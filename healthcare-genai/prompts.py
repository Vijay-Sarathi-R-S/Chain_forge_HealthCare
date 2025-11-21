# prompts.py

SOAP_TEMPLATE = """You are a clinical documentation specialist.
Return JSON that matches this Pydantic model:

ClinicalDoc = {{
  "soap": {{
    "subjective": "string",
    "objective": "string",
    "assessment": "string",
    "plan": "string"
  }},
  "discharge_summary": "string",
  "referral_letter": "string",
  "emr_json": "object"
}}

Only use facts from INPUT. Be concise and clinically clear.

INPUT:
<<<
{input_text}
>>>
"""

CLASSIFY_INSTRUCTIONS = """You will receive a clinical file and have tools:
- FileTypeDetectorTool to inspect bytes.

Use the tool and return ONLY valid JSON:
{"modality": "image"} or {"modality": "pdf"} or {"modality": "audio"} or {"modality": "text"}.
Do not add explanations.
"""
