import logging
import sys

from config.settings import settings


def get_logger(name: str) -> logging.Logger:
    settings.ensure_dirs()
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # already configured, avoid duplicate handlers

    logger.setLevel(logging.INFO)

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(logging.Formatter("%(levelname)s  %(name)s  %(message)s"))
    logger.addHandler(console)

    file_handler = logging.FileHandler(settings.logs_dir / "build.log")
    file_handler.setFormatter(logging.Formatter("%(asctime)s  %(levelname)s  %(name)s  %(message)s"))
    logger.addHandler(file_handler)

    return logger
