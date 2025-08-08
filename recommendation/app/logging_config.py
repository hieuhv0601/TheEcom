# app/logging_config.py

import logging
import logging.config
import yaml
import os
from logging.handlers import RotatingFileHandler

def setup_logger(name: str = "search_logic", config_path: str = "app/log_config.yaml"):
    """Setup logger chuẩn từ file YAML + tự động rotate log."""

    # Đảm bảo thư mục logs tồn tại
    os.makedirs("logs", exist_ok=True)

    # Load cấu hình YAML cơ bản
    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Setup console handler
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter(
        fmt="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(console_formatter)

    # Setup rotating file handler
    file_handler = RotatingFileHandler(
        "logs/server.log", 
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,              # Giữ tối đa 5 file backup
        encoding="utf-8"
    )
    file_formatter = logging.Formatter(
        fmt="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(file_formatter)

    # Add handlers vào logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
