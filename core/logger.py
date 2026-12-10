"""
=========================================
JARVIS v10
Logger Module
=========================================
"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from datetime import datetime


# ---------------------------------------
# Paths
# ---------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = ROOT_DIR / "logs"

LOG_DIR.mkdir(
    parents=True,
    exist_ok=True
)

LOG_FILE = LOG_DIR / "jarvis.log"


# ---------------------------------------
# Logger
# ---------------------------------------

logger = logging.getLogger("Jarvis")

logger.setLevel(logging.DEBUG)

logger.propagate = False


# ---------------------------------------
# Formatter
# ---------------------------------------

formatter = logging.Formatter(

    "[%(asctime)s]"

    " [%(levelname)s]"

    " %(message)s",

    datefmt="%d-%m-%Y %H:%M:%S"

)


# ---------------------------------------
# File Handler
# ---------------------------------------

file_handler = RotatingFileHandler(

    LOG_FILE,

    maxBytes=5 * 1024 * 1024,

    backupCount=5,

    encoding="utf-8"

)

file_handler.setFormatter(formatter)


# ---------------------------------------
# Console Handler
# ---------------------------------------

console_handler = logging.StreamHandler()

console_handler.setFormatter(formatter)


# ---------------------------------------
# Prevent Duplicate Handlers
# ---------------------------------------

if not logger.handlers:

    logger.addHandler(file_handler)

    logger.addHandler(console_handler)


# ---------------------------------------
# Helper Functions
# ---------------------------------------

def info(message: str):

    logger.info(message)


def warning(message: str):

    logger.warning(message)


def error(message: str):

    logger.error(message)


def critical(message: str):

    logger.critical(message)


def debug(message: str):

    logger.debug(message)


def startup():

    logger.info(

        "=" * 60

    )

    logger.info(

        "JARVIS STARTED"

    )

    logger.info(

        f"TIME : {datetime.now()}"

    )


def shutdown():

    logger.info(

        "JARVIS SHUTDOWN"

    )

    logger.info(

        "=" * 60

    )


# ---------------------------------------
# Testing
# ---------------------------------------

if __name__ == "__main__":

    startup()

    info("System Online")

    debug("Debug Message")

    warning("Warning Example")

    error("Example Error")

    critical("Critical Example")

    shutdown()