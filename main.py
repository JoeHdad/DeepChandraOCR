"""
FastAPI OCR Microservice using DeepSeek-OCR via Hugging Face Inference API.
"""
import os
import logging
from pathlib import Path
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from utils.hf_client import call_huggingface_ocr

# Load environment variables from env_vars.env file in the same directory as this script
env_path = Path(__file__).parent / 'env_vars.env'
load_dotenv(dotenv_path=env_path, override=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for startup and shutdown."""
    # Startup
    hf_token = os.getenv("HF_TOKEN")
    if hf_token:
        logger.info("🚀 DeepSeek OCR API Server is running...")
        logger.info(f"✓ HF_TOKEN loaded (length: {len(hf_token)})")
    else:
        logger.error("❌ HF_TOKEN not found in environment variables!")
        logger.error("Please ensure .env file exists with HF_TOKEN set")
    
    yield
    
    # Shutdown (if needed in the future)
    logger.info("Shutting down DeepSeek OCR API Server...")


# Create FastAPI app with lifespan
app = FastAPI(title="DeepSeek OCR API", version="1.0.0", lifespan=lifespan)

# Add CORS middleware (allow all origins)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/ocr")
async def ocr_endpoint(
    file: UploadFile = File(...),
    prompt: str = Form(None)
):
    """
    OCR endpoint that accepts an image file and returns extracted text.
    
    Args:
        file: Image file uploaded via multipart/form-data
        prompt: Optional prompt string for OCR processing
    
    Returns:
        JSON response with extracted text and raw API response
    """
    logger.info(f"OCR request received for file: {file.filename}")
    
    try:
        # Read file bytes
        file_bytes = await file.read()
        
        if not file_bytes:
            raise HTTPException(status_code=400, detail="Empty file uploaded")
        
        # Get Hugging Face token from environment
        hf_token = os.getenv("HF_TOKEN")
        if not hf_token:
            raise HTTPException(
                status_code=500,
                detail="HF_TOKEN not found in environment variables"
            )
        
        # Call Hugging Face OCR API (Chandra OCR - handles complex documents)
        logger.info("Sending request to Hugging Face Chandra OCR API...")
        try:
            raw_response = call_huggingface_ocr(
                image_bytes=file_bytes,
                hf_token=hf_token,
                prompt=prompt  # TrOCR ignores this, but kept for API compatibility
            )
        except Exception as e:
            logger.error(f"Hugging Face API error: {str(e)}")
            raise HTTPException(
                status_code=502,
                detail=f"Hugging Face API error: {str(e)}"
            )
        
        # Extract text from response
        # The response structure may vary, so we'll try to extract text intelligently
        extracted_text = ""
        if isinstance(raw_response, dict):
            # Try common response formats
            if "generated_text" in raw_response:
                extracted_text = raw_response["generated_text"]
            elif "text" in raw_response:
                extracted_text = raw_response["text"]
            elif "output" in raw_response:
                extracted_text = raw_response["output"]
            elif len(raw_response) == 1 and isinstance(list(raw_response.values())[0], str):
                extracted_text = list(raw_response.values())[0]
            else:
                # If we can't find text, return the response as string
                extracted_text = str(raw_response)
        elif isinstance(raw_response, str):
            extracted_text = raw_response
        elif isinstance(raw_response, list) and len(raw_response) > 0:
            # Handle list responses
            if isinstance(raw_response[0], dict):
                extracted_text = raw_response[0].get("generated_text", str(raw_response[0]))
            else:
                extracted_text = str(raw_response[0])
        else:
            extracted_text = str(raw_response)
        
        logger.info("OCR request completed successfully")
        
        return {
            "text": extracted_text,
            "raw_response": raw_response
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Error processing request: {str(e)}"
        )


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "DeepSeek OCR API",
        "version": "1.0.0",
        "endpoints": {
            "/ocr": "POST - Upload an image for OCR processing"
        }
    }

