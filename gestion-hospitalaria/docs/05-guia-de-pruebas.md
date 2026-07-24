# Guía de pruebas de las reglas de negocio

Todas las pruebas se ejecutan desde `http://localhost:8000/docs`, autenticándose primero
en `POST /api/auth/login` y luego en `POST /api/auth/mfa`. Copia el `access_token` y
pégalo en el botón **Authorize**.

## RN-01 — Sin doble cita con el mismo especialista

| Caso | Pasos | Resultado esperado |
|---|---|---|
| Positivo | Agendar una cita para el paciente 1 con el médico 1 en un horario libre dentro de su horario de atención | `201` |
| Negativo | Repetir exactamente la misma llamada | `409` — "El paciente ya tiene una cita con este especialista a la misma hora" |
| Negativo | Agendar en domingo o a las 22:00 | `409` — fuera del horario del especialista |

## RN-02 — Despacho solo con receta vigente

| Caso | Pasos | Resultado esperado |
|---|---|---|
| Positivo | Emitir receta como médico, luego `POST /api/farmacia/despachar` | `200`, inventario descontado |
| Negativo | Despachar la misma receta otra vez | `409` — la receta ya está en estado `utilizada` |
| Negativo | Modificar en base de datos `fecha_vencimiento` a una fecha pasada y despachar | `409` — receta vencida |
| Negativo | Despachar una receta cuyo medicamento tenga existencia insuficiente | `409` con el nombre del medicamento faltante |

## RN-03 — Sin borrado definitivo de expedientes

| Caso | Pasos | Resultado esperado |
|---|---|---|
| Negativo | `DELETE /api/pacientes/1` como administrador | `405` — el expediente no se elimina definitivamente |
| Positivo | `PATCH /api/pacientes/1/baja` | `200`, el paciente desaparece del listado pero permanece en la tabla |

## RN-04 — Menor de edad con responsable legal

| Caso | Pasos | Resultado esperado |
|---|---|---|
| Negativo | Registrar un paciente con fecha de nacimiento de hace 10 años y sin `responsable_legal_id` | `409` |
| Positivo | Crear primero el responsable en `POST /api/pacientes/responsables` y luego el paciente con ese id | `201` |

## RN-05 — El médico solo ve a sus pacientes

| Caso | Pasos | Resultado esperado |
|---|---|---|
| Positivo | Autenticarse como `ana.lopez@hospital.gt` y consultar un paciente con cita asignada | `200` |
| Negativo | Consultar un paciente sin cita con esa médica | `403` |
| Verificación | `GET /api/pacientes` como médico | Solo devuelve los pacientes con cita asignada |

## RN-06 y RN-07 — Facturación

| Caso | Pasos | Resultado esperado |
|---|---|---|
| Positivo | Emitir factura para un paciente sin saldo pendiente | `201` |
| Negativo | Emitir una segunda factura sin pagar la primera | `409` con el número de la factura pendiente |
| Positivo | `POST /api/facturacion/{id}/pagar` y luego emitir la segunda | `201` |
| Negativo | `PATCH /api/facturacion/{id}` sobre una factura ya pagada | `423` |

## RNF-04 — Autenticación multifactor

| Caso | Pasos | Resultado esperado |
|---|---|---|
| Verificación | Usar el token devuelto por `/auth/login` directamente en un endpoint protegido | `401` — falta completar el segundo factor |
| Negativo | Enviar un código TOTP incorrecto a `/auth/mfa` | `401` |
| Positivo | Enviar el código correcto de la app autenticadora | `200` con token de acceso |

## RNF-05 — Contraseña vencida

```bash
docker compose exec oracle sqlplus hospital/hospital123@FREEPDB1
UPDATE USUARIO SET ULTIMA_ACTUALIZACION_PASSWORD = SYSDATE - 100 WHERE ID = 1;
COMMIT;
```

Al volver a consultar cualquier endpoint protegido debe responder `403` indicando que la
contraseña venció. `POST /api/auth/password-change` sigue funcionando.

## RF-15 — Alerta de resultado crítico

1. Autenticarse como laboratorio.
2. `POST /api/laboratorio/resultados` con `es_critico: true` y el `cita_id` de una cita existente.
3. Abrir http://localhost:8025 y verificar que llegó el correo de alerta al médico tratante.
4. Consultar `GET /api/bitacora` como administrador y confirmar el evento "Alerta de resultado crítico enviada".

## RNF-08 — Cifrado de datos sensibles

```bash
docker compose exec oracle sqlplus hospital/hospital123@FREEPDB1
SELECT NOMBRE, IDENTIFICACION FROM PACIENTE WHERE ROWNUM <= 3;
```

El nombre se ve en claro; la identificación debe verse como una cadena base64 ilegible.
La API la devuelve descifrada solo a usuarios autorizados.

## RF-16 — Bitácora

Después de ejecutar todas las pruebas anteriores, `GET /api/bitacora` como administrador
debe mostrar los intentos de acceso fallidos, los inicios de sesión, los registros de
pacientes, las citas agendadas, las consultas de expediente y los despachos de farmacia.
No existe ningún endpoint que permita alterar o borrar estos registros.
