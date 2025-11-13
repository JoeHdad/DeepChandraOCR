# DeepSeek OCR — Cursor Prompts

This file contains two ready-to-run prompts for Cursor. Each prompt is written to be unambiguous and executable by an AI Agent inside Cursor. After each feature is implemented the agent **must run tests** that verify the feature works before moving to the next step.

---

## Prompt A — Build FastAPI OCR Microservice

```
You are an AI Developer Agent inside Cursor.
Your mission: build a fully functional OCR microservice using FastAPI in Python, integrated with the Hugging Face DeepSeek-OCR model (https://huggingface.co/deepseek-ai/DeepSeek-OCR).

### 🎯 Objective:
Create a **complete local FastAPI project** that exposes one endpoint `/ocr` to perform OCR on uploaded images using DeepSeek-OCR through the Hugging Face Inference API.

---

### 📁 Project Requirements:

**Folder structure to create:**
```
deepseek_ocr_app/
 ├── main.py
 ├── requirements.txt
 ├── .env.example
 ├── README.md
 └── utils/
      └── hf_client.py
```

---

### 🧠 Functional details:

1. `/ocr` endpoint:
   - Method: `POST`
   - Accepts: `multipart/form-data` with one field named `file` (image).
   - Optional field: `prompt` (string).
   - Returns JSON: `{ "text": "...", "raw_response": {...} }`

2. Inside the endpoint:
   - Read `.env` variable `HF_TOKEN`.
   - Send the uploaded image to Hugging Face Inference API:
     ```
     https://api-inference.huggingface.co/models/deepseek-ai/DeepSeek-OCR
     ```
   - Pass Authorization header: `Bearer <HF_TOKEN>`
   - Use `requests` library to call the API.
   - Handle `wait_for_model=true` parameter.
   - Return a cleaned text output plus the full raw JSON response.

3. Error handling:
   - Return proper HTTPException (502 for HuggingFace errors, 400 for invalid input).
   - Timeout set to 60 seconds max.

4. Add CORS middleware (allow all origins).

5. Include log messages for request start, success, and error.

---

### 📦 Dependencies (requirements.txt):
```
fastapi
uvicorn
requests
python-dotenv
pillow
```

---

### ⚙️ .env.example:
```
HF_TOKEN=your_huggingface_access_token_here
```

---

### 📘 README.md content:
- Brief description of the service.
- How to install dependencies:
  ```
  pip install -r requirements.txt
  ```
- How to run:
  ```
  uvicorn main:app --reload
  ```
- Example request using curl:
  ```
  curl -X POST "http://127.0.0.1:8000/ocr" \
       -F "file=@test.jpg" \
       -H "accept: application/json"
  ```

---

### 🧩 utils/hf_client.py:
A helper module with a function:
```python
def call_huggingface_ocr(image_bytes: bytes, hf_token: str, prompt: str = "<image>\nFree OCR.") -> dict:
    """
    Sends image bytes to DeepSeek-OCR on Hugging Face and returns JSON response.
    """
```
- Use `requests.post()` with Authorization header.
- Return parsed JSON or raise exception.

---

### 🚀 main.py:
- Load `.env` variables using `dotenv`.
- Import FastAPI, UploadFile, File, HTTPException.
- Import helper from `utils.hf_client`.
- Define `/ocr` route.
- Handle reading file bytes, optional prompt, call helper, return response.
- Include startup log: “🚀 DeepSeek OCR API Server is running...”.

---

### ✅ Additional tasks:
- Auto-create missing folders (like `utils/`).
- Use only standard Python and listed dependencies.
- No dummy code, no placeholders, everything runnable directly.

At the end, verify the structure, ensure all imports work, and the project runs locally using `uvicorn main:app --reload`.

Do not skip any file or step.
Do not hallucinate additional files.
Execute all instructions literally.
```

---

## Prompt B — Add Streamlit Frontend

```
You are an AI Developer Agent working inside Cursor.
Your task now: extend the existing project `deepseek_ocr_app/` by adding a **Streamlit-based frontend** that connects to the FastAPI OCR backend already built.

---

### 🧠 Goal:
Create a simple, elegant Streamlit app in the same project that:
1. Allows the user to upload an image (jpg/png/jpeg).
2. Sends it to the FastAPI `/ocr` endpoint (running locally).
3. Displays the OCR-extracted text nicely formatted.
4. Optionally shows the uploaded image preview.

---

### 📁 Add the following file:
`deepseek_ocr_app/frontend_app.py`

---

### 📜 frontend_app.py content requirements:

1. Use:
   ```python
   import streamlit as st
   import requests
   from PIL import Image
   import io
   ```

2. App title:
   ```
   st.title("🧠 DeepSeek OCR Interface")
   st.caption("Upload an image and extract text using DeepSeek OCR (via FastAPI backend).")
   ```

3. Add file uploader:
   ```python
   uploaded_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
   ```

4. When the user uploads a file:
   - Display image preview with `st.image()`.
   - Send it as `multipart/form-data` to the backend URL:
     ```python
     BACKEND_URL = "http://127.0.0.1:8000/ocr"
     ```
   - Use `requests.post()` with:
     ```python
     files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "image/jpeg")}
     ```
   - If request succeeds (HTTP 200):
     - Parse JSON response.
     - Extract the text: `response.json().get("text")` or look inside `"hf_raw"` if needed.
     - Display result with `st.text_area(label="Extracted Text", value=text, height=300)`
   - If fails:
     - Show an error with `st.error()`.

5. Add `st.success()` message after success.
6. Add `st.spinner("Processing...")` context manager while waiting for the API response.
7. All requests must handle exceptions (`try/except`) and display any errors clearly.

---

### 📦 Update requirements.txt:
Add:
```
streamlit
```

---

### 📘 README.md update:
Add a section at the bottom:

```
## 🧩 Run Streamlit Frontend
Make sure the FastAPI backend is already running on port 8000.

Then run:
```
streamlit run frontend_app.py
```

Open your browser at the displayed local URL.
```

---

### ✅ Expected Result:
When running `streamlit run frontend_app.py`, user can:
- Upload any image.
- See the image preview.
- Extract OCR text from the backend.
- View text output and errors neatly.

Make sure everything is functional, imports work, and the UI connects correctly to `/ocr`.

Do not skip any line or assumption.
Implement literally and completely.
```

---

## Execution & Testing Requirements (for Cursor Agent)

1. **Read this markdown file fully before starting.**
2. **Execute tasks step-by-step in the exact order:**
   - Create project skeleton and files (Prompt A).
   - Implement and run unit/integration tests for each implemented feature:
     - Test that `main.py` imports and runs without syntax errors.
     - Test `/ocr` endpoint by sending a small sample image (a test image can be generated programmatically or a tiny placeholder image created in-memory).
     - Verify the endpoint returns HTTP 200 and JSON containing `text` and `raw_response` keys.
   - Only after the OCR backend passes tests, implement Prompt B (Streamlit frontend).
   - For the frontend, run an integration test:
     - Start the backend server (uvicorn) in background or separate process.
     - Run Streamlit app in headless mode or simulate a request from the Streamlit file to the backend endpoint and verify extracted text is received and displayed.
3. **If any test fails, stop and return a clear, exact error report and the failing test logs.**
4. **On success of each feature, record a success message and proceed to the next feature.**
5. **At the end, produce a concise checklist showing:**
   - Files created
   - Tests run (and their pass/fail status)
   - Commands to run locally (uvicorn + streamlit)
6. **Do not proceed to deploy or publish anywhere. All work is local to the Cursor environment unless explicitly instructed.**

---

End of file.

