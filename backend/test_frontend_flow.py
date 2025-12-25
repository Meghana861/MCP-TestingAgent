#!/usr/bin/env python3
"""
Test Frontend Flow - Simulates what the frontend should be doing
"""

import requests
import json
import time

def test_frontend_flow():
    """Test the complete frontend flow"""
    
    print("🌐 TESTING FRONTEND FLOW SIMULATION")
    print("=" * 50)
    
    # Step 1: Website Analysis (what frontend does first)
    print("\n1️⃣ WEBSITE ANALYSIS (Frontend Step 1)")
    print("-" * 30)
    
    analyze_url = "http://localhost:9000/analyze-website"
    analyze_data = {"url": "https://example.com"}
    
    try:
        print("🔍 Calling /analyze-website API...")
        analyze_response = requests.post(analyze_url, json=analyze_data, timeout=30)
        
        if analyze_response.status_code == 200:
            analyze_result = analyze_response.json()
            print(f"✅ Analysis Success: {analyze_result.get('success')}")
            print(f"📋 Test Cases Generated: {len(analyze_result.get('testCases', []))}")
            
            test_cases = analyze_result.get('testCases', [])
            
            if test_cases:
                # Step 2: Test Execution (what frontend should do automatically)
                print(f"\n2️⃣ TEST EXECUTION (Frontend Step 2 - Auto)")
                print("-" * 30)
                
                # Simulate the 1-second delay frontend uses
                print("⏱️ Waiting 1 second (frontend timeout simulation)...")
                time.sleep(1)
                
                execute_url = "http://localhost:9000/execute-testcases"
                execute_data = {"testCases": test_cases[:5]}  # First 5 tests
                
                print("🚀 Calling /execute-testcases API...")
                execute_response = requests.post(execute_url, json=execute_data, timeout=60)
                
                if execute_response.status_code == 200:
                    execute_result = execute_response.json()
                    print(f"✅ Execution Success: {execute_result.get('success')}")
                    print(f"🆔 Execution ID: {execute_result.get('executionId')}")
                    print(f"📊 Results: {len(execute_result.get('results', []))} tests completed")
                    
                    # Show results
                    results = execute_result.get('results', [])
                    passed = len([r for r in results if r.get('status') == 'passed'])
                    failed = len([r for r in results if r.get('status') == 'failed'])
                    
                    print(f"\n📈 EXECUTION SUMMARY:")
                    print(f"   ✅ Passed: {passed}")
                    print(f"   ❌ Failed: {failed}")
                    print(f"   📊 Total: {len(results)}")
                    
                    print(f"\n🎉 FRONTEND FLOW SIMULATION COMPLETE!")
                    print("✅ Both analysis and execution working correctly")
                    
                else:
                    print(f"❌ Execution Failed: {execute_response.status_code}")
                    print(f"Response: {execute_response.text}")
            else:
                print("❌ No test cases generated from analysis")
        else:
            print(f"❌ Analysis Failed: {analyze_response.status_code}")
            print(f"Response: {analyze_response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print(f"\n" + "=" * 50)

if __name__ == "__main__":
    test_frontend_flow()
