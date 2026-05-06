from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str
    JWT_EXPIRE_HOURS: int = 48
    DEBUG: bool = False
    
    class Config:
        env_file = ".env"

settings = Settings()
