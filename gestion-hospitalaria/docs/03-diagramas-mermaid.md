# Diagramas Mermaid — Sistema de Gestión Hospitalaria

## 1. Diagrama Entidad–Relación

```mermaid
erDiagram
    RESPONSABLE_LEGAL ||--o{ PACIENTE : "tutor de"
    PACIENTE ||--o{ CITA : agenda
    PACIENTE ||--o{ RESULTADO_LABORATORIO : recibe
    PACIENTE ||--o{ FACTURA : genera
    PACIENTE ||--o{ IMAGEN_MEDICA : posee
    MEDICO ||--o{ CITA : atiende
    MEDICO ||--o{ HORARIO_ESPECIALISTA : define
    MEDICO ||--o{ RECETA : emite
    CITA ||--o| DIAGNOSTICO : produce
    DIAGNOSTICO ||--o{ TRATAMIENTO : incluye
    CITA ||--o| RECETA : origina
    RECETA ||--o{ DETALLE_RECETA : contiene
    MEDICAMENTO ||--o{ DETALLE_RECETA : referenciado
    FACTURA ||--o{ DETALLE_FACTURA : contiene
    USUARIO ||--o{ BITACORA : genera
    USUARIO ||--o| MEDICO : "perfil de"
    USUARIO ||--o| PACIENTE : "portal de"
    CITA ||--o| RESULTADO_LABORATORIO : "puede generar"
    RESPONSABLE_LEGAL {
        int id PK
        string nombre
        string identificacion "AES-256"
        string contacto "AES-256"
    }
    PACIENTE {
        int id PK
        string nombre
        date fecha_nacimiento
        string identificacion "AES-256"
        string contacto "AES-256"
        int responsable_legal_id FK "nullable si es mayor de edad"
        int usuario_id FK "nullable"
        boolean activo "baja logica, RN-03"
    }
    MEDICO {
        int id PK
        string nombre
        string especialidad
        string colegiado
        int usuario_id FK
    }
    HORARIO_ESPECIALISTA {
        int id PK
        int medico_id FK
        int dia_semana
        time hora_inicio
        time hora_fin
    }
    CITA {
        int id PK
        int paciente_id FK
        int medico_id FK
        datetime fecha_hora
        string estado "programada|confirmada|atendida|cancelada"
        string canal "web|movil"
        boolean recordatorio_enviado
    }
    DIAGNOSTICO {
        int id PK
        int cita_id FK
        string descripcion
        datetime registrado_en
    }
    TRATAMIENTO {
        int id PK
        int diagnostico_id FK
        string descripcion
    }
    RECETA {
        int id PK
        int cita_id FK
        int medico_id FK
        date fecha_emision
        date fecha_vencimiento
        string firma_electronica
        string estado "vigente|vencida|utilizada"
    }
    DETALLE_RECETA {
        int id PK
        int receta_id FK
        int medicamento_id FK
        string dosis
        int cantidad
        boolean despachado
    }
    MEDICAMENTO {
        int id PK
        string nombre
        int stock
        int stock_minimo
        decimal precio
    }
    RESULTADO_LABORATORIO {
        int id PK
        int paciente_id FK
        int cita_id FK "nullable"
        string tipo_examen
        string resultado
        boolean es_critico
        datetime fecha
        string origen "interno|externo"
    }
    IMAGEN_MEDICA {
        int id PK
        int paciente_id FK
        string tipo "radiografia|tomografia"
        string url_dicom
        datetime fecha
    }
    FACTURA {
        int id PK
        int paciente_id FK
        decimal monto
        string estado "pendiente|pagada"
        date fecha
    }
    DETALLE_FACTURA {
        int id PK
        int factura_id FK
        string concepto
        decimal monto
    }
    USUARIO {
        int id PK
        string nombre
        string email
        string rol "admin|medico|recepcionista|paciente|laboratorio|farmacia"
        string password_hash
        boolean mfa_enabled
        string mfa_secret
        date ultima_actualizacion_password
        boolean activo
    }
    BITACORA {
        int id PK
        int usuario_id FK
        string accion
        string modulo
        string detalle
        string ip
        datetime fecha_hora
    }
```

## 2. Arquitectura de despliegue

```mermaid
flowchart TB
    subgraph cliente["Clientes"]
        NAV["Navegadores<br/>Chrome · Edge · Firefox"]
        MOV["Aplicación móvil<br/>(consume la misma API)"]
    end

    subgraph host["Windows Server 2025 · Docker"]
        subgraph front["Contenedor frontend"]
            NGX["Nginx + Angular 18<br/>puerto 80"]
        end
        subgraph back["Contenedor backend"]
            API["FastAPI · Uvicorn<br/>puerto 8000"]
            SCH["APScheduler<br/>recordatorios · vencimiento de recetas"]
        end
        subgraph datos["Contenedor de base de datos"]
            ORA[("Oracle Database 23ai<br/>puerto 1521")]
        end
        BKP["Contenedor de respaldo<br/>Data Pump 02:00"]
        MAIL["Servidor de correo<br/>(pruebas: MailHog)"]
    end

    LAB["Laboratorio clínico<br/>externo"]
    SMS["Pasarela SMS"]

    NAV --> NGX
    MOV --> API
    NGX -->|/api| API
    API --> ORA
    SCH --> ORA
    SCH --> MAIL
    SCH --> SMS
    BKP --> ORA
    LAB -->|POST resultados| API
    API -->|alerta crítica| MAIL
```

## 3. Flujo: agendar cita (reglas RN-01 y RN-04)

```mermaid
sequenceDiagram
    actor R as Recepcionista / Paciente
    participant F as Angular
    participant A as API FastAPI
    participant N as Servicio de reglas
    participant D as Oracle
    participant M as Correo / SMS

    R->>F: Selecciona paciente, especialista y hora
    F->>A: POST /api/citas
    A->>N: validar_responsable_menor (RN-04)
    A->>N: validar_cita_unica (RN-01)
    A->>N: validar_horario_especialista
    alt Alguna regla falla
        N-->>A: Excepción de negocio
        A-->>F: 409 con el motivo exacto
        F-->>R: Muestra el error y mantiene el formulario
    else Todas las reglas pasan
        A->>D: INSERT CITA
        A->>M: Confirmación al paciente
        A->>D: INSERT BITACORA
        A-->>F: 201 Cita creada
        F-->>R: Confirma la cita agendada
    end
```

## 4. Flujo: resultado de laboratorio crítico (RF-15)

```mermaid
sequenceDiagram
    participant L as Laboratorio (interno o externo)
    participant A as API
    participant D as Oracle
    participant M as Correo / SMS
    participant MD as Médico tratante

    L->>A: POST /api/laboratorio/resultados
    A->>D: INSERT RESULTADO_LABORATORIO
    alt es_critico = true
        A->>D: Busca la cita y el médico tratante
        A->>M: Alerta de resultado crítico
        M->>MD: Notificación inmediata
        A->>D: INSERT BITACORA (alerta enviada)
    end
    A-->>L: 201 Resultado registrado
```

## 5. Ciclo de vida de la receta (RN-02)

```mermaid
stateDiagram-v2
    [*] --> Vigente: El médico emite y firma electrónicamente
    Vigente --> Utilizada: Farmacia despacha y descuenta inventario
    Vigente --> Vencida: Se cumple la fecha de vencimiento (tarea nocturna)
    Utilizada --> [*]
    Vencida --> [*]

    note right of Vigente
        Único estado en el que
        se permite el despacho
    end note
```

## 6. Roles y permisos

```mermaid
flowchart LR
    ADM["Administrador"] --> REP["Reportes e indicadores"]
    ADM --> HOR["Horarios de especialistas"]
    ADM --> BIT["Bitácora"]
    ADM --> BAJ["Baja lógica de expedientes"]

    REC["Recepcionista"] --> PAC["Registro de pacientes"]
    REC --> CIT["Agendar citas"]
    REC --> FAC["Facturación"]

    MED["Médico"] --> DIA["Diagnósticos y tratamientos"]
    MED --> RCT["Recetas firmadas"]
    MED --> EXP["Expediente de sus pacientes asignados"]

    LAB["Laboratorio"] --> RES["Registro de resultados"]
    LAB --> IMG["Imágenes médicas"]

    FAR["Farmacia"] --> DES["Despacho de recetas"]
    FAR --> INV["Inventario"]

    PA["Paciente"] --> VER["Consultar sus citas"]
    PA --> PDF["Descargar resultados en PDF"]
    PA --> SOL["Solicitar cita desde móvil"]
```

## 7. Cronograma de seis meses (RP-02)

```mermaid
gantt
    title Implementación en seis meses
    dateFormat YYYY-MM-DD
    axisFormat %b

    section Análisis
    Levantamiento y validación de requerimientos :a1, 2026-08-01, 21d
    Resolución del conflicto RT-04               :crit, a2, 2026-08-01, 14d
    Diseño ER y arquitectura                     :a3, after a1, 14d

    section Construcción
    Núcleo: usuarios, MFA, bitácora              :b1, after a3, 21d
    Pacientes y citas                            :b2, after b1, 28d
    Expediente, recetas y laboratorio            :b3, after b2, 28d
    Farmacia y facturación                       :b4, after b3, 21d
    Reportería e indicadores                     :b5, after b4, 14d

    section Calidad y salida
    Pruebas de carga (800 concurrentes)          :c1, after b4, 14d
    Auditoría de seguridad y datos personales    :c2, after b4, 14d
    Capacitación y gestión del cambio            :c3, after b5, 14d
    Puesta en producción                         :milestone, after c3, 1d
```
