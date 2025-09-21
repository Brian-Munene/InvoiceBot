"""Demo script: read files from test_invoices and run pipeline processing.

Usage:
    python -m invoicebot.scripts.demo_local_parse

This script runs a minimal local pipeline that uses the filesystem
fallback Gmail client and prints the processing result.
"""

from invoicebot import gmail_client, pipeline


def main():
    msgs = gmail_client.pull_invoices()
    print(f"Found {len(msgs)} message(s)")
    res = pipeline.process_messages(msgs)
    print("Processed:")
    for inv in res["ok"]:
        print(inv)
    if res["errors"]:
        print("Errors:")
        for err in res["errors"]:
            print(err)


if __name__ == "__main__":
    main()
