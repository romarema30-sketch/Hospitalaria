"""Modelo de datos derivado del diagrama ER de Gestion Hospitalaria."""
from datetime import date, datetime

from sqlalchemy import (
    Boolean, Date, DateTime, ForeignKey, Identity, Integer, Numeric, String, Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Usuario(Base):
    __tablename__ = "USUARIO"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    rol: Mapped[str] = mapped_column(String(20), nullable=False)  # admin|medico|recepcionista|paciente|laboratorio|farmacia
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    mfa_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    mfa_secret: Mapped[str | None] = mapped_column(String(64))
    ultima_actualizacion_password: Mapped[date] = mapped_column(Date, default=date.today)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)

    bitacoras: Mapped[list["Bitacora"]] = relationship(back_populates="usuario")


class ResponsableLegal(Base):
    __tablename__ = "RESPONSABLE_LEGAL"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    identificacion: Mapped[str] = mapped_column(String(255), nullable=False)  # cifrado AES-256
    contacto: Mapped[str] = mapped_column(String(255))                        # cifrado AES-256
    pacientes: Mapped[list["Paciente"]] = relationship(back_populates="responsable")


class Paciente(Base):
    __tablename__ = "PACIENTE"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    fecha_nacimiento: Mapped[date] = mapped_column(Date, nullable=False)
    identificacion: Mapped[str] = mapped_column(String(255), nullable=False)  # cifrado
    contacto: Mapped[str] = mapped_column(String(255))                        # cifrado (email|telefono)
    responsable_legal_id: Mapped[int | None] = mapped_column(ForeignKey("RESPONSABLE_LEGAL.id"))
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("USUARIO.id"))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)  # RN: nunca se elimina fisicamente

    responsable: Mapped["ResponsableLegal | None"] = relationship(back_populates="pacientes")
    citas: Mapped[list["Cita"]] = relationship(back_populates="paciente")

    @property
    def es_menor(self) -> bool:
        hoy = date.today()
        edad = hoy.year - self.fecha_nacimiento.year - (
            (hoy.month, hoy.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day)
        )
        return edad < 18


class Medico(Base):
    __tablename__ = "MEDICO"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    especialidad: Mapped[str] = mapped_column(String(80), nullable=False)
    colegiado: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("USUARIO.id"))
    horarios: Mapped[list["HorarioEspecialista"]] = relationship(back_populates="medico")


class HorarioEspecialista(Base):
    __tablename__ = "HORARIO_ESPECIALISTA"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    medico_id: Mapped[int] = mapped_column(ForeignKey("MEDICO.id"), nullable=False)
    dia_semana: Mapped[int] = mapped_column(Integer, nullable=False)  # 0=lunes .. 6=domingo
    # Oracle no tiene tipo TIME: se almacena como texto 'HH:MM' (comparable y ordenable)
    hora_inicio: Mapped[str] = mapped_column(String(5), nullable=False)
    hora_fin: Mapped[str] = mapped_column(String(5), nullable=False)
    medico: Mapped["Medico"] = relationship(back_populates="horarios")


class Cita(Base):
    __tablename__ = "CITA"
    __table_args__ = (
        # RN-01: un paciente no puede tener dos citas a la misma hora con el mismo especialista
        UniqueConstraint("paciente_id", "medico_id", "fecha_hora", name="UQ_CITA_PAC_MED_HORA"),
    )
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    paciente_id: Mapped[int] = mapped_column(ForeignKey("PACIENTE.id"), nullable=False)
    medico_id: Mapped[int] = mapped_column(ForeignKey("MEDICO.id"), nullable=False)
    fecha_hora: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="programada")
    canal: Mapped[str] = mapped_column(String(20), default="web")  # web|movil
    recordatorio_enviado: Mapped[bool] = mapped_column(Boolean, default=False)

    paciente: Mapped["Paciente"] = relationship(back_populates="citas")
    diagnostico: Mapped["Diagnostico | None"] = relationship(back_populates="cita", uselist=False)


class Diagnostico(Base):
    __tablename__ = "DIAGNOSTICO"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    cita_id: Mapped[int] = mapped_column(ForeignKey("CITA.id"), unique=True, nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    registrado_en: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    cita: Mapped["Cita"] = relationship(back_populates="diagnostico")
    tratamientos: Mapped[list["Tratamiento"]] = relationship(back_populates="diagnostico")


class Tratamiento(Base):
    __tablename__ = "TRATAMIENTO"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    diagnostico_id: Mapped[int] = mapped_column(ForeignKey("DIAGNOSTICO.id"), nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)
    diagnostico: Mapped["Diagnostico"] = relationship(back_populates="tratamientos")


class Medicamento(Base):
    __tablename__ = "MEDICAMENTO"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    stock: Mapped[int] = mapped_column(Integer, default=0)
    stock_minimo: Mapped[int] = mapped_column(Integer, default=10)
    precio: Mapped[float] = mapped_column(Numeric(10, 2), default=0)


class Receta(Base):
    __tablename__ = "RECETA"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    cita_id: Mapped[int] = mapped_column(ForeignKey("CITA.id"), nullable=False)
    medico_id: Mapped[int] = mapped_column(ForeignKey("MEDICO.id"), nullable=False)
    fecha_emision: Mapped[date] = mapped_column(Date, default=date.today)
    fecha_vencimiento: Mapped[date] = mapped_column(Date, nullable=False)
    firma_electronica: Mapped[str] = mapped_column(String(255), nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="vigente")  # vigente|vencida|utilizada
    detalles: Mapped[list["DetalleReceta"]] = relationship(back_populates="receta")


class DetalleReceta(Base):
    __tablename__ = "DETALLE_RECETA"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    receta_id: Mapped[int] = mapped_column(ForeignKey("RECETA.id"), nullable=False)
    medicamento_id: Mapped[int] = mapped_column(ForeignKey("MEDICAMENTO.id"), nullable=False)
    dosis: Mapped[str] = mapped_column(String(120))
    cantidad: Mapped[int] = mapped_column(Integer, default=1)
    despachado: Mapped[bool] = mapped_column(Boolean, default=False)
    receta: Mapped["Receta"] = relationship(back_populates="detalles")


class ResultadoLaboratorio(Base):
    __tablename__ = "RESULTADO_LABORATORIO"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    paciente_id: Mapped[int] = mapped_column(ForeignKey("PACIENTE.id"), nullable=False)
    cita_id: Mapped[int | None] = mapped_column(ForeignKey("CITA.id"))
    tipo_examen: Mapped[str] = mapped_column(String(120), nullable=False)
    resultado: Mapped[str] = mapped_column(Text, nullable=False)
    es_critico: Mapped[bool] = mapped_column(Boolean, default=False)
    fecha: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    origen: Mapped[str] = mapped_column(String(20), default="interno")  # interno|externo


class ImagenMedica(Base):
    __tablename__ = "IMAGEN_MEDICA"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    paciente_id: Mapped[int] = mapped_column(ForeignKey("PACIENTE.id"), nullable=False)
    tipo: Mapped[str] = mapped_column(String(30), nullable=False)  # radiografia|tomografia
    url_dicom: Mapped[str] = mapped_column(String(400), nullable=False)
    fecha: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)


class Factura(Base):
    __tablename__ = "FACTURA"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    paciente_id: Mapped[int] = mapped_column(ForeignKey("PACIENTE.id"), nullable=False)
    monto: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    estado: Mapped[str] = mapped_column(String(20), default="pendiente")  # pendiente|pagada
    fecha: Mapped[date] = mapped_column(Date, default=date.today)
    detalles: Mapped[list["DetalleFactura"]] = relationship(back_populates="factura")


class DetalleFactura(Base):
    __tablename__ = "DETALLE_FACTURA"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    factura_id: Mapped[int] = mapped_column(ForeignKey("FACTURA.id"), nullable=False)
    concepto: Mapped[str] = mapped_column(String(200), nullable=False)
    monto: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    factura: Mapped["Factura"] = relationship(back_populates="detalles")


class Bitacora(Base):
    __tablename__ = "BITACORA"
    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("USUARIO.id"))
    accion: Mapped[str] = mapped_column(String(200), nullable=False)
    modulo: Mapped[str] = mapped_column(String(60), nullable=False)
    detalle: Mapped[str | None] = mapped_column(Text)
    ip: Mapped[str | None] = mapped_column(String(60))
    fecha_hora: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    usuario: Mapped["Usuario | None"] = relationship(back_populates="bitacoras")
