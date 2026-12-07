FROM python:3.15-slim

ARG INSTALL_GIT=false

WORKDIR /app

COPY requirements.txt requirements-dev.txt ./

RUN pip install --no-cache-dir -r requirements-dev.txt \
    && if [ "$INSTALL_GIT" = "true" ]; then \
        apt-get update \
        && apt-get install -y --no-install-recommends git \
        && rm -rf /var/lib/apt/lists/*; \
    fi

COPY src/ ./src/
COPY tests/ ./tests/

ENTRYPOINT ["python", "-m", "src.main"]
