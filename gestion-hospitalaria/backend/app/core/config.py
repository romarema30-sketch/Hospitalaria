from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Sistema de Gestion Hospitalaria"
    API_PREFIX: str = "/api"

    DB_HOST: str = "oracle"
    DB_PORT: int = 1521
    DB_SERVICE: str = "FREEPDB1"
    DB_USER: str = "hospital"
    DB_PASSWORD: str = "hospital123"

    JWT_SECRET: str = "cambia-esta-clave-en-produccion"
    JWT_ALG: str = "HS256"
    ACCESS_TOKEN_MINUTES: int = 60

    # RNF: cifrado AES-256 (32 bytes) para datos sensibles
    AES_KEY: str = "0123456789abcdef0123456789abcdef"

    # RN: vigencia maxima de contrasena
    PASSWORD_MAX_DAYS: int = 90
    # RN: tiempo maximo para registrar una consulta
    CONSULTA_MAX_MINUTOS: int = 5
    # RN: vigencia de receta
    RECETA_VIGENCIA_DIAS: int = 30

    SMTP_HOST: str = "mailhog"
    SMTP_PORT: int = 1025
    SMS_GATEWAY_URL: str = "http://sms-gateway.local/send"
    LAB_EXTERNO_URL: str = "http://lab-externo.local/api"

    @property
    def database_url(self) -> str:
        return (
            f"oracle+oracledb://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/?service_name={self.DB_SERVICE}"
        )

    class Config:
        env_file = ".env"


settings = Settings()
