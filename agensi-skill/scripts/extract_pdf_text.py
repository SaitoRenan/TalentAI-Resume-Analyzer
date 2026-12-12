#!/usr/bin/env python3
"""Extract selectable text from a PDF. Requires PyMuPDF (fitz)."""
import sys


def main():
    if len(sys.argv) != 2:
        print("Usage: python extract_pdf_text.py path/to/resume.pdf", file=sys.stderr)
        return 2
    try:
        import fitz
    except ImportError:
        print("PyMuPDF is not installed. Ask the user to paste resume text or install pymupdf.", file=sys.stderr)
        return 3
    path = sys.argv[1]
    try:
        with fitz.open(path) as document:
            text = "\n".join(page.get_text() for page in document)
    except Exception as exc:
        print(f"Could not read PDF: {exc}", file=sys.stderr)
        return 4
    if not text.strip():
        print("No selectable text found. The PDF may be scanned; OCR is not included.", file=sys.stderr)
        return 5
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
