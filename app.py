"""
Main application module for the invoice extraction service.

This file defines a small FastAPI app with a few endpoints that
coordinate the invoice ingestion and extraction pipeline. The
implementation details are intentionally left minimal so you can
extend the functionality to suit your needs.

Endpoints
---------
* `/healthz` -- health check endpoint returning a simple JSON payload.
* `/run`     -- trigger the invoice processing pipeline for all
               messages matching configured criteria.

Usage
-----
You can run this app locally for development using Uvicorn:

```
uvicorn invoicebot.app:app --reload --port 8000
```

The production deployment could run this as a container under a
serverless environment or using a process manager such as Gunicorn.
"""

from fastapi import FastAPI, HTTPException

import gmail_client, pipeline

app = FastAPI(title="Invoice Extraction Service")


@app.get("/healthz")
def health_check() -> dict[str, bool]:
    """Simple health check endpoint.

    Returns a JSON object indicating that the service is online. This
    endpoint can be used by uptime monitors and orchestration tools to
    verify that the service is alive.
    """
    return {"ok": True}


@app.post("/run")
def run_pipeline() -> dict[str, int]:
    """Trigger the invoice processing pipeline.

    This endpoint invokes the Gmail client to fetch messages matching
    the configured search criteria, then processes each message
    through the extraction pipeline. The result includes counts of
    processed and failed messages.

    Returns
    -------
    dict
        Summary statistics containing counts of successfully processed
        and error messages.
    """
    try:
        # Fetch messages from Gmail using the client.
        messages = gmail_client.pull_invoices()

        # Process messages via the pipeline module. The pipeline
        # should implement the extraction logic, storage, and
        # persistence to the external services.
        result = pipeline.process_messages(messages)

        return {
            "processed": len(result.get("ok", [])),
            "errors": len(result.get("errors", [])),
        }
    except Exception as exc:  # pragma: no cover - error handled generically
        # In a real service you should catch and log specific
        # exceptions, returning meaningful error messages. For the
        # skeleton we just rethrow as HTTP 500.
        raise HTTPException(status_code=500, detail=str(exc))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("invoicebot.app:app", host="127.0.0.1", port=8000, reload=True)