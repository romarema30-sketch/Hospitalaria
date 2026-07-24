from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.crypto import decrypt
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.models import Cita, HorarioEspecialista, Medico, Paciente
from app.schemas.schemas import CitaIn, CitaOut, HorarioIn, MedicoIn
from app.services.audit import registrar
from app.services.notificaciones import enviar_email, enviar_sms
from app.services.reglas import (
    validar_acceso_medico, validar_cita_unica, validar_horario_especialista,
    validar_responsable_menor,
)

router = APIRouter(prefix="/citas", tags=["Citas"])


@router.post("", response_model=CitaOut, status_code=status.HTTP_201_CREATED)
def agendar(data: CitaIn, db: Session = Depends(get_db), user=Depends(get_current_user)):
    paciente = db.query(Paciente).filter(Paciente.id == data.paciente_id,
                                         Paciente.activo == True).first()
    if not paciente:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Paciente no encontrado")
    validar_responsable_menor(paciente)
    validar_cita_unica(db, data.paciente_id, data.medico_id, data.fecha_hora)
    validar_horario_especialista(db, data.medico_id, data.fecha_hora)

    cita = Cita(**data.model_dump())
    db.add(cita)
    db.commit()
    db.refresh(cita)

    contacto = decrypt(paciente.contacto) or ""
    texto = f"Su cita quedo agendada para el {cita.fecha_hora:%d/%m/%Y %H:%M}."
    if "@" in contacto:
        enviar_email(contacto, "Confirmacion de cita", texto)
    else:
        enviar_sms(contacto, texto)

    registrar(db, user.id, "citas", "Cita agendada", f"cita_id={cita.id} canal={cita.canal}")
    return cita


@router.get("", response_model=list[CitaOut])
def listar(paciente_id: int | None = None, db: Session = Depends(get_db),
           user=Depends(get_current_user)):
    q = db.query(Cita)
    if user.rol == "medico":
        medico = db.query(Medico).filter(Medico.usuario_id == user.id).first()
        q = q.filter(Cita.medico_id == (medico.id if medico else -1))
    if paciente_id:
        validar_acceso_medico(db, user, paciente_id)
        q = q.filter(Cita.paciente_id == paciente_id)
    return q.order_by(Cita.fecha_hora).all()


@router.patch("/{cita_id}/estado")
def cambiar_estado(cita_id: int, estado: str, db: Session = Depends(get_db),
                   user=Depends(get_current_user)):
    if estado not in ("programada", "confirmada", "atendida", "cancelada"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Estado no valido")
    cita = db.query(Cita).filter(Cita.id == cita_id).first()
    if not cita:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cita no encontrada")
    cita.estado = estado
    db.commit()
    registrar(db, user.id, "citas", f"Cambio de estado a {estado}", f"cita_id={cita_id}")
    return {"id": cita.id, "estado": cita.estado}


@router.post("/medicos", status_code=status.HTTP_201_CREATED)
def crear_medico(data: MedicoIn, db: Session = Depends(get_db),
                 user=Depends(require_roles("admin"))):
    m = Medico(**data.model_dump())
    db.add(m)
    db.commit()
    registrar(db, user.id, "citas", "Alta de medico", m.colegiado)
    return {"id": m.id}


@router.get("/medicos")
def listar_medicos(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return [{"id": m.id, "nombre": m.nombre, "especialidad": m.especialidad}
            for m in db.query(Medico).all()]


@router.post("/horarios", status_code=status.HTTP_201_CREATED)
def crear_horario(data: HorarioIn, db: Session = Depends(get_db),
                  user=Depends(require_roles("admin"))):
    """RF: los administradores configuran los horarios de atencion de cada especialista."""
    h = HorarioEspecialista(**data.model_dump())
    db.add(h)
    db.commit()
    registrar(db, user.id, "citas", "Configuracion de horario", f"medico_id={data.medico_id}")
    return {"id": h.id}


@router.get("/horarios/{medico_id}")
def horarios(medico_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return [{"id": h.id, "dia_semana": h.dia_semana,
             "hora_inicio": h.hora_inicio, "hora_fin": h.hora_fin}
            for h in db.query(HorarioEspecialista).filter(
                HorarioEspecialista.medico_id == medico_id).all()]


@router.get("/agenda/proximas-24h", response_model=list[CitaOut])
def proximas(db: Session = Depends(get_db), user=Depends(get_current_user)):
    ahora = datetime.now()
    return db.query(Cita).filter(
        Cita.fecha_hora.between(ahora, ahora + timedelta(hours=24)),
        Cita.estado.in_(["programada", "confirmada"]),
    ).all()
