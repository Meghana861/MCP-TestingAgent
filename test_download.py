#!/usr/bin/env python3

import requests
import os

def test_download_endpoint():
    # Get a sample report filename from the reports directory
    reports_dir = "backend/reports"
    pdf_files = [f for f in os.listdir(reports_dir) if f.startswith("test-report-") and f.endswith(".pdf")]
    
    if not pdf_files:
        print("No PDF reports found in the reports directory")
        return
    
    # Get the execution ID from the first PDF file
    sample_file = pdf_files[0]
    execution_id = sample_file.replace("test-report-", "").replace(".pdf", "")
    
    print(f"Testing download for execution ID: {execution_id}")
    print(f"Sample file: {sample_file}")
    
    # Test the download endpoint
    url = f"http://localhost:9000/download-report/{execution_id}?format=pdf"
    print(f"Testing URL: {url}")
    
    try:
        response = requests.get(url)
        print(f"Status Code: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type', 'N/A')}")
        print(f"Content-Length: {response.headers.get('content-length', 'N/A')}")
        
        if response.status_code == 200:
            print("✅ Download endpoint working correctly!")
            print(f"Downloaded {len(response.content)} bytes")
        else:
            print("❌ Download endpoint failed!")
            try:
                error_detail = response.json()
                print(f"Error details: {error_detail}")
            except:
                print(f"Error text: {response.text}")
    
    except Exception as e:
        print(f"❌ Error testing download endpoint: {e}")

if __name__ == "__main__":
    test_download_endpoint()
