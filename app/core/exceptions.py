"""Domain errors raised by the service layer.

They carry an HTTP status code but know nothing about FastAPI, so the business
logic can be tested (and reused) without the web framework. The handlers in
`app/core/handlers.py` turn them into JSON responses.
"""
from typing import Any, Optional


class DomainError(Exception):
    status_code = 400
    error = "domain_error"

    def __init__(self, message: str, details: Optional[Any] = None):
        super().__init__(message)
        self.message = message
        self.details = details


class NotFoundError(DomainError):
    """The requested resource (or a resource referenced in the body) does not exist."""

    status_code = 404
    error = "not_found"


class ConflictError(DomainError):
    """The request is valid but conflicts with the current state of the data."""

    status_code = 409
    error = "conflict"


class BusinessRuleError(DomainError):
    """The request is well-formed but breaks a domain rule."""

    status_code = 422
    error = "business_rule_violation"
