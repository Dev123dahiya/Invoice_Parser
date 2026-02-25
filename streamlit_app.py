import importlib
import json
import os
from datetime import datetime
from pathlib import Path

import streamlit as st

from app.pdf_processor import PDFProcessor

st.set_page_config(page_title="Invoice Parser", page_icon="🧾", layout="wide")

st.title("Invoice Parser")
st.caption("Upload PDF bills/invoices, run OCR, and extract structured JSON using Groq.")

# Prefer Streamlit secrets in cloud, fallback to env/config.env behavior.
if "GROQ_API_KEY" in st.secrets and st.secrets["GROQ_API_KEY"]:
    os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]

INPUT_DOCS_DIR = Path("input/input_docs")
PROCESSED_DIR = Path("input/processed")
INPUT_DOCS_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


def load_groq_pipeline():
    module = importlib.import_module("app.groq_api_v2")
    env_key = os.getenv("GROQ_API_KEY")
    if env_key:
        module.GROQ_API_KEY = env_key
    return module.process_image, module.query_llm_groq


def process_pdf(uploaded_file):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_name = Path(uploaded_file.name).stem

    safe_filename = f"{pdf_name}_{timestamp}.pdf"
    pdf_path = INPUT_DOCS_DIR / safe_filename

    with open(pdf_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    output_dir = PROCESSED_DIR / f"{pdf_name}_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)

    processor = PDFProcessor()
    image_paths = processor.convert_pdf_to_images(
        pdf_path=str(pdf_path),
        output_dir=str(output_dir),
        pdf_name=pdf_name,
    )

    process_image, query_llm_groq = load_groq_pipeline()

    extracted = []
    for img_path in image_paths:
        ocr_text = process_image(img_path)
        if not ocr_text:
            extracted.append(
                {
                    "image": Path(img_path).name,
                    "json": {"error": "OCR failed for this page"},
                }
            )
            continue

        extracted.append(
            {
                "image": Path(img_path).name,
                "json": query_llm_groq(ocr_text),
            }
        )

    return {
        "pdf_name": uploaded_file.name,
        "saved_pdf_path": str(pdf_path),
        "image_output_dir": str(output_dir),
        "image_paths": image_paths,
        "extracted_json": extracted,
    }


uploaded_files = st.file_uploader(
    "Upload one or more PDF files",
    type=["pdf"],
    accept_multiple_files=True,
)

if st.button("Process Files", type="primary", disabled=not uploaded_files):
    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key or groq_key == "your_api_key_here":
        st.error("GROQ_API_KEY is missing. Add it to Streamlit secrets or environment variables.")
    else:
        all_results = []
        progress = st.progress(0, text="Starting processing...")

        for idx, file in enumerate(uploaded_files, start=1):
            progress.progress(
                int((idx - 1) * 100 / len(uploaded_files)),
                text=f"Processing {file.name} ({idx}/{len(uploaded_files)})",
            )

            with st.spinner(f"Extracting data from {file.name}..."):
                result = process_pdf(file)
                all_results.append(result)

        progress.progress(100, text="Completed")

        st.success(f"Processed {len(all_results)} file(s)")
        st.json({"uploaded_files": all_results})

        payload = json.dumps({"uploaded_files": all_results}, indent=2)
        st.download_button(
            "Download Results JSON",
            data=payload,
            file_name="invoice_parser_results.json",
            mime="application/json",
        )
