"""
PDF parsing utilities.

This module provides functions for extracting text from PDF files using
pdfplumber. If a PDF consists of scanned images (no embedded text),
callers can fall back to OCR using the functions in the ocr module.

Usage
-----
```
from invoicebot import parse_pdf

text = parse_pdf.extract_text_from_pdf("/path/to/invoice.pdf")
```
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pdfplumber


def extract_text_from_pdf(file_path: str | Path) -> str:
    """Extract text from a PDF file using pdfplumber.

    Parameters
    ----------
    file_path : str or pathlib.Path
        The path to the PDF file to extract text from.

    Returns
    -------
    str
        A single string containing all text extracted from the PDF.
        Pages are separated by newline characters.

    Raises
    ------
    FileNotFoundError
        If the file does not exist or cannot be opened.
    """
    pdf_path = Path(file_path)
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    text_chunks: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            text_chunks.append(text)
    combined = "\n".join(text_chunks)
    # If pdfplumber didn't find any text, return an empty string so
    # callers know they should attempt OCR on the images instead.
    return combined


def has_embedded_text(file_path: str | Path) -> bool:
    """Return True if the PDF appears to contain embedded text.

    This is a fast check that inspects pages for any extracted text.
    If no text is detected, the caller may choose to run OCR over
    the PDF pages.
    """
    pdf_path = Path(file_path)
    if not pdf_path.exists():
        return False
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            if (page.extract_text() or "").strip():
                return True
    return False