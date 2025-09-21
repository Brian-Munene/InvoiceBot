"""
InvoiceBot package initializer.

This package contains modules for fetching invoices from Gmail,
extracting structured information from PDF and image documents,
persisting them in a database, and syncing them to external services
such as Google Sheets. See individual modules for more details.
"""

__all__ = [
    "app",
    "gmail_client",
    "parse_pdf",
    "ocr",
    "extract_fields",
    "pipeline",
    "sheets",
    "models",
    "settings",
]