from collections.abc import Callable

from fastapi import Depends, Header, HTTPException, Request, status

from ..core.constants import AGENT_ID_HEADER
from ..domain.exceptions import AuthorizationError
from .models import AuthenticatedUser


def get_current_user(request: Request) -> AuthenticatedUser:
    user = getattr(request.state, "user", None)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthenticated request.")
    return user


def require_roles(*roles: str) -> Callable[[AuthenticatedUser], AuthenticatedUser]:
    def dependency(user: AuthenticatedUser = Depends(get_current_user)) -> AuthenticatedUser:
        if roles and not set(roles).intersection(user.roles):
            raise AuthorizationError("The caller does not have the required role.")
        return user

    return dependency


def require_agent_binding(
    request: Request,
    x_agent_id: str = Header(default="", alias=AGENT_ID_HEADER),
    user: AuthenticatedUser = Depends(get_current_user),
) -> AuthenticatedUser:
    expected_agent = request.app.state.settings.mcp_agent_id
    if x_agent_id != expected_agent:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Agent ID does not match backend binding.")
    if user.agent_id and user.agent_id != expected_agent:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="JWT agent_id does not match backend binding.")
    return user
