from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_roles
from app.models.models import Bitacora

router = APIRouter(prefix="/bitacora", tags=["Bitacora"])


@router.get("")
def listar(desde: datetime | None = None, hasta: datetime | None = None,
           usuario_id: int | None = None, modulo: str | None = None,
           limite: int = 200, db: Session = Depends(get_db),
           user=Depends(require_roles("admin"))):
    """La bitacora es de solo lectura: no existen endpoints de edicion ni borrado."""
    q = db.query(Bitacora)
    if desde:
        q = q.filter(Bitacora.fecha_hora >= desde)
    if hasta:
        q = q.filter(Bitacora.fecha_hora <= hasta)
    if usuario_id:
        q = q.filter(Bitacora.usuario_id == usuario_id)
    if modulo:
        q = q.filter(Bitacora.modulo == modulo)
    filas = q.order_by(Bitacora.fecha_hora.desc()).limit(limite).all()
    return [{"id": b.id, "usuario_id": b.usuario_id, "modulo": b.modulo,
             "accion": b.accion, "detalle": b.detalle, "ip": b.ip,
             "fecha_hora": b.fecha_hora} for b in filas]
