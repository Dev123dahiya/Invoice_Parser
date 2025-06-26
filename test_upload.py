import requests
import json

def test_upload():
    """Test the upload endpoint with a PDF file"""
    
    # URL of the upload endpoint
    url = "http://localhost:8000/upload"
    
    # Path to the PDF file - use just the filename since the server expects a file upload
    pdf_filename = "Ajoy_May'24.pdf"
    pdf_path = f"input/input_docs/{pdf_filename}"
    
    try:
        # Open the PDF file
        with open(pdf_path, 'rb') as f:
            files = {'files': (pdf_filename, f, 'application/pdf')}
            
            print(f"Uploading {pdf_path}...")
            
            # Make the POST request
            response = requests.post(url, files=files)
            
            print(f"Response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("Upload successful!")
                print("Response:")
                print(json.dumps(result, indent=2))
                
                # Check if there are any errors in the JSON extraction
                for file_data in result.get('uploaded_files', []):
                    for json_result in file_data.get('extracted_json', []):
                        if 'error' in json_result.get('json', {}):
                            print(f"\nError found: {json_result['json']['error']}")
                        else:
                            print(f"\nSuccessfully extracted JSON for {json_result['image']}")
                            print(f"JSON preview: {str(json_result['json'])[:200]}...")
            else:
                print(f"Upload failed with status {response.status_code}")
                print(f"Error: {response.text}")
                
    except Exception as e:
        print(f"Error during upload: {str(e)}")

if __name__ == "__main__":
    test_upload() 