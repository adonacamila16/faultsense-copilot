from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    aoai_endpoint: str
    aoai_key: str
    aoai_api_version: str
    chat_deployment: str
    judge_deployment: str
    embed_deployment: str
    search_endpoint: str
    search_key: str
    search_index: str
    storage_conn_str: str
    storage_container: str

settings = Settings()