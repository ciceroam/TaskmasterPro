from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "TaskMaster Pro"
    DATABASE_URL: str = "sqlite:///./taskmaster.db"
    DEBUG: bool = False

    model_config = {"env_file": ".env"}


settings = Settings()
