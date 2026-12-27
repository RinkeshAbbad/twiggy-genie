from uuid import UUID
from contextlib import contextmanager

import jwt

from app.core.database import SessionLocal
from app.core.security import decode_access_token
from app.models.user import User


class MCPAuthError(PermissionError):
    pass


def authenticate_token(token: str):

    if not token:
        raise MCPAuthError("Authentication required")

    try:
        return UUID(decode_access_token(token))

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise MCPAuthError("Invalid or expired token")


@contextmanager
def authenticated_session(token: str):

    user_id = authenticate_token(token)

    with SessionLocal() as db:

        user = db.get(User, user_id)

        if user is None:
            raise MCPAuthError("User not found")

        if not user.onboarding_completed:
            raise MCPAuthError(
                "Complete onboarding before using MCP tools"
            )

        yield db, user


from starlette.responses import JSONResponse


class MCPAuthMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")

        if path == "/mcp" or path.startswith("/mcp/"):

            headers = dict(scope.get("headers", []))

            authorization = headers.get(
                b"authorization", b""
            ).decode("latin-1")

            scheme, _, token = authorization.partition(" ")

            try:

                if scheme.lower() != "bearer":
                    raise MCPAuthError("Bearer token required")

                with authenticated_session(token):
                    pass

            except MCPAuthError:

                response = JSONResponse(
                    status_code=401,
                    content={
                        "error": "Unauthorized",
                        "message": "Valid bearer token required"
                    },
                    headers={
                        "WWW-Authenticate": "Bearer"
                    }
                )

                await response(scope, receive, send)
                return

        await self.app(scope, receive, send)
