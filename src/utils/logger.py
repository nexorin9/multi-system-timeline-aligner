"""Logging system for multi-system-timeline-aligner."""

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logger(
    name: str = "timeline_aligner",
    log_file: Optional[str] = None,
    level: int = logging.INFO,
    verbose: bool = False
) -> logging.Logger:
    """Set up logger with file and console output.

    Args:
        name: Logger name
        log_file: Path to log file. If None, only console output is used.
        level: Logging level (default: INFO)
        verbose: If True, set level to DEBUG

    Returns:
        Configured logger instance
    """
    if verbose:
        level = logging.DEBUG

    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Avoid duplicate handlers
    if logger.handlers:
        return logger

    # Formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler (if log_file is specified)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def log_inconsistency(
    logger: logging.Logger,
    inconsistency_type: str,
    patient_id: str,
    admission_id: str,
    description: str,
    details: Optional[dict] = None
) -> None:
    """Log an inconsistency detection result.

    Args:
        logger: Logger instance
        inconsistency_type: Type of inconsistency (time_order, quantity, amount)
        patient_id: Patient ID
        admission_id: Admission ID
        description: Description of the inconsistency
        details: Additional details dict
    """
    msg = f"[{inconsistency_type}] Patient={patient_id}, Admission={admission_id}: {description}"
    if details:
        msg += f" | Details: {details}"
    logger.warning(msg)


# Default logger instance
_default_logger: Optional[logging.Logger] = None


def get_default_logger() -> logging.Logger:
    """Get or create default logger instance."""
    global _default_logger
    if _default_logger is None:
        _default_logger = setup_logger()
    return _default_logger