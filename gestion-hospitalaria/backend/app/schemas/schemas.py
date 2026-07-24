from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class MFAIn(BaseModel):
    mfa_token: str
    codigo: str = Field(min_length=6, max_length=6)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    requiere_mfa: bool = False
    rol: str | None = None
    nombre: str | None = None


class CambioPasswordIn(BaseModel):
    password_actual: str
    password_nueva: str = Field(min_length=10)


class ResponsableIn(BaseModel):
    nombre: str
    identificacion: str
    contacto: str


class PacienteIn(BaseModel):
    nombre: str
    fecha_nacimiento: date
    identificacion: str
    contacto: str
    responsable_legal_id: int | None = None


class PacienteOut(BaseModel):
    id: int
    nombre: str
    fecha_nacimiento: date
    identificacion: str
    contacto: str
    responsable_legal_id: int | None
    es_menor: bool
    activo: bool


class MedicoIn(BaseModel):
    nombre: str
    especialidad: str
    colegiado: str
    usuario_id: int | None = None


class HorarioIn(BaseModel):
    medico_id: int
    dia_semana: int = Field(ge=0, le=6)
    hora_inicio: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")  # 'HH:MM'
    hora_fin: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")


class CitaIn(BaseModel):
    paciente_id: int
    medico_id: int
    fecha_hora: datetime
    canal: str = "web"


class CitaOut(BaseModel):
    id: int
    paciente_id: int
    medico_id: int
    fecha_hora: datetime
    estado: str
    canal: str

    class Config:
        from_attributes = True


class TratamientoIn(BaseModel):
    descripcion: str


class DiagnosticoIn(BaseModel):
    cita_id: int
    descripcion: str
    inicio_registro: datetime  # para validar el limite de 5 minutos
    tratamientos: list[TratamientoIn] = []


class DetalleRecetaIn(BaseModel):
    medicamento_id: int
    dosis: str
    cantidad: int = Field(gt=0)


class RecetaIn(BaseModel):
    cita_id: int
    medico_id: int
    pin_firma: str  # firma electronica del medico
    detalles: list[DetalleRecetaIn]


class DespachoIn(BaseModel):
    receta_id: int


class MedicamentoIn(BaseModel):
    nombre: str
    stock: int = 0
    stock_minimo: int = 10
    precio: float = 0


class ResultadoLabIn(BaseModel):
    paciente_id: int
    cita_id: int | None = None
    tipo_examen: str
    resultado: str
    es_critico: bool = False
    origen: str = "interno"


class FacturaIn(BaseModel):
    paciente_id: int
    detalles: list[dict]


class ImagenMedicaIn(BaseModel):
    paciente_id: int
    tipo: str
    url_dicom: str
