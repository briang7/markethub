from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db: str = "markethub"
    redis_url: str = "redis://localhost:6379/2"
    jwt_secret: str = "markethub-dev-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7
    stripe_secret_key: str = "sk_test_placeholder"
    stripe_webhook_secret: str = "whsec_placeholder"
    cors_origins: str = "http://localhost:3100"

    model_config = {"env_prefix": "", "case_sensitive": False}


settings = Settings()
