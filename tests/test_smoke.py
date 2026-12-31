"""Basic smoke tests to verify project setup."""

from src.db import RAW_DATA_DIR, PROCESSED_DATA_DIR


def test_data_directories_exist() -> None:
    """Ensure raw and processed data directories are present."""
    assert RAW_DATA_DIR.exists()
    assert PROCESSED_DATA_DIR.exists()
