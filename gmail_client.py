"""
Gmail client utilities for fetching invoice messages.

This module encapsulates interaction with the Gmail API. It provides
a simple function to search for messages containing invoices and to
download their attachments. The actual authentication and API calls
are not implemented here; instead, stub functions demonstrate the
expected interface. You can replace these with real API calls using
google-api-python-client and proper OAuth2 setup.
"""

from typing import Iterable, Any
from pathlib import Path
import os


def _scan_local_test_invoices(dir_path: str | None = None) -> Iterable[dict]:
    """Yield simple message-like dicts for each file in a test directory.

    This fallback makes it easy to test the pipeline without a
    configured Gmail API. Files in the directory will be returned as
    attachments with `filename` and `path` keys.
    """
    base = Path(dir_path or os.environ.get("INVOICEBOT_TEST_INBOX", "test_invoices"))
    if not base.exists():
        return []
    messages = []
    for idx, p in enumerate(sorted(base.iterdir())):
        if p.is_file():
            messages.append({
                "id": f"local-{idx}",
                "attachments": [{"filename": p.name, "path": str(p)}],
            })
    return messages


def pull_invoices(query: str | None = None) -> Iterable[Any]:
    """Retrieve Gmail messages matching the invoice search query.

    Parameters
    ----------
    query : str, optional
        Gmail search query to filter messages. If not provided, a
        default query will be used that finds messages with attachments
        likely to contain invoices.

    Returns
    -------
    iterable
        An iterable of Gmail message objects. Each message should
        contain metadata and attachments accessible via your Gmail
        client implementation.
    """
    if query is None:
        # Default search: messages with attachments containing words
        # like "invoice" or "receipt" within the past 30 days. You
        # should adjust this query to suit your needs. See Gmail
        # advanced search operators for more options.
        query = "subject:(invoice OR receipt) newer_than:30d has:attachment"

    # If the environment has a flag to use local test files, return
    # messages built from a local directory. This makes it easy to
    # run the pipeline during development without OAuth credentials.
    if os.environ.get("INVOICEBOT_USE_LOCAL", "1") in ("1", "true", "True"):
        return _scan_local_test_invoices()

    # TODO: Implement the Gmail API logic here and yield real
    # message objects. For now, return an empty list to indicate
    # no remote messages found.
    return []