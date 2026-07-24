# Requerimientos clasificados — Sistema de Gestión Hospitalaria

**Convención de códigos**

| Prefijo | Tipo | Definición aplicada |
|---|---|---|
| `RF` | Requerimiento funcional | Una acción que el sistema debe ejecutar. |
| `RNF` | Requerimiento no funcional | Una cualidad del sistema (rendimiento, seguridad, disponibilidad, usabilidad). |
| `RN` | Regla de negocio | Una restricción del dominio hospitalario que el software debe hacer cumplir. |
| `RT` | Restricción técnica | Una decisión de tecnología o plataforma impuesta al proyecto. |
| `RP` | Restricción de proyecto | Un límite de costo, tiempo o alcance. |
| `RL` | Requerimiento legal / de cumplimiento | Obligación derivada de normativa. |

---

## 1. Requerimientos funcionales (RF)

| Código | Requerimiento | Actor | Módulo | Prioridad |
|---|---|---|---|---|
| RF-01 | Los recepcionistas deberán registrar nuevos pacientes. | Recepcionista | Pacientes | Alta |
| RF-02 | Los administradores deberán generar reportes mensuales de ingresos. | Administrador | Reportes | Alta |
| RF-03 | Los pacientes podrán descargar sus resultados de laboratorio en formato PDF. | Paciente | Laboratorio | Media |
| RF-04 | Los médicos podrán registrar diagnósticos y tratamientos. | Médico | Expediente | Alta |
| RF-05 | El laboratorio deberá registrar automáticamente los resultados de los exámenes realizados. | Sistema / Laboratorio | Laboratorio | Alta |
| RF-06 | El sistema permitirá programar citas médicas desde dispositivos móviles. | Paciente | Citas | Alta |
| RF-07 | Los pacientes podrán visualizar el estado de sus citas. | Paciente | Citas | Media |
| RF-08 | El sistema deberá enviar recordatorios automáticos por correo electrónico y SMS. | Sistema | Notificaciones | Media |
| RF-09 | Los administradores podrán configurar los horarios de atención de cada especialista. | Administrador | Citas | Alta |
| RF-10 | El módulo de farmacia deberá controlar automáticamente el inventario de medicamentos. | Sistema | Farmacia | Alta |
| RF-11 | El sistema permitirá registrar imágenes médicas como radiografías y tomografías. | Médico / Imagenología | Expediente | Media |
| RF-12 | Los pacientes podrán solicitar citas mediante una aplicación móvil. | Paciente | Citas | Alta |
| RF-13 | Los médicos deberán firmar electrónicamente las recetas emitidas. | Médico | Expediente | Alta |
| RF-14 | El sistema deberá generar indicadores estadísticos para la dirección del hospital. | Dirección | Reportes | Media |
| RF-15 | El sistema deberá enviar una notificación automática al médico cuando un resultado de laboratorio sea clasificado como crítico. | Sistema | Laboratorio | Alta |
| RF-16 | El sistema deberá registrar una bitácora de todas las acciones realizadas por los usuarios. | Sistema | Auditoría | Alta |

> **Nota sobre RF-16:** aunque frecuentemente se clasifica como RNF de auditabilidad, aquí se trata como funcional porque el sistema debe *ejecutar* la escritura del evento y exponer la consulta de bitácora. La cualidad asociada (inalterabilidad del registro) se recoge en RNF-09.

## 2. Requerimientos no funcionales (RNF)

| Código | Requerimiento | Categoría | Métrica de verificación |
|---|---|---|---|
| RNF-01 | La aplicación debe funcionar en navegadores modernos: Chrome, Edge y Firefox. | Compatibilidad | Pruebas en las 2 últimas versiones estables de cada navegador. |
| RNF-02 | El sistema deberá estar disponible las 24 horas del día durante todo el año. | Disponibilidad | Uptime ≥ 99.5% mensual (≈ 3.6 h de indisponibilidad/año a 99.96%). |
| RNF-03 | El tiempo máximo permitido para registrar una consulta será de cinco minutos. | Usabilidad / Rendimiento | Tiempo medido de apertura a guardado ≤ 5 min en el 95% de los casos. |
| RNF-04 | Todos los accesos deberán realizarse mediante autenticación multifactor (MFA). | Seguridad | 100% de las sesiones exigen segundo factor TOTP. |
| RNF-05 | Los usuarios deberán cambiar su contraseña cada 90 días. | Seguridad | Política de expiración forzada al día 90. |
| RNF-06 | La plataforma deberá soportar al menos 800 usuarios concurrentes. | Rendimiento / Escalabilidad | Prueba de carga: 800 sesiones activas, p95 de respuesta < 2 s. |
| RNF-07 | Las copias de seguridad deberán ejecutarse automáticamente cada noche. | Continuidad | Respaldo diario verificado; RPO ≤ 24 h. |
| RNF-08 | Todos los datos sensibles deberán almacenarse utilizando cifrado AES-256. | Seguridad | Revisión de columnas sensibles cifradas en reposo. |
| RNF-09 | La bitácora debe ser un registro inalterable y consultable. | Auditabilidad | Ausencia de endpoints de edición/borrado sobre `BITACORA`. |

## 3. Reglas de negocio (RN)

| Código | Regla | Dónde se hace cumplir |
|---|---|---|
| RN-01 | Ningún paciente podrá tener dos citas médicas a la misma hora con el mismo especialista. | Restricción `UNIQUE(paciente_id, medico_id, fecha_hora)` + validación en `reglas.validar_cita_unica`. |
| RN-02 | Los medicamentos únicamente podrán ser despachados cuando exista una receta médica vigente. | `reglas.validar_receta_vigente` en el despacho de farmacia. |
| RN-03 | Ningún usuario podrá eliminar expedientes médicos definitivamente. | `DELETE` bloqueado (HTTP 405); solo baja lógica. |
| RN-04 | Los pacientes menores de edad deberán estar asociados a un responsable legal. | `reglas.validar_responsable_menor` al registrar paciente y al agendar. |
| RN-05 | Los médicos únicamente podrán visualizar la información de los pacientes asignados a ellos. | `reglas.validar_acceso_medico` en todas las consultas de expediente. |
| RN-06 | Ninguna factura podrá emitirse si el paciente posee pagos pendientes de consultas anteriores. | `reglas.validar_sin_pagos_pendientes`. |
| RN-07 | Ningún empleado podrá modificar una factura que ya haya sido pagada. | `reglas.validar_factura_editable` (HTTP 423). |

## 4. Restricciones técnicas (RT)

| Código | Restricción | Estado |
|---|---|---|
| RT-01 | Toda la información médica deberá almacenarse utilizando Oracle Database. | **Cumplida** — Oracle Database 23ai Free en contenedor, driver `python-oracledb`. |
| RT-02 | El hospital utilizará infraestructura basada en Windows Server 2025. | **Cumplida por diseño** — despliegue con Docker Desktop / WSL2 sobre Windows Server 2025. |
| RT-03 | El sistema deberá integrarse con el laboratorio clínico externo. | **Cumplida** — endpoint `POST /api/laboratorio/integracion/externo`. |
| RT-04 | Se requiere utilizar el lenguaje de programación C# sobre .NET 9. | **⚠ EN CONFLICTO** — ver sección 6. |

## 5. Restricciones de proyecto y cumplimiento legal

| Código | Restricción |
|---|---|
| RP-01 | El presupuesto máximo del proyecto será de Q850,000. |
| RP-02 | El hospital desea implementar el sistema en un plazo máximo de seis meses. |
| RL-01 | El sistema deberá cumplir con la legislación vigente sobre protección de datos personales. |

## 6. Conflicto de requerimientos detectado

**RT-04 (C# sobre .NET 9) vs. la arquitectura implementada (Python/FastAPI + Angular).**

Este es un conflicto real entre el pliego de requerimientos y la solicitud de construcción. Se documenta abiertamente en lugar de ocultarlo, porque un requerimiento de plataforma no se resuelve en silencio:

- El prototipo entregado implementa el backend en **Python 3.12 con FastAPI** y el frontend en **Angular 18**.
- Todo lo demás del pliego se respeta: Oracle (RT-01), Windows Server (RT-02), integración externa (RT-03).
- La arquitectura es *portable*: la lógica de negocio está aislada en `app/services/reglas.py`, de modo que migrarla a C#/.NET 9 sería una reescritura de capa, no un rediseño.

**Opciones para el comité de proyecto:**

1. **Solicitar cambio formal a RT-04**, justificando Python por costo de licenciamiento y velocidad de entrega dentro de RP-02 (seis meses).
2. **Mantener RT-04** y usar este prototipo como especificación ejecutable para una implementación en .NET 9 con Entity Framework Core y Oracle.ManagedDataAccess.
3. **Arquitectura híbrida**: núcleo clínico en .NET 9 (por RT-04) y servicios auxiliares (reportería, notificaciones) en Python.

La decisión debe quedar en acta antes de cerrar el diseño, porque afecta al perfil del equipo y al presupuesto RP-01.

## 7. Matriz de trazabilidad requerimiento → componente

| Requerimiento | Entidad ER | Endpoint / módulo |
|---|---|---|
| RF-01 | `PACIENTE`, `RESPONSABLE_LEGAL` | `POST /api/pacientes` |
| RF-02 | `FACTURA` | `GET /api/reportes/ingresos-mensuales` |
| RF-03 | `RESULTADO_LABORATORIO` | `GET /api/laboratorio/resultados/{id}/pdf` |
| RF-04 | `DIAGNOSTICO`, `TRATAMIENTO` | `POST /api/expedientes/diagnosticos` |
| RF-05 | `RESULTADO_LABORATORIO` | `POST /api/laboratorio/resultados` |
| RF-06, RF-12 | `CITA` | `POST /api/citas` (campo `canal`) |
| RF-07 | `CITA` | `GET /api/citas` |
| RF-08 | `CITA` | `job_recordatorios` (APScheduler) |
| RF-09 | `HORARIO_ESPECIALISTA` | `POST /api/citas/horarios` |
| RF-10 | `MEDICAMENTO`, `DETALLE_RECETA` | `POST /api/farmacia/despachar` |
| RF-11 | `IMAGEN_MEDICA` | `POST /api/expedientes/imagenes` |
| RF-13 | `RECETA.firma_electronica` | `POST /api/expedientes/recetas` |
| RF-14 | Varias (agregaciones) | `GET /api/reportes/indicadores` |
| RF-15 | `RESULTADO_LABORATORIO.es_critico` | `services/notificaciones.alerta_resultado_critico` |
| RF-16 | `BITACORA` | `services/audit.registrar` |
| RNF-04 | `USUARIO.mfa_secret` | `POST /api/auth/login` + `/api/auth/mfa` |
| RNF-05 | `USUARIO.ultima_actualizacion_password` | `security.password_expirado` |
| RNF-07 | — | servicio `backup` en `docker-compose.yml` |
| RNF-08 | Columnas `identificacion`, `contacto` | `core/crypto.py` (AES-256-GCM) |
| RN-01 … RN-07 | Varias | `services/reglas.py` |
