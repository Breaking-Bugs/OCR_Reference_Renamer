import sys
import re
import csv
import shutil
import hashlib
from pathlib import Path
from datetime import datetime

# =========================================================
# LOCAL MODULE LOADING
# =========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODULE_DIR = BASE_DIR / "modules"

sys.path.insert(0, str(MODULE_DIR))

# =========================================================
# IMPORTS
# =========================================================

import cv2
import numpy as np
import pytesseract

from pdf2image import convert_from_path

# =========================================================
# PATHS
# =========================================================

INCOMING_DIR = BASE_DIR / "incoming_pdfs"

PROCESSED_DIR = BASE_DIR / "processed_upload"

FAILED_DIR = BASE_DIR / "failed_pdfs"

LOG_DIR = BASE_DIR / "logs"

REFERENCE_DIR = BASE_DIR / "reference_lists"

POPPLER_PATH = (
    BASE_DIR
    / "third_party"
    / "poppler"
    / "Library"
    / "bin"
)

TESSERACT_PATH = (
    BASE_DIR
    / "third_party"
    / "tesseract"
    / "tesseract.exe"
)

pytesseract.pytesseract.tesseract_cmd = str(TESSERACT_PATH)

# =========================================================
# CONFIG
# =========================================================

REFERENCE_REGEX = r'ARCH\d{11}'

TESSERACT_CONFIG = r'--oem 1 --psm 6'

NOW = datetime.now()

TODAY = NOW.strftime("%Y-%m-%d")

TIMESTAMP = NOW.strftime("%Y-%m-%d %H:%M:%S")

TIMESTAMP_FILE = NOW.strftime("%Y-%m-%d_%H-%M-%S")

AUDIT_FILE = (
    LOG_DIR
    / f"audit_{TIMESTAMP_FILE}.csv"
)

REFERENCE_FILE = (
    REFERENCE_DIR
    / f"references_{TIMESTAMP_FILE}.txt"
)

# =========================================================
# COUNTERS
# =========================================================

success_count = 0

failure_count = 0

duplicate_count = 0

# =========================================================
# HELPERS
# =========================================================

def calculate_sha256(filepath):

    sha256 = hashlib.sha256()

    with open(filepath, "rb") as f:

        for chunk in iter(lambda: f.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def preprocess_image(image):

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    gray = cv2.GaussianBlur(
        gray,
        (3, 3),
        0
    )

    _, thresh = cv2.threshold(
        gray,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    return thresh


def extract_reference(pdf_path):

    pages = convert_from_path(
        pdf_path,
        dpi=300,
        first_page=1,
        last_page=1,
        poppler_path=str(POPPLER_PATH)
    )

    image = np.array(pages[0])

    image = cv2.cvtColor(
        image,
        cv2.COLOR_RGB2BGR
    )

    processed = preprocess_image(image)

    text = pytesseract.image_to_string(
        processed,
        config=TESSERACT_CONFIG
    )

    matches = re.findall(
        REFERENCE_REGEX,
        text
    )

    matches = list(set(matches))

    if len(matches) == 1:
        return matches[0]

    return None


def generate_output_path(reference):

    counter = 2

    while True:

        filename = f"{reference}_{counter}.pdf"

        output_path = PROCESSED_DIR / filename

        if not output_path.exists():
            return output_path

        counter += 1


# =========================================================
# START
# =========================================================

print("\n" + "=" * 60)
print("OCR REFERENCE RENAMER")
print("=" * 60)

print(f"\nIncoming folder:")
print(INCOMING_DIR)

pdf_files = list(INCOMING_DIR.glob("*.pdf"))

print(f"\nFound {len(pdf_files)} PDF files\n")

# =========================================================
# PROCESSING
# =========================================================

audit_rows = []

references = []

processed_references = set()

for pdf_file in pdf_files:

    print("-" * 60)
    print(f"Processing: {pdf_file.name}")

    try:

        reference = extract_reference(pdf_file)

        if not reference:

            failed_path = FAILED_DIR / pdf_file.name

            shutil.move(
                str(pdf_file),
                str(failed_path)
            )

            audit_rows.append([
                TIMESTAMP,
                pdf_file.name,
                "",
                "",
                "REFERENCE_NOT_FOUND",
                ""
            ])

            failure_count += 1

            print("FAILED: Reference not found")

            continue

        # =================================================
        # DUPLICATE CHECK
        # =================================================

        if reference in processed_references:

            failed_path = FAILED_DIR / pdf_file.name

            shutil.move(
                str(pdf_file),
                str(failed_path)
            )

            audit_rows.append([
                TIMESTAMP,
                pdf_file.name,
                reference,
                "",
                "DUPLICATE_REFERENCE",
                ""
            ])

            duplicate_count += 1

            print(f"FAILED: Duplicate reference {reference}")

            continue

        processed_references.add(reference)

        # =================================================
        # MOVE FILE
        # =================================================

        output_path = generate_output_path(reference)

        shutil.move(
            str(pdf_file),
            str(output_path)
        )

        sha256 = calculate_sha256(output_path)

        references.append(reference)

        audit_rows.append([
            TIMESTAMP,
            pdf_file.name,
            reference,
            output_path.name,
            "SUCCESS",
            sha256
        ])

        success_count += 1

        print(f"SUCCESS: {reference}")

    except Exception as e:

        failed_path = FAILED_DIR / pdf_file.name

        try:

            shutil.move(
                str(pdf_file),
                str(failed_path)
            )

        except:
            pass

        audit_rows.append([
            TIMESTAMP,
            pdf_file.name,
            "",
            "",
            f"ERROR: {str(e)}",
            ""
        ])

        failure_count += 1

        print(f"ERROR: {e}")

# =========================================================
# WRITE REFERENCE LIST
# =========================================================

with open(
    REFERENCE_FILE,
    "w",
    encoding="utf-8"
) as f:

    for ref in references:
        f.write(ref + "\n")

# =========================================================
# WRITE AUDIT CSV
# =========================================================

with open(
    AUDIT_FILE,
    "w",
    newline="",
    encoding="utf-8"
) as csvfile:

    writer = csv.writer(csvfile)

    writer.writerow([
        "timestamp",
        "original_file",
        "reference",
        "new_filename",
        "status",
        "sha256"
    ])

    writer.writerows(audit_rows)

# =========================================================
# SUMMARY
# =========================================================

print("\n" + "=" * 60)
print("PROCESSING COMPLETE")
print("=" * 60)

print(f"\nSuccessful: {success_count}")

print(f"Failed: {failure_count}")

print(f"Duplicates: {duplicate_count}")

print(f"\nReference list:")
print(REFERENCE_FILE)

print(f"\nAudit log:")
print(AUDIT_FILE)

print("\nDone.\n")