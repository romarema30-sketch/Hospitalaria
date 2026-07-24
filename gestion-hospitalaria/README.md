# Sistema de Gestión Hospitalaria

Prototipo funcional con backend en **Python 3.12 / FastAPI**, frontend en **Angular 18**,
base de datos **Oracle Database 23ai**, todo orquestado con **Docker Compose**.

---

## 1. Puesta en marcha

```bash
# 1. Copiar variables de entorno
cp .env.example .env

# 2. Levantar todo (la primera vez Oracle tarda entre 3 y 6 minutos)
docker compose up -d --build

# 3. Ver el progreso de Oracle
docker compose logs -f oracle
# Esperar el mensaje: DATABASE IS READY TO USE!

# 4. Cargar datos iniciales
docker compose exec backend python seed.py
```

El comando anterior imprime en consola los **secretos MFA** de cada usuario. Cópialos y
regístralos en Google Authenticator, Microsoft Authenticator o similar.

| Servicio | URL |
|---|---|
| Aplicación web | http://localhost:4200 |
| API (documentación interactiva) | http://localhost:8000/docs |
| Correos de prueba (MailHog) | http://localhost:8025 |
| Oracle | `localhost:1521/FREEPDB1` |

**Usuarios de prueba** — contraseña única: `Hospital2025!`

| Correo | Rol |
|---|---|
| admin@hospital.gt | admin |
| ana.lopez@hospital.gt | medico |
| recepcion@hospital.gt | recepcionista |
| lab@hospital.gt | laboratorio |
| farmacia@hospital.gt | farmacia |

### Si no quieres usar MFA mientras pruebas

```bash
docker compose exec backend python -c "
from app.core.database import SessionLocal
from app.models.models import Usuario
db = SessionLocal()
db.query(Usuario).update({'mfa_enabled': False})
db.commit()
print('MFA desactivado para todos los usuarios')
"
```

## 2. Estructura del proyecto

```
gestion-hospitalaria/
├── docker-compose.yml          Orquestación de los cinco servicios
├── .env.example                Variables de entorno
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── seed.py                 Datos iniciales
│   └── app/
│       ├── main.py             Aplicación y tareas programadas
│       ├── core/               Configuración, base de datos, seguridad, cifrado AES-256
│       ├── models/models.py    16 entidades del diagrama ER
│       ├── schemas/            Validación de entrada y salida
│       ├── routers/            9 módulos de API
│       └── services/           Reglas de negocio, bitácora, notificaciones, PDF
├── frontend/
│   ├── Dockerfile              Compilación con Node y publicación con Nginx
│   ├── nginx.conf              Proxy inverso hacia /api
│   └── src/app/
│       ├── core/               Servicio de API, sesión, interceptor, guarda de ruta
│       └── pages/              Login con MFA, panel, pacientes, citas, farmacia, bitácora
├── db/
│   ├── init/                   Scripts de inicialización de Oracle
│   └── scripts/backup.sh       Respaldo automático nocturno
└── docs/
    ├── 01-requerimientos-clasificados.md
    ├── 02-riesgos.md
    ├── 03-diagramas-mermaid.md
    ├── 04-prompts-ia.md
    └── 05-guia-de-pruebas.md
```

## 3. Dónde vive cada regla de negocio

Todas las reglas están centralizadas en `backend/app/services/reglas.py`. Ninguna regla
se aplica solo en el frontend: la interfaz muestra el error, pero quien decide es la API.

| Regla | Función |
|---|---|
| RN-01 Sin doble cita con el mismo especialista | `validar_cita_unica` + `UNIQUE` en la tabla `CITA` |
| RN-02 Despacho solo con receta vigente | `validar_receta_vigente` |
| RN-03 Sin borrado definitivo de expedientes | `bloquear_eliminacion_definitiva` (HTTP 405) |
| RN-04 Menor de edad con responsable legal | `validar_responsable_menor` |
| RN-05 Médico solo ve sus pacientes | `validar_acceso_medico` |
| RN-06 Sin factura con saldo pendiente | `validar_sin_pagos_pendientes` |
| RN-07 Factura pagada inmodificable | `validar_factura_editable` (HTTP 423) |

## 4. Requerimientos no funcionales implementados

- **MFA (RNF-04):** inicio de sesión en dos pasos con TOTP. El primer token solo sirve
  para presentar el segundo factor; sin el código de seis dígitos no se emite token de acceso.
- **Contraseña cada 90 días (RNF-05):** `security.password_expirado` bloquea cualquier
  operación con HTTP 403 y solo deja pasar el cambio de contraseña.
- **Cifrado AES-256 (RNF-08):** `core/crypto.py` cifra identificación y contacto de
  pacientes y responsables con AES-256-GCM antes de escribir en Oracle.
- **Bitácora (RF-16, RNF-09):** `services/audit.registrar` escribe cada acción sensible.
  La API expone únicamente lectura sobre `BITACORA`; no existe endpoint de edición ni borrado.
- **Respaldos nocturnos (RNF-07):** el servicio `backup` ejecuta Data Pump a las 02:00 y
  conserva 30 días de retención.
- **800 concurrentes (RNF-06):** pool de 20 conexiones con 40 de desbordamiento e índices
  sobre las tablas de mayor volumen (`db/init/02_indices.sql`).
- **Recordatorios (RF-08):** tarea horaria que notifica las citas de las próximas 24 horas
  por correo o SMS según el contacto registrado.

## 5. Conflicto conocido

El pliego exige **C# sobre .NET 9** (RT-04) y este prototipo está en Python. No es un
descuido: está documentado en `docs/01-requerimientos-clasificados.md`, sección 6, con
las tres opciones que el comité de proyecto debe resolver, y registrado como el riesgo
crítico R-01. Todo lo demás del pliego (Oracle, Windows Server 2025, integración externa)
sí se respeta.

## 6. Comandos útiles

```bash
docker compose logs -f backend            # Registros del backend
docker compose restart backend            # Reiniciar solo el backend
docker compose exec backend python seed.py   # Recargar datos iniciales
docker compose down                       # Detener sin borrar datos
docker compose down -v                    # Detener y borrar la base de datos
```

Para conectarse a Oracle con SQL*Plus:

```bash
docker compose exec oracle sqlplus hospital/hospital123@FREEPDB1
```

## 7. Antes de llevarlo a producción

Este es un prototipo académico. Para un entorno real hace falta como mínimo:

1. Cambiar `JWT_SECRET` y `AES_KEY` por valores generados aleatoriamente y guardados en
   un gestor de secretos, nunca en el repositorio.
2. Servir todo bajo TLS con certificado válido.
3. Reemplazar MailHog por el servidor de correo institucional y contratar una pasarela SMS real.
4. Sustituir la firma electrónica simulada (hash SHA-256) por certificados de un
   prestador de servicios de certificación autorizado.
5. Configurar Oracle en alta disponibilidad y probar la restauración de respaldos.
6. Ejecutar una auditoría de seguridad y una evaluación de impacto en protección de datos.

## 8. Prueba automatizada de las reglas de negocio

El proyecto incluye una batería de 39 verificaciones que se ejecuta contra una base
SQLite en memoria, sin necesidad de Oracle:

```bash
docker compose exec backend python tests/prueba_reglas.py
```

Cubre las siete reglas de negocio, el flujo completo de MFA, la expiración de contraseña
a los 90 días, el descifrado AES, la generación de PDF, la bitácora y los reportes.
Todas deben salir en OK.

## 9. Correcciones aplicadas (v1.1)

- `backend/Dockerfile`: se eliminó `libaio1`, que ya no existe con ese nombre en Debian 13
  (trixie) y además no hace falta porque `python-oracledb` opera en modo *thin*.
- `HORARIO_ESPECIALISTA`: las columnas de hora pasaron de `Time` a `VARCHAR2(5)` con
  formato `HH:MM`, porque **Oracle no tiene tipo de dato TIME**.
- Todas las claves primarias usan ahora `Identity()`, que genera
  `GENERATED BY DEFAULT AS IDENTITY`. Sin esto Oracle no autonumera el id y cada
  inserción falla con ORA-01400.
- Los filtros `columna.is_(True)` se cambiaron por `columna == True`. El primero compila a
  `IS 1`, que Oracle rechaza; el segundo compila a `= 1`, que es lo correcto.
- `requirements.txt`: se agregó `email-validator`, que Pydantic necesita para validar los
  campos `EmailStr` y sin el cual la aplicación no llega ni a importarse.
- `angular.json`: se agregó `"polyfills": ["zone.js"]`. Sin esa línea la compilación
  termina bien pero Angular aborta el arranque en el navegador y la página queda **en
  blanco** (error NG0908 en la consola).
- `angular.json`: se desactivó la incrustación de fuentes (`fonts.inline: false`). Con la
  opción activa, la compilación descarga las tipografías desde Google y falla en cualquier
  máquina sin internet o con la salida restringida.
