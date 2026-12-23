from contextlib import contextmanager
import time

import jwt

from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.middleware.auth_context import get_access_token

from app.config import settings
from app.database import SessionLocal
from app.models.user import User
from app.security.jwt import decode_access_token


class TwiggyTokenVerifier(TokenVerifier):

    async def verify_token(
        self,
        token: str
    ) -> AccessToken | None:

        try:
            user_id = decode_access_token(token)

            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM],
                options={
                    "require": ["sub", "iat", "exp"]
                }
            )

            expires_at = int(payload["exp"])

            if expires_at <= time.time():
                return None

            with SessionLocal() as db:

                user = db.get(User, user_id)

                if user is None:
                    return None

            return AccessToken(
                token=token,
                client_id=user_id,
                subject=user_id,
                scopes=["commerce"],
                expires_at=expires_at
            )

        except (jwt.InvalidTokenError, ValueError, TypeError):
            return None


@contextmanager
def authenticated_user_session():

    access_token = get_access_token()

    if access_token is None:
        raise PermissionError(
            "Authentication required."
        )

    if (
        access_token.expires_at is None
        or access_token.expires_at <= time.time()
    ):
        raise PermissionError(
            "Authentication token expired."
        )

    user_id = access_token.subject

    if not user_id:
        raise PermissionError(
            "Invalid authenticated user."
        )

    with SessionLocal() as db:

        user = db.get(User, user_id)

        if user is None:
            raise PermissionError(
                "Authenticated user not found."
            )

        yield db, user