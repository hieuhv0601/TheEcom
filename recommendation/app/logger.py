# app/logger.py

import logging
import logging.config
import yaml
import os
import uuid
from logging.handlers import RotatingFileHandler
from contextvars import ContextVar

# ContextVar để giữ trace_id theo từng request
trace_id_ctx = ContextVar("trace_id", default=None)

# Global logger cache
_LOGGER_CACHE = {}

def load_log_config(config_path: str = "app/log_config.yaml"):
    """Load cấu hình logging từ YAML."""
    if not os.path.exists("logs"):
        os.makedirs("logs", exist_ok=True)

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)
    return config

class ContextualFormatter(logging.Formatter):
    """Formatter tự động chèn trace_id vào log."""

    def format(self, record):
        trace_id = trace_id_ctx.get()
        if trace_id:
            record.trace_id = trace_id
        else:
            record.trace_id = "-"
        return super().format(record)

def get_logger(name: str = "app", level: str = "DEBUG"):
    """Lấy logger theo tên, tự động setup nếu chưa có."""

    if name in _LOGGER_CACHE:
        return _LOGGER_CACHE[name]

    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), "DEBUG"))

    if not logger.handlers:
        console_handler = logging.StreamHandler()
        formatter = ContextualFormatter(
            fmt="%(asctime)s | %(trace_id)s | %(name)s | %(levelname)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        console_handler.setFormatter(formatter)

        file_handler = RotatingFileHandler(
            "logs/server.log",
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8"
        )
        file_handler.setFormatter(formatter)

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

    _LOGGER_CACHE[name] = logger
    return logger

def set_trace_id(trace_id=None):
    """Gán trace_id cho context hiện tại."""
    if trace_id is None:
        trace_id = str(uuid.uuid4())
    trace_id_ctx.set(trace_id)
