from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    APP_NAME : str
    APP_VERSION : str

    FILE_ALLOWED_TYPES : list[str]
    FILE_MAX_SIZE_MB : int
    FILE_DEFAULT_MAX_CHUNK_SIZE : int

    MONGO_URI : str
    MONGO_DB_NAME : str

    model_config = SettingsConfigDict(env_file=".env")

def get_settings():
    return Settings()