from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "DevLandingAPI"
    debug: bool = False
    log_level: str = "INFO"
    host: str = "0.0.0.0"
    port: int = 8000

    # SMTP
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "dev@example.com"
    owner_email: str = "owner@example.com"

    # AI
    openai_api_key: str = ""
    ai_model: str = "gpt-3.5-turbo"

    # Rate limiting
    rate_limit: str = "5/hour"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()