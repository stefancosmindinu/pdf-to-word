"""
pdf_to_word.py — Convert PDF to Word (.docx)
Uses pdf2docx

Usage:
    python pdf_to_word.py document.pdf
    python pdf_to_word.py document.pdf --output output_folder/
    python pdf_to_word.py *.pdf
    python pdf_to_word.py folder/
    python pdf_to_word.py document.pdf --pages 1-5
    python pdf_to_word.py document.pdf --pages 1,3,5

Install dependencies:
    pip install pdf2docx
"""

import sys
import os
import glob
from pathlib import Path


def parse_pages(pages_str: str) -> list:
    """Parses a page string: '1-5' or '1,3,5'"""
    pages = []
    if not pages_str:
        return None

    for part in pages_str.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-")
            pages.extend(range(int(start) - 1, int(end)))
        else:
            pages.append(int(part) - 1)
    return pages


def convert_to_word(input_path: str, output_dir: str = None, pages: list = None) -> bool:
    """Converts a PDF to Word using pdf2docx."""
    try:
        from pdf2docx import Converter
    except ImportError:
        print("  [ERROR] pdf2docx is not installed.")
        print("  Install: pip install pdf2docx")
        return False

    input_path = Path(input_path)

    if not input_path.exists():
        print(f"  [ERROR] File not found: {input_path}")
        return False

    if input_path.suffix.lower() != ".pdf":
        print(f"  [SKIP] Not a PDF: {input_path.suffix}")
        return False

    if output_dir:
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
    else:
        out_dir = input_path.parent

    output_path = out_dir / (input_path.stem + ".docx")

    pages_info = f" (pages {pages})" if pages else ""
    print(f"  Converting: {input_path.name}{pages_info} → {output_path.name}")

    try:
        cv = Converter(str(input_path))

        if pages:
            cv.convert(str(output_path), pages=pages)
        else:
            cv.convert(str(output_path))

        cv.close()

        if output_path.exists():
            size_kb = output_path.stat().st_size / 1024
            print(f"  [OK] Saved: {output_path} ({size_kb:.1f} KB)")
            return True
        else:
            print(f"  [ERROR] Output file was not created.")
            return False

    except Exception as e:
        print(f"  [ERROR] {str(e)[:200]}")
        return False


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    args = sys.argv[1:]
    output_dir = None
    pages = None

    if "--output" in args:
        idx = args.index("--output")
        output_dir = args[idx + 1]
        args = [a for i, a in enumerate(args) if i != idx and i != idx + 1]

    if "--pages" in args:
        idx = args.index("--pages")
        pages = parse_pages(args[idx + 1])
        args = [a for i, a in enumerate(args) if i != idx and i != idx + 1]

    files = []
    for arg in args:
        if os.path.isdir(arg):
            files.extend(glob.glob(os.path.join(arg, "*.pdf")))
        else:
            matches = glob.glob(arg)
            if matches:
                files.extend(matches)
            else:
                files.append(arg)

    if not files:
        print("[ERROR] No PDF files found to convert.")
        sys.exit(1)

    print(f"\n=== PDF to Word Converter ===")
    print(f"Files to convert: {len(files)}")
    if output_dir:
        print(f"Output folder: {output_dir}")
    print()

    ok = 0
    fail = 0

    for f in files:
        success = convert_to_word(f, output_dir, pages)
        if success:
            ok += 1
        else:
            fail += 1

    print(f"\n=== Result ===")
    print(f"Successfully converted: {ok}")
    if fail:
        print(f"Failed: {fail}")


if __name__ == "__main__":
    main()
