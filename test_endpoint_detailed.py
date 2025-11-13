"""Detailed test script to verify /ocr endpoint with env_vars.env."""
import sys
from io import BytesIO
from PIL import Image
import requests
import json

# Create a simple test image programmatically
def create_test_image():
    """Create a small test image in memory."""
    img = Image.new('RGB', (100, 50), color='white')
    img_bytes = BytesIO()
    img.save(img_bytes, format='PNG')
    return img_bytes.getvalue()

def test_endpoint():
    """Test the /ocr endpoint with detailed error reporting."""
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
    
    # Test 2: Test /ocr endpoint with test image
    test_image = create_test_image()
    files = {"file": ("test.png", test_image, "image/png")}
    
    try:
        print("\nTesting /ocr endpoint...")
        response = requests.post(f"{base_url}/ocr", files=files, timeout=30)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("OK: Response received successfully")
            if "text" in data and "raw_response" in data:
                print("OK: Response contains 'text' and 'raw_response' keys")
                print(f"OK: Text extracted: {data['text'][:50]}..." if len(data['text']) > 50 else f"OK: Text extracted: {data['text']}")
                return True
            else:
                print(f"ERROR: Response missing required keys. Got: {list(data.keys())}")
                return False
        else:
            # Show error details
            try:
                error_data = response.json()
                print(f"ERROR: Error response: {json.dumps(error_data, indent=2)}")
            except:
                print(f"ERROR: Error response (text): {response.text[:200]}")
            return False
            
    except requests.exceptions.Timeout:
        print("ERROR: Request timed out")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("Detailed Endpoint Test")
    print("=" * 50)
    success = test_endpoint()
    print("=" * 50)
    sys.exit(0 if success else 1)

