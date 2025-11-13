# OCR Microservice

A FastAPI-based OCR microservice that uses **Chandra OCR** (and fallback models) via Hugging Face Inference API to extract text from uploaded images. Chandra is a highly accurate OCR model that handles complex tables, forms, handwriting with full layout preservation.

**Model**: [datalab-to/chandra](https://github.com/datalab-to/chandra) - High accuracy OCR with excellent performance on complex documents.

## Features

- RESTful API endpoint for OCR processing
- **Primary Model**: Chandra OCR (datalab-to/chandra) - handles complex tables, forms, handwriting
- Automatic fallback to other OCR models if Chandra is unavailable
- Support for image uploads (JPG, PNG, JPEG)
- CORS enabled for cross-origin requests
- Comprehensive error handling and logging
- Streamlit frontend for easy image upload and text extraction
- Local Tesseract OCR fallback if all API models fail

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
   - Ensure `env_vars.env` exists with your Hugging Face access token:
   ```
   HF_TOKEN=your_huggingface_access_token_here
   ```
   - The application loads from `env_vars.env` automatically

## Running the Service

Start the FastAPI server:
```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`

## API Endpoints

### POST `/ocr`

Upload an image for OCR processing.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Fields:
  - `file` (required): Image file (JPG, PNG, JPEG)
  - `prompt` (optional): Custom prompt string

**Response:**
```json
{
  "text": "Extracted text from image",
  "raw_response": {
    "generated_text": "..."
  }
}
```

**Example using curl:**
```bash
curl -X POST "http://127.0.0.1:8000/ocr" \
     -F "file=@test.jpg" \
     -H "accept: application/json"
```

## 🧩 Run Streamlit Frontend

Make sure the FastAPI backend is already running on port 8000.

Then run:
```bash
streamlit run frontend_app.py
```

Open your browser at the displayed local URL.

## Project Structure

```
deepseek_ocr_app/
 ├── main.py              # FastAPI application
 ├── frontend_app.py      # Streamlit frontend
 ├── requirements.txt     # Python dependencies
 ├── .env.example        # Environment variables template
 ├── README.md           # This file
 └── utils/
      └── hf_client.py   # Hugging Face API client
```

DeepChandraOCR Project Technology Stack
Core Backend: FastAPI + Uvicorn for high-performance API services
Frontend: Streamlit for user-friendly web interface

AI/OCR Engine: Chandra OCR (primary) with TrOCR, Tesseract fallbacks
Image Processing: Pillow for image handling and manipulation
API Integration: Hugging Face Inference API, requests library
Environment Management: python-dotenv for configuration
File Upload: python-multipart for secure image uploads

The project uses a microservice architecture with multi-tier fallback strategy to ensure reliable OCR processing of complex documents, forms, tables, and handwriting with high accuracy text extraction.
