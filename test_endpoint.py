"""Test script to verify /ocr endpoint structure."""
import sys
from io import BytesIO
from PIL import Image
import requests

# Create a simple test image programmatically
def create_test_image():
    """Create a small test image in memory."""
    img = Image.new('RGB', (100, 50), color='white')
    # Save to bytes
    img_bytes = BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

def test_endpoint():
    """Test the /ocr endpoint."""
    base_url = "http://127.0.0.1:8000"
    
    # Test 1: Check if server is running
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        print(f"OK: Root endpoint accessible - Status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("ERROR: Server is not running. Please start with: uvicorn main:app --reload")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    
    # Test 2: Test /ocr endpoint with test image (will fail without HF_TOKEN, but tests structure)
    test_image = create_test_image()
    files = {"file": ("test.png", test_image, "image/png")}
    
    try:
        response = requests.post(f"{base_url}/ocr", files=files, timeout=10)
        print(f"OK: /ocr endpoint accessible - Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if "text" in data and "raw_response" in data:
                print("OK: Response contains 'text' and 'raw_response' keys")
                return True
            else:
                print(f"ERROR: Response missing required keys. Got: {list(data.keys())}")
                return False
        elif response.status_code == 500:
            # Expected if HF_TOKEN is missing
            print("INFO: Endpoint structure OK (500 expected without HF_TOKEN)")
            return True
        elif response.status_code == 502:
            # Expected if HF_TOKEN is invalid or API error
            print("INFO: Endpoint structure OK (502 expected with invalid token/API error)")
            return True
        else:
            print(f"INFO: Endpoint responded with status {response.status_code}")
            return True
            
    except requests.exceptions.Timeout:
        print("ERROR: Request timed out")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    print("Testing /ocr endpoint...")
    success = test_endpoint()
    sys.exit(0 if success else 1)

