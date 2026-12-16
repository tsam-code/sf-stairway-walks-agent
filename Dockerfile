FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

COPY pyproject.toml requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY sf_stairway_agent ./sf_stairway_agent

RUN useradd --create-home appuser
USER appuser

EXPOSE 8080

CMD ["sh", "-c", "adk api_server --host 0.0.0.0 --port ${PORT} --trace_to_cloud --session_service_uri=${SESSION_DATABASE_URL} ."]
