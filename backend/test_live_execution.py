#!/usr/bin/env python3

import requests
import json
import time

def test_live_execution():
    """Test the complete live execution flow"""
    
    # Test website analysis first
    print("=== TESTING WEBSITE ANALYSIS ===")
    
    analyze_data = {
        "url": "https://example.com"
    }
    
    try:
        analyze_response = requests.post(
            "http://localhost:9000/analyze-website",
            json=analyze_data,
            timeout=30
        )
        
        if analyze_response.status_code == 200:
            result = analyze_response.json()
            print(f"✅ Website analysis successful: {len(result.get('testCases', []))} test cases generated")
            test_cases = result.get('testCases', [])
            
            if test_cases:
                # Test execution with real test cases
                print("\n=== TESTING TEST EXECUTION ===")
                
                # Take first 5 test cases for quick test
                execute_data = {
                    "testCases": test_cases[:5]
                }
                
                execute_response = requests.post(
                    "http://localhost:9000/execute-testcases",
                    json=execute_data,
                    timeout=60
                )
                
                if execute_response.status_code == 200:
                    exec_result = execute_response.json()
                    print(f"✅ Test execution successful: {exec_result.get('message', 'No message')}")
                    print(f"📊 Execution ID: {exec_result.get('executionId', 'Unknown')}")
                    
                    results = exec_result.get('results', [])
                    passed = len([r for r in results if r.get('status') == 'passed'])
                    failed = len([r for r in results if r.get('status') == 'failed'])
                    
                    print(f"📈 Results: {passed} passed, {failed} failed out of {len(results)} total")
                    
                    # Show sample results
                    print("\n=== SAMPLE TEST RESULTS ===")
                    for i, result in enumerate(results[:3]):
                        status = result.get('status', 'unknown')
                        title = result.get('title', 'No title')
                        actual = result.get('actualResult', 'No result')[:100]
                        print(f"{i+1}. {status.upper()}: {title}")
                        print(f"   Result: {actual}...")
                    
                else:
                    print(f"❌ Test execution failed: {execute_response.status_code}")
                    print(f"Response: {execute_response.text}")
            else:
                print("❌ No test cases generated to execute")
        else:
            print(f"❌ Website analysis failed: {analyze_response.status_code}")
            print(f"Response: {analyze_response.text}")
            
    except Exception as e:
        print(f"❌ Error during test: {e}")

if __name__ == "__main__":
    test_live_execution()
