# InvoiceBot Starter Repository

This repository contains a minimal skeleton for an invoice extraction
and automation service. It is designed to help you build a service
that connects to Gmail, extracts invoice data from email attachments,
parses and normalizes the data, persists it to a database, and
syncs it to external systems like Google Sheets or accounting
software.

The project is structured around FastAPI and SQLModel. Many modules
contain stub functions that you should fill in with your own logic.

## Project Structure

```
invoicebot/
  __init__.py         Package initializer
  app.py              FastAPI application definition
  gmail_client.py     Gmail API client functions
  parse_pdf.py        Text extraction from PDF files
  ocr.py              OCR functions for scanned documents
  extract_fields.py   Business logic for parsing invoice fields
  pipeline.py         Orchestration of message processing
  sheets.py           Google Sheets integration helpers
  models.py           Database models using SQLModel
  settings.py         Configuration management using Pydantic
  vendor_map.yaml     Sample vendor normalization mapping
  requirements.txt    Python dependencies for the service
  Dockerfile          Container specification for deployment
  README.md           This file

```

## Getting Started

1. Clone this repository and create a Python virtual environment:

   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

2. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Set up your environment variables. At a minimum you should
   provide Gmail API credentials and your Google Sheets ID. You can
   use a `.env` file or export them in your shell. For example:

   ```bash
   export INVOICEBOT_SPREADSHEET_ID="your-google-sheets-id"
   export INVOICEBOT_GMAIL_QUERY="subject:(invoice OR receipt) newer_than:30d has:attachment"
   ```

4. Run the application locally:

   ```bash
   uvicorn invoicebot.app:app --reload
   ```

5. Open `http://localhost:8000/docs` to explore the API.

## Next Steps

* Implement Gmail authentication and message retrieval in
  `gmail_client.py`.
* Enhance `parse_pdf.py` and `ocr.py` to handle various invoice
  formats.
* Fill in the extraction logic in `extract_fields.py` using
  regular expressions and optional LLM support.
* Implement database connectivity in `models.py` and hook it into
  your pipeline.
* Replace the stub in `sheets.py` with a real Google Sheets
  integration using `gspread` or the official API.

Happy coding!