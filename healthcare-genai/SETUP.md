# Quick Setup Guide

## Prerequisites Checklist

- [ ] Python 3.8+ installed
- [ ] Tesseract OCR installed (for image processing)
- [ ] Gemini API key obtained

## Step-by-Step Setup

### 1. Install Tesseract OCR

**Windows:**
- Download from: https://github.com/UB-Mannheim/tesseract/wiki
- Install to default location: `C:\Program Files\Tesseract-OCR`
- Add to PATH or note the installation path

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
cd healthcare-genai
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the `healthcare-genai` directory:

```env
GEMINI_API_KEY=your_api_key_here
```

Get your API key from: https://makersuite.google.com/app/apikey

### 5. Run the Application

**Windows:**
```bash
run.bat
```

**macOS/Linux:**
```bash
chmod +x run.sh
./run.sh
```

**Or directly:**
```bash
streamlit run app.py
```

### 6. Access the Application

Open your browser to: http://localhost:8501

## Troubleshooting

### Tesseract Not Found
- Ensure Tesseract is installed and in your PATH
- On Windows, you may need to add `C:\Program Files\Tesseract-OCR` to PATH

### API Key Error
- Verify `.env` file exists in `healthcare-genai` directory
- Check that `GEMINI_API_KEY` is set correctly
- Restart the application after creating `.env`

### Import Errors
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again
- Check Python version: `python --version` (should be 3.8+)

### Audio Transcription Slow
- First run downloads Whisper model (~150MB)
- Subsequent runs are faster
- Ensure stable internet connection for first run

## Testing

Run the smoke test to verify setup:

```bash
python tests/test_smoke.py
```

Expected output: `✅ Test passed!`

