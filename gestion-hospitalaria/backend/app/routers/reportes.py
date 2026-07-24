from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_roles
from app.models.models import Bitacora, Cita, Factura, Medicamento, ResultadoLaboratorio
from app.services.audit import registrar

router = APIRouter(prefix="/reportes", tags=["Reportes e indicadores"])


@router.get("/ingresos-mensuales")
def ingresos_mensuales(anio: int, db: Session = Depends(get_db),
                       user=Depends(require_roles("admin"))):
    """RF: los administradores generan reportes mensuales de ingresos."""
    filas = db.query(
        func.extract("month", Factura.fecha).label("mes"),
        func.sum(Factura.monto).label("total"),
        func.count(Factura.id).label("facturas"),
    ).filter(
        func.extract("year", Factura.fecha) == anio, Factura.estado == "pagada"
    ).group_by(func.extract("month", Factura.fecha)).all()

    registrar(db, user.id, "reportes", "Reporte de ingresos mensuales", f"anio={anio}")
    return [{"mes": int(f.mes), "total": float(f.total or 0), "facturas": f.facturas}
            for f in filas]


@router.get("/indicadores")
def indicadores(db: Session = Depends(get_db), user=Depends(require_roles("admin"))):
    """RF: indicadores estadisticos para la direccion del hospital."""
    hoy = date.today()
    citas_total = db.query(func.count(Cita.id)).scalar() or 0
    atendidas = db.query(func.count(Cita.id)).filter(Cita.estado == "atendida").scalar() or 0
    canceladas = db.query(func.count(Cita.id)).filter(Cita.estado == "cancelada").scalar() or 0
    return {
        "citas_totales": citas_total,
        "citas_atendidas": atendidas,
        "tasa_ausentismo_pct": round((canceladas / citas_total * 100) if citas_total else 0, 2),
        "resultados_criticos": db.query(func.count(ResultadoLaboratorio.id)).filter(
            ResultadoLaboratorio.es_critico == True).scalar() or 0,
        "medicamentos_bajo_minimo": db.query(func.count(Medicamento.id)).filter(
            Medicamento.stock <= Medicamento.stock_minimo).scalar() or 0,
        "ingresos_mes_actual": float(db.query(func.sum(Factura.monto)).filter(
            Factura.estado == "pagada",
            func.extract("month", Factura.fecha) == hoy.month,
            func.extract("year", Factura.fecha) == hoy.year).scalar() or 0),
        "cartera_pendiente": float(db.query(func.sum(Factura.monto)).filter(
            Factura.estado == "pendiente").scalar() or 0),
        "eventos_bitacora": db.query(func.count(Bitacora.id)).scalar() or 0,
    }
