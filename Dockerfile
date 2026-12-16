FROM ghcr.io/astral-sh/uv:python3.13-trixie-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 \
    && rm -rf /var/lib/apt/lists/*

COPY . .

RUN uv sync --locked

EXPOSE 8080

CMD ["sh", "-c", "uv run --no-sync alembic upgrade head && exec uv run --no-sync python -m app.main"]
