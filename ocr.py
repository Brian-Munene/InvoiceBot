"""
OCR utilities for scanned PDFs and images.

This module defines a basic interface for performing optical
character recognition (OCR) on image files. The default
implementation uses EasyOCR as it is easy to install and requires
minimal configuration. You can swap in pytesseract or any other OCR
engine if preferred.
"""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

try:
    import easyocr
except ImportError:
    easyocr = None  # type: ignore


def ocr_image_files(image_paths: Sequence[str | Path], lang: str = "en") -> str:
    """Perform OCR on a sequence of image files.

    Parameters
    ----------
    image_paths : sequence of str or pathlib.Path
        A sequence of file paths to the images that need OCR. These
        could be pages from a scanned PDF or standalone images.
    lang : str, default 'en'
        Language code(s) specifying which language models to use for
        OCR. Consult EasyOCR's documentation for supported codes.

    Returns
    -------
    str
        Concatenated OCR output from all images, separated by
        newlines.
    """
    if easyocr is None:
        raise RuntimeError(
            "EasyOCR is not installed. Please add 'easyocr' to your requirements."
        )
    reader = easyocr.Reader([lang])
    results = []
    for path in image_paths:
        output = reader.readtext(str(path), detail=0)
        results.append(" ".join(output))
    return "\n".join(results)