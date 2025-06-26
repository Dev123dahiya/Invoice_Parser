import cv2
import json
import os
import re
import requests
import time
import easyocr
from dotenv import load_dotenv

# Load environment variables from app/config.env (handle encoding issues)
GROQ_API_KEY = None
try:
    env_path = os.path.join(os.path.dirname(__file__), 'config.env')
    if os.path.exists(env_path):
        load_dotenv(dotenv_path=env_path, encoding='utf-8')
        GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    else:
        print(f"Info: config.env file not found at {env_path}")
        print("Creating config.env file with template...")
        # Create a template config.env file
        with open(env_path, 'w', encoding='utf-8') as f:
            f.write("# Groq API Configuration\n")
            f.write("# Replace 'your_api_key_here' with your actual Groq API key\n")
            f.write("# Get your API key from: https://console.groq.com/keys\n")
            f.write("GROQ_API_KEY=your_api_key_here\n")
        print(f"Created config.env file at {env_path}")
        print("Please edit the config.env file and add your actual Groq API key")
except Exception as e:
    print(f"Warning: Could not load config.env file from {env_path}: {e}")

# Try to get API key from environment variables
if not GROQ_API_KEY:
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Check if API key is properly configured
if not GROQ_API_KEY or GROQ_API_KEY == "your_api_key_here":
    print("Warning: GROQ_API_KEY not found or not set properly")
    print("Please set your Groq API key in one of these ways:")
    print("1. Edit the config.env file in the app directory")
    print("2. Set the GROQ_API_KEY environment variable")
    print("3. Get your API key from: https://console.groq.com/keys")
    print("4. Restart the application after setting the API key")

# Initialize EasyOCR with English language
reader = easyocr.Reader(['en'], gpu=False)

def safe_extract_json(text):
    """Enhanced JSON extraction with advanced error recovery"""
    if not text:
        return {"error": "Empty response text"}

    # First attempt - try direct parsing
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        error_msg = str(e)
        error_pos = e.pos if hasattr(e, 'pos') else None
        original_text = text
    except Exception as e:
        error_msg = str(e)
        error_pos = None
        original_text = text

    # Second attempt - try to locate JSON object/array
    json_str = None
    for pattern in [r'\{[\s\S]*\}', r'\[[\s\S]*\]']:
        match = re.search(pattern, text)
        if match:
            json_str = match.group()
            break

    if not json_str:
        return {"error": "No JSON structure found", "text_sample": text[:200] + "..."}

    # Common JSON fixes
    fixes = [
        # Fix unquoted property names
        (r'([\{,])(\s*)([a-zA-Z_][a-zA-Z0-9_]*)(\s*:\s*)', r'\1\2"\3"\4'),
        # Fix single quotes
        (r"'([^']+)'", r'"\1"'),
        # Remove trailing commas
        (r',(\s*[}\]])', r'\1'),
        # Fix missing commas between items
        (r'"\s*"', r'", "'),
        # Escape problematic characters
        (r'\\', r'\\\\'),
        # Fix broken numbers
        (r':\s*([0-9]+)\s*([,\]}])', r': \1\2')
    ]

    for pattern, replacement in fixes:
        try:
            json_str = re.sub(pattern, replacement, json_str)
        except Exception:
            continue

    # Final attempt with fixes
    try:
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        # If we have error position, show context
        error_context = ""
        if error_pos and len(json_str) > error_pos:
            start = max(0, error_pos - 20)
            end = min(len(json_str), error_pos + 20)
            error_context = f" near: '{json_str[start:end]}'"
        
        return {
            "error": f"JSON parsing failed after fixes: {str(e)}{error_context}",
            "position": error_pos,
            "text_sample": json_str[:200] + "...",
            "original_text": original_text[:200] + "..."
        }

def process_image(image_path):
    """More robust image processing with retries"""
    try:
        # Read image with multiple attempts
        for attempt in range(3):
            try:
                img = cv2.imread(image_path)
                if img is not None:
                    break
                time.sleep(0.5)
            except Exception as e:
                print(f"Attempt {attempt + 1} failed for {image_path}: {str(e)}")
                time.sleep(1)
        else:
            print(f"Failed to read image after 3 attempts: {image_path}")
            return None

        # Preprocessing with error handling
        try:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            bw = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                     cv2.THRESH_BINARY, 11, 8)
        except Exception as e:
            print(f"Image preprocessing failed for {image_path}: {str(e)}")
            bw = gray  # Fallback to grayscale

        # OCR with error handling
        try:
            result = reader.readtext(bw)
            if not result or not result[0]:
                print(f"No OCR results for {image_path}")
                return None
            return "\n".join([line[1] for line in result])
        except Exception as e:
            print(f"OCR failed for {image_path}: {str(e)}")
            return None
    except Exception as e:
        print(f"Unexpected error processing {image_path}: {str(e)}")
        return None

def query_llm_groq(ocr_text, context=None, max_retries=3):
    """Enhanced LLM query with context support"""
    
    # Check if API key is available
    if not GROQ_API_KEY or GROQ_API_KEY == "your_api_key_here":
        return {
            "error": "Groq API key not configured",
            "message": "Please set your GROQ_API_KEY in the config.env file or environment variables",
            "setup_instructions": [
                "1. Get your API key from: https://console.groq.com/keys",
                "2. Edit the config.env file in the app directory",
                "3. Replace 'your_api_key_here' with your actual API key"
            ]
        }
    
    # Truncate OCR text if too long (Groq has token limits)
    if len(ocr_text) > 7000:  # Leave room for context
        ocr_text = ocr_text[:7000] + "...[truncated]"
    
    # Build context section
    context_section = ""
    if context and context.strip():
        context_section = f"""
ADDITIONAL CONTEXT PROVIDED BY USER:
{context.strip()}

Use this context to better understand the purpose and nature of this receipt/bill.
"""
    
    prompt = f"""
Please analyze this receipt OCR text and return structured data in PERFECTLY VALID JSON format:
{ocr_text}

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
    
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    # Try different model configurations
    model_configs = [
        {
            "model": "llama3-8b-8192",  # More commonly available model
            "temperature": 0.1,
            "max_tokens": 4096
        },
        {
            "model": "mixtral-8x7b-32768",  # Alternative model
            "temperature": 0.1,
            "max_tokens": 4096
        },
        {
            "model": "llama3-70b-8192",  # Original model (if available)
            "temperature": 0.1,
            "max_tokens": 4096
        }
    ]

    for config_idx, config in enumerate(model_configs):
        print(f"Trying model: {config['model']}")
        
        data = {
            "messages": [
                {
                    "role": "system",
                    "content": "You are a JSON generator that ALWAYS returns perfectly valid JSON. "
                              "Extract receipt data and format as JSON. Use any provided context to enhance the analysis."
                },
                {"role": "user", "content": prompt}
            ],
            **config
        }
        
        for attempt in range(max_retries):
            try:
                print(f"  Attempt {attempt + 1}/{max_retries}")
                response = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers=headers,
                    json=data,
                    timeout=45
                )
                
                # Print response details for debugging
                print(f"  Response Status: {response.status_code}")
                
                if response.status_code == 400:
                    error_detail = response.json() if response.content else "No error details"
                    print(f"  400 Error Details: {error_detail}")
                    break  # Try next model instead of retrying same model
                
                response.raise_for_status()
                
                result = response.json()
                if not result.get("choices"):
                    raise ValueError("No choices in response")
                    
                content = result["choices"][0]["message"]["content"]
                
                # Clean the response
                content = content.strip()
                if content.startswith('```json'):
                    content = content[7:]
                if content.endswith('```'):
                    content = content[:-3]
                content = content.strip()
                
                parsed = safe_extract_json(content)
                
                if "error" in parsed:
                    print(f"  JSON parsing error: {parsed['error']}")
                    if attempt < max_retries - 1:
                        time.sleep(2)
                        continue
                    else:
                        break  # Try next model
                        
                print(f"  Success with model: {config['model']}")
                return parsed
                
            except requests.exceptions.RequestException as e:
                print(f"  Request error: {str(e)}")
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 2
                    print(f"  Waiting {wait_time} seconds before retry...")
                    time.sleep(wait_time)
                else:
                    break  # Try next model
                    
            except Exception as e:
                print(f"  Unexpected error: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                else:
                    break  # Try next model

    # If all models and attempts failed
    return {
        "error": "Failed with all available models and attempts",
        "models_tried": [config["model"] for config in model_configs],
        "last_error": "See console output for details"
    }