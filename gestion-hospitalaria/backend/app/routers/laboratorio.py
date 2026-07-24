from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.models import Cita, Medico, Paciente, ResultadoLaboratorio, Usuario
from app.schemas.schemas import ResultadoLabIn
from app.services.audit import registrar
from app.services.notificaciones import alerta_resultado_critico
from app.services.pdf import resultado_pdf
from app.services.reglas import validar_acceso_medico

router = APIRouter(prefix="/laboratorio", tags=["Laboratorio"])


@router.post("/resultados", status_code=status.HTTP_201_CREATED)
def registrar_resultado(data: ResultadoLabIn, db: Session = Depends(get_db),
                        user=Depends(require_roles("laboratorio", "admin"))):
    """RF: el laboratorio registra automaticamente los resultados.
    RF: notificacion automatica al medico cuando el resultado es critico."""
    r = ResultadoLaboratorio(**data.model_dump())
    db.add(r)
    db.commit()
    db.refresh(r)

    if r.es_critico:
        paciente = db.query(Paciente).filter(Paciente.id == r.paciente_id).first()
        email_medico = None
        if r.cita_id:
            cita = db.query(Cita).filter(Cita.id == r.cita_id).first()
            if cita:
                medico = db.query(Medico).filter(Medico.id == cita.medico_id).first()
                if medico and medico.usuario_id:
                    u = db.query(Usuario).filter(Usuario.id == medico.usuario_id).first()
                    email_medico = u.email if u else None
        alerta_resultado_critico(email_medico or "direccion.medica@hospital.gt",
                                 paciente.nombre if paciente else "N/D", r.tipo_examen)
        registrar(db, user.id, "laboratorio", "Alerta de resultado critico enviada",
                  f"resultado_id={r.id}")

    registrar(db, user.id, "laboratorio", "Registro de resultado", f"resultado_id={r.id}")
    return {"id": r.id, "es_critico": r.es_critico}


@router.post("/integracion/externo", status_code=status.HTTP_202_ACCEPTED)
def ingesta_externa(payload: list[ResultadoLabIn], db: Session = Depends(get_db),
                    user=Depends(require_roles("laboratorio", "admin"))):
    """Endpoint de integracion con el laboratorio clinico externo."""
    creados = []
    for item in payload:
        r = ResultadoLaboratorio(**{**item.model_dump(), "origen": "externo"})
        db.add(r)
        db.flush()
        creados.append(r.id)
    db.commit()
    registrar(db, user.id, "laboratorio", "Ingesta de laboratorio externo", str(creados))
    return {"recibidos": len(creados), "ids": creados}


@router.get("/resultados/{paciente_id}")
def listar_resultados(paciente_id: int, db: Session = Depends(get_db),
                      user=Depends(get_current_user)):
    validar_acceso_medico(db, user, paciente_id)
    return [{"id": r.id, "tipo_examen": r.tipo_examen, "es_critico": r.es_critico,
             "fecha": r.fecha, "origen": r.origen}
            for r in db.query(ResultadoLaboratorio).filter(
                ResultadoLaboratorio.paciente_id == paciente_id).all()]


@router.get("/resultados/{resultado_id}/pdf")
def descargar_pdf(resultado_id: int, db: Session = Depends(get_db),
                  user=Depends(get_current_user)):
    """RF: los pacientes descargan sus resultados en formato PDF."""
    r = db.query(ResultadoLaboratorio).filter(ResultadoLaboratorio.id == resultado_id).first()
    if not r:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Resultado no encontrado")
    paciente = db.query(Paciente).filter(Paciente.id == r.paciente_id).first()
    if user.rol == "paciente" and paciente.usuario_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Solo puede descargar sus propios resultados")
    validar_acceso_medico(db, user, r.paciente_id)

    pdf = resultado_pdf(paciente.nombre if paciente else "N/D", r)
    registrar(db, user.id, "laboratorio", "Descarga de resultado PDF", f"resultado_id={r.id}")
    return Response(pdf, media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="resultado_{r.id}.pdf"'})
