class AppError(Exception):
    def __init__(self, status_code: int, code: str, message: str) -> None:
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(message)


class BadRequestError(AppError):
    def __init__(self, message: str = "Некорректный запрос") -> None:
        super().__init__(status_code=400, code="BAD_REQUEST", message=message)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Требуется авторизация") -> None:
        super().__init__(status_code=401, code="UNAUTHORIZED", message=message)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Недостаточно прав для выполнения действия") -> None:
        super().__init__(status_code=403, code="FORBIDDEN", message=message)


class NotFoundError(AppError):
    def __init__(self, message: str = "Ресурс не найден") -> None:
        super().__init__(status_code=404, code="NOT_FOUND", message=message)


class ConflictError(AppError):
    def __init__(self, message: str = "Конфликт данных") -> None:
        super().__init__(status_code=409, code="CONFLICT", message=message)