class MCPError(Exception):
    status_code = 500
    error_code = "mcp_error"

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class AuthenticationError(MCPError):
    status_code = 401
    error_code = "authentication_failed"


class AuthorizationError(MCPError):
    status_code = 403
    error_code = "forbidden"


class ValidationError(MCPError):
    status_code = 422
    error_code = "validation_error"


class NotFoundError(MCPError):
    status_code = 404
    error_code = "not_found"
