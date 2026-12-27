"""Same-origin ASGI entry point. Run one process for in-memory conversations."""
import os
from pathlib import Path

import uvicorn
from starlette.responses import FileResponse
from starlette.staticfiles import StaticFiles

port = int(os.getenv("PORT", "10000"))
os.environ["MCP_URL"] = f"http://127.0.0.1:{port}/mcp"
url = os.environ["DATABASE_URL"]
if url.startswith(("postgres://", "postgresql://")):
    os.environ["DATABASE_URL"] = "postgresql+psycopg://" + url.split("://", 1)[1]

from app.core.database import Base, engine
from app.models import catalog, user, cart, order
from app.mcp.server import mcp
from mcp.server.transport_security import TransportSecuritySettings

# Allow the public Render host alongside the agent's internal loopback requests.
host = os.getenv("RENDER_EXTERNAL_HOSTNAME") or os.getenv("PUBLIC_HOST")
if host:
    mcp.settings.transport_security = TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=[host, host + ":443", "127.0.0.1:*", "localhost:*"],
        allowed_origins=["https://" + host, "http://127.0.0.1:*", "http://localhost:*"],
    )

from app.main import app as api
from scripts.seed_catalog import seed

dist = Path(__file__).resolve().parents[1] / "frontend/dist"
static = StaticFiles(directory=dist)

async def application(scope, receive, send):
    path = scope.get("path", "/")
    first = path.split("/")[1] if "/" in path else ""
    if scope["type"] != "http" or first in {
        "api", "mcp", "health", "docs", "openapi.json", "redoc"
    }:
        await api(scope, receive, send)
    elif first in {"assets", "images"} or "." in path:
        await static(scope, receive, send)
    else:
        await FileResponse(dist / "index.html")(scope, receive, send)

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    seed()
    uvicorn.run(application, host="0.0.0.0", port=port, workers=1)
