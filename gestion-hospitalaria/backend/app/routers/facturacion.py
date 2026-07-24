from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_roles
from app.models.models import DetalleFactura, Factura
from app.schemas.schemas import FacturaIn
from app.services.audit import registrar
from app.services.reglas import validar_factura_editable, validar_sin_pagos_pendientes

router = APIRouter(prefix="/facturacion", tags=["Facturacion"])


@router.post("", status_code=status.HTTP_201_CREATED)
def emitir(data: FacturaIn, db: Session = Depends(get_db),
           user=Depends(require_roles("admin", "recepcionista"))):
    """RN: no se emite factura si el paciente tiene pagos pendientes anteriores."""
    validar_sin_pagos_pendientes(db, data.paciente_id)

    total = sum(float(d.get("monto", 0)) for d in data.detalles)
    f = Factura(paciente_id=data.paciente_id, monto=total, estado="pendiente")
    db.add(f)
    db.flush()
    for d in data.detalles:
        db.add(DetalleFactura(factura_id=f.id, concepto=d.get("concepto", "Servicio"),
                              monto=float(d.get("monto", 0))))
    db.commit()
    registrar(db, user.id, "facturacion", "Emision de factura", f"factura_id={f.id}")
    return {"id": f.id, "monto": total}


@router.get("")
def listar(paciente_id: int | None = None, db: Session = Depends(get_db),
           user=Depends(require_roles("admin", "recepcionista"))):
    q = db.query(Factura)
    if paciente_id:
        q = q.filter(Factura.paciente_id == paciente_id)
    return [{"id": f.id, "paciente_id": f.paciente_id, "monto": float(f.monto),
             "estado": f.estado, "fecha": f.fecha} for f in q.all()]


@router.patch("/{factura_id}")
def modificar(factura_id: int, monto: float, db: Session = Depends(get_db),
              user=Depends(require_roles("admin", "recepcionista"))):
    """RN: ningun empleado puede modificar una factura ya pagada."""
    f = db.query(Factura).filter(Factura.id == factura_id).first()
    if not f:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Factura no encontrada")
    validar_factura_editable(f)
    f.monto = monto
    db.commit()
    registrar(db, user.id, "facturacion", "Modificacion de factura", f"factura_id={factura_id}")
    return {"id": f.id, "monto": float(f.monto)}


@router.post("/{factura_id}/pagar")
def pagar(factura_id: int, db: Session = Depends(get_db),
          user=Depends(require_roles("admin", "recepcionista"))):
    f = db.query(Factura).filter(Factura.id == factura_id).first()
    if not f:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Factura no encontrada")
    if f.estado == "pagada":
        raise HTTPException(status.HTTP_409_CONFLICT, "La factura ya esta pagada")
    f.estado = "pagada"
    db.commit()
    registrar(db, user.id, "facturacion", "Pago de factura", f"factura_id={factura_id}")
    return {"id": f.id, "estado": f.estado}
