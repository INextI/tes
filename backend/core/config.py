from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class DBSettings(BaseModel):
    url: str = "postgresql+asyncpg://user:1234@localhost:5432/db"
    echo: bool = True


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_nested_delimiter="__",
    )

    db: DBSettings = DBSettings()
    api_prefix: str = "/api"


settings = Settings()