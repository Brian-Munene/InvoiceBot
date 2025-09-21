FROM python:3.11-slim

# Install system dependencies. These may be required for OCR engines
# such as Tesseract. You can install additional packages as needed.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tesseract-ocr \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

# Create and set the working directory
WORKDIR /app

# Copy the package code
COPY . /app

# Install Python dependencies. The requirements.txt file should
# declare the packages required by your service.
RUN pip install --no-cache-dir -r requirements.txt

# Expose the port on which the FastAPI app will listen
EXPOSE 8000

# Define the default command to run the app with Uvicorn
CMD ["uvicorn", "invoicebot.app:app", "--host", "0.0.0.0", "--port", "8000"]