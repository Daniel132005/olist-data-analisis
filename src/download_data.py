"""Download the Olist E-Commerce dataset from Kaggle into data/raw/."""

import shutil
from pathlib import Path
import kagglehub

from src.db import RAW_DATA_DIR


DATASET_SLUG = "olistbr/brazilian-ecommerce"


def download_olist_dataset(target_dir: Path = RAW_DATA_DIR) -> list[Path]:
    """Download Olist CSV files via kagglehub and copy them to data/raw/."""
    target_dir.mkdir(parents=True, exist_ok=True)
    cached_path = Path(kagglehub.dataset_download(DATASET_SLUG))

    copied_files: list[Path] = []
    for csv_file in sorted(cached_path.glob("*.csv")):
        destination = target_dir / csv_file.name
        shutil.copy2(csv_file, destination)
        copied_files.append(destination)

    return copied_files


if __name__ == "__main__":
    files = download_olist_dataset()
    print(f"Downloaded {len(files)} CSV files to {RAW_DATA_DIR}:")
    for path in files:
        print(f" - {path.name}")
