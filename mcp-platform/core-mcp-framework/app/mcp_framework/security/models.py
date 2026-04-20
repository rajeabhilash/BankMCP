from dataclasses import dataclass, field


@dataclass(slots=True)
class AuthenticatedUser:
    user_id: str
    roles: list[str] = field(default_factory=list)
    agent_id: str | None = None
