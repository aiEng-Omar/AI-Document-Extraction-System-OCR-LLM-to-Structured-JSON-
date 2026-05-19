import streamlit as st
from PIL import Image
import pytesseract
from dotenv import load_dotenv
import os
import json
from langchain_openai import ChatOpenAI

load_dotenv()

openrouter_api_key = os.getenv("OPENROUTER_API_KEY")

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

llm = ChatOpenAI(
    model="google/gemini-2.0-flash-001",
    api_key=openrouter_api_key,
    base_url="https://openrouter.ai/api/v1",
    temperature=0.3,
)

st.set_page_config(
    page_title="Invoice Extractor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0b1220 0%, #111827 45%, #1e1b4b 100%);
    color: white;
}

[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0b1220 0%, #111827 45%, #1e1b4b 100%);
}

[data-testid="stHeader"] {
    background: rgba(0, 0, 0, 0);
}

[data-testid="stToolbar"] {
    right: 1rem;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827 0%, #0f172a 100%);
}

.hero-card {
    background: linear-gradient(135deg, rgba(30,41,59,0.95), rgba(15,23,42,0.95));
    padding: 28px;
    border-radius: 22px;
    border: 1px solid rgba(255,255,255,0.08);
    box-shadow: 0 10px 30px rgba(0,0,0,0.30);
    margin-bottom: 24px;
    backdrop-filter: blur(6px);
}

.section-card {
    background: rgba(17,24,39,0.82);
    padding: 20px;
    border-radius: 18px;
    border: 1px solid rgba(255,255,255,0.08);
    box-shadow: 0 8px 24px rgba(0,0,0,0.22);
    margin-bottom: 18px;
    backdrop-filter: blur(6px);
}

.big-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 10px;
    color: white;
}

.sub-title {
    color: #d1d5db;
    font-size: 17px;
    line-height: 1.7;
}

.small-muted {
    color: #9ca3af;
    font-size: 14px;
}

.metric-box {
    background: rgba(15,23,42,0.78);
    border: 1px solid rgba(255,255,255,0.08);
    padding: 16px;
    border-radius: 16px;
    text-align: center;
    backdrop-filter: blur(6px);
}

.metric-title {
    color: #93c5fd;
    font-size: 13px;
}

.metric-value {
    color: white;
    font-size: 24px;
    font-weight: 700;
}

.stButton > button {
    width: 100%;
    border-radius: 14px;
    padding: 0.8rem 1rem;
    font-size: 16px;
    font-weight: 700;
    border: none;
    background: linear-gradient(90deg, #2563eb, #7c3aed);
    color: white;
    box-shadow: 0 8px 20px rgba(37,99,235,0.25);
}

.stDownloadButton > button {
    width: 100%;
    border-radius: 14px;
    padding: 0.8rem 1rem;
    font-size: 15px;
    font-weight: 700;
}

div[data-testid="stFileUploader"] {
    background: rgba(17,24,39,0.82);
    padding: 15px;
    border-radius: 16px;
    border: 1px dashed rgba(255,255,255,0.18);
}

textarea, .stTextInput input {
    background-color: rgba(17,24,39,0.9) !important;
    color: white !important;
}

h1, h2, h3, h4, h5, h6, p, label {
    color: white;
}

pre, code {
    border-radius: 12px !important;
}
</style>
""", unsafe_allow_html=True)


def extract_text_from_file(uploaded_file):
    try:
        image = Image.open(uploaded_file)
        gray_image = image.convert("L")
        extracted_text = pytesseract.image_to_string(gray_image).strip()
        return extracted_text
    except Exception as e:
        st.error(f"Error extracting text: {str(e)}")
        return None


def process_invoice_text(extracted_text):
    prompt = f"""
You are an invoice information extractor.
Extract information from the invoice text below and return ONLY valid JSON.

Try to return fields like:
- invoice_number
- invoice_date
- due_date
- vendor_name
- customer_name
- subtotal
- tax
- total
- currency
- items

Invoice text:
{extracted_text}
"""
    response = llm.invoke(prompt)
    result = response.content.strip()
    result = result.replace("```json", "").replace("```", "").strip()
    return result


st.markdown("""
<div class="hero-card">
    <div class="big-title">📄 AI Invoice Information Extractor</div>
    <div class="sub-title">
        Upload an invoice image, extract text using OCR, then convert it into structured JSON using OpenRouter.
        This design is cleaner, darker, and more professional for demos and portfolio projects.
    </div>
</div>
""", unsafe_allow_html=True)

col_a, col_b, col_c = st.columns(3)

with col_a:
    st.markdown("""
    <div class="metric-box">
        <div class="metric-title">OCR Engine</div>
        <div class="metric-value">Tesseract</div>
    </div>
    """, unsafe_allow_html=True)

with col_b:
    st.markdown("""
    <div class="metric-box">
        <div class="metric-title">LLM Provider</div>
        <div class="metric-value">OpenRouter</div>
    </div>
    """, unsafe_allow_html=True)

with col_c:
    st.markdown("""
    <div class="metric-box">
        <div class="metric-title">Output</div>
        <div class="metric-value">JSON</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

left_col, right_col = st.columns([1, 1.2], gap="large")

with left_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Upload Invoice")
    st.caption("Supported formats: PNG, JPG, JPEG")

    uploaded_file = st.file_uploader(
        "Choose an invoice image",
        type=["png", "jpg", "jpeg"],
        label_visibility="collapsed"
    )

    extract_clicked = st.button("✨ Extract Invoice Information")
    st.markdown('</div>', unsafe_allow_html=True)

    if uploaded_file is not None:
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        st.subheader("Preview")
        st.image(uploaded_file, caption="Uploaded Invoice", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

with right_col:
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("Results Panel")
    st.caption("Your extracted text and structured invoice data will appear here.")
    st.info("Upload an invoice and click the button to start processing.")
    st.markdown('</div>', unsafe_allow_html=True)

if uploaded_file is not None and extract_clicked:
    try:
        with st.spinner("Reading invoice image with OCR..."):
            extracted_text = extract_text_from_file(uploaded_file)

        if not extracted_text:
            st.error("No text could be extracted from this invoice.")
        else:
            with st.spinner("Sending extracted text to OpenRouter..."):
                result = process_invoice_text(extracted_text)
                json_data = json.loads(result)

            st.markdown('<div class="section-card">', unsafe_allow_html=True)
            st.subheader("Quick Summary")

            if isinstance(json_data, dict):
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Invoice #", str(json_data.get("invoice_number", "N/A")))
                c2.metric("Date", str(json_data.get("invoice_date", "N/A")))
                c3.metric("Vendor", str(json_data.get("vendor_name", "N/A")))
                c4.metric("Total", str(json_data.get("total", "N/A")))

            st.markdown('</div>', unsafe_allow_html=True)

            text_col, json_col = st.columns(2, gap="large")

            with text_col:
                st.markdown('<div class="section-card">', unsafe_allow_html=True)
                st.subheader("🔎 Extracted Text")
                st.text_area(
                    "OCR Text",
                    extracted_text,
                    height=350,
                    label_visibility="collapsed"
                )
                st.markdown('</div>', unsafe_allow_html=True)

            with json_col:
                st.markdown('<div class="section-card">', unsafe_allow_html=True)
                st.subheader("📋 Structured JSON")
                st.code(json.dumps(json_data, indent=2), language="json")
                st.download_button(
                    label="💾 Download JSON",
                    data=json.dumps(json_data, indent=4),
                    file_name="invoice_data.json",
                    mime="application/json"
                )
                st.markdown('</div>', unsafe_allow_html=True)

            st.success("Invoice processed successfully.")

    except json.JSONDecodeError:
        st.error("The model response was not valid JSON.")
        if 'result' in locals():
            st.code(result, language="json")
    except Exception as e:
        st.error(f"Error processing invoice: {str(e)}")

st.markdown("""
<br>
<div class="small-muted">
Built with Streamlit + Tesseract OCR + OpenRouter
</div>
""", unsafe_allow_html=True)