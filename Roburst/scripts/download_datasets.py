"""
Dataset download and extraction helper for full UCI Air Quality and Intel Lab datasets.
"""
import sys
from pathlib import Path
import urllib.request
import zipfile
import gzip
import shutil

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

UCI_URL = "https://archive.ics.uci.edu/static/public/360/air+quality.zip"
INTEL_URL = "http://db.csail.mit.edu/labdata/data.txt.gz"


def download_uci():
    dest_zip = RAW_DIR / "air_quality.zip"
    print(f"Downloading UCI Air Quality from {UCI_URL}...")
    try:
        urllib.request.urlretrieve(UCI_URL, dest_zip)
        with zipfile.ZipFile(dest_zip, 'r') as zip_ref:
            # Extract AirQualityUCI.csv
            for file in zip_ref.namelist():
                if file.endswith(".csv"):
                    zip_ref.extract(file, RAW_DIR)
                    extracted = RAW_DIR / file
                    target = RAW_DIR / "uci_air_quality.csv"
                    shutil.move(extracted, target)
                    print(f"Extracted UCI Air Quality to {target}")
        dest_zip.unlink(missing_ok=True)
    except Exception as e:
        print(f"Failed to download UCI Air Quality: {e}")
        print("Please download manually from https://archive.ics.uci.edu/dataset/360/air+quality")


def download_intel():
    dest_gz = RAW_DIR / "data.txt.gz"
    print(f"Downloading Intel Lab data from {INTEL_URL}...")
    try:
        urllib.request.urlretrieve(INTEL_URL, dest_gz)
        target = RAW_DIR / "intel_lab_data.txt"
        with gzip.open(dest_gz, 'rb') as f_in:
            with open(target, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        print(f"Extracted Intel Lab data to {target}")
        dest_gz.unlink(missing_ok=True)
    except Exception as e:
        print(f"Failed to download Intel Lab data: {e}")
        print("Please download manually from http://db.csail.mit.edu/labdata/labdata.html")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "uci":
        download_uci()
    elif len(sys.argv) > 1 and sys.argv[1] == "intel":
        download_intel()
    else:
        download_uci()
        download_intel()
