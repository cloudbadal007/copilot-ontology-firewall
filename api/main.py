"""
Production-grade FastAPI application for the Copilot Ontology Firewall.

Provides /validate, /allowed-actions, /health, and /metrics endpoints
for Microsoft Copilot Studio integration.
"""

from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.middleware import RequestLoggingMiddleware
from api.routes import router, set_firewall
from firewall.ontology_firewall import OntologyFirewall

# Structured logging
logging.basicConfig(
    level=getattr(logging, os.environ.get("LOG_LEVEL", "INFO")),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# CORS origins for Copilot Studio
DEFAULT_CORS = [
    "https://copilotstudio.microsoft.com",
    "https://*.powerapps.com",
    "https://*.powerplatform.microsoft.com",
    "http://localhost:8000",
    "http://localhost:3000",
]


def _get_cors_origins() -> list[str]:
    """Get CORS origins from env or default."""
    raw = os.environ.get("CORS_ORIGINS", "")
    if raw:
        return [o.strip() for o in raw.split(",") if o.strip()]
    return DEFAULT_CORS


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Startup: load ontology and initialize firewall. Shutdown: cleanup."""
    from api.routes import _firewall

    try:
        if _firewall is None:
            ontology_path = os.environ.get(
                "ONTOLOGY_PATH", "ontology/enterprise_contracts.ttl"
            )
            firewall = OntologyFirewall(ontology_path=ontology_path)
            set_firewall(firewall)
            logger.info("Firewall initialized with %d triples", firewall.triple_count)
        yield
    except FileNotFoundError as e:
        logger.error("Failed to load ontology: %s", e)
        raise
    finally:
        logger.info("Shutting down Ontology Firewall API")


app = FastAPI(
    title="Copilot Ontology Firewall API",
    description="Semantic validation layer for Microsoft Copilot Studio. Prevents AI agents from executing invalid, unauthorized, or state-violating actions.",
    version="1.0.0",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Validation", "description": "Action validation endpoints"},
        {"name": "System", "description": "Health and metrics"},
    ],
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# Request logging
app.add_middleware(RequestLoggingMiddleware)


# Global exception handler - never expose stack traces
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return structured error response without stack trace."""
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal error occurred. Please try again later.",
            "error_type": type(exc).__name__,
        },
    )


app.include_router(router, prefix="")
