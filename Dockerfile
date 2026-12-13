# Container image for the app.
# Build:  docker build -t myapp .
# Run:    docker run -d --name myapp -p 127.0.0.1:8000:8000 -v myapp-data:/data myapp
# 127.0.0.1 keeps the app reachable from this PC only, until SPEC.md says otherwise.
# /data is the place for files that must survive a restart or a rebuilt image
# (a mounted volume in Docker, the chart's PVC in Kubernetes). No secrets go in
# this file or the image.

# Pinned to an exact image: a tag can be moved, a digest can't.
FROM python:3.14-slim@sha256:03d49e06b761277805c529646a538515c22d7b1e2240fc62b704b0e027a2ae2e

# Print logs straight away; don't write .pyc files into the image.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Runtime libraries only (not the test tools in requirements-dev.txt).
# Copied before the code so Docker can reuse this layer when only code changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Run as an ordinary user, not root. /data belongs to that user so a new
# Docker volume mounted there starts out writable by the app. The Helm chart
# runs as the same uid/gid (10001).
RUN useradd --no-create-home --shell /usr/sbin/nologin --uid 10001 app \
    && mkdir /data \
    && chown app:app /data
USER app

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
