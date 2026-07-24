-- Ajustes de sesion e indices de apoyo. Las tablas las crea SQLAlchemy al iniciar el backend.
ALTER SESSION SET NLS_DATE_FORMAT = 'YYYY-MM-DD';

-- Perfil de contrasenas: vencimiento cada 90 dias (RNF de seguridad)
BEGIN
  EXECUTE IMMEDIATE 'CREATE PROFILE perfil_hospital LIMIT PASSWORD_LIFE_TIME 90 FAILED_LOGIN_ATTEMPTS 5';
EXCEPTION WHEN OTHERS THEN NULL;
END;
/
