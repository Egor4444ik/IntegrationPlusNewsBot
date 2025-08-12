from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    TELEGRAM_BOT_TOKEN: str 
    DB_HOST: str 
    DB_PORT: int 
    DB_NAME: str 
    DB_USER: str 
    DB_PASSWORD: str 
    MODE: Literal["DEV","PROD","TEST"] = "DEV"
    
    MODE: Literal["DEV","PROD","TEST"]
    
    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    
    @property
    def TEST_DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.TEST_DB_USER}:{self.TEST_DB_PASS}"
            f"@{self.TEST_DB_HOST}:{self.TEST_DB_PORT}/{self.TEST_DB_NAME}"
    )

    class Config:
        env_file = "utils/.env"

settings = Settings()
