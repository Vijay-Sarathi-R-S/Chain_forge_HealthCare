# tools/file_tools.py

from typing import Type
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import mimetypes
import imghdr


class DetectInputSchema(BaseModel):
    filename: str = Field(..., description="Original uploaded filename")
    bytes_b64: str = Field(..., description="Base64-encoded file content")


class FileTypeDetectorTool(BaseTool):
    name: str = "File Type Detector"
    description: str = "Detects whether content is audio, image, pdf, or text."
    args_schema: Type[BaseModel] = DetectInputSchema

    def _run(self, filename: str, bytes_b64: str) -> dict:
        import base64
        import magic

        raw = base64.b64decode(bytes_b64)
        mime = None

        try:
            mime = magic.from_buffer(raw, mime=True)
        except Exception as e:
            # Fallback to mimetypes if python-magic fails
            try:
                mime = mimetypes.guess_type(filename)[0]
            except Exception:
                pass

        ext = (filename.rsplit(".", 1)[-1] if "." in filename else "").lower()

        # Determine modality based on extension and MIME type
        if ext in {"wav", "mp3", "m4a", "flac", "ogg"} or (mime and "audio" in mime):
            modality = "audio"
        elif ext in {"png", "jpg", "jpeg", "tiff", "bmp", "webp"}:
            modality = "image"
        elif mime and "image" in mime:
            modality = "image"
        elif imghdr.what(None, h=raw):
            modality = "image"
        elif ext == "pdf" or (mime and "pdf" in mime):
            modality = "pdf"
        else:
            modality = "text"

        return {"modality": modality, "mime": mime or "unknown", "ext": ext}
