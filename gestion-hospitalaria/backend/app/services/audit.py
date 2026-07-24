"""RNF: bitacora de todas las acciones de los usuarios."""
from sqlalchemy.orm import Session

from app.models.models import Bitacora


def registrar(db: Session, usuario_id: int | None, modulo: str, accion: str,
              detalle: str | None = None, ip: str | None = None) -> None:
    db.add(Bitacora(usuario_id=usuario_id, modulo=modulo, accion=accion,
                    detalle=detalle, ip=ip))
    db.commit()
