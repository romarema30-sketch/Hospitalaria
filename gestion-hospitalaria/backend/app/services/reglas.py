"""Reglas de negocio centralizadas. Cada funcion lanza HTTPException si se viola la regla."""
from datetime import date, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.models import (
    Cita, Factura, HorarioEspecialista, Medico, Paciente, Receta,
)


def _error(msg: str, code: int = status.HTTP_409_CONFLICT):
    raise HTTPException(code, msg)


# RN-01
def validar_cita_unica(db: Session, paciente_id: int, medico_id: int, fecha_hora: datetime,
                       cita_id: int | None = None) -> None:
    q = db.query(Cita).filter(
        Cita.paciente_id == paciente_id,
        Cita.medico_id == medico_id,
        Cita.fecha_hora == fecha_hora,
        Cita.estado != "cancelada",
    )
    if cita_id:
        q = q.filter(Cita.id != cita_id)
    if q.first():
        _error("El paciente ya tiene una cita con este especialista a la misma hora")


# RN-02: la cita debe caer dentro del horario configurado del especialista
def validar_horario_especialista(db: Session, medico_id: int, fecha_hora: datetime) -> None:
    horarios = db.query(HorarioEspecialista).filter(
        HorarioEspecialista.medico_id == medico_id,
        HorarioEspecialista.dia_semana == fecha_hora.weekday(),
    ).all()
    if not horarios:
        _error("El especialista no atiende ese dia")
    hora = fecha_hora.strftime("%H:%M")
    if not any(h.hora_inicio <= hora < h.hora_fin for h in horarios):
        _error("La hora solicitada esta fuera del horario de atencion del especialista")


# RN-03: paciente menor de edad requiere responsable legal
def validar_responsable_menor(paciente: Paciente) -> None:
    if paciente.es_menor and not paciente.responsable_legal_id:
        _error("Un paciente menor de edad debe estar asociado a un responsable legal")


# RN-04: solo se despacha con receta vigente
def validar_receta_vigente(receta: Receta) -> None:
    if receta.estado != "vigente":
        _error(f"La receta esta en estado '{receta.estado}' y no puede despacharse")
    if receta.fecha_vencimiento < date.today():
        receta.estado = "vencida"
        _error("La receta esta vencida")
    if not receta.firma_electronica:
        _error("La receta no cuenta con firma electronica del medico")


# RN-05: no se factura si hay pagos pendientes anteriores
def validar_sin_pagos_pendientes(db: Session, paciente_id: int) -> None:
    pendiente = db.query(Factura).filter(
        Factura.paciente_id == paciente_id, Factura.estado == "pendiente"
    ).first()
    if pendiente:
        _error(f"El paciente tiene la factura #{pendiente.id} pendiente de pago")


# RN-06: no se modifica una factura pagada
def validar_factura_editable(factura: Factura) -> None:
    if factura.estado == "pagada":
        _error("Una factura pagada no puede modificarse", status.HTTP_423_LOCKED)


# RN-07: el medico solo ve a sus pacientes asignados
def validar_acceso_medico(db: Session, usuario, paciente_id: int) -> None:
    if usuario.rol != "medico":
        return
    medico = db.query(Medico).filter(Medico.usuario_id == usuario.id).first()
    if not medico:
        _error("El usuario no tiene perfil medico asociado", status.HTTP_403_FORBIDDEN)
    asignado = db.query(Cita).filter(
        Cita.medico_id == medico.id, Cita.paciente_id == paciente_id
    ).first()
    if not asignado:
        _error("Solo puede consultar pacientes asignados a usted", status.HTTP_403_FORBIDDEN)


# RN-08: el expediente nunca se elimina definitivamente
def bloquear_eliminacion_definitiva() -> None:
    raise HTTPException(
        status.HTTP_405_METHOD_NOT_ALLOWED,
        "Los expedientes medicos no se eliminan de forma definitiva. Use la baja logica.",
    )


# RN-09: tiempo maximo para registrar una consulta
def validar_tiempo_consulta(inicio: datetime) -> None:
    limite = timedelta(minutes=settings.CONSULTA_MAX_MINUTOS)
    if datetime.now() - inicio > limite:
        _error(
            f"Se excedio el tiempo maximo de {settings.CONSULTA_MAX_MINUTOS} minutos "
            f"para registrar la consulta. Reinicie el registro.",
            status.HTTP_408_REQUEST_TIMEOUT,
        )
