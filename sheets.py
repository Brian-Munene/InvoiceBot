"""
Google Sheets integration helpers.

This module defines functions to append processed invoice data to a
Google Sheets spreadsheet. In a production system, you would use
gspread or the official Google Sheets API client to authenticate and
update a spreadsheet. Here we include a simple stub that prints
invoices to stdout.
"""

from __future__ import annotations

import models
import os
import json
from datetime import datetime

try:
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
except Exception:
    gspread = None


_SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def append_invoice(invoice: models.Invoice) -> None:
    """Append a single invoice record to a Google Sheet.

    Parameters
    ----------
    invoice : Invoice
        The invoice instance to be appended to the spreadsheet.

    Notes
    -----
    This function currently prints the invoice to stdout to
    demonstrate where Google Sheets updates would occur. Replace this
    placeholder with a real integration using gspread or the Google
    Sheets API. Remember to handle authentication securely.
    """
    spreadsheet_id = os.environ.get("INVOICEBOT_SPREADSHEET_ID")
    sa_json = os.environ.get("INVOICEBOT_GOOGLE_SERVICE_ACCOUNT_JSON")

    row = [
        invoice.created_at.isoformat() if invoice.created_at else "",
        invoice.message_id,
        invoice.vendor_name,
        invoice.invoice_number or "",
        str(invoice.total) if invoice.total is not None else "",
        invoice.status,
        invoice.source_filename or "",
    ]

    if spreadsheet_id and sa_json and gspread is not None:
        try:
            creds_info = json.loads(sa_json)
            creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_info, _SCOPES)
            gc = gspread.authorize(creds)
            sh = gc.open_by_key(spreadsheet_id)
            ws = sh.sheet1
            ws.append_row(row)
            return
        except Exception:
            # fallback to printing on any failure
            pass

    # Fallback: print to stdout so there's a visible side-effect
    print(f"[Google Sheets - Fallback] {row}")