from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Use default values for optional-at-startup fields to prevent crashes
    database_url: str = "sqlite:///./fallback.db"
    jwt_secret: str = "unsecure_fallback_secret_change_me_immediately"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    backend_cors_origins: str = "*"

    @field_validator("database_url", mode="before")
    @classmethod
    def fix_database_url(cls, v: str) -> str:
        if not v:
            print("WARNING: DATABASE_URL is missing. Falling back to local SQLite.")
            return "sqlite:///./fallback.db"
        if v.startswith("postgres://"):
            v = v.replace("postgres://", "postgresql+psycopg://", 1)
        elif v.startswith("postgresql://"):
            v = v.replace("postgresql://", "postgresql+psycopg://", 1)
        return v

    @field_validator("jwt_secret", mode="before")
    @classmethod
    def warn_missing_secret(cls, v: str) -> str:
        if not v or v == "unsecure_fallback_secret_change_me_immediately":
            print("CRITICAL WARNING: JWT_SECRET is missing. Authentication is NOT SECURE.")
        return v or "unsecure_fallback_secret_change_me_immediately"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.backend_cors_origins.split(",") if o.strip()]


settings = Settings()

