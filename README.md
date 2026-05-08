# OCR Reference Renamer

## Purpose

Processes scanned withholding tax refund PDFs.

Workflow:
1. Save PDFs into `incoming_pdfs`
2. Run `process_refunds.py`
3. PDFs are OCR processed automatically
4. PDFs renamed using ARCH reference
5. Files moved to `processed_upload`
6. Reference list and audit logs generated

---

## Requirements

- Python 3.11+
- No admin rights required
- No installations required

---

## Usage

python process_refunds.py

---

## Output

### Upload-ready PDFs
processed_upload/

### Failed PDFs
failed_pdfs/

### Reference lists
reference_lists/

### Audit logs
logs/