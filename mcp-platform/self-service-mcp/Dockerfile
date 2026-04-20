FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /opt/app

COPY core-mcp-framework /opt/core-mcp-framework
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir /opt/core-mcp-framework

COPY self-service-mcp/pyproject.toml ./pyproject.toml
COPY self-service-mcp/app ./app
RUN pip install --no-cache-dir .

EXPOSE 8000

CMD ["gunicorn", "-k", "uvicorn.workers.UvicornWorker", "-w", "2", "-b", "0.0.0.0:8000", "self_service_mcp.main:app"]
