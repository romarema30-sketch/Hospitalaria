import hashlib
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.models import (
    Cita, Diagnostico, ImagenMedica, Medico, Receta, DetalleReceta, Tratamiento,
)
from app.schemas.schemas import DiagnosticoIn, ImagenMedicaIn, RecetaIn
from app.services.audit import registrar
from app.services.reglas import validar_acceso_medico, validar_tiempo_consulta

router = APIRouter(prefix="/expedientes", tags=["Expediente clinico"])


@router.post("/diagnosticos", status_code=status.HTTP_201_CREATED)
def registrar_diagnostico(data: DiagnosticoIn, db: Session = Depends(get_db),
                          user=Depends(require_roles("medico", "admin"))):
    """RF: los medicos registran diagnosticos y tratamientos.
    RN: el registro no puede exceder 5 minutos desde que se abrio la consulta."""
    validar_tiempo_consulta(data.inicio_registro)
    cita = db.query(Cita).filter(Cita.id == data.cita_id).first()
    if not cita:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Cita no encontrada")
    validar_acceso_medico(db, user, cita.paciente_id)

    diag = Diagnostico(cita_id=data.cita_id, descripcion=data.descripcion)
    db.add(diag)
    db.flush()
    for t in data.tratamientos:
        db.add(Tratamiento(diagnostico_id=diag.id, descripcion=t.descripcion))
    cita.estado = "atendida"
    db.commit()
    registrar(db, user.id, "expedientes", "Registro de diagnostico", f"cita_id={data.cita_id}")
    return {"id": diag.id}


@router.post("/recetas", status_code=status.HTTP_201_CREATED)
def emitir_receta(data: RecetaIn, db: Session = Depends(get_db),
                  user=Depends(require_roles("medico"))):
    """RF: los medicos firman electronicamente las recetas emitidas."""
    medico = db.query(Medico).filter(Medico.usuario_id == user.id).first()
    if not medico or medico.id != data.medico_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Solo el medico tratante firma la receta")

    firma = hashlib.sha256(
        f"{medico.colegiado}|{data.cita_id}|{data.pin_firma}|{date.today()}".encode()
    ).hexdigest()

    receta = Receta(
        cita_id=data.cita_id, medico_id=data.medico_id,
        fecha_vencimiento=date.today() + timedelta(days=settings.RECETA_VIGENCIA_DIAS),
        firma_electronica=firma, estado="vigente",
    )
    db.add(receta)
    db.flush()
    for d in data.detalles:
        db.add(DetalleReceta(receta_id=receta.id, medicamento_id=d.medicamento_id,
                             dosis=d.dosis, cantidad=d.cantidad))
    db.commit()
    registrar(db, user.id, "expedientes", "Emision de receta firmada", f"receta_id={receta.id}")
    return {"id": receta.id, "firma_electronica": firma,
            "vence": receta.fecha_vencimiento.isoformat()}


@router.get("/recetas/{receta_id}")
def ver_receta(receta_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    r = db.query(Receta).filter(Receta.id == receta_id).first()
    if not r:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Receta no encontrada")
    return {
        "id": r.id, "estado": r.estado, "fecha_emision": r.fecha_emision,
        "fecha_vencimiento": r.fecha_vencimiento, "firma_electronica": r.firma_electronica,
        "detalles": [{"medicamento_id": d.medicamento_id, "dosis": d.dosis,
                      "cantidad": d.cantidad, "despachado": d.despachado} for d in r.detalles],
    }


@router.post("/imagenes", status_code=status.HTTP_201_CREATED)
def registrar_imagen(data: ImagenMedicaIn, db: Session = Depends(get_db),
                     user=Depends(require_roles("medico", "laboratorio", "admin"))):
    """RF: registro de imagenes medicas (radiografias, tomografias)."""
    if data.tipo not in ("radiografia", "tomografia", "ultrasonido", "resonancia"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Tipo de imagen no soportado")
    img = ImagenMedica(**data.model_dump())
    db.add(img)
    db.commit()
    registrar(db, user.id, "expedientes", "Carga de imagen medica", f"paciente_id={data.paciente_id}")
    return {"id": img.id}


@router.get("/imagenes/{paciente_id}")
def imagenes(paciente_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    validar_acceso_medico(db, user, paciente_id)
    return [{"id": i.id, "tipo": i.tipo, "url_dicom": i.url_dicom, "fecha": i.fecha}
            for i in db.query(ImagenMedica).filter(ImagenMedica.paciente_id == paciente_id).all()]
