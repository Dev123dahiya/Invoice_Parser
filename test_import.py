#!/usr/bin/env python3

try:
    print("Testing imports...")
    from app.groq_api_v2 import process_image, query_llm_groq
    print("✅ Successfully imported process_image and query_llm_groq")
    
    import easyocr
    print("✅ Successfully imported easyocr")
    
    import cv2
    print("✅ Successfully imported cv2")
    
    print("\n🎉 All imports successful! The OCR pipeline should work now.")
    
except Exception as e:
    print(f"❌ Import failed: {str(e)}")
    import traceback
    traceback.print_exc() 