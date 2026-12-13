"""The app. Features get built from SPEC.md through the pipeline."""
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

BASE = Path(__file__).parent

# The automatic API pages (/docs, /redoc, /openapi.json) are off: they list every
# endpoint to anyone who can reach the app. Turn them on only if SPEC.md asks.
app = FastAPI(title="myapp", docs_url=None, redoc_url=None, openapi_url=None)
templates = Jinja2Templates(directory=BASE / "templates")


@app.get("/health")
def health() -> dict:
    """Liveness check used by CI's docker-build job and the Helm chart's probes."""
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")
