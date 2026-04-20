"""Utility functions for the robot."""

import shutil
from pathlib import Path

from libraries.config import CONFIG
from libraries.logging_file import logger


def setup_output_directory() -> None:
    """
    Setup output directory for the robot.

    Creates output directory and removes existing one if present.
    """
    output_dir = Path(CONFIG.DIRECTORIES.OUTPUT)
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"Output directory setup: {output_dir}")
