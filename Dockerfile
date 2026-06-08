FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Install deps first so this layer is cached even when source changes
COPY pyproject.toml .
RUN mkdir -p src/climate_assessment && \
    touch src/climate_assessment/__init__.py && \
    pip install --no-cache-dir -e ".[dev]"

COPY . .
