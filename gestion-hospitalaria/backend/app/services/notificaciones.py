"""Envio de recordatorios y alertas por correo y SMS."""
import logging
import smtplib
from email.message import EmailMessage

import httpx

from app.core.config import settings

log = logging.getLogger("notificaciones")


def enviar_email(destino: str, asunto: str, cuerpo: str) -> bool:
    try:
        msg = EmailMessage()
        msg["From"] = "no-reply@hospital.gt"
        msg["To"] = destino
        msg["Subject"] = asunto
        msg.set_content(cuerpo)
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=10) as s:
            s.send_message(msg)
        return True
    except Exception as exc:  # el fallo de notificacion nunca bloquea la operacion clinica
        log.warning("No se pudo enviar el correo a %s: %s", destino, exc)
        return False


def enviar_sms(telefono: str, texto: str) -> bool:
    try:
        httpx.post(settings.SMS_GATEWAY_URL, json={"to": telefono, "body": texto}, timeout=10)
        return True
    except Exception as exc:
        log.warning("No se pudo enviar el SMS a %s: %s", telefono, exc)
        return False


def alerta_resultado_critico(medico_email: str, paciente: str, examen: str) -> None:
    enviar_email(
        medico_email,
        f"RESULTADO CRITICO - {paciente}",
        f"El examen '{examen}' del paciente {paciente} fue clasificado como CRITICO. "
        f"Revise el expediente de inmediato.",
    )
