from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.models import DetalleReceta, Medicamento, Receta
from app.schemas.schemas import DespachoIn, MedicamentoIn
from app.services.audit import registrar
from app.services.notificaciones import enviar_email
from app.services.reglas import validar_receta_vigente

router = APIRouter(prefix="/farmacia", tags=["Farmacia"])


@router.post("/medicamentos", status_code=status.HTTP_201_CREATED)
def crear_medicamento(data: MedicamentoIn, db: Session = Depends(get_db),
                      user=Depends(require_roles("admin", "farmacia"))):
    m = Medicamento(**data.model_dump())
    db.add(m)
    db.commit()
    registrar(db, user.id, "farmacia", "Alta de medicamento", m.nombre)
    return {"id": m.id}


@router.get("/inventario")
def inventario(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return [{"id": m.id, "nombre": m.nombre, "stock": m.stock,
             "stock_minimo": m.stock_minimo,
             "bajo_minimo": m.stock <= m.stock_minimo}
            for m in db.query(Medicamento).order_by(Medicamento.nombre).all()]


@router.post("/despachar")
def despachar(data: DespachoIn, db: Session = Depends(get_db),
              user=Depends(require_roles("farmacia", "admin"))):
    """RN: los medicamentos solo se despachan con receta medica vigente.
    RF: el inventario se descuenta automaticamente."""
    receta = db.query(Receta).filter(Receta.id == data.receta_id).first()
    if not receta:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Receta no encontrada")
    validar_receta_vigente(receta)

    detalles = db.query(DetalleReceta).filter(
        DetalleReceta.receta_id == receta.id, DetalleReceta.despachado == False).all()
    if not detalles:
        raise HTTPException(status.HTTP_409_CONFLICT, "La receta ya fue despachada por completo")

    faltantes = []
    for d in detalles:
        med = db.query(Medicamento).filter(Medicamento.id == d.medicamento_id).first()
        if not med or med.stock < d.cantidad:
            faltantes.append(med.nombre if med else f"id={d.medicamento_id}")
    if faltantes:
        raise HTTPException(status.HTTP_409_CONFLICT,
                            f"Existencias insuficientes: {', '.join(faltantes)}")

    alertas = []
    for d in detalles:
        med = db.query(Medicamento).filter(Medicamento.id == d.medicamento_id).first()
        med.stock -= d.cantidad
        d.despachado = True
        if med.stock <= med.stock_minimo:
            alertas.append(med.nombre)

    receta.estado = "utilizada"
    db.commit()

    if alertas:
        enviar_email("farmacia@hospital.gt", "Existencias bajo el minimo",
                     "Reabastecer: " + ", ".join(alertas))

    registrar(db, user.id, "farmacia", "Despacho de receta", f"receta_id={receta.id}")
    return {"mensaje": "Receta despachada", "alertas_stock": alertas}


@router.post("/mantenimiento/vencer-recetas")
def vencer_recetas(db: Session = Depends(get_db), user=Depends(require_roles("admin"))):
    n = db.query(Receta).filter(Receta.estado == "vigente",
                                Receta.fecha_vencimiento < date.today()).update(
        {"estado": "vencida"}, synchronize_session=False)
    db.commit()
    registrar(db, user.id, "farmacia", "Vencimiento automatico de recetas", f"total={n}")
    return {"recetas_vencidas": n}
