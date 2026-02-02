FROM python:3.11-slim AS base

WORKDIR /app

RUN pip install --no-cache-dir -U pip

COPY pyproject.toml /app/pyproject.toml
RUN pip install --no-cache-dir .

COPY src /app/src
COPY alembic.ini /app/alembic.ini
COPY migrations /app/migrations
COPY tests /app/tests

ENV PYTHONPATH=/app/src
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]


FROM base AS test
RUN pip install --no-cache-dir ".[dev]"
