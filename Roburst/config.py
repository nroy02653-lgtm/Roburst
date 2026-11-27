import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
DATA_RAW_DIR = DATA_DIR / "raw"
DATA_PROCESSED_DIR = DATA_DIR / "processed"
DATA_RESULTS_DIR = DATA_DIR / "results"

STATIC_DIR = BASE_DIR / "static"
PLOTS_DIR = STATIC_DIR / "plots"
TEMPLATES_DIR = BASE_DIR / "templates"

# Ensure runtime directories exist
for p in [DATA_RAW_DIR, DATA_PROCESSED_DIR, DATA_RESULTS_DIR, PLOTS_DIR]:
    p.mkdir(parents=True, exist_ok=True)

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "academic-robust-statistics-sensor-streams-2026")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    UPLOAD_FOLDER = str(DATA_RAW_DIR)
    DEFAULT_SEED = 42

    # Adcker Editorial Brutalist Visual Tokens
    COLOR_INK_BLACK = "#191919"
    COLOR_BONE_CANVAS = "#efedea"
    COLOR_STONE_VEIL = "#e3e1de"
