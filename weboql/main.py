"""WebOQL — Web-based OQL scenario editor and executor"""

import argparse
import logging
import os
from importlib.metadata import PackageNotFoundError, version as dist_version
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import uvicorn
from pydantic_settings import BaseSettings, SettingsConfigDict

from weboql.api.editor import router as editor_router
from weboql.api.plugins_api import router as plugins_router
from weboql.api.schema import router as schema_router

try:
    from oqlos.shared._endpoint_helpers import serve_html_page
except Exception as exc:  # noqa: BLE001 - the shared helper is an optional dependency
    # The shared helper lives in a private module of the sibling ``oqlos``
    # distribution and is not always importable: the installed ``oqlos``
    # namespace can shadow the source tree, and the helper itself depends on
    # ``oqlos.errors``. Importing the application must not depend on it, so
    # fall back to the local equivalent.
    from weboql.api.html_pages import serve_html_page

    _SERVE_HTML_FALLBACK_ERROR = exc
else:
    _SERVE_HTML_FALLBACK_ERROR = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if _SERVE_HTML_FALLBACK_ERROR is not None:
    logger.warning(
        "oqlos.shared._endpoint_helpers is unavailable (%s: %s); "
        "serving HTML pages with the local fallback.",
        type(_SERVE_HTML_FALLBACK_ERROR).__name__,
        _SERVE_HTML_FALLBACK_ERROR,
    )


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env file"""
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Server Configuration
    web_port: int = 8203
    web_host: str = "0.0.0.0"
    
    # Scenarios Directory
    scenarios_dir: str = "/home/tom/github/oqlos/oqlos/oqlos/scenarios"
    
    # Hardware Mode
    hardware_mode: str = "mock"
    
    # Hardware Service URLs
    piadc_url: str | None = None
    motor_url: str | None = None
    
    # Modbus Configuration
    modbus_serial_port: str | None = None
    modbus_host: str | None = None
    modbus_port: int | None = None
    
    # Logging
    log_level: str = "INFO"
    
    # CORS Settings
    cors_origins: str = "*"
    
    # Service Metadata
    service_name: str = "weboql"
    service_version: str = "0.1.0"


# Load settings
settings = Settings()
SCENARIOS_DIR = Path(settings.scenarios_dir)
WEB_PORT = settings.web_port

# Create FastAPI app
app = FastAPI(title="WebOQL Editor", version="0.1.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(",") if settings.cors_origins != "*" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(editor_router)
app.include_router(plugins_router)
app.include_router(schema_router)

# Static files
STATIC_DIR = Path(__file__).parent / "api" / "static"


def _serve_page(html_file: str, missing_title: str, missing_message: str) -> HTMLResponse:
    """Serve a static HTML page from the static directory."""
    return serve_html_page(
        STATIC_DIR / html_file,
        missing_title=missing_title,
        missing_message=missing_message,
    )


@app.get("/", response_class=HTMLResponse)
async def index_page():
    """Serve the editor UI at root"""
    return _serve_page("editor.html", "WebOQL Editor", "editor.html not found.")


@app.get("/editor", response_class=HTMLResponse)
async def editor_page():
    """Serve the editor UI"""
    return _serve_page("editor.html", "WebOQL Editor", "editor.html not found.")


@app.get("/dsl", response_class=HTMLResponse)
async def dsl_page():
    """Serve the shared DSL schema client."""
    return _serve_page("dsl-client.html", "WebOQL DSL Client", "dsl-client.html not found.")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": settings.service_name,
        "version": settings.service_version,
        "port": WEB_PORT,
        "scenarios_dir": str(SCENARIOS_DIR),
        "hardware_mode": settings.hardware_mode
    }


def _package_version() -> str:
    version_file = Path(__file__).resolve().parents[1] / "VERSION"
    if version_file.is_file():
        text = version_file.read_text(encoding="utf-8").strip()
        if text:
            return text
    try:
        return dist_version("weboql")
    except PackageNotFoundError:
        return "0.1.2"


def run(argv: list[str] | None = None) -> None:
    """Entry point for weboql-server console script."""
    parser = argparse.ArgumentParser(prog="weboql-server")
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {_package_version()}")
    parser.parse_args(argv)
    try:
        from .autoupdate import check_for_updates
        check_for_updates("weboql")
    except Exception:
        pass
    uvicorn.run(app, host=settings.web_host, port=WEB_PORT)


if __name__ == "__main__":
    run()
