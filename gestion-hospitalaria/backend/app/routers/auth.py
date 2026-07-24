from datetime import date, datetime, timedelta, timezone

import pyotp
from fastapi import APIRouter, Depends, HTTPException, Request, status
from jose import jwt
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    create_token, decode_token, get_current_user, hash_password, new_mfa_secret,
    password_expirado, verify_password, verify_totp,
)
from app.models.models import Usuario
from app.schemas.schemas import CambioPasswordIn, LoginIn, MFAIn, TokenOut
from app.services.audit import registrar

router = APIRouter(prefix="/auth", tags=["Autenticacion"])


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, request: Request, db: Session = Depends(get_db)):
    """Paso 1 del MFA: credenciales. Devuelve un token temporal de MFA."""
    user = db.query(Usuario).filter(Usuario.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        registrar(db, None, "auth", "Intento de acceso fallido", data.email,
                  request.client.host if request.client else None)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Credenciales invalidas")
    if not user.activo:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Usuario inactivo")

    registrar(db, user.id, "auth", "Credenciales validadas", None,
              request.client.host if request.client else None)

    if user.mfa_enabled:
        temp = jwt.encode(
            {"sub": str(user.id), "scope": "mfa",
             "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
            settings.JWT_SECRET, algorithm=settings.JWT_ALG)
        return TokenOut(access_token=temp, requiere_mfa=True)

    return TokenOut(access_token=create_token(user), rol=user.rol, nombre=user.nombre)


@router.post("/mfa", response_model=TokenOut)
def verificar_mfa(data: MFAIn, request: Request, db: Session = Depends(get_db)):
    """Paso 2 del MFA: codigo TOTP de 6 digitos."""
    payload = decode_token(data.mfa_token)
    if payload.get("scope") != "mfa":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Token de MFA invalido")
    user = db.query(Usuario).filter(Usuario.id == int(payload["sub"])).first()
    if not user or not user.mfa_secret or not verify_totp(user.mfa_secret, data.codigo):
        registrar(db, user.id if user else None, "auth", "MFA fallido")
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Codigo MFA incorrecto")

    registrar(db, user.id, "auth", "Inicio de sesion exitoso", None,
              request.client.host if request.client else None)
    return TokenOut(access_token=create_token(user), rol=user.rol, nombre=user.nombre)


@router.get("/mfa/provisioning")
def provisioning_uri(user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Devuelve el URI otpauth:// para registrar la cuenta en Google/Microsoft Authenticator."""
    if not user.mfa_secret:
        user.mfa_secret = new_mfa_secret()
        db.commit()
    uri = pyotp.TOTP(user.mfa_secret).provisioning_uri(
        name=user.email, issuer_name="Hospital GT")
    return {"uri": uri, "secret": user.mfa_secret}


@router.post("/password-change")
def password_change(data: CambioPasswordIn, request: Request,
                    db: Session = Depends(get_db)):
    """Permite cambiar la contrasena incluso si esta vencida (politica de 90 dias)."""
    from fastapi.security.utils import get_authorization_scheme_param
    auth = request.headers.get("Authorization", "")
    _, token = get_authorization_scheme_param(auth)
    payload = decode_token(token)
    user = db.query(Usuario).filter(Usuario.id == int(payload["sub"])).first()
    if not user or not verify_password(data.password_actual, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "La contrasena actual no coincide")
    user.password_hash = hash_password(data.password_nueva)
    user.ultima_actualizacion_password = date.today()
    db.commit()
    registrar(db, user.id, "auth", "Cambio de contrasena")
    return {"mensaje": "Contrasena actualizada. Vence en 90 dias."}


@router.get("/me")
def me(user=Depends(get_current_user)):
    return {
        "id": user.id, "nombre": user.nombre, "email": user.email, "rol": user.rol,
        "mfa_enabled": user.mfa_enabled,
        "password_vencido": password_expirado(user),
    }
