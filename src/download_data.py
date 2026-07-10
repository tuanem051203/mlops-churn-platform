"""Download the public IBM Telco Customer Churn CSV."""

import argparse
import shutil
from pathlib import Path
from urllib.request import urlopen

DATASET_URL = (
    "https://raw.githubusercontent.com/IBM/"
    "telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
)
DEFAULT_OUTPUT = Path("data/raw/telco_customer_churn.csv")


def download_dataset(output_path: Path, url: str = DATASET_URL) -> Path:
    """Download the dataset unless it already exists."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        print(f"Dataset already exists: {output_path}")
        return output_path

    temporary_path = output_path.with_suffix(".tmp")
    try:
        with urlopen(url, timeout=60) as response, temporary_path.open("wb") as file:
            shutil.copyfileobj(response, file)
        temporary_path.replace(output_path)
    finally:
        temporary_path.unlink(missing_ok=True)

    print(f"Downloaded dataset to: {output_path}")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    download_dataset(args.output)


if __name__ == "__main__":
    main()
