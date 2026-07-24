"""Prueba funcional de las reglas de negocio.

Se ejecuta contra una base SQLite en memoria, sin tocar Oracle, para poder
verificar la logica de negocio sin levantar toda la infraestructura.

    docker compose exec backend python tests/prueba_reglas.py

Cubre las 7 reglas de negocio, el flujo MFA, la expiracion de contrasena a los
90 dias, la generacion de PDF, la bitacora y los reportes.
"""
import logging
logging.getLogger("httpx").setLevel(logging.WARNING)

import sqlalchemy as sa
from sqlalchemy.pool import StaticPool
_orig = sa.create_engine
sa.create_engine = lambda url, **kw: _orig("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
import app.core.database as dbmod
dbmod.SessionLocal.configure(bind=dbmod.engine)

from datetime import date, datetime, timedelta
import pyotp
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import Base, SessionLocal
from app.models.models import *
from app.core.security import hash_password
from app.core.crypto import encrypt

Base.metadata.create_all(bind=dbmod.engine)
db = SessionLocal()
sec = pyotp.random_base32()
u_adm = Usuario(nombre="Admin", email="admin@h.gt", rol="admin", password_hash=hash_password("Hospital2025!"), mfa_enabled=True, mfa_secret=sec, ultima_actualizacion_password=date.today())
u_med = Usuario(nombre="Dra Ana", email="ana@h.gt", rol="medico", password_hash=hash_password("Hospital2025!"), mfa_enabled=False, mfa_secret=sec, ultima_actualizacion_password=date.today())
u_rec = Usuario(nombre="Recep", email="rec@h.gt", rol="recepcionista", password_hash=hash_password("Hospital2025!"), mfa_enabled=False, ultima_actualizacion_password=date.today())
db.add_all([u_adm,u_med,u_rec]); db.flush()
med = Medico(nombre="Dra Ana", especialidad="Interna", colegiado="CM-1", usuario_id=u_med.id)
db.add(med); db.flush()
for d in range(5):
    db.add(HorarioEspecialista(medico_id=med.id, dia_semana=d, hora_inicio="08:00", hora_fin="16:00"))
db.commit()
c = TestClient(app)
ok=fail=0
def chk(nom, cond, extra=""):
    global ok,fail
    if cond: ok+=1; print(f"  OK   {nom}")
    else: fail+=1; print(f"  FALLA {nom}  {extra}")

print("\n--- SALUD Y MFA ---")
chk("GET /api/health", c.get("/api/health").status_code==200)
r=c.post("/api/auth/login", json={"email":"admin@h.gt","password":"Hospital2025!"})
chk("login admin pide MFA", r.status_code==200 and r.json()["requiere_mfa"], r.text[:200])
tmp=r.json()["access_token"]
chk("token MFA no sirve como acceso", c.get("/api/auth/me", headers={"Authorization":f"Bearer {tmp}"}).status_code==401)
chk("codigo MFA malo -> 401", c.post("/api/auth/mfa", json={"mfa_token":tmp,"codigo":"000000"}).status_code in (401,))
r=c.post("/api/auth/mfa", json={"mfa_token":tmp,"codigo":pyotp.TOTP(sec).now()})
chk("codigo MFA correcto -> token", r.status_code==200 and "access_token" in r.json(), r.text[:200])
H_ADM={"Authorization":f"Bearer {r.json()['access_token']}"}
chk("password mal -> 401", c.post("/api/auth/login", json={"email":"admin@h.gt","password":"x"}).status_code==401)

def tok(email):
    r=c.post("/api/auth/login", json={"email":email,"password":"Hospital2025!"})
    return {"Authorization":f"Bearer {r.json()['access_token']}"}
H_REC=tok("rec@h.gt"); H_MED=tok("ana@h.gt")

print("\n--- RN-04 menor de edad ---")
menor={"nombre":"Nino","fecha_nacimiento":"2015-01-01","identificacion":"111","contacto":"a@a.gt","responsable_legal_id":None}
chk("menor sin responsable -> 409", c.post("/api/pacientes", json=menor, headers=H_REC).status_code==409)
rid=c.post("/api/pacientes/responsables", json={"nombre":"Tutor","identificacion":"999","contacto":"t@t.gt"}, headers=H_REC).json()["id"]
menor["responsable_legal_id"]=rid
chk("menor con responsable -> 201", c.post("/api/pacientes", json=menor, headers=H_REC).status_code==201)
r=c.post("/api/pacientes", json={"nombre":"Maria","fecha_nacimiento":"1990-05-12","identificacion":"222","contacto":"m@m.gt","responsable_legal_id":None}, headers=H_REC)
chk("adulto -> 201", r.status_code==201, r.text[:200])
pid=r.json()["id"]
chk("descifrado de identificacion", r.json()["identificacion"]=="222", r.text[:150])
chk("recepcionista NO crea medicos (403)", c.post("/api/citas/medicos", json={"nombre":"X","especialidad":"Y","colegiado":"Z"}, headers=H_REC).status_code==403)

print("\n--- RN-01 y horarios ---")
prox=datetime.now().replace(hour=10,minute=0,second=0,microsecond=0)+timedelta(days=1)
while prox.weekday()>4: prox+=timedelta(days=1)
cita={"paciente_id":pid,"medico_id":med.id,"fecha_hora":prox.isoformat(),"canal":"web"}
r=c.post("/api/citas", json=cita, headers=H_REC)
chk("agendar cita -> 201", r.status_code==201, r.text[:250])
cid=r.json().get("id")
chk("cita duplicada -> 409", c.post("/api/citas", json=cita, headers=H_REC).status_code==409)
noche=prox.replace(hour=22)
chk("fuera de horario -> 409", c.post("/api/citas", json={**cita,"fecha_hora":noche.isoformat()}, headers=H_REC).status_code==409)

print("\n--- RN-03 sin borrado definitivo ---")
chk("DELETE paciente -> 405", c.delete(f"/api/pacientes/{pid}", headers=H_ADM).status_code==405)
print("\n--- RN-05 medico solo sus pacientes ---")
chk("medico ve su paciente", c.get(f"/api/pacientes/{pid}", headers=H_MED).status_code==200)
chk("medico NO ve ajeno -> 403", c.get("/api/pacientes/1", headers=H_MED).status_code==403)

print("\n--- RF-04 y RNF-03 (5 min) ---")
diag={"cita_id":cid,"descripcion":"Faringitis","inicio_registro":datetime.now().isoformat(),"tratamientos":[{"descripcion":"Reposo"}]}
chk("diagnostico a tiempo -> 201", c.post("/api/expedientes/diagnosticos", json=diag, headers=H_MED).status_code==201)
tarde={**diag,"inicio_registro":(datetime.now()-timedelta(minutes=9)).isoformat()}
chk("consulta > 5 min -> 408", c.post("/api/expedientes/diagnosticos", json=tarde, headers=H_MED).status_code==408)

print("\n--- RF-13 receta y RN-02 despacho ---")
mid=c.post("/api/farmacia/medicamentos", json={"nombre":"Amoxicilina","stock":10,"stock_minimo":8,"precio":3.5}, headers=H_ADM).json()["id"]
r=c.post("/api/expedientes/recetas", json={"cita_id":cid,"medico_id":med.id,"pin_firma":"1234","detalles":[{"medicamento_id":mid,"dosis":"1c/8h","cantidad":3}]}, headers=H_MED)
chk("receta firmada -> 201", r.status_code==201 and len(r.json().get("firma_electronica",""))==64, r.text[:200])
rec_id=r.json().get("id")
r=c.post("/api/farmacia/despachar", json={"receta_id":rec_id}, headers=H_ADM)
chk("despacho con receta vigente -> 200", r.status_code==200, r.text[:200])
chk("alerta de stock bajo minimo", r.status_code==200 and r.json().get("alertas_stock")==["Amoxicilina"], r.text[:150])
chk("stock descontado 10->7", c.get("/api/farmacia/inventario", headers=H_ADM).json()[0]["stock"]==7)
chk("re-despacho -> 409", c.post("/api/farmacia/despachar", json={"receta_id":rec_id}, headers=H_ADM).status_code==409)

print("\n--- RN-06 y RN-07 facturacion ---")
f1=c.post("/api/facturacion", json={"paciente_id":pid,"detalles":[{"concepto":"Consulta","monto":150}]}, headers=H_REC)
chk("primera factura -> 201", f1.status_code==201, f1.text[:200])
chk("2da factura con saldo -> 409", c.post("/api/facturacion", json={"paciente_id":pid,"detalles":[{"concepto":"Otra","monto":50}]}, headers=H_REC).status_code==409)
fid=f1.json()["id"]
chk("pagar factura -> 200", c.post(f"/api/facturacion/{fid}/pagar", headers=H_REC).status_code==200)
chk("modificar factura pagada -> 423", c.patch(f"/api/facturacion/{fid}?monto=99", headers=H_REC).status_code==423)
chk("factura tras pagar -> 201", c.post("/api/facturacion", json={"paciente_id":pid,"detalles":[{"concepto":"Otra","monto":50}]}, headers=H_REC).status_code==201)

print("\n--- RF-15 y RF-03 laboratorio ---")
u_lab=Usuario(nombre="Lab", email="lab@h.gt", rol="laboratorio", password_hash=hash_password("Hospital2025!"), mfa_enabled=False, ultima_actualizacion_password=date.today())
db.add(u_lab); db.commit()
H_LAB=tok("lab@h.gt")
r=c.post("/api/laboratorio/resultados", json={"paciente_id":pid,"cita_id":cid,"tipo_examen":"Hemograma","resultado":"Leucocitos altos","es_critico":True,"origen":"interno"}, headers=H_LAB)
chk("resultado critico -> 201", r.status_code==201 and r.json()["es_critico"], r.text[:200])
res_id=r.json()["id"]
p=c.get(f"/api/laboratorio/resultados/{res_id}/pdf", headers=H_MED)
chk("descarga PDF", p.status_code==200 and p.content[:4]==b"%PDF", f"status={p.status_code}")
chk("ingesta lab externo -> 202", c.post("/api/laboratorio/integracion/externo", json=[{"paciente_id":pid,"tipo_examen":"Glucosa","resultado":"95","es_critico":False}], headers=H_LAB).status_code==202)

print("\n--- RF-16 bitacora y RF-02/14 reportes ---")
b=c.get("/api/bitacora", headers=H_ADM)
chk("bitacora accesible al admin", b.status_code==200 and len(b.json())>10, f"n={len(b.json()) if b.status_code==200 else b.status_code}")
chk("bitacora vetada al medico -> 403", c.get("/api/bitacora", headers=H_MED).status_code==403)
chk("indicadores", c.get("/api/reportes/indicadores", headers=H_ADM).status_code==200)
chk("ingresos mensuales", c.get(f"/api/reportes/ingresos-mensuales?anio={date.today().year}", headers=H_ADM).status_code==200)

print("\n--- RNF-05 contrasena vencida ---")
db2=SessionLocal(); uu=db2.query(Usuario).filter(Usuario.email=="rec@h.gt").first()
uu.ultima_actualizacion_password=date.today()-timedelta(days=120); db2.commit(); db2.close()
chk("password vencida -> 403", c.get("/api/pacientes", headers=H_REC).status_code==403)
chk("cambio de password permitido", c.post("/api/auth/password-change", json={"password_actual":"Hospital2025!","password_nueva":"NuevaClave2026!"}, headers=H_REC).status_code==200)
chk("acceso restablecido", c.get("/api/pacientes", headers=H_REC).status_code==200)

print(f"\n{'='*46}\nRESULTADO:  {ok} correctas  |  {fail} fallidas\n{'='*46}")
