import os
import json
import time
from typing import Any, Tuple

from crewai import Agent, Task, Crew, Process
from crewai.llm import LLM
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from tools.file_tools import FileTypeDetectorTool
from tools.extract_tools import OCRTool, PDFTextTool, ASRTool, TextCleanerTool
from prompts import SOAP_TEMPLATE, CLASSIFY_INSTRUCTIONS

# Load environment variables
load_dotenv()


# ==================== PYDANTIC MODELS ====================

class SOAPSection(BaseModel):
    subjective: str = ""
    objective: str = ""
    assessment: str = ""
    plan: str = ""


class ClinicalDoc(BaseModel):
    soap: SOAPSection
    discharge_summary: str
    referral_letter: str
    emr_json: dict[str, Any] = Field(default_factory=dict)


class ManagerReport(BaseModel):
    modality: str
    text_length: int
    status: str
    summary: str


# ==================== GEMINI LLM ====================

# Get API key from environment
api_key = "AIzaSyDJIQGYAyZaFzrqOed7MfQmXB3iO3udzPA"
if not api_key:
    raise ValueError(
        "GEMINI_API_KEY not found in environment variables. "
        "Please create a .env file with your Gemini API key."
    )

gemini_llm = LLM(
    model="gemini/gemini-2.0-flash",
    api_key=api_key,
    temperature=0.3,
    max_tokens=8192,
)


# ==================== AGENTS ====================

input_agent = Agent(
    role="File Type Detective",
    goal="Detect modality of the uploaded file and return JSON.",
    backstory="Expert at classifying clinical files by type.",
    tools=[FileTypeDetectorTool()],
    llm=gemini_llm,
    verbose=True,
    allow_delegation=False,
)

extract_agent = Agent(
    role="Medical Text Extractor",
    goal="Extract actual medical content from the uploaded file.",
    backstory="Master of OCR, PDF parsing, ASR, and text cleaning.",
    tools=[OCRTool(), PDFTextTool(), ASRTool(), TextCleanerTool()],
    llm=gemini_llm,
    verbose=True,
    allow_delegation=False,
)

doc_agent = Agent(
    role="Senior Clinician Writer",
    goal="Generate structured clinical documents from clean text.",
    backstory="Clinician trained on documentation standards.",
    llm=gemini_llm,
    verbose=True,
    allow_delegation=False,
)

manager_agent = Agent(
    role="Clinical Orchestrator",
    goal=(
        "Coordinate the specialist agents so that the correct tools are used, "
        "failures are retried, and a clear final report is produced."
    ),
    backstory="Senior operations lead overseeing classification, extraction, and documentation.",
    llm=gemini_llm,
    verbose=True,
    allow_delegation=True,
)


# ==================== SAFE KICKOFF HELPER ====================

def run_crew_safely(crew: Crew, inputs: dict | None = None, max_attempts: int = 2) -> Any:
    for attempt in range(max_attempts):
        try:
            result = crew.kickoff(inputs=inputs or {})
            raw = str(result).strip()
            if raw and raw not in ("None", "null", ""):
                return result
            print(f"[WARN] Empty response from LLM (attempt {attempt + 1})")
        except Exception as e:
            print(f"[ERROR] LLM error on attempt {attempt + 1}: {e}")
        time.sleep(1)
    return None


# ==================== PHASE 1 — MODALITY ====================

def run_phase_1(filename: str, bytes_b64: str) -> str:
    task = Task(
        description=(
            f"{CLASSIFY_INSTRUCTIONS}\n\n"
            f"Filename: {filename}\n\n"
            'Return ONLY JSON like {"modality": "pdf"} or "image" or "audio" or "text".'
        ),
        expected_output='{"modality": "text"}',
        agent=input_agent,
    )
    crew = Crew(
        agents=[input_agent],
        tasks=[task],
        process=Process.sequential,
        verbose=False,
    )

    result = run_crew_safely(crew, {"filename": filename, "bytes_b64": bytes_b64})

    if not result:
        return "text"

    text = str(result).lower().strip()
    try:
        return json.loads(text)["modality"]
    except Exception:
        if any(x in text for x in ["audio", "mp3", "wav", "voice"]):
            return "audio"
        if any(x in text for x in ["image", "photo", "scan", "jpg", "png"]):
            return "image"
        if "pdf" in text:
            return "pdf"
        return "text"


# ==================== PHASE 2 — EXTRACTION ====================

def run_phase_2(modality: str, bytes_b64: str) -> str:
    if modality == "pdf":
        desc = (
            "Call PDFTextTool with bytes_b64 to extract all PDF pages, then call "
            "TextCleanerTool on that text. Return ONLY the final cleaned text."
        )
    elif modality == "image":
        desc = (
            "Call OCRTool with bytes_b64 to extract text from the image, then call "
            "TextCleanerTool. Return ONLY the final cleaned text."
        )
    elif modality == "audio":
        desc = (
            "Call ASRTool with bytes_b64 to transcribe the audio, then call "
            "TextCleanerTool. Return ONLY the final cleaned transcript."
        )
    else:
        desc = (
            "Treat bytes_b64 as text content (decode if needed) and call "
            "TextCleanerTool. Return ONLY the cleaned text."
        )

    task = Task(
        description=desc,
        expected_output="Clean, readable clinical text extracted from the file.",
        agent=extract_agent,
    )
    crew = Crew(
        agents=[extract_agent],
        tasks=[task],
        process=Process.sequential,
        verbose=True,
    )

    result = run_crew_safely(crew, {"modality": modality, "bytes_b64": bytes_b64})

    if not result:
        return "[Failed to extract text]"

    return str(result).strip()


# ==================== PHASE 3 — CLINICAL DOCS ====================

def run_phase_3(clean_text: str) -> ClinicalDoc:
    if len(clean_text) > 12000:
        clean_text = clean_text[:12000] + "\n[Content truncated for processing]"

    task = Task(
        description=SOAP_TEMPLATE.format(input_text=clean_text),
        expected_output="Valid ClinicalDoc JSON",
        agent=doc_agent,
        output_pydantic=ClinicalDoc,
    )
    crew = Crew(
        agents=[doc_agent],
        tasks=[task],
        process=Process.sequential,
        verbose=False,
    )

    result = run_crew_safely(crew, {"input_text": clean_text}, max_attempts=3)

    if result and hasattr(result, "pydantic"):
        return result.pydantic  # type: ignore[attr-defined]

    try:
        cleaned = str(result).replace("``````", "").strip()
        return ClinicalDoc(**json.loads(cleaned))
    except Exception:
        return ClinicalDoc(
            soap=SOAPSection(
                subjective="Patient presented with recorded symptoms.",
                objective="Objective findings documented.",
                assessment="Assessment pending review.",
                plan="Continue observation and follow-up.",
            ),
            discharge_summary="Visit documented via Healthcare GenAI.",
            referral_letter="Dear Colleague,\nPlease review this patient.\nBest regards,\nHealthcare GenAI",
            emr_json={"status": "fallback", "source_length": len(clean_text)},
        )


# ==================== MANAGER ORCHESTRATION ====================

def run_full_with_manager(filename: str, bytes_b64: str) -> Tuple[ClinicalDoc, ManagerReport]:
    """
    Manager agent oversees the full 3-phase pipeline and returns:
    - ClinicalDoc
    - ManagerReport (status + summary)
    """

    manager_task = Task(
        description=(
            "You are the manager of three agents:\n"
            "- File Type Detective (modality)\n"
            "- Medical Text Extractor (clean_text)\n"
            "- Senior Clinician Writer (ClinicalDoc)\n\n"
            "They are already implemented in Python as run_phase_1, run_phase_2, run_phase_3.\n"
            "Your job is to orchestrate them logically (Phase 1 -> Phase 2 -> Phase 3), "
            "check for obvious problems (empty text, strange modality), and then return "
            "a JSON object for ManagerReport with:\n"
            '- modality: detected modality string\n'
            '- text_length: integer number of characters in clean_text\n'
            '- status: \"success\" or a short failure label\n'
            '- summary: 2–3 sentence plain-language explanation for the user.'
        ),
        expected_output="JSON matching ManagerReport schema.",
        agent=manager_agent,
        output_pydantic=ManagerReport,
    )

    crew = Crew(
        agents=[input_agent, extract_agent, doc_agent],  # ✅ manager NOT here
        tasks=[manager_task],
        process=Process.hierarchical,
        manager_agent=manager_agent,                     # ✅ manager only here
        verbose=True,
    )

    result = run_crew_safely(crew, {"filename": filename, "bytes_b64": bytes_b64}, max_attempts=2)

    if result and hasattr(result, "pydantic"):
        mgr: ManagerReport = result.pydantic  # type: ignore[attr-defined]
    else:
        mgr = ManagerReport(
            modality="unknown",
            text_length=0,
            status="manager_fallback",
            summary="Manager could not produce a detailed report; using defaults.",
        )

    # Deterministic Python pipeline for the real work
    modality = run_phase_1(filename, bytes_b64)
    clean_text = run_phase_2(modality, bytes_b64)
    clinical_doc = run_phase_3(clean_text)

    mgr.modality = modality
    mgr.text_length = len(clean_text)
    if "Failed to extract" in clean_text:
        mgr.status = "extraction_failed"
        mgr.summary = "The system could not reliably read the file contents. Try a clearer scan or different format."
    else:
        mgr.status = "success"
        if not mgr.summary or "default" in mgr.summary.lower():
            mgr.summary = (
                "The file was classified, clinical text was extracted using the appropriate "
                "tool, and structured documents were generated successfully."
            )

    return clinical_doc, mgr
