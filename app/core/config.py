from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import BaseModel, ConfigDict, SecretStr


class ConfigNode(
    BaseModel
):  # "Узел" конфигурации, от него наследуются все узлы конфигурации, кроме основного (Config)
    model_config = ConfigDict(extra="forbid")


class DatabaseConfig(
    ConfigNode
):  # Узел конфигурации, хранящий настройки для работы с базой данных
    async_driver: str = "postgresql+asyncpg"
    sync_driver: str = "postgresql+psycopg"
    user: str = "postgres"
    password: str
    host: str = "127.0.0.1"
    port: int = 5432
    name: str = "kanban"

    @property
    def async_url(
        self,
    ) -> str:  # Метод для формирования асинхронного url (для основной работы с бд)
        return f"{self.async_driver}://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"

    @property
    def sync_url(
        self,
    ) -> str:  # Метод для формирования синхронного url (для миграций alembic)
        return f"{self.sync_driver}://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"


class ServerConfig(
    ConfigNode
):  # Узел конфигурации, хранящий настройки для запуска сервера
    host: str = "127.0.0.1"
    port: int = 8080

    @property
    def url(self) -> str:  # Метод для формирования url
        return f"{self.host}:{self.port}"


class JWTConfig(ConfigNode):  # Узел конфигурации, хранящий настройки для JWT
    secret_key: SecretStr
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 360


class AppConfig(
    ConfigNode
):  # Узел конфигурации, группирующий настройки относящиеся к приложению
    jwt: JWTConfig


class Config(
    BaseSettings
):  # Главный класс конфигурации, группирующий все узлы конфигурации
    model_config = SettingsConfigDict(
        extra="forbid",  # Дополнительные пары ключ-значение из .env - игнорируются
        env_file=".env",  # Путь к .env файлу из рабочей директории
        env_nested_delimiter="__",
    )  # Настройки класса

    database: DatabaseConfig
    server: ServerConfig
    app: AppConfig


config = Config()  # Инициализация одного глобального конфига
