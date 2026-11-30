from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = (
        "mssql+pyodbc://sa:FieldLedger%21Dev2026@localhost:1433/fieldledger"
        "?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"
    )
    cors_origins: list[str] = ["http://localhost:5173"]


settings = Settings()
