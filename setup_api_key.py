#!/usr/bin/env python3
"""
API Key Setup Script for goq_cat

This script helps you configure your Groq API key for the OCR system.
"""

import os
import sys
from pathlib import Path

def setup_api_key():
    """Interactive setup for the Groq API key"""
    
    print("=" * 60)
    print("Groq API Key Setup for goq_cat")
    print("=" * 60)
    
    # Check if config.env exists
    config_path = Path("app/config.env")
    
    if not config_path.exists():
        print("❌ config.env file not found!")
        print("Please run the application first to create the config file.")
        return False
    
    # Read current config
    with open(config_path, 'r') as f:
        current_config = f.read()
    
    if "your_api_key_here" in current_config:
        print("📝 Current status: API key needs to be configured")
        print("\nTo configure your API key:")
        print("1. Get your API key from: https://console.groq.com/keys")
        print("2. Edit the file: app/config.env")
        print("3. Replace 'your_api_key_here' with your actual API key")
        print("4. Restart the application")
        
        # Offer to open the file for editing
        try:
            response = input("\nWould you like to open the config file for editing? (y/n): ").lower().strip()
            if response in ['y', 'yes']:
                if sys.platform == "win32":
                    os.system(f'notepad "{config_path}"')
                elif sys.platform == "darwin":
                    os.system(f'open "{config_path}"')
                else:
                    os.system(f'xdg-open "{config_path}"')
                print("✅ Config file opened for editing")
        except KeyboardInterrupt:
            print("\nSetup cancelled")
            return False
            
    else:
        print("✅ API key appears to be configured")
        print("You can test the configuration by running: python test_import.py")
    
    print("\n" + "=" * 60)
    return True

if __name__ == "__main__":
    setup_api_key() 

    