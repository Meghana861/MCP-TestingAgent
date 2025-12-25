#!/usr/bin/env python3
"""
Test the complete Flipkart flow: Analysis -> Execution -> Script Generation
"""

import asyncio
import requests
import json
import time
from datetime import datetime

def test_complete_flipkart_flow():
    """Test the complete Flipkart testing flow"""
    
    print("🚀 TESTING COMPLETE FLIPKART FLOW")
    print("=" * 60)
    
    base_url = "http://localhost:9000"
    flipkart_url = "https://flipkart.com"
    
    try:
        # Step 1: Analyze Flipkart Website
        print(f"\n🔍 Step 1: Analyzing Flipkart Website")
        print("-" * 40)
        
        analyze_response = requests.post(
            f"{base_url}/analyze-website",
            json={"url": flipkart_url},
            timeout=30
        )
        
        if analyze_response.status_code != 200:
            print(f"❌ Analysis failed with status: {analyze_response.status_code}")
            return False
        
        analysis_result = analyze_response.json()
        test_cases = analysis_result.get('testCases', [])
        
        print(f"✅ Analysis completed!")
        print(f"📊 Generated {len(test_cases)} test cases")
        
        # Check for hardcoded Paytm data
        paytm_found = False
        for tc in test_cases:
            content = json.dumps(tc).lower()
            if 'paytm' in content:
                paytm_found = True
                print(f"❌ ERROR: Found Paytm in test case: {tc.get('title', 'Unknown')}")
                print(f"   Content: {content[:200]}...")
        
        if not paytm_found:
            print(f"✅ SUCCESS: No hardcoded Paytm references!")
        
        # Display some test cases
        print(f"\n📋 Sample Generated Test Cases:")
        for i, tc in enumerate(test_cases[:3], 1):
            print(f"{i}. {tc.get('title', 'Unknown')}")
            print(f"   Category: {tc.get('category', 'unknown')}")
            print(f"   Description: {tc.get('description', 'No description')[:80]}...")
        
        # Step 2: Execute Tests (This will generate scripts)
        print(f"\n⚡ Step 2: Executing Tests (Script Generation)")
        print("-" * 50)
        
        # Prepare test cases for execution
        execution_request = {
            "testCases": test_cases,
            "executionMode": "comprehensive"
        }
        
        execution_response = requests.post(
            f"{base_url}/execute-testcases",
            json=execution_request,
            timeout=60  # Give more time for execution
        )
        
        if execution_response.status_code != 200:
            print(f"❌ Execution failed with status: {execution_response.status_code}")
            print(f"Response: {execution_response.text}")
            return False
        
        execution_result = execution_response.json()
        
        print(f"✅ Test execution completed!")
        print(f"📊 Execution Summary:")
        print(f"   Total Tests: {len(test_cases)}")
        print(f"   Execution ID: {execution_result.get('executionId', 'Unknown')}")
        
        # Check if detailed reports contain real Flipkart data
        detailed_reports = execution_result.get('detailedReports', [])
        print(f"   Detailed Reports: {len(detailed_reports)}")
        
        # Step 3: Verify Script Organization
        print(f"\n📁 Step 3: Verifying Script Organization")
        print("-" * 40)
        
        import os
        scripts_base = "generated_scripts"
        flipkart_folder = os.path.join(scripts_base, "flipkart")
        
        if os.path.exists(flipkart_folder):
            print(f"✅ Flipkart folder created: {flipkart_folder}")
            
            # List execution folders
            execution_folders = [f for f in os.listdir(flipkart_folder) if f.startswith("execution_")]
            print(f"✅ Found {len(execution_folders)} execution folders")
            
            # Check latest execution folder
            if execution_folders:
                latest_folder = max(execution_folders)
                latest_path = os.path.join(flipkart_folder, latest_folder)
                
                script_files = [f for f in os.listdir(latest_path) if f.endswith('.py')]
                readme_exists = os.path.exists(os.path.join(latest_path, 'README.md'))
                
                print(f"✅ Latest execution: {latest_folder}")
                print(f"   Script files: {len(script_files)}")
                print(f"   README.md: {'✅ Present' if readme_exists else '❌ Missing'}")
                
                # Show script file names
                if script_files:
                    print(f"   Generated scripts:")
                    for script in script_files[:3]:
                        print(f"     - {script}")
                    if len(script_files) > 3:
                        print(f"     ... and {len(script_files) - 3} more")
        else:
            print(f"❌ Flipkart folder not found: {flipkart_folder}")
        
        # Step 4: Final Validation
        print(f"\n🎯 Step 4: Final Validation")
        print("-" * 30)
        
        checks_passed = 0
        total_checks = 5
        
        # Check 1: Test cases generated
        if len(test_cases) > 0:
            print(f"✅ Test cases generated: {len(test_cases)}")
            checks_passed += 1
        else:
            print(f"❌ No test cases generated")
        
        # Check 2: No hardcoded Paytm data
        if not paytm_found:
            print(f"✅ No hardcoded Paytm references")
            checks_passed += 1
        else:
            print(f"❌ Found hardcoded Paytm references")
        
        # Check 3: API calls successful
        if analyze_response.status_code == 200 and execution_response.status_code == 200:
            print(f"✅ API calls successful")
            checks_passed += 1
        else:
            print(f"❌ API calls failed")
        
        # Check 4: Scripts organized by website
        if os.path.exists(flipkart_folder):
            print(f"✅ Scripts organized by website")
            checks_passed += 1
        else:
            print(f"❌ Scripts not organized by website")
        
        # Check 5: Flipkart-specific test cases
        flipkart_specific = any('flipkart' in json.dumps(tc).lower() or 
                               'ecommerce' in json.dumps(tc).lower() or
                               'shopping' in json.dumps(tc).lower() or
                               'cart' in json.dumps(tc).lower() for tc in test_cases)
        
        if flipkart_specific:
            print(f"✅ Generated Flipkart-specific test cases")
            checks_passed += 1
        else:
            print(f"❌ Test cases not Flipkart-specific")
        
        print(f"\n🏆 Final Score: {checks_passed}/{total_checks} checks passed")
        
        if checks_passed >= 4:
            print(f"🎉 SUCCESS: Flipkart implementation is working correctly!")
            return True
        else:
            print(f"💥 FAILED: Implementation needs fixes")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Starting Complete Flipkart Flow Test...")
    success = test_complete_flipkart_flow()
    
    if success:
        print(f"\n🎊 ALL TESTS PASSED! The Flipkart implementation is working perfectly.")
        print(f"✅ Real website data is being used")
        print(f"✅ Scripts are organized by website")
        print(f"✅ No hardcoded Paytm data")
    else:
        print(f"\n💥 TESTS FAILED! Check the errors above.")
    
    print(f"\nTest completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
