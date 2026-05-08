import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

MODULE_DIR = BASE_DIR / "modules"

sys.path.insert(0, str(MODULE_DIR))

import pytesseract

TESSERACT_PATH = (
    BASE_DIR
    / "third_party"
    / "tesseract"
    / "tesseract.exe"
)

pytesseract.pytesseract.tesseract_cmd = str(TESSERACT_PATH)

print("SUCCESS")
print("Tesseract path:")
print(TESSERACT_PATH)