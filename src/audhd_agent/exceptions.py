class AuDHDAgentError(Exception):
    """Base exception for all agent errors."""


class NotFoundError(AuDHDAgentError):
    def __init__(self, resource: str, resource_id: str) -> None:
        self.resource = resource
        self.resource_id = resource_id
        super().__init__(f"{resource} '{resource_id}' not found")


class DuplicateError(AuDHDAgentError):
    """Raised when a uniqueness constraint is violated."""


class ValidationError(AuDHDAgentError):
    """Raised when input data fails validation before persistence."""
