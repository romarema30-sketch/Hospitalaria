# Prompts de IA para generar los entregables

Cada prompt está redactado para copiarse y pegarse tal cual. Ajusta solo lo que va entre `[corchetes]`.

---

## 1. Mapa Miro — Prompt para Miro AI

> **Contexto de uso:** en Miro, abre un tablero nuevo → panel de IA → pega el prompt. Miro AI genera mejor si le das la estructura por capas y le dices explícitamente qué forma y color usar.

```
Genera un mapa visual de sistema para un proyecto de software llamado "Sistema de
Gestión Hospitalaria". Organízalo en cinco columnas verticales de izquierda a derecha,
cada una con un color distinto y un título en la parte superior:

COLUMNA 1 - ACTORES (color azul):
Paciente, Responsable legal, Recepcionista, Médico especialista, Personal de laboratorio,
Personal de farmacia, Administrador, Dirección del hospital, Laboratorio clínico externo.

COLUMNA 2 - MÓDULOS DEL SISTEMA (color verde):
Autenticación y MFA, Gestión de pacientes, Agendamiento de citas, Expediente clínico,
Laboratorio e imágenes, Farmacia e inventario, Facturación, Reportes e indicadores,
Bitácora de auditoría.

COLUMNA 3 - REGLAS DE NEGOCIO (color amarillo, forma de rombo):
RN-01 Sin doble cita con el mismo especialista a la misma hora.
RN-02 Solo se despacha con receta vigente.
RN-03 Los expedientes nunca se eliminan definitivamente.
RN-04 Todo menor de edad requiere responsable legal.
RN-05 El médico solo ve a sus pacientes asignados.
RN-06 No se factura con saldo pendiente anterior.
RN-07 Una factura pagada no se modifica.

COLUMNA 4 - REQUERIMIENTOS NO FUNCIONALES (color morado):
Disponibilidad 24/7, 800 usuarios concurrentes, MFA obligatorio, contraseña cada 90 días,
cifrado AES-256, respaldos nocturnos, compatibilidad Chrome/Edge/Firefox,
registro de consulta en 5 minutos.

COLUMNA 5 - RIESGOS (color rojo, forma de triángulo):
R-01 Conflicto de plataforma C#/.NET vs Python (crítico).
R-02 Plazo de seis meses insuficiente (crítico).
R-03 Fuga de datos clínicos (alto).
R-04 Costo de licenciamiento Oracle (alto).
R-05 Falla de integración con laboratorio externo (alto).
R-06 Incumplimiento de disponibilidad 24/7 (alto).
R-07 Alerta de resultado crítico no entregada (alto).

Dibuja flechas desde cada actor hacia los módulos que utiliza, y desde cada regla de
negocio hacia el módulo donde se aplica. Agrega una nota adhesiva grande en la esquina
superior derecha con el texto: "Restricciones: Oracle Database · Windows Server 2025 ·
presupuesto Q850,000 · plazo 6 meses".
```

**Prompt alterno para el mapa de procesos (segundo tablero):**

```
Crea un diagrama de flujo horizontal del proceso de atención hospitalaria, con carriles
(swimlanes) para: Paciente, Recepción, Médico, Laboratorio, Farmacia y Facturación.
El flujo es: el paciente solicita cita desde la app móvil o el portal web → recepción
valida que no exista otra cita con el mismo especialista a la misma hora → se confirma
la cita y se envía recordatorio por correo y SMS → el paciente se presenta → el médico
registra diagnóstico y tratamiento en menos de cinco minutos → si requiere exámenes,
laboratorio registra el resultado y notifica al médico si es crítico → si requiere
medicamento, el médico emite receta con firma electrónica → farmacia valida que la
receta esté vigente y despacha descontando inventario → facturación emite la factura
solo si el paciente no tiene pagos pendientes. Marca con un rombo rojo cada punto donde
se aplica una regla de negocio.
```

---

## 2. Documentación en Notion — Prompt para Notion AI

> **Contexto de uso:** crea una página vacía en Notion, escribe `/ai` y pega el prompt. Genera primero la estructura y después pide cada sección por separado; Notion AI pierde detalle si le pides todo de una vez.

**Prompt 1 — estructura del espacio de trabajo:**

```
Crea la estructura de documentación de un proyecto de software llamado "Sistema de
Gestión Hospitalaria". Genera una página principal con las siguientes subpáginas y su
contenido inicial:

1. Resumen ejecutivo — objetivo del proyecto, alcance, presupuesto máximo de Q850,000
   y plazo de seis meses.
2. Catálogo de requerimientos — base de datos con las propiedades: Código (título),
   Tipo (selección: Funcional, No funcional, Regla de negocio, Restricción técnica,
   Restricción de proyecto, Legal), Descripción (texto), Módulo (selección), Prioridad
   (selección: Alta, Media, Baja), Estado (selección: Propuesto, Aprobado, En desarrollo,
   Implementado, Verificado), Responsable (persona).
3. Matriz de riesgos — base de datos con: ID, Riesgo, Categoría, Probabilidad (1-5),
   Severidad (1-5), Exposición (fórmula: Probabilidad × Severidad), Nivel (fórmula que
   devuelva Bajo, Medio, Alto o Crítico), Mitigación, Contingencia, Responsable.
4. Arquitectura — descripción de la arquitectura en contenedores con backend, frontend,
   base de datos Oracle y servicio de respaldo.
5. Modelo de datos — descripción de las 16 entidades del diagrama entidad-relación.
6. Decisiones de arquitectura (ADR) — plantilla con: contexto, decisión, alternativas
   evaluadas, consecuencias.
7. Plan de pruebas — casos de prueba por regla de negocio.
8. Bitácora del proyecto — registro semanal de avances y bloqueos.

Usa vistas de tabla agrupadas por Tipo en el catálogo de requerimientos y una vista de
tablero agrupada por Nivel en la matriz de riesgos.
```

**Prompt 2 — carga del catálogo de requerimientos:**

```
En la base de datos "Catálogo de requerimientos", crea un registro por cada uno de los
siguientes requerimientos, clasificándolos correctamente por tipo y asignando módulo y
prioridad según su naturaleza:

[Pega aquí la lista completa de los 39 requerimientos del pliego]

Reglas de clasificación que debes aplicar:
- Si describe una acción que el sistema ejecuta, es Funcional.
- Si describe una cualidad (rendimiento, seguridad, disponibilidad, usabilidad,
  compatibilidad), es No funcional.
- Si empieza con "Ningún", "Únicamente", "Solo" o impone una restricción del dominio
  hospitalario, es Regla de negocio.
- Si menciona un lenguaje, motor de base de datos, sistema operativo o integración
  específica, es Restricción técnica.
- Si menciona presupuesto o plazo, es Restricción de proyecto.
- Si menciona legislación o normativa, es Legal.

Marca en rojo cualquier conflicto que detectes entre requerimientos y explícalo en una
llamada (callout) al final de la página.
```

**Prompt 3 — ADR del conflicto de plataforma:**

```
Redacta un registro de decisión de arquitectura (ADR) con el siguiente contexto:
el pliego de requerimientos exige desarrollar en C# sobre .NET 9, pero el equipo
implementó el prototipo en Python con FastAPI y Angular. La base de datos Oracle y el
despliegue en Windows Server 2025 sí se respetan. Evalúa tres alternativas: (a) solicitar
cambio formal al requerimiento de plataforma, (b) reescribir el backend en .NET 9 usando
el prototipo como especificación, (c) arquitectura híbrida. Para cada alternativa incluye
impacto en costo, en el plazo de seis meses y en el perfil del equipo. Cierra con una
recomendación argumentada y los criterios que la sustentan.
```

---

## 3. Prompt para regenerar o extender el diagrama ER

```
Actúa como arquitecto de datos. A partir del siguiente diagrama entidad-relación en
sintaxis Mermaid de un sistema de gestión hospitalaria, revisa la normalización hasta
tercera forma normal, identifica entidades faltantes y propón los índices necesarios
para soportar 800 usuarios concurrentes sobre Oracle Database.

[Pega aquí el bloque erDiagram completo]

Para cada cambio que propongas indica: qué requerimiento del sistema lo justifica, el
DDL de Oracle correspondiente y el impacto sobre las consultas existentes. Señala
específicamente cómo garantizar a nivel de base de datos que ningún paciente tenga dos
citas a la misma hora con el mismo especialista, y cómo impedir el borrado físico de
expedientes médicos.
```

---

## 4. Prompt para generar los casos de prueba

```
Actúa como analista de calidad de software. Con base en estas siete reglas de negocio de
un sistema hospitalario, genera una tabla de casos de prueba. Para cada regla incluye al
menos un caso positivo y dos casos negativos, con las columnas: ID del caso, Regla
asociada, Precondición, Pasos, Datos de entrada, Resultado esperado, Código HTTP esperado.

RN-01 Ningún paciente puede tener dos citas a la misma hora con el mismo especialista.
RN-02 Los medicamentos solo se despachan con receta médica vigente.
RN-03 Ningún usuario puede eliminar expedientes médicos definitivamente.
RN-04 Los pacientes menores de edad deben estar asociados a un responsable legal.
RN-05 Los médicos solo pueden ver la información de sus pacientes asignados.
RN-06 No puede emitirse factura si el paciente tiene pagos pendientes anteriores.
RN-07 Ningún empleado puede modificar una factura ya pagada.

Incluye además casos de prueba para el flujo de autenticación multifactor y para la
expiración de contraseña a los 90 días.
```

---

## 5. Prompt para la aplicación móvil (RF-12)

```
Diseña la aplicación móvil de pacientes de un sistema hospitalario que consume una API
REST ya existente. Pantallas requeridas: inicio de sesión con autenticación multifactor
por código de seis dígitos, listado de citas con su estado, solicitud de nueva cita
seleccionando especialidad y horario disponible, descarga de resultados de laboratorio en
PDF y recepción de recordatorios push. Entrega la navegación, el modelo de estado y el
contrato de cada llamada a la API. La aplicación no debe permitir ver información de
otros pacientes bajo ninguna circunstancia.
```

---

## 6. Prompt para la presentación al comité

```
Elabora una presentación de doce diapositivas para el comité directivo de un hospital
sobre el proyecto "Sistema de Gestión Hospitalaria". Audiencia: dirección médica y
administrativa, sin perfil técnico. Estructura: problema actual, objetivo del sistema,
alcance por módulos, arquitectura explicada en términos no técnicos, las siete reglas de
negocio que el sistema hace cumplir automáticamente, cronograma de seis meses, los cuatro
riesgos de mayor exposición con su mitigación, presupuesto de Q850,000, indicadores de
éxito y decisión que se solicita al comité sobre el conflicto de plataforma tecnológica.
Cada diapositiva debe tener un mensaje principal de una sola frase.
```

---

## 7. Nota sobre el uso de estos prompts

Ninguna de estas herramientas produce un entregable final utilizable sin revisión. Lo que
generan Miro AI y Notion AI es un punto de partida que ahorra el trabajo de estructura,
no el criterio de análisis. En particular:

- Los clasificadores automáticos tienden a etiquetar como funcional lo que en realidad es
  regla de negocio. Revisa cada renglón contra la definición de la sección 1 del documento
  de requerimientos.
- Las herramientas de IA no detectan por sí solas conflictos entre requerimientos, como el
  de la plataforma tecnológica. Ese análisis hay que hacerlo y luego pedirle a la
  herramienta que lo documente.
- Las estimaciones de probabilidad y severidad de los riesgos deben validarse con las
  jefaturas de cada área, no aceptarse tal como las genera un modelo.
