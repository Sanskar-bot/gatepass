from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://gatepass:gatepass@localhost:5433/gatepass"
    test_database_url: str | None = None
    # The default only suits local development; set JWT_SECRET anywhere else.
    jwt_secret: str = "dev-only-secret-change-me-before-deploying"
    token_lifetime_minutes: int = 120
    bcrypt_rounds: int = 12
    cors_origins: list[str] = ["http://localhost:5173"]
    # Used only by `python -m app.seed`.
    admin_email: str | None = None
    admin_password: str | None = None
