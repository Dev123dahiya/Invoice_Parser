#!/usr/bin/env python3
"""
Test script to verify API key configuration
"""

from app.groq_api_v2 import GROQ_API_KEY

def test_api_key():
    print("=" * 50)
    print("API Key Configuration Test")
    print("=" * 50)
    
    if GROQ_API_KEY and GROQ_API_KEY != "your_api_key_here":
        print("✅ API Key is properly configured!")
        print(f"Key starts with: {GROQ_API_KEY[:10]}...")
        print("The application is ready to use!")
    else:
        print("❌ API Key is not configured properly")
        print("Please check your config.env file")
    
    print("=" * 50)

if __name__ == "__main__":
    test_api_key() 