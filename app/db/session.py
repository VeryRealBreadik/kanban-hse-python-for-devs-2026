from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import config


engine = create_async_engine(
    url=config.database.async_url,
    echo=False,
    connect_args={
        "server_settings": {
            "timezone": "UTC",
        },
    },
)
AsyncSessionMaker = async_sessionmaker(
    bind=engine, autoflush=True, expire_on_commit=False
)  # Инициализация одного глобального factory для создания сессий к базе данных
