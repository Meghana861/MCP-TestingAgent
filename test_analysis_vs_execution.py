#!/usr/bin/env python3
"""
Test to verify what test cases are being generated vs executed
"""

import sys
sys.path.append('backend')

import asyncio
import requests
import json

async def test_analysis_vs_execution():
    """Test the difference between analysis and execution"""
    
    print("🔍 Testing Analysis vs Execution for Supabase")
    print("=" * 60)
    
    base_url = "http://localhost:9000"
    test_url = "https://supabase.com/"
    
    # Test 1: Website Analysis
    print(f"\n1️⃣ Testing Website Analysis for {test_url}")
    print("-" * 40)
    
    try:
        response = requests.post(
            f"{base_url}/analyze-website",
            json={"url": test_url},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            test_cases = data.get('testCases', [])
            print(f"✅ Analysis Generated {len(test_cases)} test cases:")
            
            for i, test_case in enumerate(test_cases[:3], 1):
                print(f"   {i}. {test_case.get('title', 'No title')}")
                print(f"      Category: {test_case.get('category', 'N/A')}")
                print(f"      Steps: {len(test_case.get('steps', []))}")
                if test_case.get('steps'):
                    print(f"      First Step: {test_case['steps'][0]}")
                print()
            
            if len(test_cases) > 3:
                print(f"   ... and {len(test_cases) - 3} more test cases")
                
        else:
            print(f"❌ Analysis failed: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Error in analysis: {e}")
    
    # Test 2: Test Execution (to see what actually gets executed)
    print(f"\n2️⃣ Testing Test Execution")
    print("-" * 40)
    
    # Use a simple test case to see what the executor generates
    sample_test_case = {
        "id": "test_supabase_sample",
        "title": "Supabase Platform Test",
        "description": f"Test Supabase platform functionality | Endpoint: {test_url}",
        "steps": ["Navigate to homepage", "Check documentation"],
        "expectedResult": "Platform should work correctly",
        "category": "functional",
        "priority": "High"
    }
    
    try:
        response = requests.post(
            f"{base_url}/execute-testcases",
            json={"testCases": [sample_test_case]},
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            results = data.get('results', [])
            print(f"✅ Execution completed with {len(results)} results:")
            
            if results:
                result = results[0]
                print(f"   Status: {result.get('status', 'N/A')}")
                print(f"   Actual Result: {result.get('actualResult', 'N/A')[:200]}...")
                
                # Check if the actualResult mentions Supabase or is generic
                actual_result = result.get('actualResult', '')
                if 'supabase' in actual_result.lower():
                    print("   ✅ Result is Supabase-specific!")
                elif 'paytm' in actual_result.lower():
                    print("   ❌ Result mentions Paytm (generic hardcoded)")
                else:
                    print("   ⚠️  Result is generic")
                    
        else:
            print(f"❌ Execution failed: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Error in execution: {e}")
    
    print(f"\n🎯 Diagnosis:")
    print("If analysis generates Supabase-specific test cases but execution")
    print("shows Paytm-related results, then the enhanced_test_executor")
    print("is ignoring the actual test cases and generating its own.")

if __name__ == "__main__":
    asyncio.run(test_analysis_vs_execution())
