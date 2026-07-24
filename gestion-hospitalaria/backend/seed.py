"""Carga de datos iniciales. Ejecutar: docker compose exec backend python seed.py"""
from datetime import date, datetime, timedelta

from app.core.crypto import encrypt
from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password, new_mfa_secret
from app.models.models import (
    Cita, HorarioEspecialista, Medicamento, Medico, Paciente, ResponsableLegal, Usuario,
)

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if db.query(Usuario).count() > 0:
    print("La base ya contiene datos. Nada que sembrar.")
    raise SystemExit(0)

usuarios = [
    ("Administrador", "admin@hospital.gt", "admin"),
    ("Dra. Ana Lopez", "ana.lopez@hospital.gt", "medico"),
    ("Recepcion Central", "recepcion@hospital.gt", "recepcionista"),
    ("Laboratorio Clinico", "lab@hospital.gt", "laboratorio"),
    ("Farmacia", "farmacia@hospital.gt", "farmacia"),
]
creados = {}
for nombre, email, rol in usuarios:
    u = Usuario(nombre=nombre, email=email, rol=rol,
                password_hash=hash_password("Hospital2025!"),
                mfa_enabled=True, mfa_secret=new_mfa_secret(),
                ultima_actualizacion_password=date.today())
    db.add(u)
    db.flush()
    creados[rol] = u

medico = Medico(nombre="Dra. Ana Lopez", especialidad="Medicina Interna",
                colegiado="CM-10233", usuario_id=creados["medico"].id)
db.add(medico)
db.flush()

for dia in range(0, 5):  # lunes a viernes
    db.add(HorarioEspecialista(medico_id=medico.id, dia_semana=dia,
                               hora_inicio="08:00", hora_fin="16:00"))

resp = ResponsableLegal(nombre="Carlos Perez", identificacion=encrypt("2544 33221 0101"),
                        contacto=encrypt("carlos.perez@correo.gt"))
db.add(resp)
db.flush()

p1 = Paciente(nombre="Maria Gomez", fecha_nacimiento=date(1990, 5, 12),
              identificacion=encrypt("1998 55443 0902"),
              contacto=encrypt("maria.gomez@correo.gt"))
p2 = Paciente(nombre="Luis Perez", fecha_nacimiento=date(2014, 3, 8),
              identificacion=encrypt("3011 22110 0101"),
              contacto=encrypt("carlos.perez@correo.gt"),
              responsable_legal_id=resp.id)
db.add_all([p1, p2])
db.flush()

proxima = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=1)
while proxima.weekday() > 4:
    proxima += timedelta(days=1)
db.add(Cita(paciente_id=p1.id, medico_id=medico.id, fecha_hora=proxima, estado="programada"))

db.add_all([
    Medicamento(nombre="Amoxicilina 500mg", stock=120, stock_minimo=30, precio=3.5),
    Medicamento(nombre="Ibuprofeno 400mg", stock=40, stock_minimo=50, precio=1.75),
    Medicamento(nombre="Losartan 50mg", stock=200, stock_minimo=40, precio=2.2),
])

db.commit()

print("Datos iniciales cargados. Contrasena para todos los usuarios: Hospital2025!")
print("\nSecretos MFA (registrelos en Google Authenticator):")
for rol, u in creados.items():
    print(f"  {u.email:32} rol={rol:14} secreto={u.mfa_secret}")
db.close()
