class AppError(Exception):
    def __init__(self, status_code: int, code: str, message: str) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(message)


class BadRequestError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(status_code=400, code="BAD_REQUEST", message=message)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Требуется аутентификация") -> None:
        super().__init__(status_code=401, code="UNAUTHORIZED", message=message)


class NotFoundError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(status_code=404, code="NOT_FOUND", message=message)


class ConflictError(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(
            status_code=409,
            code="BUSINESS_RULE_CONFLICT",
            message=message,
        )