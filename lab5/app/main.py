from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.config import settings
from app.database import Base, engine
from app.exceptions import AppError
from app.logging_setup import setup_logging
from app.routers.users import router as users_router

logger = setup_logging(settings.log_level)


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    logger.info("Database initialized with url=%s", settings.database_url)
    yield


app = FastAPI(
    title=settings.app_name,
    description="Лабораторная работа №4: слоистая архитектура (Handler / Service / Repository), DI, конфигурация через env и БД SQLite/SQLAlchemy",
    version=settings.app_version,
    lifespan=lifespan,
)


def error_response(
    status_code: int,
    code: str,
    message: str,
    details: list[dict] | None = None,
) -> JSONResponse:
    content: dict = {
        "error": {
            "code": code,
            "message": message,
        }
    }
    if details is not None:
        content["error"]["details"] = details
    return JSONResponse(status_code=status_code, content=content)


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    logger.warning(
        "App error (%s / %s) on %s %s: %s",
        exc.status_code,
        exc.code,
        request.method,
        request.url.path,
        exc.message,
    )
    return error_response(
        status_code=exc.status_code,
        code=exc.code,
        message=exc.message,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    formatted_details = []
    for err in exc.errors():
        field_path = " -> ".join(str(part) for part in err.get("loc", []))
        formatted_details.append(
            {
                "field": field_path,
                "message": err.get("msg", "Invalid value"),
                "type": err.get("type", "validation_error"),
            }
        )

    logger.warning(
        "Validation error on %s %s: %s",
        request.method,
        request.url.path,
        formatted_details,
    )
    return error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        code="VALIDATION_ERROR",
        message="Переданы некорректные данные в запросе",
        details=formatted_details,
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception(
        "Unhandled 500 error on %s %s",
        request.method,
        request.url.path,
    )
    return error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        code="INTERNAL_SERVER_ERROR",
        message="Внутренняя ошибка сервера. Инцидент записан в лог",
    )


app.include_router(users_router)


@app.get("/debug/error-500")
def trigger_500_error() -> None:
    raise RuntimeError("Тестовая внутренняя ошибка сервера (500)")