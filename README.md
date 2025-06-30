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
