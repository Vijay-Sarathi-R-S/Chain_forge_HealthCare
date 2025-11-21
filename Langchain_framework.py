# app.py — MEDSCRIBE SECURE PRO (Enhanced Professional UI)

import streamlit as st
from PIL import Image
import google.generativeai as genai
import PyPDF2
import io
import os
from datetime import datetime

# LangChain
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# PDF & DOCX
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from docx import Document

# ====================== CONFIG ======================
st.set_page_config(
    page_title="MedScribe Secure Pro",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for professional hospital UI
st.markdown("""
<style>
    /* Main container styling */
    .main {
        background-color: #f8fafc;
    }
    
    /* Header styling */
    .hospital-header {
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .hospital-title {
        color: white;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
        text-align: center;
    }
    
    .hospital-subtitle {
        color: #e0e7ff;
        font-size: 1.1rem;
        text-align: center;
        margin-top: 0.5rem;
    }
    
    /* Card styling */
    .info-card {
        background: white;
        padding: 1.5rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        border-left: 4px solid #3b82f6;
        margin-bottom: 1.5rem;
    }
    
    /* Status indicators */
    .status-badge {
        display: inline-block;
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    .status-ready {
        background-color: #dcfce7;
        color: #166534;
    }
    
    .status-pending {
        background-color: #fef3c7;
        color: #92400e;
    }
    
    /* File upload area */
    .stFileUploader {
        background: white;
        padding: 2rem;
        border-radius: 8px;
        border: 2px dashed #cbd5e1;
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
        color: white;
        font-weight: 600;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        border: none;
        box-shadow: 0 4px 6px rgba(59, 130, 246, 0.3);
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(59, 130, 246, 0.4);
    }
    
    /* Download section */
    .download-section {
        background: white;
        padding: 2rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
        margin-top: 2rem;
    }
    
    /* Preview section */
    .preview-container {
        background: white;
        padding: 2rem;
        border-radius: 8px;
        margin-top: 2rem;
        border: 1px solid #e2e8f0;
    }
    
    /* Instructions */
    .instruction-step {
        display: flex;
        align-items: center;
        margin-bottom: 1rem;
        padding: 1rem;
        background: #f1f5f9;
        border-radius: 6px;
    }
    
    .step-number {
        background: #3b82f6;
        color: white;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        margin-right: 1rem;
        flex-shrink: 0;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #64748b;
        padding: 2rem;
        margin-top: 3rem;
        border-top: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

# Secrets
os.makedirs(".streamlit", exist_ok=True)
secrets_path = ".streamlit/secrets.toml"
if not os.path.exists(secrets_path):
    with open(secrets_path, "w") as f:
        f.write('GEMINI_API_KEY = "AIzaSyAvGZcDvQOtPdZ80Rekeya14zvB6eliTbc"\n')

try:
    GEMINI_KEY = st.secrets["GEMINI_API_KEY"]
    if len(GEMINI_KEY) < 30: GEMINI_KEY = None
except:
    GEMINI_KEY = None

# ====================== HEADER ======================
st.markdown("""
<div class="hospital-header">
    <h1 class="hospital-title">ChainForge SOAP Report Generator </h1>
    <p class="hospital-subtitle">Professional Clinical Documentation System</p>
</div>
""", unsafe_allow_html=True)

# ====================== API KEY SETUP ======================
if not GEMINI_KEY:
    st.markdown('<div class="info-card">', unsafe_allow_html=True)
    st.markdown('<span class="status-badge status-pending">⚠️ Setup Required</span>', unsafe_allow_html=True)
    st.markdown("### System Configuration")
    st.markdown("Please enter your Gemini API key to activate the system.")
    key = st.text_input("Gemini API Key:", type="password", placeholder="Enter your API key here")
    if st.button("🔐 Activate System"):
        if key and len(key) > 30:
            with open(secrets_path, "w") as f:
                f.write(f'GEMINI_API_KEY = "{key}"\n')
            st.success("✅ System activated successfully! Please refresh the page.")
        else:
            st.error("❌ Invalid API key. Please check and try again.")
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()
else:
    
    st.markdown('<span class="status-badge status-ready">✅ System Ready</span>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# ====================== LANGCHAIN SETUP ======================
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=GEMINI_KEY,
    temperature=0.1,
    max_tokens=2000
)

parser = StrOutputParser()

# ====================== PROMPTS ======================

REDACTION_PROMPT =  """
Write a formal medical referral letter based entirely on the redacted clinical information provided below.
Do not add any PHI or fabricate clinical details.
If any information is missing, indicate: Information not provided.

Structure:

Introduction
- Purpose of referral
- Specialty requested

Clinical Summary
- Key symptoms
- Relevant history
- Examination findings
- Investigations performed
- Working diagnosis

Reason for Referral
- Specify what evaluation or intervention is being requested

Current Treatment or Medications

Recommendations to Specialist

Closing Note

Rules:
Maintain a professional and respectful clinical tone.
Keep the letter concise and actionable for the receiving specialist.
Do not introduce PHI or identifiers.
Do not invent vitals, labs, or events not provided in the source text.
Return only the referral letter.
Do not use stars, markdown, or special symbols but use bold text in headings.
also provide headings that match to the contet that is meaningful to the content. 

Source text:
{text}
"""

SOAP_PROMPT = """
Write a complete, medically accurate SOAP note based only on the following redacted clinical information.
Do not hallucinate any facts. Only infer what is medically reasonable from the provided text.

The SOAP structure must be:

S – Subjective
• Chief complaint
• History of Present Illness (HPI)
• Symptoms reported
• Relevant medical history
• Patient-reported issues or progress

O – Objective
• Vitals (only if present)
• Physical exam findings
• Lab results
• Imaging results
• Clinically relevant observations

A – Assessment
• Working diagnosis
• Differential diagnoses
• Clinical reasoning based strictly on the provided text

P – Plan
• Recommended investigations
• Medications if medically appropriate
• Procedures if relevant
• Follow-up instructions
• Safety considerations

Rules:

Do not add any PHI.

Do not invent vitals, labs, imaging, timelines, or new symptoms.

If a section is missing data, write: Information not provided.

Use clinical, professional, and concise language.

Do not use special characters such as stars or bold formatting.

Return only the final SOAP note.

Do not use bold text, stars, markdown, or special symbols.

also provide headings that match to the contet that is meaningful to the content. 

Source text:
{text}
"""

DISCHARGE_PROMPT = """
Generate a complete and professional hospital discharge summary strictly from the redacted clinical information provided below.

If any section lacks information, write: Information not provided.

Mandatory Sections:

Reason for Admission

Pertinent History and Initial Presentation

Hospital Course

Key Findings

Consultations (only if mentioned in the source text)

Procedures Performed

Medications on Admission versus Discharge

Discharge Condition

Discharge Plan and Instructions

Follow-up Recommendations

Red Flags for Return to Hospital

Rules:

Do not add PHI or identifiable information.

Do not invent vitals, labs, imaging findings, procedures, or symptoms.

Use concise and clinically accurate language.

Organize the output using the headings exactly as listed.

Return only the discharge summary in plain text with no special symbols or formatting.

Do not use bold text, stars, markdown, or special symbols.

Source text:
{text}
"""

REFERRAL_PROMPT = """
WWrite a formal medical referral letter based entirely on the redacted clinical information provided below.
Do not add any PHI or fabricate clinical details.
If any information is missing, indicate: Information not provided.

Structure:

Introduction
• Purpose of referral
• Specialty requested

Clinical Summary
• Key symptoms
• Relevant history
• Examination findings
• Investigations performed
• Working diagnosis

Reason for Referral
• Specify what evaluation or intervention is being requested

Current Treatment or Medications

Recommendations to Specialist

Closing Note

Rules:

Maintain a professional and respectful clinical tone.

Keep the letter concise and actionable for the receiving specialist.

Do not introduce PHI or identifiers.

Do not invent vitals, labs, or events not provided in the source text.

Return only the referral letter.

Do not use bold text, stars, markdown, or special symbols.

Source text:
{text}
"""

# LangChain chains
redact_chain = {"text": RunnablePassthrough()} | ChatPromptTemplate.from_template(REDACTION_PROMPT) | llm | parser
soap_chain = {"text": RunnablePassthrough()} | ChatPromptTemplate.from_template(SOAP_PROMPT) | llm | parser
discharge_chain = {"text": RunnablePassthrough()} | ChatPromptTemplate.from_template(DISCHARGE_PROMPT) | llm | parser
referral_chain = {"text": RunnablePassthrough()} | ChatPromptTemplate.from_template(REFERRAL_PROMPT) | llm | parser

# ====================== FILE PROCESSING ======================
def extract_text_from_files(files):
    full_text = ""
    for file in files:
        if file.type == "application/pdf":
            reader = PyPDF2.PdfReader(file)
            text = "\n".join([p.extract_text() or "" for p in reader.pages])
            full_text += f"\n\n--- {file.name} ---\n{text}"
        else:
            img = Image.open(file)
            ocr = genai.GenerativeModel("gemini-2.0-flash").generate_content(
                ["Extract ALL text exactly as written.", img]
            ).text
            full_text += f"\n\n--- OCR {file.name} ---\n{ocr}"
    return full_text

# ====================== INSTRUCTIONS ======================
st.markdown("### 📋 Instructions")
st.markdown("""
<div class="instruction-step">
    <div class="step-number">1</div>
    <div>Upload patient documents (medical records, lab reports, imaging results)</div>
</div>
<div class="instruction-step">
    <div class="step-number">2</div>
    <div>Click "Generate Clinical Reports" to process the documents</div>
</div>
<div class="instruction-step">
    <div class="step-number">3</div>
    <div>Review the generated reports and download in your preferred format</div>
</div>
""", unsafe_allow_html=True)

# ====================== FILE UPLOAD ======================
st.markdown("### 📁 Document Upload")
files = st.file_uploader(
    "Upload Patient Documents",
    type=["png", "jpg", "jpeg", "pdf"],
    accept_multiple_files=True,
    help="Supported formats: PDF, PNG, JPG, JPEG"
)

if files:
    st.markdown(f"**{len(files)} file(s) uploaded successfully**")
    with st.expander("📄 View uploaded files"):
        for idx, file in enumerate(files, 1):
            st.text(f"{idx}. {file.name} ({file.type})")

# ====================== GENERATION ======================
if files and GEMINI_KEY:
    st.markdown("---")
    if st.button("🚀 Generate Clinical Reports", type="primary"):
        with st.spinner("⏳ Processing documents and generating reports..."):
            try:
                raw_text = extract_text_from_files(files)
                
                # Progress tracking
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                status_text.text("Generating SOAP Note...")
                progress_bar.progress(25)
                soap = soap_chain.invoke(raw_text)
                
                status_text.text("Generating Discharge Summary...")
                progress_bar.progress(50)
                discharge = discharge_chain.invoke(raw_text)
                
                status_text.text("Generating Referral Letter...")
                progress_bar.progress(75)
                referral = referral_chain.invoke(raw_text)
                
                status_text.text("Preparing documents...")
                progress_bar.progress(90)

                # ====================== PDF ======================
                def create_pdf():
                    buffer = io.BytesIO()
                    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=80)
                    styles = getSampleStyleSheet()
                    styles.add(ParagraphStyle(
                        name="TitleBlue",
                        parent=styles["Title"],
                        fontSize=22,
                        textColor=colors.HexColor("#1e40af"),
                        alignment=1,
                        spaceAfter=30
                    ))

                    story = [
                        Paragraph("ChainForge SOAP Report Generator ", styles["TitleBlue"]),
                        Paragraph("Clinical Report", styles["Title"]),
                        Spacer(1, 20),
                        Paragraph(f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}", styles["Normal"]),
                        Spacer(1, 30),
                        Paragraph("SOAP NOTE", styles["Heading1"]),
                        Paragraph(soap.replace("\n", "<br/>"), styles["Normal"]),
                        Spacer(1, 20),
                        Paragraph("DISCHARGE SUMMARY", styles["Heading1"]),
                        Paragraph(discharge.replace("\n", "<br/>"), styles["Normal"]),
                        Spacer(1, 20),
                        Paragraph("REFERRAL LETTER", styles["Heading1"]),
                        Paragraph(referral.replace("\n", "<br/>"), styles["Normal"]),
                    ]
                    doc.build(story)
                    return buffer.getvalue()

                # ====================== DOCX ======================
                def create_docx():
                    doc = Document()
                    doc.add_heading("ChainForge SOAP Report Generator  – Clinical Report", 0)
                    doc.add_paragraph(f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')}")
                    doc.add_heading("SOAP Note", 1)
                    doc.add_paragraph(soap)
                    doc.add_heading("Discharge Summary", 1)
                    doc.add_paragraph(discharge)
                    doc.add_heading("Referral Letter", 1)
                    doc.add_paragraph(referral)
                    buffer = io.BytesIO()
                    doc.save(buffer)
                    return buffer.getvalue()

                pdf = create_pdf()
                docx = create_docx()
                
                progress_bar.progress(100)
                status_text.empty()
                progress_bar.empty()

                st.success("✅ Reports generated successfully!")

                # ====================== DOWNLOAD SECTION ======================
                st.markdown('<div class="download-section">', unsafe_allow_html=True)
                st.markdown("### 📥 Download Reports")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.download_button(
                        "📄 Download PDF",
                        pdf,
                        f"Clinical_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                        "application/pdf",
                        use_container_width=True
                    )
                with col2:
                    st.download_button(
                        "📝 Download DOCX",
                        docx,
                        f"Clinical_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.docx",
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )
                st.markdown('</div>', unsafe_allow_html=True)

                # ====================== PREVIEW ======================
                st.markdown('<div class="preview-container">', unsafe_allow_html=True)
                st.markdown("### 👁️ Report Preview")
                
                tab1, tab2, tab3 = st.tabs(["SOAP Note", "Discharge Summary", "Referral Letter"])
                
                with tab1:
                    st.text_area("SOAP Note", soap, height=400, disabled=True)
                
                with tab2:
                    st.text_area("Discharge Summary", discharge, height=400, disabled=True)
                
                with tab3:
                    st.text_area("Referral Letter", referral, height=400, disabled=True)
                
                st.markdown('</div>', unsafe_allow_html=True)

            except Exception as e:
                st.error(f"❌ Error during processing: {str(e)}")
                st.info("Please check your documents and try again.")

# ====================== FOOTER ======================
st.markdown("""
<div class="footer">
    <p><strong>ChainForge SOAP Report Generator </strong> | Professional Clinical Documentation System</p>
    <p>Powered by LangChain & Google Gemini AI | HIPAA-Compliant Design</p>
</div>
""", unsafe_allow_html=True)
