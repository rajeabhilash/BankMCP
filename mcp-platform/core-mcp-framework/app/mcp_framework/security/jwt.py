from jose import JWTError, jwt

from ..core.config import Settings
from ..core.constants import ROLES_CLAIM, USER_ID_CLAIM
from ..domain.exceptions import AuthenticationError
from .models import AuthenticatedUser


class JWTService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def decode_token(self, token: str) -> AuthenticatedUser:
        try:
            payload = jwt.decode(
                token,
                self._settings.jwt_secret_key,
                algorithms=[self._settings.jwt_algorithm],
                audience=self._settings.jwt_audience,
                issuer=self._settings.jwt_issuer,
            )
        except JWTError as exc:
            raise AuthenticationError("Invalid or expired JWT token.") from exc

        user_id = payload.get(USER_ID_CLAIM)
        if not user_id:
            raise AuthenticationError("JWT token is missing subject claim.")

        roles = payload.get(ROLES_CLAIM, [])
        if not isinstance(roles, list):
            raise AuthenticationError("JWT roles claim must be a list.")

        return AuthenticatedUser(
            user_id=user_id,
            roles=roles,
            agent_id=payload.get("agent_id"),
        )
