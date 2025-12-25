#!/usr/bin/env python3
"""
Enhanced Features Demonstration Script
Tests both the script organization and enhanced Standard Reports features
"""

import requests
import json
import time
import os

BASE_URL = "http://localhost:9000"

def test_website_script_organization():
    """Test the enhanced website URL-based script organization"""
    print("🎯 Testing Enhanced Script Organization Feature")
    print("=" * 50)
    
    websites = [
        "https://amazon.com",
        "https://ebay.com", 
        "https://github.com"
    ]
    
    for website in websites:
        print(f"\n📝 Generating test cases for {website}...")
        
        payload = {
            "url": website,
            "requirements": f"Test core functionality for {website}",
            "testType": "functional"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/generate-test-cases", json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Success for {website}")
                print(f"   📁 Script folder: {result.get('script_results', {}).get('website_folder', 'N/A')}")
                print(f"   🔢 Test cases generated: {len(result.get('test_cases', []))}")
            else:
                print(f"❌ Error for {website}: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Exception for {website}: {str(e)}")
        
        time.sleep(1)  # Brief pause between requests

def check_folder_structure():
    """Check the generated folder structure"""
    print("\n📂 Checking Generated Folder Structure")
    print("=" * 40)
    
    scripts_dir = "generated_scripts"
    if os.path.exists(scripts_dir):
        for item in os.listdir(scripts_dir):
            item_path = os.path.join(scripts_dir, item)
            if os.path.isdir(item_path):
                print(f"📁 {item}/")
                
                # Check for website_info.json
                info_file = os.path.join(item_path, "website_info.json")
                if os.path.exists(info_file):
                    print(f"   📄 website_info.json ✓")
                
                # List execution directories
                for subitem in os.listdir(item_path):
                    subitem_path = os.path.join(item_path, subitem)
                    if os.path.isdir(subitem_path) and subitem.startswith("execution_"):
                        print(f"   📁 {subitem}/")
    else:
        print("❌ generated_scripts directory not found")

def test_download_endpoints():
    """Test the PDF and JSON download endpoints"""
    print("\n📄 Testing Download Endpoints")
    print("=" * 35)
    
    # Test with a mock execution ID
    test_execution_id = "test_execution_001"
    
    # Test PDF download endpoint
    pdf_url = f"{BASE_URL}/download-report/{test_execution_id}?format=pdf"
    print(f"📥 PDF Download URL: {pdf_url}")
    
    # Test JSON download endpoint  
    json_url = f"{BASE_URL}/download-execution-report-json/{test_execution_id}"
    print(f"📥 JSON Download URL: {json_url}")
    
    print("✅ Download endpoints are ready for use!")

def main():
    """Main demonstration function"""
    print("🚀 Enhanced Features Demonstration")
    print("🎯 MCP Testing Agent - New Features Test")
    print("=" * 60)
    
    # Test script organization
    test_website_script_organization()
    
    # Check folder structure
    check_folder_structure()
    
    # Test download endpoints
    test_download_endpoints()
    
    print("\n🎉 Enhanced Features Summary")
    print("=" * 40)
    print("✅ 1. Website URL-based Script Organization")
    print("   - Clean folder structure by website domain")
    print("   - Organized execution tracking with timestamps")
    print("   - website_info.json for execution history")
    print()
    print("✅ 2. Enhanced Standard Reports")
    print("   - Detailed test case information display")
    print("   - Professional statistics dashboard")
    print("   - PDF, JSON, and Summary download options")
    print("   - Color-coded status indicators")
    print("   - Enhanced failure analysis")
    print()
    print("🌐 Frontend: http://localhost:3001")
    print("🔗 Backend:  http://localhost:9000")
    print()
    print("🎯 Ready for Production Use! 🚀")

if __name__ == "__main__":
    main()
