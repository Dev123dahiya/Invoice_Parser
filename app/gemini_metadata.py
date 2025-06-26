import os
import google.generativeai as genai
from pathlib import Path
import mimetypes
from dotenv import load_dotenv

# Load API key - make sure this environment variable is set
load_dotenv()
API_KEY = os.getenv("GOOGLE_AI_STUDIO")
if not API_KEY:
    raise ValueError("GOOGLE_AI_STUDIO environment variable not set")

MODEL_NAME = "gemini-2.0-flash-exp"  # Updated model name
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel(MODEL_NAME)

def load_file_as_part(path: str):
    """Load file and return in format expected by Gemini API"""
    file_path = Path(path)
    
    # Check if file exists
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Get MIME type
    mime_type, _ = mimetypes.guess_type(file_path)
    if mime_type is None:
        # Default to common image types if detection fails
        if file_path.suffix.lower() in ['.jpg', '.jpeg']:
            mime_type = 'image/jpeg'
        elif file_path.suffix.lower() == '.png':
            mime_type = 'image/png'
        elif file_path.suffix.lower() == '.pdf':
            mime_type = 'application/pdf'
        else:
            raise ValueError(f"Could not determine MIME type for {file_path}")
    
    # Read file data
    try:
        file_data = file_path.read_bytes()
    except Exception as e:
        raise IOError(f"Could not read file {file_path}: {e}")
    
    return {
        "mime_type": mime_type,
        "data": file_data,
    }

def extract_receipt_data(file_path: str):
    """Extract receipt data from image or PDF"""
    try:
        # Load file
        file_data = load_file_as_part(file_path)
        
        # Enhanced prompt for better results
        prompt = f"""
        Analyze this receipt/document and extract all possible information in JSON format.
        
        Important rules for the JSON response:
        1. ALL property names MUST be in double quotes
        2. Use ONLY double quotes for strings (no single quotes)
        3. No trailing commas in arrays or objects
        4. No comments in the JSON
        5. All special characters must be properly escaped
        6. Categorise the items into the following categories: 
        "electronics", "stationary", "electrical appliances", "tools",
        "cleaning supplies", "beauty products", "clothing and jewellery",
        "food and beverages", "books", "furniture", "grocery", "medicines", "others"
        7. Determine the context of the bill using the items and their categories.

        Required structure:
        {{
        "invoiceNumber": "string",
        "date": "string",
        "vendor": {{
            "name": "string",
            "address": "string or null",
            "contactDetails": "string or null",
            "taxID": "string or null"
        }},
        "items": [
            {{
            "itemName": "string",
            "itemCategory": "string",
            "quantity": 1,
            "unitPrice": 0.0,
            "totalPrice": 0.0
            }}
        ],
        "subtotal": 0.0,
        "discounts": 0.0,
        "taxVAT": {{
            "rate": 0.0,
            "amount": 0.0
        }},
        "totalAmount": 0.0,
        "bill_context": "string"
        }}

        Return ONLY valid JSON, no additional text or explanations.
        """       
        # Generate content
        response = model.generate_content([prompt, file_data])
        
        if response.text:
            return response.text
        else:
            return "No response generated"
            
    except Exception as e:
        return f"Error processing file: {str(e)}"

# Main execution
if __name__ == "__main__":
    file_path = "test_receipts/10.jpg"
    
    # Check if file exists before processing
    if not Path(file_path).exists():
        print(f"Error: File '{file_path}' not found")
        print("Please check the file path and ensure the file exists")
    else:
        print(f"Processing file: {file_path}")
        result = extract_receipt_data(file_path)
        print("Result:")
        print(result)