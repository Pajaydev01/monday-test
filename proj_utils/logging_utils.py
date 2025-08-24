import logging
from pathlib import Path

def get_logger(file_path: str, level: int = logging.INFO) -> logging.Logger:
    """
    Return a logger that writes to both console and a log file under `logs/`
    mirroring the caller's path relative to the project root.

    Example:
        file_path = tests/test_client_integration.py
        -> logs/tests/test_client_integration.log
    """
    file_path = Path(file_path).resolve()
    # project root assumed as parent of the top-level folders (tests/, src/, utils/, etc.)
    project_root = file_path.parents[1]

    relative_path = file_path.relative_to(project_root)  # e.g. tests/test_client_integration.py
    logs_dir = project_root / "logs" / relative_path.parent
    logs_dir.mkdir(parents=True, exist_ok=True)

    log_file = logs_dir / f"{relative_path.stem}.log"

    # Use a unique logger name per file to avoid cross-talk
    logger = logging.getLogger(str(relative_path))
    logger.setLevel(level)

    # Prevent duplicate handlers if this function is called multiple times
    if not logger.handlers:
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(level)
        logger.addHandler(ch)

        # File handler
        fh = logging.FileHandler(log_file, mode="a")
        fh.setLevel(level)
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        fh.setFormatter(formatter)
        logger.addHandler(fh)

        # Optional: do not propagate to root to avoid double logs
        logger.propagate = False

    return logger
