import logging
import os
import sys
from logging.handlers import RotatingFileHandler

from app.config import LOG_LEVEL, LOG_FILE

# ─── Ensure log directory exists ────────────────────────────────────────────
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

# ─── ANSI color codes for console ───────────────────────────────────────────
COLORS = {
    "DEBUG":    "\033[36m",   # cyan
    "INFO":     "\033[32m",   # green
    "WARNING":  "\033[33m",   # yellow
    "ERROR":    "\033[31m",   # red
    "CRITICAL": "\033[35m",   # magenta
    "RESET":    "\033[0m",
}


class ColorFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        color  = COLORS.get(record.levelname, COLORS["RESET"])
        reset  = COLORS["RESET"]
        record.levelname = f"{color}{record.levelname:8}{reset}"
        return super().format(record)


def get_logger(name: str = "assistant") -> logging.Logger:
    logger = logging.getLogger(name)

    if logger.handlers:          # already configured
        return logger

    logger.setLevel(getattr(logging, LOG_LEVEL.upper(), logging.INFO))

    # ── Console handler (colored) ────────────────────────────────────────────
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(ColorFormatter(
        fmt="%(asctime)s  %(levelname)s  %(name)s — %(message)s",
        datefmt="%H:%M:%S",
    ))

    # ── Rotating File handler (max 5MB, keep 3 backups) ──────────────────────
    file_h = RotatingFileHandler(
        LOG_FILE, encoding="utf-8",
        maxBytes=5 * 1024 * 1024,   # 5 MB
        backupCount=3
    )
    file_h.setFormatter(logging.Formatter(
        fmt="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    ))

    logger.addHandler(console)
    logger.addHandler(file_h)
    return logger
