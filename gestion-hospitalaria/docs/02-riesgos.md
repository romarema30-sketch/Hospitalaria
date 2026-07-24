# Matriz de riesgos — Sistema de Gestión Hospitalaria

**Escala:** Probabilidad (P) y Severidad (S) de 1 a 5. **Exposición = P × S.**
Nivel: 1–6 Bajo · 7–12 Medio · 13–19 Alto · 20–25 Crítico.

| ID | Riesgo | Categoría | Origen (requerimiento) | P | S | Exp. | Nivel | Mitigación | Plan de contingencia | Responsable |
|---|---|---|---|---|---|---|---|---|---|---|
| R-01 | Conflicto de plataforma: el pliego exige C#/.NET 9 pero se desarrolla en Python | Técnico / Alcance | RT-04 | 5 | 5 | 25 | **Crítico** | Escalar el conflicto al comité en la primera semana y obtener resolución en acta; aislar la lógica de negocio en una capa portable | Reescritura del backend en .NET 9 usando el prototipo como especificación ejecutable (≈ 8 semanas) | Líder de proyecto |
| R-02 | El plazo de 6 meses es insuficiente para 16 RF, 9 RNF y 7 reglas de negocio | Cronograma | RP-02 | 4 | 5 | 20 | **Crítico** | Priorizar por MoSCoW; entregar en 3 incrementos (citas → expediente → farmacia/facturación) | Negociar alcance mínimo viable para el mes 6 y diferir reportería avanzada | Líder de proyecto |
| R-03 | Fuga o exposición de datos clínicos sensibles | Seguridad / Legal | RL-01, RNF-08 | 3 | 5 | 15 | **Alto** | AES-256-GCM en reposo, TLS en tránsito, MFA obligatorio, bitácora inalterable, principio de mínimo privilegio | Plan de respuesta a incidentes, notificación a la autoridad y a los titulares, auditoría forense sobre `BITACORA` | Oficial de seguridad |
| R-04 | Costo de licenciamiento de Oracle Database consume el presupuesto | Financiero | RT-01, RP-01 | 4 | 4 | 16 | **Alto** | Dimensionar edición desde el inicio (Free/SE2 vs. EE); cotizar antes de firmar arquitectura | Migrar a Oracle SE2 o negociar licenciamiento por núcleo con el proveedor | Gerencia administrativa |
| R-05 | Falla en la integración con el laboratorio clínico externo (API de terceros) | Integración | RT-03 | 4 | 4 | 16 | **Alto** | Contrato de interfaz documentado, cola de reintentos, endpoint de ingesta idempotente | Captura manual temporal por el personal de laboratorio con marca `origen=manual` | Arquitecto de integración |
| R-06 | Incumplimiento de la disponibilidad 24/7 exigida | Operación | RNF-02 | 3 | 5 | 15 | **Alto** | Alta disponibilidad de base de datos, réplicas del backend, monitoreo con alertas, ventanas de mantenimiento sin caída | Modo de contingencia en papel para admisión y triaje; sincronización posterior | Jefe de infraestructura |
| R-07 | Notificación de resultado crítico no llega al médico a tiempo | Clínico / Seguridad del paciente | RF-15 | 3 | 5 | 15 | **Alto** | Doble canal (correo + SMS), confirmación de lectura, escalamiento a jefatura si no hay acuse en 15 min | Llamada telefónica desde laboratorio según protocolo institucional | Jefe de laboratorio |
| R-08 | El sistema no soporta 800 usuarios concurrentes en producción | Rendimiento | RNF-06 | 3 | 4 | 12 | Medio | Pool de conexiones dimensionado, índices en `CITA` y `BITACORA`, pruebas de carga desde el mes 3 | Escalado horizontal del backend y balanceador; limitar reportería pesada a horario nocturno | Arquitecto de software |
| R-09 | Rechazo del personal médico al límite de 5 minutos por consulta | Organizacional | RNF-03 | 4 | 3 | 12 | Medio | Diseño de formulario en una sola pantalla, autoguardado de borrador, capacitación previa | Convertir el límite en indicador de alerta y no en bloqueo duro; revisar el requerimiento con dirección médica | Gestión del cambio |
| R-10 | Pérdida de datos por respaldo no verificado | Continuidad | RNF-07 | 2 | 5 | 10 | Medio | Respaldo nocturno automático + prueba mensual de restauración documentada | Restauración desde el respaldo válido más reciente; recaptura del período perdido | DBA |
| R-11 | Fricción de usuarios con MFA y cambio de contraseña cada 90 días | Usabilidad / Adopción | RNF-04, RNF-05 | 4 | 2 | 8 | Medio | Onboarding con QR para la app autenticadora, recordatorio a los 80 días, mesa de ayuda dedicada la primera semana | Códigos de respaldo de un solo uso y procedimiento presencial de reseteo | Mesa de ayuda |
| R-12 | Incompatibilidad de la aplicación entre Chrome, Edge y Firefox | Compatibilidad | RNF-01 | 2 | 3 | 6 | Bajo | Pruebas cruzadas automatizadas en cada release | Corrección puntual con *polyfill* y aviso de navegador recomendado | QA |
| R-13 | Dependencia de Windows Server 2025 (versión reciente, soporte de terceros inmaduro) | Infraestructura | RT-02 | 3 | 3 | 9 | Medio | Validar compatibilidad de Docker/WSL2 y del cliente Oracle antes del despliegue | Despliegue de contenedores sobre host Linux en la misma red, con Windows Server como entorno cliente | Jefe de infraestructura |
| R-14 | Firma electrónica sin validez legal reconocida | Legal | RF-13, RL-01 | 3 | 4 | 12 | Medio | Consultar el marco legal guatemalteco de firma electrónica y usar certificados de un prestador autorizado | Respaldo con firma manuscrita digitalizada mientras se regulariza | Asesoría legal |
| R-15 | Regla RN-06 (no facturar con saldo pendiente) bloquea atención de urgencias | Proceso de negocio | RN-06 | 3 | 4 | 12 | Medio | Definir excepción explícita para urgencias con autorización de jefatura, registrada en bitácora | Facturación diferida con expediente marcado y cobro posterior | Dirección administrativa |

## Riesgos por categoría

| Categoría | Cantidad | Exposición acumulada |
|---|---|---|
| Técnico / Arquitectura | 4 | 66 |
| Seguridad y legal | 3 | 39 |
| Cronograma y presupuesto | 2 | 36 |
| Operación y continuidad | 3 | 34 |
| Organizacional / usabilidad | 3 | 33 |

## Seguimiento

- **Semanal:** riesgos críticos (R-01, R-02).
- **Quincenal:** riesgos altos (R-03 a R-07).
- **Mensual:** revisión completa de la matriz y recálculo de exposición.
- Todo riesgo materializado se documenta como incidente con su causa raíz y se refleja en la bitácora del sistema cuando aplique.
