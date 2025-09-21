"""
Field extraction logic for invoice documents.

This module defines functions to extract structured invoice data from
unstructured text. The extraction process typically involves a
combination of regular expressions, heuristics, and optional LLM
fallbacks for ambiguous cases. Currently the implementation is a
placeholder; you should fill in the extraction logic based on your
desired schema.
"""

from __future__ import annotations

from typing import List, Any

import re
import hashlib
from datetime import datetime

import models, parse_pdf, ocr


def _normalize_number(s: str) -> str:
    return re.sub(r"[^0-9\.\,]", "", s)


def parse_text_to_invoice(text: str, message_id: str | None = None, source_filename: str | None = None) -> models.Invoice:
    """Parse free-form invoice text into an Invoice model using regex heuristics.

    This is intentionally simple: it attempts to find invoice number,
    dates, and amounts. For production use replace or augment with an
    ML/LLM approach or more sophisticated rules.
    """
    # Basic heuristics
    invoice_number = None
    invoice_date = None
    total = None

    # invoice number patterns
    m = re.search(r"invoice\s*#?:?\s*([A-Z0-9\-_/]+)", text, re.IGNORECASE)
    if m:
        invoice_number = m.group(1).strip()

    # date patterns (YYYY-MM-DD, DD/MM/YYYY, etc.)
    date_match = re.search(r"(\d{4}-\d{2}-\d{2})|(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", text)
    if date_match:
        invoice_date = date_match.group(0)
        # try to coerce to ISO-like format only; models.Invoice expects date objects
        try:
            parsed = datetime.fromisoformat(invoice_date)
            invoice_date = parsed.date()
        except Exception:
            # best effort: leave as string or None
            try:
                parsed = datetime.strptime(invoice_date, "%d/%m/%Y")
                invoice_date = parsed.date()
            except Exception:
                invoice_date = None

    # total patterns: look for words 'total' or 'amount' near a currency-like amount
    total_match = re.search(r"(?:total|amount)[:\s]*([A-Z$€£]?\s*[0-9\,]+\.?[0-9]{0,2})", text, re.IGNORECASE)
    if total_match:
        raw = total_match.group(1)
        raw = _normalize_number(raw)
        try:
            total = float(raw.replace(",", ""))
        except Exception:
            total = None

    # vendor: first line or 'From:' label
    vendor = None
    m2 = re.search(r"^From:\s*(.+)$", text, re.IGNORECASE | re.MULTILINE)
    if m2:
        vendor = m2.group(1).strip()
    else:
        # fallback to first non-empty line
        for line in text.splitlines():
            if line.strip():
                vendor = line.strip()
                break

    raw_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()

    inv = models.Invoice(
        message_id=str(message_id or "unknown"),
        vendor_name=vendor or "unknown",
        invoice_number=invoice_number,
        invoice_date=invoice_date,
        total=total,
        source_filename=source_filename,
        status="parsed",
        raw_text_hash=raw_hash,
    )
    return inv


def extract_invoices_from_message(message: Any) -> List[models.Invoice]:
    """Extract invoice data from a Gmail message.

    Parameters
    ----------
    message : object
        A Gmail message instance containing attachments that may be
        invoices. The exact type depends on your Gmail client
        implementation. At minimum, it should expose the message ID
        and attachments in a way you can iterate over.

    Returns
    -------
    list of Invoice
        A list of Invoice objects extracted from the message's
        attachments. In practice, most messages should yield zero or
        one invoices.
    """
    invoices: List[models.Invoice] = []

    # Expect message to have an 'attachments' attribute which is a
    # sequence of dicts with 'filename' and 'path' keys for local
    # testing. This keeps the function testable without Gmail API.
    attachments = getattr(message, "attachments", None) or message.get("attachments", [])
    for att in attachments:
        filename = att.get("filename") if isinstance(att, dict) else getattr(att, "filename", None)
        path = att.get("path") if isinstance(att, dict) else getattr(att, "path", None)
        if not path:
            continue
        try:
            # If the attachment is a text or HTML file, read and parse it
            text = ""
            lower = (path or "").lower()
            if lower.endswith(".txt") or lower.endswith(".html") or lower.endswith(".htm"):
                try:
                    with open(path, "r", encoding="utf-8") as fh:
                        text = fh.read()
                except Exception:
                    text = ""
            else:
                # If PDF has embedded text, use pdf parser; otherwise run OCR.
                try:
                    if path and path.lower().endswith(".pdf") and parse_pdf.has_embedded_text(path):
                        text = parse_pdf.extract_text_from_pdf(path)
                    else:
                        # Attempt OCR on the file. The ocr module expects
                        # a sequence of image paths; for PDFs you would
                        # need to convert pages to images first. For this
                        # starter code we assume callers may pass images or
                        # already-extracted PDF page images.
                        text = ocr.ocr_image_files([path])
                except Exception:
                    # Fallback: try pdf text extraction even if check failed
                    try:
                        text = parse_pdf.extract_text_from_pdf(path)
                    except Exception:
                        text = ""

            if not text:
                continue

            inv = parse_text_to_invoice(text, message_id=str(getattr(message, "id", message.get("id", "unknown"))), source_filename=filename)
            invoices.append(inv)
        except Exception:
            # skip problematic attachments but continue processing
            continue

    return invoices