"""Python Logger package."""

import logging
import os
import sys
from typing import Any

from loguru import logger


def setup_logger(debug_mode: bool = False) -> Any:  # noqa: ANN401
    """Configure Loguru logger.

    Args:
        debug_mode: Enables debug logging if True.
    """
    # Remove default logger handler
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)

    def format_callable(record: dict[str, str]) -> str:
        format_separator = " | "
        format_fields = {
            "time": "<green>{time:YYYY-MM-DD HH:mm:SS.SSS zz}</green>",
            "level": "<level>{level: <8}</level>",
            "location": "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan>",
            "message": "<level>{message}</level>",
            "exception": "{exception}",
            "extra": "extra: {extra}",
            "ending_required_when_format_is_a_callable": "\n",
        }
        if not record["extra"]:
            del format_fields["extra"]
        if not record["exception"]:
            del format_fields["exception"]
        return format_separator.join(format_fields.values())

    # Loguru sink configuration
    sink_kwargs = {
        "format": format_callable,
        "level": logging.DEBUG if debug_mode else logging.INFO,
    }
    logger.remove(0)  # Remove default logger
    if sys.stdout.isatty() or os.getenv("PYCHARM_HOSTED"):
        # Pretty logging for console
        logger.add(sys.stdout, **sink_kwargs)
        logger.info("Setup logger for console environment with pretty messages.")
    else:
        # JSON logging for non-console
        sink_kwargs["serialize"] = True  # Log in JSON format
        logger.add(sys.stdout, **sink_kwargs)
        logger.info("Setup logger for non-console environment in JSON format.")

    # Intercept standard logging
    class InterceptHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            try:
                level = logger.level(record.levelname).name
            except ValueError:
                level = record.levelno

            frame, depth = logging.currentframe(), 2
            while frame.f_back and frame.f_code.co_filename == logging.__file__:
                frame = frame.f_back
                depth += 1

            logger.opt(depth=depth, exception=record.exc_info).log(
                level,
                record.getMessage(),
            )

    logging.basicConfig(handlers=[InterceptHandler()], level=logging.INFO)

    # Redirect standard loggers
    loggers = (
        "uvicorn",
        "uvicorn.access",
        "uvicorn.error",
        "fastapi",
        "asyncio",
        "starlette",
        "httpx",
        "httpcore",
    )
    for logger_name in loggers:
        logging_logger = logging.getLogger(logger_name)
        logging_logger.handlers = []
        logging_logger.propagate = True

    # Set httpx and httpcore log levels to WARNING to reduce noise
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)

    return logger
