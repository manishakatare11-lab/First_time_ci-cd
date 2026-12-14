from pathlib import Path
import logging

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def get_logger(name="automation"):
    log_dir = PROJECT_ROOT / "Reports" / "Logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "automation.log"

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    # Avoid duplicate handlers when called from multiple Page Objects/tests.
    if not any(
        isinstance(handler, logging.FileHandler)
        and Path(handler.baseFilename) == log_file.resolve()
        for handler in logger.handlers
    ):
        handler = logging.FileHandler(log_file, encoding="utf-8")
        handler.setFormatter(logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        ))
        logger.addHandler(handler)

    return logger
