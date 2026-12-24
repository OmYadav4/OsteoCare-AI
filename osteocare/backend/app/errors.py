class ApiError(Exception):
    """Raised by validation/services/auth. The web layer turns it into a JSON error response.
    `code` is an optional machine-readable reason (e.g. 'auth_required') the frontend can act on."""
    def __init__(self, status, message, errors=None, code=None):
        super().__init__(message)
        self.status, self.message, self.errors, self.code = status, message, errors or {}, code
