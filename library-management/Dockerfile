# Container image for the Library Management Flask app (CISC 327 Assignment 4).
# Build:  docker build -t cisc327-a4 .
# Run:    docker run --rm -p 5000:5000 cisc327-a4
FROM python:3.12-slim

# No .pyc files in the image, and log output goes straight to `docker logs`.
# TZ: the app stamps loans with date.today(), so the container must use the
# same time zone as the library (and the host running the E2E tests).
# Without it the container runs on UTC and dates roll over 5 hours early.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=America/Toronto

# Time zone data so TZ above takes effect in the slim image.
RUN apt-get update \
    && apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install dependencies first so this layer is cached when only code changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only what the app needs at runtime (see .dockerignore for exclusions).
COPY run.py notification_service.py ./
COPY app ./app

# Run as an unprivileged user instead of root.
RUN useradd --create-home appuser
USER appuser

EXPOSE 5000

# Listen on 0.0.0.0 so the app is reachable from outside the container.
CMD ["flask", "--app", "run:app", "run", "--host=0.0.0.0", "--port=5000"]
