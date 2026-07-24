import logging
from contextlib import asynccontextmanager
from datetime import datetime, timedelta

from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.routers import (
    auth, bitacora, citas, expedientes, facturacion, farmacia, laboratorio,
    pacientes, reportes,
)

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("hospital")
scheduler = BackgroundScheduler(timezone="America/Guatemala")


def job_recordatorios():
    """Recordatorios automaticos de cita por correo y SMS (24 h antes)."""
    from app.core.crypto import decrypt
    from app.models.models import Cita, Paciente
    from app.services.notificaciones import enviar_email, enviar_sms

    db = SessionLocal()
    try:
        ahora = datetime.now()
        citas = db.query(Cita).filter(
            Cita.fecha_hora.between(ahora, ahora + timedelta(hours=24)),
            Cita.recordatorio_enviado == False,
            Cita.estado.in_(["programada", "confirmada"]),
        ).all()
        for c in citas:
            p = db.query(Paciente).filter(Paciente.id == c.paciente_id).first()
            if not p:
                continue
            contacto = decrypt(p.contacto) or ""
            texto = f"Recordatorio: su cita es el {c.fecha_hora:%d/%m/%Y a las %H:%M}."
            enviar_email(contacto, "Recordatorio de cita", texto) if "@" in contacto \
                else enviar_sms(contacto, texto)
            c.recordatorio_enviado = True
        db.commit()
        log.info("Recordatorios enviados: %d", len(citas))
    finally:
        db.close()


def job_vencer_recetas():
    from datetime import date
    from app.models.models import Receta

    db = SessionLocal()
    try:
        n = db.query(Receta).filter(Receta.estado == "vigente",
                                    Receta.fecha_vencimiento < date.today()).update(
            {"estado": "vencida"}, synchronize_session=False)
        db.commit()
        log.info("Recetas vencidas: %d", n)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    scheduler.add_job(job_recordatorios, "interval", hours=1, id="recordatorios")
    scheduler.add_job(job_vencer_recetas, "cron", hour=0, minute=5, id="vencer_recetas")
    scheduler.start()
    log.info("Backend iniciado")
    yield
    scheduler.shutdown()


app = FastAPI(
    title=settings.APP_NAME,
    description="API del Sistema de Gestion Hospitalaria",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for modulo in (auth, pacientes, citas, expedientes, laboratorio, farmacia,
               facturacion, reportes, bitacora):
    app.include_router(modulo.router, prefix=settings.API_PREFIX)


@app.get(f"{settings.API_PREFIX}/health", tags=["Sistema"])
def health():
    return {"estado": "ok", "servicio": settings.APP_NAME,
            "hora": datetime.now().isoformat()}
