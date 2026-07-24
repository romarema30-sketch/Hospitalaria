from datetime import datetime, timedelta, timezone

import pyotp
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_PREFIX}/auth/login")


def hash_password(p: str) -> str:
    return pwd_context.hash(p)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def new_mfa_secret() -> str:
    return pyotp.random_base32()


def verify_totp(secret: str, code: str) -> bool:
    return pyotp.TOTP(secret).verify(code, valid_window=1)


def create_token(user, scope: str = "access") -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_MINUTES)
    payload = {
        "sub": str(user.id),
        "rol": user.rol,
        "nombre": user.nombre,
        "scope": scope,
        "exp": exp,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
    except JWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token invalido o expirado")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    from app.models.models import Usuario

    payload = decode_token(token)
    if payload.get("scope") != "access":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Falta completar el segundo factor (MFA)")
    user = db.query(Usuario).filter(Usuario.id == int(payload["sub"])).first()
    if not user or not user.activo:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuario no valido")
    if password_expirado(user):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Contrasena vencida: debe cambiarla antes de continuar (politica de 90 dias)",
        )
    return user


def password_expirado(user) -> bool:
    if not user.ultima_actualizacion_password:
        return True
    dias = (datetime.now(timezone.utc).date() - user.ultima_actualizacion_password).days
    return dias >= settings.PASSWORD_MAX_DAYS


def require_roles(*roles: str):
    def dep(user=Depends(get_current_user)):
        if user.rol not in roles:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                f"El rol '{user.rol}' no tiene permiso sobre este recurso",
            )
        return user

    return dep
