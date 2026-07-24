from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.crypto import decrypt, encrypt
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.models import Paciente, ResponsableLegal
from app.schemas.schemas import PacienteIn, PacienteOut, ResponsableIn
from app.services.audit import registrar
from app.services.reglas import bloquear_eliminacion_definitiva, validar_acceso_medico, validar_responsable_menor

router = APIRouter(prefix="/pacientes", tags=["Pacientes"])


def _salida(p: Paciente) -> PacienteOut:
    return PacienteOut(
        id=p.id, nombre=p.nombre, fecha_nacimiento=p.fecha_nacimiento,
        identificacion=decrypt(p.identificacion), contacto=decrypt(p.contacto),
        responsable_legal_id=p.responsable_legal_id, es_menor=p.es_menor, activo=p.activo,
    )


@router.post("/responsables", status_code=status.HTTP_201_CREATED)
def crear_responsable(data: ResponsableIn, db: Session = Depends(get_db),
                      user=Depends(require_roles("admin", "recepcionista"))):
    r = ResponsableLegal(nombre=data.nombre, identificacion=encrypt(data.identificacion),
                         contacto=encrypt(data.contacto))
    db.add(r)
    db.commit()
    registrar(db, user.id, "pacientes", "Alta de responsable legal", r.nombre)
    return {"id": r.id}


@router.post("", response_model=PacienteOut, status_code=status.HTTP_201_CREATED)
def crear_paciente(data: PacienteIn, request: Request, db: Session = Depends(get_db),
                   user=Depends(require_roles("admin", "recepcionista"))):
    """RF: los recepcionistas registran nuevos pacientes."""
    p = Paciente(
        nombre=data.nombre, fecha_nacimiento=data.fecha_nacimiento,
        identificacion=encrypt(data.identificacion), contacto=encrypt(data.contacto),
        responsable_legal_id=data.responsable_legal_id,
    )
    validar_responsable_menor(p)
    db.add(p)
    db.commit()
    db.refresh(p)
    registrar(db, user.id, "pacientes", "Registro de paciente", f"paciente_id={p.id}",
              request.client.host if request.client else None)
    return _salida(p)


@router.get("", response_model=list[PacienteOut])
def listar(db: Session = Depends(get_db), user=Depends(get_current_user)):
    q = db.query(Paciente).filter(Paciente.activo == True)
    if user.rol == "medico":
        from app.models.models import Cita, Medico
        medico = db.query(Medico).filter(Medico.usuario_id == user.id).first()
        ids = [c.paciente_id for c in db.query(Cita).filter(
            Cita.medico_id == (medico.id if medico else -1)).all()]
        q = q.filter(Paciente.id.in_(ids or [-1]))
    return [_salida(p) for p in q.all()]


@router.get("/{paciente_id}", response_model=PacienteOut)
def detalle(paciente_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    validar_acceso_medico(db, user, paciente_id)
    p = db.query(Paciente).filter(Paciente.id == paciente_id).first()
    if not p:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Paciente no encontrado")
    registrar(db, user.id, "pacientes", "Consulta de expediente", f"paciente_id={paciente_id}")
    return _salida(p)


@router.delete("/{paciente_id}")
def eliminar(paciente_id: int, user=Depends(require_roles("admin"))):
    """RN: ningun usuario puede eliminar expedientes medicos definitivamente."""
    bloquear_eliminacion_definitiva()


@router.patch("/{paciente_id}/baja")
def baja_logica(paciente_id: int, db: Session = Depends(get_db),
                user=Depends(require_roles("admin"))):
    p = db.query(Paciente).filter(Paciente.id == paciente_id).first()
    if not p:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Paciente no encontrado")
    p.activo = False
    db.commit()
    registrar(db, user.id, "pacientes", "Baja logica de expediente", f"paciente_id={paciente_id}")
    return {"mensaje": "Expediente inactivado. La informacion se conserva en el historico."}
