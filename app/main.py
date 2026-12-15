import asyncio
from uvicorn import Config, Server

from app.api.fastapi import app
from app.core.config import config as app_config


async def main():
    config = Config(
        app=app,
        host=app_config.server.host,
        port=app_config.server.port,
    )
    server = Server(config)
    await server.serve()


if __name__ == "__main__":
    asyncio.run(main())
