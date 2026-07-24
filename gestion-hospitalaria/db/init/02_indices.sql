-- Ejecutar despues del primer arranque del backend (cuando ya existen las tablas).
-- docker compose exec oracle sqlplus hospital/hospital123@FREEPDB1 @/container-entrypoint-initdb.d/02_indices.sql
CREATE INDEX IX_CITA_FECHA ON CITA (FECHA_HORA);
CREATE INDEX IX_CITA_MEDICO ON CITA (MEDICO_ID, FECHA_HORA);
CREATE INDEX IX_BITACORA_FECHA ON BITACORA (FECHA_HORA);
CREATE INDEX IX_RESULTADO_PAC ON RESULTADO_LABORATORIO (PACIENTE_ID, FECHA);
CREATE INDEX IX_FACTURA_PAC ON FACTURA (PACIENTE_ID, ESTADO);
