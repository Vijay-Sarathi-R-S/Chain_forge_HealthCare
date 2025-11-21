# 🏥 Healthcare GenAI - Clinical Documentation Wizard

An intelligent AI-powered system that automatically processes clinical files (audio, images, PDFs, text) and generates structured clinical documentation including SOAP notes, discharge summaries, referral letters, and EMR-compatible JSON.

## ✨ Features

- **Multi-Modal Input Support**: Process audio recordings, medical images, PDF documents, and text files
- **Intelligent File Detection**: Automatically identifies file type and modality
- **Advanced Extraction**: 
  - OCR for medical images
  - PDF text extraction
  - Audio transcription (ASR)
  - Text cleaning and normalization
- **Clinical Document Generation**:
  - SOAP Notes (Subjective, Objective, Assessment, Plan)
  - Discharge Summaries
  - Referral Letters
  - EMR-compatible JSON
- **Manager Agent Orchestration**: Intelligent coordination of specialized AI agents
- **PDF Export**: Download comprehensive clinical reports as PDF

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Tesseract OCR (for image processing)
  - **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
  - **macOS**: `brew install tesseract`
  - **Linux**: `sudo apt-get install tesseract-ocr`

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd healthcare-genai
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   # Copy the example file
   cp .env.example .env
   
   # Edit .env and add your Gemini API key
   # Get your API key from: https://makersuite.google.com/app/apikey
   ```

5. **Configure Tesseract (if using OCR):**
   - Windows: Add Tesseract to PATH or set `TESSDATA_PREFIX` environment variable
   - The path is usually: `C:\Program Files\Tesseract-OCR`

### Running the Application

```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## 📋 Usage

1. **Upload a Clinical File**: Click "Browse files" and select:
   - Audio files: `.wav`, `.mp3`, `.m4a`, `.flac`, `.ogg`
   - Image files: `.png`, `.jpg`, `.jpeg`, `.tiff`, `.bmp`, `.webp`
   - PDF files: `.pdf`
   - Text files: `.txt`, `.md`, `.rtf`

2. **Phase 1 - Input Understanding**: Click "Run Phase 1" to detect the file type

3. **Phase 2 - Content Extraction**: Click "Run Phase 2" to extract clinical text

4. **Phase 3 - Generate Documents**: Click "Generate Documents" to create:
   - SOAP Note
   - Discharge Summary
   - Referral Letter
   - EMR JSON
   - Manager Report

5. **Download Report**: Click "Download Clinical Report (PDF)" to save the complete documentation

## 🏗️ Architecture

The system uses a 3-phase pipeline with CrewAI agents:

- **Phase 1**: File Type Detection Agent
- **Phase 2**: Medical Text Extraction Agent (OCR/PDF/ASR)
- **Phase 3**: Clinical Documentation Agent (SOAP/Discharge/Referral)
- **Manager Agent**: Orchestrates the entire workflow

## 🛠️ Technology Stack

- **CrewAI**: Multi-agent orchestration framework
- **Streamlit**: Web interface
- **Gemini 1.5 Flash**: LLM for document generation
- **Tesseract OCR**: Image text extraction
- **PDFPlumber**: PDF text extraction
- **Faster-Whisper**: Audio transcription
- **ReportLab**: PDF generation
- **Pydantic**: Data validation

## 📁 Project Structure

```
healthcare-genai/
├── app.py                 # Streamlit web application
├── crew_pipeline.py       # CrewAI agents and pipeline
├── prompts.py             # Prompt templates
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── README.md             # This file
└── tools/
    ├── __init__.py
    ├── extract_tools.py  # OCR, PDF, ASR, Text cleaning tools
    └── file_tools.py     # File type detection tool
```

## 🔒 Security Notes

- Never commit your `.env` file with API keys
- Keep your Gemini API key secure
- This is a demonstration system - ensure HIPAA compliance for production use

## 🐛 Troubleshooting

**Issue**: Tesseract not found
- **Solution**: Install Tesseract and ensure it's in your PATH

**Issue**: API key error
- **Solution**: Check that `GEMINI_API_KEY` is set in your `.env` file

**Issue**: Import errors
- **Solution**: Ensure all dependencies are installed: `pip install -r requirements.txt`

**Issue**: Audio transcription slow
- **Solution**: First run downloads the Whisper model (~150MB). Subsequent runs are faster.

## 📝 License

This project is for demonstration purposes. Ensure compliance with healthcare regulations (HIPAA, etc.) before production use.

## 🤝 Contributing

This is a hackathon project. Feel free to extend and improve!

---

**Built with ❤️ for Healthcare Innovation**

