from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):

    APP_NAME : str
    APP_VERSION : str

    FILE_ALLOWED_TYPES : list[str]
    FILE_MAX_SIZE_MB : int
    FILE_DEFAULT_MAX_CHUNK_SIZE : int

    MONGO_URI : str
    MONGO_DB_NAME : str


    GENERATION_BACKED : str
    EMBEDING_BACKEND : str

    OPENAI_API_KEY : str = None
    OPENAI_API_URL : str = None
    COHERE_API_key : str = None

    GENERATION_MODEL_ID : str = None
    EMBDEDING_MODEL_ID : str = None
    EMBEDING_MODEL_size : int = None

    INPUT_DEFAULT_MAX_CHARACTERS : int = None
    GENERATION_DEFAULT_MAX_TOKENS : int = None
    GENERATION_DEFAULT_TEMPERATURE : float = None


    VECTOR_DB_BACKEND : str
    VECTOR_DB_PATH : str
    QDRANT_DB_DISTANCE_METHOD : str = None

    DEFAULT_RAG_LANGUAGE : str = 'en'

    model_config = SettingsConfigDict(env_file=".env")

def get_settings():
    return Settings()