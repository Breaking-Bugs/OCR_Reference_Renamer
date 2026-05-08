import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

MODULE_DIR = BASE_DIR / "modules"

sys.path.insert(0, str(MODULE_DIR))

from pdf2image import convert_from_path

POPPLER_PATH = (
    BASE_DIR
    / "third_party"
    / "poppler"
    / "Library"
    / "bin"
)

PDF_PATH = BASE_DIR / "incoming_pdfs" / "test.pdf"

OUTPUT_DIR = BASE_DIR / "temp_images"

OUTPUT_DIR.mkdir(exist_ok=True)

pages = convert_from_path(
    PDF_PATH,
    dpi=300,
    first_page=1,
    last_page=1,
    poppler_path=str(POPPLER_PATH)
)

image_path = OUTPUT_DIR / "test_page.png"

pages[0].save(image_path, "PNG")

print("SUCCESS")
print(f"Saved image to: {image_path}")