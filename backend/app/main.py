from app.api.genie import router as genie_router
from app.api.commerce import router as commerce_router
from app.api.catalog import router as catalog_router
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.database import engine

from app.api.auth import router as auth_router
from app.api.evaluation import router as eval_router

from app.mcp.server import mcp
from app.mcp.auth import MCPAuthMiddleware

import app.mcp.tools


mcp_app = mcp.streamable_http_app()


@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Starting Twiggy Genie...")

    async with mcp.session_manager.run():

        print("MCP session manager started.")
        yield

    print("Twiggy Genie stopped.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Intelligent, safety-first AI food commerce platform."
    ),
    lifespan=lifespan
)


@app.get("/")
def root():

    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to Twiggy Genie",
        "documentation": "/docs",
        "mcp_endpoint": "/mcp",
        "mcp_tools": 8
    }


@app.get("/health")
def health_check():

    try:

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
            "version": settings.APP_VERSION
        }

    except SQLAlchemyError:

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


app.include_router(auth_router)
app.include_router(eval_router)

app.add_middleware(MCPAuthMiddleware)

app.include_router(catalog_router)

app.include_router(commerce_router)

app.include_router(genie_router)

app.mount("/", mcp_app)
