FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.5.21 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
COPY backend backend
COPY frontend frontend
COPY scripts/entrypoint.sh scripts/entrypoint.sh
RUN chmod +x scripts/entrypoint.sh && mkdir -p data

ENV PATH="/app/.venv/bin:$PATH" DATABASE_PATH=/app/data/unsafe_app.db
EXPOSE 8000
ENTRYPOINT ["scripts/entrypoint.sh"]
