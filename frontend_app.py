"""
Streamlit frontend for DeepSeek OCR API.
"""
import streamlit as st
import requests
from PIL import Image
import io

# Configure page
st.set_page_config(page_title="DeepSeek OCR", page_icon="🧠", layout="wide")

# App title
st.title("🧠 DeepSeek OCR Interface")
st.caption("Upload an image and extract text using DeepSeek OCR (via FastAPI backend).")

# Backend URL
BACKEND_URL = "http://127.0.0.1:8000/ocr"

# File uploader
uploaded_file = st.file_uploader(
    "Upload an image",
    type=["jpg", "jpeg", "png"],
    help="Select an image file to extract text from"
)

if uploaded_file is not None:
    # Display image preview
    try:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Image", use_container_width=True)
    except Exception as e:
        st.error(f"Error displaying image: {str(e)}")
        st.stop()
    
    # Process button
    if st.button("Extract Text", type="primary"):
        try:
            # Prepare file for upload
            file_bytes = uploaded_file.getvalue()
            files = {
                "file": (uploaded_file.name, file_bytes, "image/jpeg")
            }
            
            # Show spinner while processing
            with st.spinner("Processing image with DeepSeek OCR..."):
                # Send request to backend
                response = requests.post(
                    BACKEND_URL,
                    files=files,
                    timeout=60
                )
            
            # Handle response
            if response.status_code == 200:
                data = response.json()
                
                # Extract text from response
                extracted_text = data.get("text", "")
                
                # If text is empty, try to get from raw_response
                if not extracted_text and "raw_response" in data:
                    raw = data["raw_response"]
                    if isinstance(raw, dict):
                        extracted_text = raw.get("generated_text", raw.get("text", str(raw)))
                    else:
                        extracted_text = str(raw)
                
                # Display extracted text
                st.success("Text extracted successfully!")
                st.text_area(
                    label="Extracted Text",
                    value=extracted_text,
                    height=300,
                    help="The text extracted from the image"
                )
                
                # Optionally show raw response in expander
                with st.expander("View Raw Response"):
                    st.json(data.get("raw_response", {}))
                    
            elif response.status_code == 400:
                error_data = response.json() if response.headers.get("content-type") == "application/json" else {}
                error_msg = error_data.get("detail", "Bad request")
                st.error(f"Error: {error_msg}")
            elif response.status_code == 502:
                error_data = response.json() if response.headers.get("content-type") == "application/json" else {}
                error_msg = error_data.get("detail", "Hugging Face API error")
                st.error(f"Hugging Face API Error: {error_msg}")
            elif response.status_code == 500:
                error_data = response.json() if response.headers.get("content-type") == "application/json" else {}
                error_msg = error_data.get("detail", "Server error")
                st.error(f"Server Error: {error_msg}")
            else:
                st.error(f"Unexpected error: Status {response.status_code}")
                try:
                    st.json(response.json())
                except:
                    st.text(response.text)
                    
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to backend server. Please make sure the FastAPI server is running on http://127.0.0.1:8000")
            st.info("Start the backend with: `uvicorn main:app --reload`")
        except requests.exceptions.Timeout:
            st.error("⏱️ Request timed out. The image processing took too long.")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

# Sidebar info
with st.sidebar:
    st.header("About")
    st.info(
        "This app uses the DeepSeek-OCR model via Hugging Face Inference API "
        "to extract text from images. Make sure the FastAPI backend is running."
    )
    st.header("Instructions")
    st.markdown("""
    1. Start the FastAPI backend:
       ```bash
       uvicorn main:app --reload
       ```
    2. Upload an image file
    3. Click "Extract Text"
    4. View the extracted text
    """)

