from pathlib import Path

# directories
BASE_DIR = Path(__file__).resolve().parent
PARENT_DIR = Path(__file__).resolve().parents[1]
LOG_FILE = PARENT_DIR / "bot_log.txt"
IMAGES_PATH = BASE_DIR / 'IMAGES'
RESULTS_PATH = PARENT_DIR / 'GDA_OPS_RESULTS'