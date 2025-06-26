# OCR Input System

A modular OCR input system that handles PDF uploads and converts them to individual page images for further processing.

## Features

- **Multiple PDF Upload**: Upload one or more PDF files via REST API
- **Automatic Image Extraction**: Convert each PDF page to high-quality JPEG images (300 DPI)
- **Organized Storage**: Timestamped folder structure for easy organization
- **Modular Design**: Separate PDF processing module for reusability
- **Comprehensive Logging**: Detailed logging at key stages
- **Error Handling**: Robust error handling with graceful failure recovery

## Folder Structure

```
goq_cat/
├── input/
│   ├── input_docs/              # Original PDF files
│   │   ├── invoice_Jan2025.pdf
│   │   └── report_Feb2025.pdf
│   └── processed/               # Extracted page images
│       ├── invoice_Jan2025_20250620_1503/
│       │   ├── page_1.jpg
│       │   └── page_2.jpg
│       └── report_Feb2025_20250620_1504/
│           ├── page_1.jpg
│           ├── page_2.jpg
│           └── page_3.jpg
├── main.py                      # FastAPI application
├── pdf_processor.py             # PDF processing module
├── requirements.txt             # Python dependencies
├── test_system.py              # Test script
├── upload.log                  # Processing logs
├── README.md                   # This file
└── .gitignore                  # Git ignore rules
```

## Installation

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install system dependencies (for pdf2image):**
   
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

## API Key Configuration

This application uses the Groq API for OCR text processing. You need to configure your API key before using the system.

### Setting Up Your API Key

1. **Get your Groq API key:**
   - Visit: https://console.groq.com/keys
   - Create an account or sign in
   - Generate a new API key

2. **Configure the API key:**
   
   **Option 1: Using config.env file (Recommended)**
   - The application will automatically create a `config.env` file in the `app/` directory
   - Edit `app/config.env` and replace `your_api_key_here` with your actual API key:
     ```
     GROQ_API_KEY=gsk_your_actual_api_key_here
     ```
   
   **Option 2: Environment variable**
   - Set the environment variable before running the application:
     ```bash
     # Windows
     set GROQ_API_KEY=gsk_your_actual_api_key_here
     
     # macOS/Linux
     export GROQ_API_KEY=gsk_your_actual_api_key_here
     ```

3. **Restart the application** after setting the API key

### Security Notes

- Never commit your actual API key to version control
- The `config.env` file is automatically created and should be kept local
- Consider using environment variables in production environments
- Keep your API key secure and don't share it publicly

## Usage

### Starting the Server

```bash
python main.py
```

The server will start on `http://localhost:8000`

### API Endpoints

#### 1. Upload PDFs
**POST** `/upload`

Upload one or more PDF files and automatically extract images from each page.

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
      ]
    },
    {
      "pdf_name": "report_Feb2025.pdf",
      "saved_pdf_path": "input/input_docs/report_Feb2025.pdf",
      "image_output_dir": "input/processed/report_Feb2025_20250620_1504/",
      "image_paths": [
        "input/processed/report_Feb2025_20250620_1504/page_1.jpg",
        "input/processed/report_Feb2025_20250620_1504/page_2.jpg",
        "input/processed/report_Feb2025_20250620_1504/page_3.jpg"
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

You can modify the PDF processing settings in `pdf_processor.py`:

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
  - Error conditions
  - Folder creation

## Error Handling

The system includes comprehensive error handling for:

- Invalid file types (non-PDF files)
- Corrupted PDF files
- File system errors
- PDF processing errors
- Multiple file upload failures (continues with remaining files)

All errors are logged and returned with appropriate HTTP status codes.

## Dependencies

- **FastAPI**: Web framework for building APIs
- **pdf2image**: PDF to image conversion
- **Pillow**: Image processing
- **python-multipart**: File upload handling
- **uvicorn**: ASGI server
- **requests**: HTTP client (for testing)

## Development

### Adding New Features

1. **New Image Formats**: Modify the `PDFProcessor` class to support additional formats
2. **Batch Processing**: Add endpoints for processing multiple PDFs
3. **Image Compression**: Implement additional compression options
4. **OCR Integration**: Add OCR processing to extracted images
5. **File Validation**: Add more sophisticated PDF validation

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

### Logs

Check the `upload.log` file for detailed information about:
- PDF processing status
- File creation
- Error messages
- Performance metrics
- Upload timestamps

### Performance Tips

- Use appropriate DPI settings (300 DPI minimum as required)
- Monitor memory usage for large PDFs
- Consider processing large files in batches
- Regularly clean up old processed folders if needed 