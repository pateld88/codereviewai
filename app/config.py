from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    github_app_id: str
    github_private_key_path: str = "./private-key.pem"
    github_webhook_secret: str

    groq_api_key: str

    redis_url: str = "redis://localhost:6379"
    database_url: str

    environment: str = "development"
    log_level: str = "INFO"
    max_diff_tokens: int = 4000

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
