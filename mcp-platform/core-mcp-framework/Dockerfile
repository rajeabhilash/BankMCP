FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /opt/core-mcp-framework

COPY core-mcp-framework/pyproject.toml ./pyproject.toml
COPY core-mcp-framework/app ./app

RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir .
