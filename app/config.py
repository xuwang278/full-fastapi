from pydantic_settings import BaseSettings


# Validate environment variables
# In .env, values are read as strings, and Pydantic will convert them to the declared field type.
# e.g. if DATABASE_HOSTNAME is missing from .env, Settings() raises a validation error
# e.g. if database_password is a int in .env, Pydantic casts it to a str
class Settings(BaseSettings):
    database_hostname: str  # variable name is case-insensitive by default
    database_port: str
    database_password: str
    database_name: str
    database_username: str
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

    class Config:
        env_file = ".env"


settings = (
    Settings()
)  # access the validated environment variables via settings.database_hostname, settings.secret_key, etc.
