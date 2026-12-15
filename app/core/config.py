from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import BaseModel, ConfigDict, SecretStr


class ConfigNode(BaseModel):
    model_config = ConfigDict(extra="forbid")


class DatabaseConfig(ConfigNode):
    async_driver: str = "postgresql+asyncpg"
    sync_driver: str = "postgresql+psycopg"
    user: str = "postgres"
    password: str
    host: str = "127.0.0.1"
    port: int = 5432
    name: str = "kanban"

    @property
    def async_url(self) -> str:
        return f"{self.async_driver}://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"

    @property
    def sync_url(self) -> str:
        return f"{self.sync_driver}://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


class ServerConfig(ConfigNode):
    host: str = "127.0.0.1"
    port: int = 8080

    @property
    def url(self) -> str:
        return f"{self.host}:{self.port}"


class JWTConfig(ConfigNode):
    secret_key: SecretStr
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 360


class AppConfig(ConfigNode):
    jwt: JWTConfig


class Config(BaseSettings):
    model_config = SettingsConfigDict(
        extra="forbid",
        env_file=".env",
        env_nested_delimiter="__",
    )

    database: DatabaseConfig
    server: ServerConfig
    app: AppConfig


config = Config()
