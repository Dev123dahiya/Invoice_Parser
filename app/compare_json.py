
import os
import requests
import time
from dotenv import load_dotenv
import json

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY environment variable not set. Please configure your API key in config.env or environment variables.")
def compare_jsons(json1, json2, max_retries=3):

    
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

    
    prompt = f"""
Please compare these two JSON responses where Response 2 is the benchmark:

**Response 1 (to be evaluated):**
```json
{json.dumps(json1, indent=2)}
```

**Response 2 (benchmark):**
```json
{json.dumps(json2, indent=2)}
```

**Comparison Criteria:** Compare the structure, content, and semantic meaning

Please provide your analysis in the following JSON format:
{{
    "accuracy_percentage": <number between 0-100>,
    "detailed_analysis": "<detailed explanation of similarities and differences>",
    "key_differences": ["<difference 1>", "<difference 2>", "..."]
}}

Consider:
1. Structural similarity (keys, nesting, data types)
2. Content accuracy (values, semantic meaning)
3. Completeness (missing or extra fields)
4. Data type consistency
5. Overall semantic equivalence



        Required structure schmema for the given json for comparison:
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
                    "content": "You are an expert JSON analyst. Compare JSON responses and provide accurate percentage scores with detailed analysis."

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
                
                    
                content = result["choices"][0]["message"]["content"].strip()
                
                # Clean the response
                if content.startswith("```json"):
                    content = content[7:]
                if content.endswith("```"):
                    content = content[:-3]
                content = content.strip()
                
                try:
                    parsed = json.loads(content)
                    print(f"  Success with model: {config['model']}")
                    return parsed
                except json.JSONDecodeError as json_err:
                    print(f"  JSON decode error: {json_err}")
                    print(f"  Raw content: {content}")
                    continue  # Retry same model

            except requests.exceptions.RequestException as e:
                print(f"  Request error: {str(e)}")
                time.sleep((attempt + 1) * 2)
            except Exception as e:
                print(f"  Unexpected error: {str(e)}")
                time.sleep(2)

    return {
        "error": "Failed with all available models and attempts",
        "models_tried": [config["model"] for config in model_configs],
        "last_error": "See console output for details"
    }