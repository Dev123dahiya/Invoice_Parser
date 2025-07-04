#!/usr/bin/env python3
"""
Test script for the OCR Input System
This script helps verify that the system is working correctly
"""

import requests
import os
import time
from pathlib import Path

def test_server_health():
    """Test if the server is running"""
    try:
        response = requests.get("http://localhost:8000/")
        if response.status_code == 200:
            print("✅ Server is running")
            return True
        else:
            print(f"❌ Server returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running on http://localhost:8000")
        return False

def test_files_endpoint():
    """Test the /files endpoint"""
    try:
        response = requests.get("http://localhost:8000/files")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Files endpoint working. Found {data.get('total_pdfs', 0)} PDFs")
            return True
        else:
            print(f"❌ Files endpoint returned status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error testing files endpoint: {e}")
        return False

def test_upload_with_sample_pdfs():
    """Test upload with sample PDFs (if available)"""
    # Check if there are sample PDFs in the current directory
    sample_pdfs = list(Path(".").glob("*.pdf"))
    
    if not sample_pdfs:
        print("⚠️  No sample PDFs found in current directory")
        print("   Create test PDFs or download them to test the upload functionality")
        return False
    
    print(f"📄 Testing upload with {len(sample_pdfs)} PDF(s):")
    for pdf in sample_pdfs:
        print(f"   - {pdf.name}")
    
    try:
        # Prepare files for upload
        files = []
        for pdf in sample_pdfs:
            with open(pdf, 'rb') as f:
                files.append(('files', (pdf.name, f, 'application/pdf')))
        
        # Upload files
        response = requests.post("http://localhost:8000/upload", files=files)
        
        if response.status_code == 200:
            data = response.json()
            uploaded_files = data.get('uploaded_files', [])
            print(f"✅ Upload successful!")
            print(f"   Processed {len(uploaded_files)} files:")
            
            for file_info in uploaded_files:
                pdf_name = file_info.get('pdf_name')
                image_paths = file_info.get('image_paths', [])
                print(f"   - {pdf_name}: {len(image_paths)} pages")
                print(f"     Saved to: {file_info.get('saved_pdf_path')}")
                print(f"     Images in: {file_info.get('image_output_dir')}")
            
            return True
        else:
            print(f"❌ Upload failed with status code: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error during upload test: {e}")
        return False

def check_folder_structure():
    """Check if the required folders exist"""
    input_docs = Path("input/input_docs")
    processed = Path("input/processed")
    
    print("\n📁 Checking folder structure:")
    
    if input_docs.exists():
        print(f"✅ Input docs folder exists: {input_docs}")
        pdf_count = len(list(input_docs.glob("*.pdf")))
        print(f"   Contains {pdf_count} PDF files")
    else:
        print(f"❌ Input docs folder missing: {input_docs}")
    
    if processed.exists():
        print(f"✅ Processed folder exists: {processed}")
        folder_count = len([f for f in processed.iterdir() if f.is_dir()])
        print(f"   Contains {folder_count} processed folders")
        
        # List some processed folders
        folders = list(processed.iterdir())
        if folders:
            print("   Sample processed folders:")
            for folder in folders[:3]:  # Show first 3 folders
                if folder.is_dir():
                    image_count = len(list(folder.glob("*.jpg")))
                    print(f"     - {folder.name}: {image_count} images")
    else:
        print(f"❌ Processed folder missing: {processed}")

def test_single_file_upload():
    """Test single file upload functionality"""
    sample_pdfs = list(Path(".").glob("*.pdf"))
    
    if not sample_pdfs:
        print("⚠️  No sample PDFs available for single file test")
        return False
    
    sample_pdf = sample_pdfs[0]
    print(f"\n📄 Testing single file upload with: {sample_pdf.name}")
    
    try:
        with open(sample_pdf, 'rb') as f:
            files = [('files', (sample_pdf.name, f, 'application/pdf'))]
            response = requests.post("http://localhost:8000/upload", files=files)
        
        if response.status_code == 200:
            data = response.json()
            uploaded_files = data.get('uploaded_files', [])
            if uploaded_files:
                file_info = uploaded_files[0]
                print(f"✅ Single file upload successful!")
                print(f"   PDF: {file_info.get('pdf_name')}")
                print(f"   Pages: {len(file_info.get('image_paths', []))}")
                print(f"   Output dir: {file_info.get('image_output_dir')}")
                return True
        else:
            print(f"❌ Single file upload failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error during single file upload test: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing OCR Input System (Updated Version)")
    print("=" * 50)
    
    # Test server health
    if not test_server_health():
        print("\n💡 To start the server, run: python main.py")
        return
    
    # Test files endpoint
    test_files_endpoint()
    
    # Test single file upload
    test_single_file_upload()
    
    # Test multiple file upload (if multiple PDFs available)
    test_upload_with_sample_pdfs()
    
    # Check folder structure
    check_folder_structure()
    
    print("\n" + "=" * 50)
    print("🎉 Testing complete!")
    print("\n📖 Next steps:")
    print("1. Use Postman to upload PDF(s) to http://localhost:8000/upload")
    print("2. Check the generated folder structure:")
    print("   - input/input_docs/ (original PDFs)")
    print("   - input/processed/ (extracted images)")
    print("3. Verify that images are named page_1.jpg, page_2.jpg, etc.")
    print("4. Check upload.log for detailed processing information")

if __name__ == "__main__":
    main() 