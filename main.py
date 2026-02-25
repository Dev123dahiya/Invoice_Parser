from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import shutil
from datetime import datetime
from pathlib import Path
import uuid
from app.pdf_processor import PDFProcessor
from app.groq_api_v2 import process_image, query_llm_groq
import logging
from app.gemini_metadata import extract_receipt_data
from app.compare_json import compare_jsons
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('upload.log')
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="OCR Input System", description="Modular OCR input system for PDF processing")

# Create necessary directories
INPUT_DOCS_DIR = Path("input/input_docs")
PROCESSED_DIR = Path("input/processed")

# Ensure directories exist
INPUT_DOCS_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

app.mount("/css", StaticFiles(directory="css"), name="css")
app.mount("/js", StaticFiles(directory="js"), name="js")
app.mount("/assets", StaticFiles(directory="assets"), name="assets")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # You can restrict this later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "OCR Input System is running"}

@app.get("/ui")
async def ui():
    return FileResponse("index.html")

@app.post("/upload")
async def upload_pdfs(files: list[UploadFile] = File(...)):
    """
    Upload one or more PDF files and extract images from each page
    but try uisng a single file that is recommended to be a single page pdf for the ocr.
    
    """
    try:
        logger.info(f"Starting upload process for {len(files)} files")
        
        uploaded_files = []
        
        for file in files:
            try:
                # Validate file type
                if not file.filename.lower().endswith('.pdf'):
                    logger.warning(f"Skipping non-PDF file: {file.filename}")
                    continue
                
                logger.info(f"Processing file: {file.filename}")
                
                # Generate timestamp for organization
                timestamp = datetime.now().strftime("%Y%m%d_%H%M")
                
                # Get PDF name without extension
                pdf_name = Path(file.filename).stem
                
                # Create timestamped folder name
                folder_name = f"{pdf_name}_{timestamp}"
                
                # Save PDF to input/input_docs folder with original filename
                pdf_path = INPUT_DOCS_DIR / file.filename
                with open(pdf_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)
                
                logger.info(f"Saved PDF to: {pdf_path}")
                
                # Create folder for processed images
                images_folder = PROCESSED_DIR / folder_name
                images_folder.mkdir(parents=True, exist_ok=True)
                
                logger.info(f"Created image folder: {images_folder}")
                
                # Process PDF and extract images
                pdf_processor = PDFProcessor()
                image_paths = pdf_processor.convert_pdf_to_images(
                    pdf_path=str(pdf_path),
                    output_dir=str(images_folder),
                    pdf_name=pdf_name
                )
                
                # OCR + LLM JSON extraction
                image_json_results = []
                for img_path in image_paths:
                    ocr_text = process_image(img_path)
                    if not ocr_text:
                        logger.warning(f"OCR failed for {img_path}")
                        continue

                    structured_json = query_llm_groq(ocr_text)
                    image_json_results.append({
                        "image": os.path.basename(img_path),
                        "json": structured_json
                    })

                # Create response data for this file
                file_data = {
                    "pdf_name": file.filename,
                    "saved_pdf_path": str(pdf_path),
                    "image_output_dir": str(images_folder) + "/",
                    "image_paths": image_paths,
                    "extracted_json": image_json_results
                }
                
                uploaded_files.append(file_data)
                logger.info(f"Successfully processed {file.filename} with {len(image_paths)} pages")
                
            except Exception as e:
                logger.error(f"Error processing file {file.filename}: {str(e)}")
                # Continue with other files even if one fails
                continue
        
        if not uploaded_files:
            raise HTTPException(status_code=400, detail="No valid PDF files were processed")
        
        logger.info(f"Upload process completed. Successfully processed {len(uploaded_files)} files")
        
        return JSONResponse({
            "uploaded_files": uploaded_files
        })
        
    except Exception as e:
        logger.error(f"Error in upload process: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing PDFs: {str(e)}")

@app.get("/files")
async def list_files():
    """
    List all uploaded PDFs and their processed images
    """
    try:
        pdfs = []
        for pdf_file in INPUT_DOCS_DIR.glob("*.pdf"):
            pdf_name = pdf_file.stem
            # Find corresponding processed folder
            processed_folders = list(PROCESSED_DIR.glob(f"{pdf_name}_*"))
            
            processed_info = []
            for folder in processed_folders:
                images = [str(img.name) for img in folder.glob("*.jpg")]
                processed_info.append({
                    "folder": str(folder),
                    "images": images,
                    "total_images": len(images)
                })
            
            pdfs.append({
                "pdf_name": pdf_file.name,
                "pdf_path": str(pdf_file),
                "processed_folders": processed_info
            })
        
        return {
            "total_pdfs": len(pdfs),
            "pdfs": pdfs
        }
        
    except Exception as e:
        logger.error(f"Error listing files: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing files: {str(e)}")

@app.post("/validate")
async def validate_result(file: UploadFile = File(...)):
    """
    Validate the JSON result against the original PDF file
    """
    try:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")

        # Save the uploaded PDF
        pdf_path = INPUT_DOCS_DIR / file.filename
        with open(pdf_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        logger.info(f"Saved PDF for validation: {pdf_path}")

        # Process the PDF to extract images
        pdf_processor = PDFProcessor()
        image_paths = pdf_processor.convert_pdf_to_images(
            pdf_path=str(pdf_path),
            output_dir=str(PROCESSED_DIR),
            pdf_name=file.filename
        )

        if not image_paths:
            raise HTTPException(status_code=500, detail="No images extracted from PDF")

        # Perform OCR and LLM processing on the images
        results = []
        for img_path in image_paths:
            ocr_text = process_image(img_path)
            if not ocr_text:
                logger.warning(f"OCR failed for {img_path}")
                continue

            structured_json_1 = query_llm_groq(ocr_text)
            structured_json_2 = extract_receipt_data(img_path)

            comparison_result = compare_jsons(structured_json_1, structured_json_2)
            results.append({
                "image": os.path.basename(img_path),
                "comparison_result": comparison_result
            })

        logger.info(f"Validation completed for {file.filename}")

        return JSONResponse({
            "results": results
        })

    except Exception as e:
        logger.error(f"Validation failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

    

            



if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 
