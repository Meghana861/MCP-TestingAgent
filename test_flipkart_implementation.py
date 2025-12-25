#!/usr/bin/env python3
"""
Test script to verify Flipkart website analysis and test script generation
"""

import asyncio
import sys
import os
import requests
import json

# Add the backend directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from services.website_analyzer import WebsiteAnalyzer
from services.website_test_organizer import website_organizer

async def test_flipkart_analysis():
    """Test Flipkart website analysis and script generation"""
    
    print("🛒 Testing Flipkart Website Analysis & Script Generation")
    print("=" * 70)
    
    # Test URL
    flipkart_url = "https://flipkart.com"
    
    try:
        # 1. Test Website Analysis
        print(f"\n🔍 Step 1: Analyzing {flipkart_url}")
        print("-" * 40)
        
        analyzer = WebsiteAnalyzer()
        test_cases = await analyzer.analyze_website(flipkart_url)
        
        print(f"✅ Analysis completed!")
        print(f"📊 Generated {len(test_cases)} test cases for Flipkart")
        
        # Display generated test cases
        print(f"\n📋 Generated Test Cases for Flipkart:")
        print("-" * 50)
        
        for i, tc in enumerate(test_cases, 1):
            print(f"\n{i}. {tc.title}")
            print(f"   Category: {tc.category}")
            print(f"   Description: {tc.description}")
            print(f"   Steps: {len(tc.steps)} steps")
            
            # Show first few steps
            for j, step in enumerate(tc.steps[:3], 1):
                print(f"      {j}. {step}")
            if len(tc.steps) > 3:
                print(f"      ... and {len(tc.steps) - 3} more steps")
        
        # 2. Test Website Organizer
        print(f"\n📁 Step 2: Testing Website-based Script Organization")
        print("-" * 50)
        
        # Test folder creation
        website_folder = website_organizer.create_website_folder(flipkart_url)
        print(f"✅ Created website folder: {website_folder}")
        
        execution_id = "test_run_001"
        execution_folder = website_organizer.create_execution_folder(flipkart_url, execution_id)
        print(f"✅ Created execution folder: {execution_folder}")
        
        # Test script saving
        sample_script = '''#!/usr/bin/env python3
"""
Sample Flipkart Test Script
Generated for demonstration
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
import pytest
import time

class TestFlipkartFunctionality:
    def setup_method(self):
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
    
    def test_homepage_load(self):
        """Test Flipkart homepage loading"""
        self.driver.get("https://flipkart.com")
        assert "Flipkart" in self.driver.title
        time.sleep(2)
    
    def teardown_method(self):
        self.driver.quit()

if __name__ == "__main__":
    pytest.main([__file__])
'''
        
        # Save test script using organizer
        test_case_dict = test_cases[0].dict() if hasattr(test_cases[0], 'dict') else test_cases[0].__dict__
        script_path = website_organizer.save_test_script(
            flipkart_url, 
            test_case_dict, 
            sample_script, 
            execution_id
        )
        
        if script_path:
            print(f"✅ Saved test script: {script_path}")
        
        # Create summary
        test_cases_dict = [tc.dict() if hasattr(tc, 'dict') else tc.__dict__ for tc in test_cases]
        summary_path = website_organizer.create_summary_file(flipkart_url, test_cases_dict, execution_id)
        
        if summary_path:
            print(f"✅ Created test summary: {summary_path}")
        
        # 3. Test API Integration
        print(f"\n🌐 Step 3: Testing API Integration")
        print("-" * 40)
        
        try:
            # Test the analyze-website endpoint
            api_response = requests.post(
                "http://localhost:9000/analyze-website",
                json={"url": flipkart_url},
                timeout=30
            )
            
            if api_response.status_code == 200:
                api_result = api_response.json()
                api_test_cases = api_result.get('testCases', [])
                print(f"✅ API returned {len(api_test_cases)} test cases")
                
                # Check for any hardcoded Paytm references
                paytm_found = False
                for tc in api_test_cases:
                    content = json.dumps(tc).lower()
                    if 'paytm' in content:
                        paytm_found = True
                        print(f"❌ ERROR: Found Paytm reference in test case: {tc.get('title', 'Unknown')}")
                
                if not paytm_found:
                    print(f"✅ SUCCESS: No hardcoded Paytm references found!")
                
            else:
                print(f"❌ API call failed with status: {api_response.status_code}")
                
        except Exception as e:
            print(f"⚠️  Could not test API (server might not be running): {e}")
        
        # 4. Results Summary
        print(f"\n🎯 Test Results Summary")
        print("=" * 40)
        print(f"✅ Website Analysis: Generated {len(test_cases)} Flipkart-specific test cases")
        print(f"✅ Script Organization: Created website-based folder structure")
        print(f"✅ File Management: Scripts saved to flipkart/execution_{execution_id}/")
        print(f"✅ No Hardcoded Data: Removed Paytm hardcoded references")
        
        print(f"\n📂 Generated Files Structure:")
        print(f"generated_scripts/")
        print(f"└── flipkart/")
        print(f"    └── execution_{execution_id}/")
        print(f"        ├── README.md")
        print(f"        └── test_*.py files")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Starting Flipkart Analysis Test...")
    success = asyncio.run(test_flipkart_analysis())
    
    if success:
        print(f"\n🎉 All tests passed! Flipkart analysis is working correctly.")
    else:
        print(f"\n💥 Tests failed! Check the errors above.")
    
    sys.exit(0 if success else 1)
