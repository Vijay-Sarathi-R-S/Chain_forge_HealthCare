import base64
import json
import os
from io import BytesIO

import streamlit as st
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from dotenv import load_dotenv

from crew_pipeline import (
    run_phase_1,
    run_phase_2,
    run_phase_3,
    run_full_with_manager,
    ClinicalDoc,
    ManagerReport,
)

# Load environment variables
load_dotenv()

# Check for API key
if not "AIzaSyDJIQGYAyZaFzrqOed7MfQmXB3iO3udzPA":
    st.error("⚠️ **GEMINI_API_KEY not found!** Please create a `.env` file with your Gemini API key.")
    st.info("Get your API key from: https://makersuite.google.com/app/apikey")
    st.stop()

st.set_page_config(
    page_title="Healthcare GenAI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better presentation
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .phase-box {
        padding: 1.5rem;
        border-radius: 10px;
        background-color: #f0f2f6;
        margin: 1rem 0;
    }
    .success-box {
        padding: 1rem;
        border-radius: 5px;
        background-color: #d4edda;
        border-left: 4px solid #28a745;
    }
    .info-box {
        padding: 1rem;
        border-radius: 5px;
        background-color: #d1ecf1;
        border-left: 4px solid #17a2b8;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🏥 Healthcare GenAI</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Clinical Documentation Wizard</div>', unsafe_allow_html=True)
st.markdown("---")

# Initialize session state
for key in ["phase", "p1", "p2"]:
    if key not in st.session_state:
        st.session_state[key] = {} if key != "phase" else 1

# Sidebar with instructions
with st.sidebar:
    st.header("📖 Instructions")
    st.markdown("""
    1. **Upload** a clinical file (audio, image, PDF, or text)
    2. **Phase 1**: Detect file type and modality
    3. **Phase 2**: Extract clinical text content
    4. **Phase 3**: Generate clinical documents
    
    **Supported Formats:**
    - 🎵 Audio: WAV, MP3, M4A, FLAC, OGG
    - 🖼️ Images: PNG, JPG, JPEG, TIFF, BMP, WEBP
    - 📄 Documents: PDF, TXT, MD, RTF
    """)
    
    st.markdown("---")
    st.header("🔄 Reset")
    if st.button("Start Over", use_container_width=True):
        for key in ["phase", "p1", "p2"]:
            if key in st.session_state:
                del st.session_state[key]
        st.session_state.phase = 1
        st.rerun()

# Main content area
st.header("📤 Step 1: Upload Clinical File")
uploaded = st.file_uploader(
    "Choose a file to process",
    type=[
        "wav", "mp3", "m4a", "flac", "ogg",
        "png", "jpg", "jpeg", "tiff", "bmp", "webp",
        "pdf", "txt", "md", "rtf",
    ],
    help="Upload a clinical file in any supported format",
    label_visibility="visible"
)

if uploaded:
    st.success(f"✅ File uploaded: **{uploaded.name}** ({uploaded.size:,} bytes)")

# ----- Phase 1 -----
if st.session_state.phase == 1:
    st.markdown("---")
    st.header("🔍 Phase 1: Input Understanding")
    st.markdown("**Detecting file type and modality...**")
    
    if uploaded and st.button("▶️ Run Phase 1", type="primary", use_container_width=True):
        with st.spinner("🔍 Analyzing file structure and content type..."):
            try:
                b64 = base64.b64encode(uploaded.getvalue()).decode()
                modality = run_phase_1(uploaded.name, b64)

                if not modality or modality.strip() == "":
                    st.error("❌ Phase 1 failed: Could not detect file modality.")
                    st.stop()

                st.session_state.p1 = {
                    "filename": uploaded.name,
                    "b64": b64,
                    "modality": modality.strip(),
                }
                
                modality_emoji = {
                    "audio": "🎵",
                    "image": "🖼️",
                    "pdf": "📄",
                    "text": "📝"
                }.get(modality.strip().lower(), "📋")
                
                st.markdown(f"""
                <div class="success-box">
                    <h4>✅ Phase 1 Complete!</h4>
                    <p><strong>Detected Modality:</strong> {modality_emoji} {modality.strip().title()}</p>
                </div>
                """, unsafe_allow_html=True)
                
                st.session_state.phase = 2
                st.rerun()
            except Exception as e:
                st.error(f"❌ Error in Phase 1: {e}")
                with st.expander("🔍 Error Details"):
                    st.exception(e)

# ----- Phase 2 -----
if st.session_state.phase == 2:
    st.markdown("---")
    st.header("📝 Phase 2: Content Extraction")
    modality = st.session_state.p1.get("modality", "unknown")
    
    modality_emoji = {
        "audio": "🎵",
        "image": "🖼️",
        "pdf": "📄",
        "text": "📝"
    }.get(modality.lower(), "📋")
    
    st.markdown(f"""
    <div class="info-box">
        <strong>Detected Modality:</strong> {modality_emoji} {modality.title()}
    </div>
    """, unsafe_allow_html=True)

    if st.button("▶️ Run Phase 2", type="primary", use_container_width=True):
        extraction_method = {
            "audio": "🎤 Transcribing audio...",
            "image": "👁️ Performing OCR...",
            "pdf": "📖 Extracting PDF text...",
            "text": "📝 Processing text..."
        }.get(modality.lower(), "🔄 Extracting content...")
        
        with st.spinner(extraction_method):
            try:
                text = run_phase_2(modality, st.session_state.p1["b64"])

                if not text or len(text.strip()) < 10:
                    st.error("❌ Phase 2 failed: Extracted text is too short or empty.")
                    with st.expander("📋 Extracted Content"):
                        st.code(text[:500] if text else "No content extracted")
                    st.stop()

                st.session_state.p2 = {"clean_text": text.strip()}
                st.markdown(f"""
                <div class="success-box">
                    <h4>✅ Phase 2 Complete!</h4>
                    <p><strong>Extracted Text Length:</strong> {len(text.strip()):,} characters</p>
                </div>
                """, unsafe_allow_html=True)
                
                st.session_state.phase = 3
                st.rerun()
            except Exception as e:
                st.error(f"❌ Error in Phase 2: {e}")
                with st.expander("🔍 Error Details"):
                    st.exception(e)

# ----- Phase 3 -----
if st.session_state.phase == 3:
    st.markdown("---")
    st.header("📋 Phase 3: Generate Clinical Documents")

    clean_text = st.session_state.p2.get("clean_text", "")
    
    with st.expander("📄 View Extracted Clinical Text", expanded=False):
        st.text_area("", clean_text, height=200, disabled=True, label_visibility="collapsed")
        st.caption(f"Total characters: {len(clean_text):,}")

    if st.button("🚀 Generate Clinical Documents", type="primary", use_container_width=True):
        with st.spinner("🤖 AI agents are generating your clinical documents... This may take a moment."):
            try:
                clinical_doc, mgr = run_full_with_manager(
                    st.session_state.p1["filename"],
                    st.session_state.p1["b64"],
                )

                st.balloons()
                st.markdown("""
                <div class="success-box">
                    <h3>🎉 Success! All clinical documents generated successfully!</h3>
                </div>
                """, unsafe_allow_html=True)
                st.markdown("---")

                # Display documents in tabs
                tab1, tab2, tab3, tab4, tab5 = st.tabs([
                    "📋 SOAP Note", 
                    "🏥 Discharge Summary", 
                    "✉️ Referral Letter", 
                    "💾 EMR JSON", 
                    "📊 Manager Report"
                ])
                
                with tab1:
                    st.markdown("### Subjective")
                    st.info(clinical_doc.soap.subjective)
                    st.markdown("### Objective")
                    st.info(clinical_doc.soap.objective)
                    st.markdown("### Assessment")
                    st.warning(clinical_doc.soap.assessment)
                    st.markdown("### Plan")
                    st.success(clinical_doc.soap.plan)
                
                with tab2:
                    st.markdown(clinical_doc.discharge_summary)
                
                with tab3:
                    st.markdown(clinical_doc.referral_letter)
                
                with tab4:
                    st.json(clinical_doc.emr_json)
                    st.download_button(
                        label="📥 Download EMR JSON",
                        data=json.dumps(clinical_doc.emr_json, indent=2),
                        file_name="emr_data.json",
                        mime="application/json"
                    )
                
                with tab5:
                    st.markdown("### Processing Status")
                    status_color = "🟢" if mgr.status == "success" else "🟡"
                    st.markdown(f"**Status:** {status_color} {mgr.status.title()}")
                    st.markdown(f"**Detected Modality:** {mgr.modality.title()}")
                    st.markdown(f"**Extracted Text Length:** {mgr.text_length:,} characters")
                    st.markdown("### Summary")
                    st.info(mgr.summary)

                # Helper function to escape HTML and handle special characters
                def escape_html(text):
                    if not text:
                        return ""
                    # Replace common HTML entities and escape special chars
                    text = str(text).replace("&", "&amp;")
                    text = text.replace("<", "&lt;")
                    text = text.replace(">", "&gt;")
                    return text
                
                # ---- PDF generation ----
                pdf_buffer = BytesIO()
                pdf_doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
                styles = getSampleStyleSheet()
                title_style = ParagraphStyle(
                    "Title",
                    parent=styles["Heading1"],
                    fontSize=18,
                    spaceAfter=12,
                )
                heading_style = ParagraphStyle(
                    "Heading",
                    parent=styles["Heading2"],
                    fontSize=14,
                    spaceAfter=8,
                )
                body_style = styles["BodyText"]

                story = []
                story.append(Paragraph("Clinical Documentation Report", title_style))
                story.append(Spacer(1, 0.2 * inch))
                
                story.append(Paragraph("SOAP Note", heading_style))
                story.append(Paragraph(f"<b>Subjective:</b> {escape_html(clinical_doc.soap.subjective)}", body_style))
                story.append(Paragraph(f"<b>Objective:</b> {escape_html(clinical_doc.soap.objective)}", body_style))
                story.append(Paragraph(f"<b>Assessment:</b> {escape_html(clinical_doc.soap.assessment)}", body_style))
                story.append(Paragraph(f"<b>Plan:</b> {escape_html(clinical_doc.soap.plan)}", body_style))
                story.append(Spacer(1, 0.2 * inch))

                story.append(Paragraph("Discharge Summary", heading_style))
                story.append(Paragraph(escape_html(clinical_doc.discharge_summary), body_style))
                story.append(Spacer(1, 0.2 * inch))

                story.append(Paragraph("Referral Letter", heading_style))
                story.append(Paragraph(escape_html(clinical_doc.referral_letter), body_style))
                story.append(Spacer(1, 0.2 * inch))

                story.append(Paragraph("Manager Agent Report", heading_style))
                story.append(Paragraph(f"Status: {escape_html(mgr.status)}", body_style))
                story.append(Paragraph(f"Modality: {escape_html(mgr.modality)}", body_style))
                story.append(Paragraph(f"Extracted text length: {mgr.text_length}", body_style))
                story.append(Paragraph(f"Summary: {escape_html(mgr.summary)}", body_style))

                pdf_doc.build(story)
                pdf_bytes = pdf_buffer.getvalue()

                st.markdown("---")
                st.markdown("### 📥 Download Complete Report")
                st.download_button(
                    label="📄 Download Clinical Report (PDF)",
                    data=pdf_bytes,
                    file_name=f"clinical_report_{st.session_state.p1['filename'].split('.')[0]}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary"
                )

            except Exception as e:
                st.error(f"❌ Error in Phase 3: {e}")
                with st.expander("🔍 Error Details"):
                    st.exception(e)
