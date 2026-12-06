from contextvars import ContextVar
import logging
from pathlib import Path
import time
from typing import Any

from sqlalchemy import event
from sqlalchemy.engine import Engine

from app.config import settings

_query_counter: ContextVar[int | None] = ContextVar("query_counter", default=None)
_slow_queries_history: list[dict[str, Any]] = []


def _setup_slow_query_logger() -> logging.Logger:
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    logger = logging.getLogger("slow_queries")
    logger.setLevel(logging.WARNING)
    logger.handlers.clear()

    handler = logging.FileHandler(log_dir / "slow_queries.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)
    return logger


slow_logger = _setup_slow_query_logger()


def start_query_counting():
    return _query_counter.set(0)


def get_query_count() -> int:
    val = _query_counter.get()
    return val if val is not None else 0


def reset_query_counting(token) -> None:
    _query_counter.reset(token)


def get_slow_queries() -> list[dict[str, Any]]:
    return list(_slow_queries_history[-50:])


def register_engine_profiler(engine: Engine) -> None:
    @event.listens_for(engine, "before_cursor_execute")
    def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        conn.info.setdefault("query_start_time", []).append(time.perf_counter())
        current = _query_counter.get()
        if current is not None:
            _query_counter.set(current + 1)

    @event.listens_for(engine, "after_cursor_execute")
    def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        start_times = conn.info.get("query_start_time")
        if not start_times:
            return
        duration_ms = (time.perf_counter() - start_times.pop()) * 1000.0
        clean_sql = " ".join(statement.split())

        if duration_ms >= settings.slow_query_threshold_ms:
            entry = {
                "duration_ms": round(duration_ms, 3),
                "threshold_ms": settings.slow_query_threshold_ms,
                "sql": clean_sql[:300],
            }
            _slow_queries_history.append(entry)
            slow_logger.warning(
                "SLOW QUERY (%.3f ms >= %.1f ms): %s",
                duration_ms,
                settings.slow_query_threshold_ms,
                clean_sql,
            )