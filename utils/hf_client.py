"""
Hugging Face client for OCR model (Chandra OCR - High accuracy OCR).
Chandra handles complex tables, forms, handwriting with full layout preservation.
Source: https://github.com/datalab-to/chandra
"""
import requests
import base64
import time
from typing import Dict
import io


def call_huggingface_ocr(image_bytes: bytes, hf_token: str, prompt: str = None) -> dict:
    """
    Sends image bytes to Chandra OCR model on Hugging Face and returns JSON response.
    Chandra is a highly accurate OCR model that handles complex tables, forms, and handwriting.
    
    Args:
        image_bytes: The image file as bytes
        hf_token: Hugging Face access token
        prompt: Optional prompt string (not used for Chandra, kept for compatibility)
    
    Returns:
        dict: Parsed JSON response from Hugging Face API
    
    Raises:
        requests.exceptions.RequestException: If the API request fails
        ValueError: If the response cannot be parsed as JSON
    """
    # Using Chandra OCR - a highly accurate OCR model available on Hugging Face
    # Chandra handles complex tables, forms, handwriting with full layout
    # Model: datalab-to/chandra
    # Source: https://github.com/datalab-to/chandra
    model_urls = [
        "https://api-inference.huggingface.co/models/datalab-to/chandra",  # Primary: Chandra OCR
        "https://api-inference.huggingface.co/models/microsoft/trocr-base-printed",  # Fallback 1
        "https://api-inference.huggingface.co/models/microsoft/trocr-base-handwritten",  # Fallback 2
    ]
    
    headers = {
        "Authorization": f"Bearer {hf_token}"
    }
    
    # Prepare image as base64
    image_base64 = base64.b64encode(image_bytes).decode('utf-8')
    headers_json = headers.copy()
    headers_json["Content-Type"] = "application/json"
    
    payload = {
        "inputs": image_base64
    }
    
    params = {
        "wait_for_model": "true"
    }
    
    last_error = None
    
    # Try each model until one works
    for url in model_urls:
        try:
            response = requests.post(
                url,
                headers=headers_json,
                json=payload,
                params=params,
                timeout=60
            )
            
            # If 410, try next model
            if response.status_code == 410:
                last_error = f"Model {url} returned 410 (Gone)"
                continue
            
            # If 503, model is loading - wait a bit and retry this model
            if response.status_code == 503:
                time.sleep(5)  # Wait 5 seconds
                response = requests.post(
                    url,
                    headers=headers_json,
                    json=payload,
                    params=params,
                    timeout=60
                )
            
            # If successful, return the response
            if response.status_code == 200:
                return response.json()
            
            # If still error, try next model
            response.raise_for_status()
            
        except requests.exceptions.HTTPError as e:
            if hasattr(e, 'response') and e.response is not None:
                status_code = e.response.status_code
                if status_code == 410:
                    last_error = f"Model {url} returned 410 (Gone)"
                    continue
                elif status_code == 503:
                    last_error = f"Model {url} is loading (503)"
                    continue
            last_error = str(e)
            continue
        except Exception as e:
            last_error = str(e)
            continue
    
    # If all models failed, try Chandra OCR locally as primary fallback
    try:
        from chandra.model.hf import generate_hf
        from chandra.input import load_image
        from PIL import Image
        import io
        
        # Convert image bytes to PIL Image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Use Chandra OCR locally (requires model download on first use)
        # generate_hf processes images and returns markdown/text
        # First, we need to load the model (this happens automatically on first call)
        result = generate_hf(image)
        
        # Chandra returns markdown/text, extract the text
        if isinstance(result, dict):
            extracted_text = result.get("text", result.get("markdown", str(result)))
        elif isinstance(result, str):
            extracted_text = result
        else:
            extracted_text = str(result)
        
        # Return in the same format as Hugging Face API
        return {
            "generated_text": extracted_text.strip()
        }
    except ImportError:
        # If chandra-ocr is not installed, try Tesseract as fallback
        try:
            import pytesseract
            from PIL import Image
            import io
            
            # Convert image bytes to PIL Image
            image = Image.open(io.BytesIO(image_bytes))
            
            # Use Tesseract OCR locally
            extracted_text = pytesseract.image_to_string(image)
            
            # Return in the same format as Hugging Face API
            return {
                "generated_text": extracted_text.strip()
            }
        except ImportError:
            # Neither Chandra nor Tesseract available
            raise Exception(
                f"All Hugging Face OCR models failed (returned 410 - not available on free API). "
                f"Last error: {last_error}. "
                f"\n\nSOLUTIONS:\n"
                f"1. Install Chandra OCR locally: pip install chandra-ocr (RECOMMENDED)\n"
                f"2. Install Tesseract OCR: pip install pytesseract + install Tesseract\n"
                f"3. Use Hugging Face Pro/Enterprise for API access\n"
                f"4. Deploy your own model on Hugging Face Spaces\n"
                f"\nChandra OCR (best option):\n"
                f"  pip install chandra-ocr\n"
                f"  (Model will download automatically on first use)\n"
                f"\nTesseract OCR (fallback):\n"
                f"  pip install pytesseract\n"
                f"  Windows: https://github.com/UB-Mannheim/tesseract/wiki\n"
                f"  Mac: brew install tesseract\n"
                f"  Linux: sudo apt-get install tesseract-ocr"
            )
        except Exception as tesseract_error:
            raise Exception(
                f"All OCR methods failed.\n"
                f"Hugging Face API error: {last_error}\n"
                f"Tesseract OCR error: {str(tesseract_error)}\n"
                f"\nTry installing Chandra OCR: pip install chandra-ocr"
            )
    except Exception as chandra_error:
        # If Chandra fails, try Tesseract
        try:
            import pytesseract
            from PIL import Image
            import io
            
            image = Image.open(io.BytesIO(image_bytes))
            extracted_text = pytesseract.image_to_string(image)
            
            return {
                "generated_text": extracted_text.strip()
            }
        except Exception as final_error:
            raise Exception(
                f"All OCR methods failed.\n"
                f"Hugging Face API error: {last_error}\n"
                f"Chandra OCR error: {str(chandra_error)}\n"
                f"Tesseract OCR error: {str(final_error)}\n"
                f"\nPlease install Chandra OCR: pip install chandra-ocr"
            )

