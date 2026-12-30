from pathlib import Path

# directories
BASE_DIR = Path(__file__).resolve().parent
PARENT_DIR = Path(__file__).resolve().parents[1]
LOG_FILE = PARENT_DIR / "bot_log.txt"
IMAGES_PATH = BASE_DIR / 'IMAGES'
RESULTS_PATH = PARENT_DIR / 'GDA_OPS_RESULTS'

# worksheet deatils
SPREADSHEET_ID = '1_of8GVSOMuHlVFxrc4_P5kKljZSS3Oaz7tgfrBA8D3Y' 
WORKSHEET_GID = '1900833982'
BIG_DICT_AREA = "A5:B6"
SAMLL_DICT_AREA = "A7:B21"