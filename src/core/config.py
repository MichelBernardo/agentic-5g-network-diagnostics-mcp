from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_URL: str

    NVIDIA_API_KEY: str

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_enconding='utf-8',
        case_sensitive=True,
        extra='ignore'
    )


settings = Settings()