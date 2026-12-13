"""The app. Features get built from SPEC.md through the pipeline."""
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

BASE = Path(__file__).parent

app = FastAPI(title="myapp")
templates = Jinja2Templates(directory=BASE / "templates")


@app.get("/health")
def health() -> dict:
    """Liveness check used by CI's docker-build job and the Helm chart's probes."""
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")
