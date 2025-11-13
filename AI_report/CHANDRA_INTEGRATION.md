# Chandra OCR Integration

## Overview

The OCR microservice now uses **Chandra OCR** as the primary model. Chandra is a highly accurate OCR model that handles complex tables, forms, handwriting with full layout preservation.

**Source**: [https://github.com/datalab-to/chandra](https://github.com/datalab-to/chandra)

## Integration Strategy

The system uses a **multi-tier fallback approach**:

1. **Primary**: Try Chandra OCR via Hugging Face Inference API
2. **Fallback 1**: Try other OCR models (TrOCR) via API
3. **Fallback 2**: Use Chandra OCR locally (chandra-ocr package)
4. **Fallback 3**: Use Tesseract OCR locally

## Installation

### Option 1: Chandra OCR (Recommended)

```bash
pip install chandra-ocr
```

**Note**: The model will download automatically on first use (may take a few minutes).

### Option 2: Tesseract OCR (Fallback)

```bash
pip install pytesseract
# Then install Tesseract OCR:
# Windows: https://github.com/UB-Mannheim/tesseract/wiki
# Mac: brew install tesseract
# Linux: sudo apt-get install tesseract-ocr
```

## How It Works

1. **API First**: Tries to use Chandra via Hugging Face Inference API
   - Model: `datalab-to/chandra`
   - Fast and doesn't require local model download
   - May require Hugging Face Pro/Enterprise for access

2. **Local Chandra**: If API fails, uses Chandra locally
   - Requires `chandra-ocr` package
   - Model downloads automatically on first use
   - Works offline after initial download
   - Best accuracy for complex documents

3. **Tesseract Fallback**: If Chandra fails, uses Tesseract
   - Requires `pytesseract` and Tesseract installation
   - Good for simple text extraction
   - Free and open source

## Features

- ✅ **Complex Document Support**: Tables, forms, handwriting
- ✅ **Layout Preservation**: Maintains document structure
- ✅ **Multi-language**: Supports 40+ languages
- ✅ **Automatic Fallback**: Seamless switching between methods
- ✅ **No API Required**: Works locally after installation

## Usage

Once installed, the service automatically uses the best available method:

```bash
# Start the server
cd deepseek_ocr_app
uvicorn main:app --reload

# Use the Streamlit frontend
streamlit run frontend_app.py
```

## Model Information

**Chandra OCR**:
- **Accuracy**: High (83.1% on olmOCR benchmark)
- **Strengths**: Tables (88.0%), Long text (92.3%), Base text (99.9%)
- **License**: Apache 2.0 (code), Modified OpenRAIL-M (model)
- **Free for**: Research, personal use, startups < $2M

## Troubleshooting

### If API returns 410:
- This is normal - many models aren't available on free API
- The system automatically falls back to local Chandra

### If Chandra local fails:
- Make sure `chandra-ocr` is installed: `pip install chandra-ocr`
- First use will download the model (may take time)
- Check internet connection for initial download

### If all methods fail:
- Install Tesseract as final fallback
- Check error messages for specific issues

## Performance

- **API Method**: Fastest (if available), requires internet
- **Local Chandra**: Fast after model load, best accuracy
- **Tesseract**: Fast, good for simple documents

## License

- **Code**: Apache 2.0 (free to use)
- **Model**: Modified OpenRAIL-M
  - Free for research, personal use, small startups
  - Commercial license available for larger use

For more information, visit: https://github.com/datalab-to/chandra

