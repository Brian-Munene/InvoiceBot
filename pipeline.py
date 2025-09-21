"""
Extraction pipeline module.

This module coordinates the overall invoice extraction workflow. It is
responsible for orchestrating the different components: downloading
attachments from email messages, parsing PDF or image content,
performing OCR when necessary, extracting structured fields from
unstructured text, storing data in a database, and pushing the
results to external systems like Google Sheets.

The pipeline functions defined here should be pure and easy to test.
You can extend them with additional logging, error handling and
notifications.
"""

from __future__ import annotations

from typing import Iterable, Mapping, Dict, List, Any

import extract_fields, models, ocr, parse_pdf, sheets

# Ensure database tables exist for development workflows
try:
    models.init_db()
except Exception:
    # swallow DB initialization errors here; callers can initialize
    # explicitly if they prefer.
    pass


def process_messages(messages: Iterable[Any]) -> Dict[str, List[models.Invoice]]:
    """Process a sequence of Gmail messages and extract invoice data.

    Parameters
    ----------
    messages : iterable
        A sequence of Gmail message objects (the exact type depends on
        your Gmail client implementation). Each message is expected to
        contain attachments representing invoice PDFs or images.

    Returns
    -------
    dict
        A dictionary with two keys: "ok" containing a list of
        successfully processed Invoice instances, and "errors"
        containing a list of Invoice instances that failed processing.
    """
    processed: List[models.Invoice] = []
    errors: List[models.Invoice] = []

    for message in messages:
        # Placeholder logic: iterate over attachments and perform
        # extraction. Replace with your actual message processing
        # implementation.
        try:
            # For each attachment, parse its content.
            # The extract_fields.parse_attachment function should
            # encapsulate PDF reading and OCR where necessary.
            invoices = extract_fields.extract_invoices_from_message(message)

            for inv in invoices:
                try:
                    # persist to DB
                    with models.get_session() as session:
                        session.add(inv)
                        session.commit()
                        session.refresh(inv)
                    processed.append(inv)
                    sheets.append_invoice(inv)
                except Exception:
                    inv.status = "error"
                    errors.append(inv)
        except Exception:
            # For a robust solution, catch specific exceptions and
            # record the cause of failure on the Invoice instance. Here
            # we simply mark the entire message as error.
            # Note: in practice, you may process some attachments
            # successfully and some not; adapt accordingly.
            invoice = models.Invoice(
                message_id=str(getattr(message, "id", "unknown")),
                vendor_name="unknown",
                total=None,
                raw_text_hash="",
                status="error",
            )
            errors.append(invoice)

    return {"ok": processed, "errors": errors}