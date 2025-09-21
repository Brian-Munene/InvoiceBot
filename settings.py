"""
Configuration settings for the invoice extraction service.

This module uses Pydantic's BaseSettings to manage environment
configuration. Put any environment variables or configuration values
here to keep them in one place. The fields defined here will
automatically read values from environment variables prefixed with
`INVOICEBOT_` unless otherwise specified.

Example
-------
```
export INVOICEBOT_GMAIL_QUERY='subject:(invoice OR receipt) newer_than:30d has:attachment'
export INVOICEBOT_SPREADSHEET_ID='your-google-sheet-id'
```

Use settings like this:

```
from invoicebot.settings import Settings

cfg = Settings()
print(cfg.gmail_query)
```
"""

from __future__ import annotations

from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    gmail_query: str = Field(
        default="subject:(invoice OR receipt) newer_than:30d has:attachment",
        description=(
            "Default Gmail search query used by gmail_client. You can override this via "
            "the INVOICEBOT_GMAIL_QUERY environment variable."
        ),
    )
    spreadsheet_id: str | None = Field(
        default=None,
        description=(
            "Google Sheets ID where invoices will be appended. Set this in the "
            "INVOICEBOT_SPREADSHEET_ID environment variable."
        ),
    )

    class Config:
        env_prefix = "INVOICEBOT_"


settings = Settings()  # Singleton instance for convenience