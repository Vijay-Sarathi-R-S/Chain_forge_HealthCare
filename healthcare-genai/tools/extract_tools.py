# tools/extract_tools.py
from typing import Type
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

class ImageOCRSchema(BaseModel):
    bytes_b64: str = Field(...)

class PDFExtractSchema(BaseModel):
    bytes_b64: str = Field(...)

class AudioASRSchema(BaseModel):
    bytes_b64: str = Field(...)

class TextCleanSchema(BaseModel):
    text: str = Field(...)

class OCRTool(BaseTool):
    name: str = "OCR Tool"
    description: str = "Extracts text from images using Tesseract."
    args_schema: Type[BaseModel] = ImageOCRSchema
    def _run(self, bytes_b64: str) -> str:
        import base64
        import io
        from PIL import Image
        import pytesseract
        
        try:
            img_data = base64.b64decode(bytes_b64)
            img = Image.open(io.BytesIO(img_data))
            text = pytesseract.image_to_string(img)
            return text if text else "[No text detected in image]"
        except Exception as e:
            return f"[OCR Error: {str(e)}. Make sure Tesseract is installed and in PATH.]"

class PDFTextTool(BaseTool):
    name: str = "PDF Parser"
    description: str = "Extracts text from PDFs with pdfplumber."
    args_schema: Type[BaseModel] = PDFExtractSchema
    def _run(self, bytes_b64: str) -> str:
        import base64
        import io
        import pdfplumber
        
        try:
            raw = io.BytesIO(base64.b64decode(bytes_b64))
            chunks = []
            with pdfplumber.open(raw) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        chunks.append(text)
            result = "\n".join(chunks)
            return result if result else "[No text found in PDF]"
        except Exception as e:
            return f"[PDF Extraction Error: {str(e)}]"

class ASRTool(BaseTool):
    name: str = "ASR Tool"
    description: str = "Transcribes audio with faster-whisper."
    args_schema: Type[BaseModel] = AudioASRSchema
    _model = None
    def _ensure(self):
        if ASRTool._model is None:
            try:
                from faster_whisper import WhisperModel
                ASRTool._model = WhisperModel("base", device="cpu", compute_type="int8")
            except Exception as e:
                raise ImportError(
                    f"Failed to load Whisper model. Make sure faster-whisper is installed: {e}"
                )
    def _run(self, bytes_b64: str) -> str:
        import base64
        import tempfile
        import os
        
        self._ensure()
        raw = base64.b64decode(bytes_b64)
        
        # Create temporary file
        temp_file = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                f.write(raw)
                temp_file = f.name
            
            segments, _ = ASRTool._model.transcribe(temp_file, beam_size=5)
            transcript = " ".join(seg.text for seg in segments)
            return transcript
        finally:
            # Clean up temporary file
            if temp_file and os.path.exists(temp_file):
                try:
                    os.unlink(temp_file)
                except Exception:
                    pass

class TextCleanerTool(BaseTool):
    name: str = "Text Cleaner"
    description: str = "Normalizes whitespace and removes noise."
    args_schema: Type[BaseModel] = TextCleanSchema
    def _run(self, text: str) -> str:
        import re
        if not text:
            return ""
        # Normalize whitespace (multiple spaces/tabs/newlines to single space)
        cleaned = re.sub(r"\s+", " ", text)
        # Remove leading/trailing whitespace
        cleaned = cleaned.strip()
        # Remove any null bytes or other control characters (except newlines in content)
        cleaned = re.sub(r"[\x00-\x08\x0b-\x0c\x0e-\x1f]", "", cleaned)
        return cleaned
