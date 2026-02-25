# OCR Bill Analyzer

A sophisticated PDF bill and invoice analysis system that combines OCR (Optical Character Recognition) with Large Language Models (LLMs) to extract structured data from documents. This system provides both REST API and command-line interfaces for processing PDF files and extracting meaningful information.

## Features

- **PDF Processing**: Convert PDF files to high-resolution images (300 DPI) for optimal OCR results
- **OCR Integration**: Extract text from images using EasyOCR
- **LLM-Powered Analysis**: 
  - **GROQ API**: Extract structured JSON data from OCR text
  - **Gemini API**: Extract metadata and receipt information
- **REST API**: FastAPI-based web service for file uploads and processing
- **Multi-file Support**: Process multiple PDF files simultaneously
- **Structured Storage**: Organized file management with timestamped directories
- **JSON Comparison**: Compare extracted data for validation and consistency
- **Comprehensive Logging**: Detailed logging for debugging and monitoring
- **Error Handling**: Robust error handling with graceful fallbacks

## Project Structure

```
Horizon17-bill-analyser/
├── app/                        # Core application modules
│   ├── __init__.py
│   ├── compare_json.py         # JSON comparison utilities
│   ├── config.env              # Environment config (API keys, paths)
│   ├── gemini_metadata.py      # Gemini API integration
│   ├── groq_api_v2.py          # GROQ LLM integration
│   └── pdf_processor.py        # PDF to image conversion
│
├── assets/
│   └── receipt-cutoff.svg      # SVG used in front-end or reports
│
├── css/
│   └── style.css               # Front-end styling
│
├── input/                      # File storage (created at runtime)
│   ├── input_docs/             # Original PDF files
│   └── processed/              # Extracted/converted images
│
├── js/
│   └── script.js               # Front-end JavaScript
│
├── test/                       # Test files
│   ├── test_api_key.py
│   ├── test_import.py
│   ├── test_system.py
│   └── test_upload.py
│
├── .gitignore                  # Git ignore rules
├── index.html                  # Front-end HTML page
├── main.py                     # FastAPI application entry point
├── poetry.lock                 # Poetry lock file
├── pyproject.toml              # Poetry project configuration
├── README.md                   # Project documentation
├── requirements.txt            # pip requirements (if not using Poetry)
├── setup_api_key.py            # API key configuration script
└── upload.log                  # Upload logs (runtime generated)

```

## Installation

### Prerequisites

- Python 3.10 or higher
- Poetry (recommended) or pip
- API keys for GROQ and Gemini services

### Option 1: Using Poetry (Recommended)

1. **Install dependencies**
   ```bash
   poetry install
   ```

2. **Activate the virtual environment**
   ```bash
   poetry shell
   ```

### Option 2: Using pip

1. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install system dependencies (for pdf2image):**
   
   **Windows:**
   - Install poppler from: https://github.com/oschwartz10612/poppler-windows/releases/
   - Add poppler to your PATH environment variable
   
   **macOS:**
   ```bash
   brew install poppler
   ```
   
   **Linux (Ubuntu/Debian):**
   ```bash
   sudo apt-get install poppler-utils
   ```

### API Key Configuration

This application uses the GROQ API and Gemini API for LLM text processing. You need to configure your API keys before using the system.

1. **Get your API keys:**
   - GROQ API: https://console.groq.com/keys
   - Gemini API: https://aistudio.google.com/app/apikey

2. **Configure the API keys:**
   
   **Option 1: Using config.env file (Recommended)**
   - The application will automatically create a `config.env` file in the `app/` directory
   - Edit `app/config.env` and replace the placeholder values with your actual API keys:
     ```
     GROQ_API_KEY=gsk_your_actual_groq_api_key_here
     GEMINI_API_KEY=your_actual_gemini_api_key_here
     ```
   
   **Option 2: Environment variable**
   - Set the environment variables before running the application:
     ```bash
     # Windows
     set GROQ_API_KEY=gsk_your_actual_groq_api_key_here
     set GEMINI_API_KEY=your_actual_gemini_api_key_here
     
     # macOS/Linux
     export GROQ_API_KEY=gsk_your_actual_groq_api_key_here
     export GEMINI_API_KEY=your_actual_gemini_api_key_here
     ```

3. **Restart the application** after setting the API keys

### Security Notes

- Never commit your actual API keys to version control
- The `config.env` file is automatically created and should be kept local
- Consider using environment variables in production environments
- Keep your API keys secure and don't share them publicly

## Usage

### Starting the Server

```bash
# Using Poetry
poetry run uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Using Python directly
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`
The web interface will be available at `http://localhost:8000/ui`

### Streamlit App (Recommended for Live Demo)

Run locally:

```bash
streamlit run streamlit_app.py
```

Deploy on Streamlit Community Cloud:

1. Push repo to GitHub
2. In Streamlit Cloud, create app with main file: `streamlit_app.py`
3. Add secret in app settings:

```toml
GROQ_API_KEY="gsk_your_actual_key"
```

4. Deploy and use the hosted app URL

For Linux-based cloud build, this repo includes `packages.txt` with required system packages (`poppler-utils`, `libgl1`, `libglib2.0-0`).

### Live App Deployment (Render)

This repo includes `Dockerfile`, `.dockerignore`, and `render.yaml` for one-click Render deployment.

1. Push this repo to your GitHub account
2. In Render, create a new Web Service from this repo
3. Render will detect `render.yaml`
4. Add environment variables:
   - `GROQ_API_KEY`
   - `GOOGLE_AI_STUDIO`
5. Deploy and open `/ui` on your Render URL

### API Endpoints

#### 1. Upload PDFs
**POST** `/upload`

Upload one or more PDF files and automatically extract images from each page, perform OCR, and extract structured data using LLMs.

**Request:**
- Content-Type: `multipart/form-data`
- Body: One or more PDF files

**Response:**
```json
{
  "uploaded_files": [
    {
      "pdf_name": "invoice_Jan2025.pdf",
      "saved_pdf_path": "input/input_docs/invoice_Jan2025.pdf",
      "image_output_dir": "input/processed/invoice_Jan2025_20250620_1503/",
      "image_paths": [
        "input/processed/invoice_Jan2025_20250620_1503/page_1.jpg",
        "input/processed/invoice_Jan2025_20250620_1503/page_2.jpg"
      ],
      "extracted_json": [
        {
          "image": "page_1.jpg",
          "json": {
            "vendor": "Company Name",
            "amount": "$100.00",
            "date": "2024-01-01",
            "items": [...]
          }
        }
      ]
    }
  ]
}
```

#### 2. List Files
**GET** `/files`

List all uploaded PDFs and their processed images.

**Response:**
```json
{
  "total_pdfs": 2,
  "pdfs": [
    {
      "pdf_name": "invoice_Jan2025.pdf",
      "pdf_path": "input/input_docs/invoice_Jan2025.pdf",
      "processed_folders": [
        {
          "folder": "input/processed/invoice_Jan2025_20250620_1503",
          "images": ["page_1.jpg", "page_2.jpg"],
          "total_images": 2
        }
      ]
    }
  ]
}
```

#### 3. Validate Results
**POST** `/validate`

Validate extracted data against original PDF.

**Request:**
- Content-Type: `multipart/form-data`
- Body: PDF file

### Testing with Postman

1. Open Postman
2. Create a new POST request to `http://localhost:8000/upload`
3. Set the request body to `form-data`
4. Add multiple keys named `files` with type `File`
5. Select your PDF files
6. Send the request

### Example Workflow

1. **Upload multiple PDFs:**
   ```bash
   curl -X POST "http://localhost:8000/upload" \
        -H "accept: application/json" \
        -H "Content-Type: multipart/form-data" \
        -F "files=@invoice.pdf" \
        -F "files=@report.pdf"
   ```

2. **Check the folder structure:**
   ```
   input/
   ├── input_docs/
   │   ├── invoice.pdf
   │   └── report.pdf
   └── processed/
       ├── invoice_20250620_1503/
       │   ├── page_1.jpg
       │   └── page_2.jpg
       └── report_20250620_1504/
           ├── page_1.jpg
           ├── page_2.jpg
           └── page_3.jpg
   ```

## Configuration

### PDF Processing Settings

You can modify the PDF processing settings in `app/pdf_processor.py`:

```python
# Default settings
dpi = 300          # Image resolution (minimum 300 DPI as required)
format = 'JPEG'    # Output format
quality = 95       # JPEG quality (1-100)
```

### Custom Settings

To use custom settings, modify the PDFProcessor initialization in `main.py`:

```python
pdf_processor = PDFProcessor(
    dpi=400,        # Higher resolution
    format='JPEG',
    quality=90      # Slightly lower quality for smaller files
)
```

## Logging

The system provides comprehensive logging:

- **Console Output**: Real-time processing information
- **File Logging**: All logs saved to `upload.log`
- **Log Levels**: INFO, WARNING, ERROR
- **Key Events Logged**:
  - File upload start/completion
  - PDF processing steps
  - Image conversion progress
  - OCR processing
  - LLM API calls
  - Error conditions
  - Folder creation

## Error Handling

The system includes comprehensive error handling for:

- Invalid file types (non-PDF files)
- Corrupted PDF files
- File system errors
- PDF processing errors
- OCR processing errors
- LLM API errors
- Multiple file upload failures (continues with remaining files)

All errors are logged and returned with appropriate HTTP status codes.

## Dependencies

- **FastAPI**: Web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI
- **pdf2image**: PDF to image conversion
- **EasyOCR**: Optical Character Recognition
- **Pillow**: Image processing
- **OpenCV**: Computer vision library
- **requests**: HTTP library for API calls
- **google-generativeai**: Gemini API integration
- **python-dotenv**: Environment variable management
- **python-multipart**: File upload handling

## Development

### Adding New Features

1. **New Image Formats**: Modify the `PDFProcessor` class to support additional formats
2. **Batch Processing**: Add endpoints for processing multiple PDFs
3. **Image Compression**: Implement additional compression options
4. **Enhanced OCR**: Add more sophisticated OCR processing
5. **Additional LLM Providers**: Integrate other LLM APIs
6. **File Validation**: Add more sophisticated PDF validation

### Testing

Test the system with various scenarios:
- Single PDF upload
- Multiple PDF upload
- Large PDF files
- PDFs with different content types (text, images, scanned documents)
- Invalid file types
- Corrupted PDFs

Run the test script:
```bash
python test_system.py
```

## Troubleshooting

### Common Issues

1. **Poppler not found**: Ensure poppler is installed and in your PATH
2. **Permission errors**: Check folder permissions for the `input` directory
3. **Memory issues**: Reduce DPI or process large PDFs in smaller batches
4. **File size limits**: Configure your web server for larger file uploads
5. **Multiple file upload issues**: Ensure all files are valid PDFs
6. **API Key Errors**: Ensure API keys are properly configured in `app/config.env`
7. **OCR Accuracy Issues**: Use high-quality PDF files with clear text

### Logs

Check the `upload.log` file for detailed information about:
- PDF processing status
- File creation
- OCR processing
- LLM API calls
- Error messages
- Performance metrics
- Upload timestamps

### Performance Tips

- Use appropriate DPI settings (300 DPI minimum as required)
- Monitor memory usage for large PDFs
- Consider processing large files in batches
- Regularly clean up old processed folders if needed
- Ensure stable internet connection for LLM API calls

