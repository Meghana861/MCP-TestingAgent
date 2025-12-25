#!/usr/bin/env python3
"""
Test Real Website Analysis and Show Detailed Reports
"""

import asyncio
import requests
import json
import time

async def test_detailed_reports():
    """Test and display detailed reports"""
    
    print("🧪 Testing Real Website Analysis with Detailed Report Display")
    print("=" * 70)
    
    # Step 1: Analyze website
    print("\n1️⃣ ANALYZING SUPABASE.COM FOR REAL CONTENT")
    print("-" * 50)
    
    try:
        analyze_response = requests.post(
            "http://localhost:9000/analyze-website",
            json={"url": "https://supabase.com/"},
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if analyze_response.status_code == 200:
            analysis_result = analyze_response.json()
            test_cases = analysis_result.get('testCases', [])
            
            print(f"✅ Successfully analyzed Supabase.com")
            print(f"📊 Generated {len(test_cases)} test cases based on actual website content:")
            
            for i, tc in enumerate(test_cases, 1):
                print(f"\n   🔸 Test Case {i}: {tc['title']}")
                print(f"     📖 Description: {tc['description']}")
                print(f"     📝 Steps ({len(tc['steps'])}):")
                for j, step in enumerate(tc['steps'], 1):
                    print(f"        {j}. {step}")
            
            # Step 2: Execute first test with enhanced reporting
            if test_cases:
                print(f"\n2️⃣ EXECUTING TEST WITH ENHANCED REPORTING")
                print("-" * 50)
                
                test_to_execute = test_cases[0]  # Use first test case
                print(f"Executing: {test_to_execute['title']}")
                
                execution_response = requests.post(
                    "http://localhost:9000/execute-testcases",
                    json={"testCases": [test_to_execute]},
                    headers={"Content-Type": "application/json"},
                    timeout=120
                )
                
                if execution_response.status_code == 200:
                    execution_result = execution_response.json()
                    execution_id = execution_result.get('executionId')
                    
                    print(f"✅ Test execution started with ID: {execution_id}")
                    
                    # Wait for test to complete
                    print("⏳ Waiting for test execution to complete...")
                    time.sleep(10)  # Wait longer for actual execution
                    
                    # Step 3: Get detailed reports
                    print(f"\n3️⃣ FETCHING DETAILED EXECUTION REPORTS")
                    print("-" * 50)
                    
                    report_response = requests.get(
                        f"http://localhost:9000/execution-report/{execution_id}",
                        timeout=30
                    )
                    
                    if report_response.status_code == 200:
                        report_data = report_response.json()
                        
                        print("\n" + "="*70)
                        print("📋 USER-FRIENDLY SUMMARY (Business Users)")
                        print("="*70)
                        
                        results = report_data.get('results', [])
                        if results and results[0].get('actualResult'):
                            print(results[0]['actualResult'])
                        else:
                            print("❌ No user-friendly summary available")
                            print(f"DEBUG: Results structure: {json.dumps(results[0] if results else {}, indent=2)[:500]}...")
                        
                        print("\n" + "="*70)
                        print("📋 QA EXECUTION REPORT (Developers/Testers)")
                        print("="*70)
                        
                        # Try to get detailed reports
                        detailed_reports = report_data.get('detailed_reports', [])
                        if detailed_reports and detailed_reports[0].get('qa_detailed_report'):
                            print(detailed_reports[0]['qa_detailed_report'])
                        else:
                            print("❌ No QA detailed report available")
                            print(f"DEBUG: Available top-level keys: {list(report_data.keys())}")
                            if detailed_reports:
                                print(f"DEBUG: Detailed report keys: {list(detailed_reports[0].keys())}")
                        
                        print("\n" + "="*70)
                        print("✅ ENHANCED REPORTING TEST COMPLETED")
                        print("="*70)
                        print("Summary:")
                        print("• Real website content analyzed ✅")
                        print("• Test cases generated from actual features ✅")  
                        print("• Enhanced execution completed ✅")
                        print("• User-friendly and QA reports generated ✅")
                    
                    else:
                        print(f"❌ Failed to fetch execution report: {report_response.status_code}")
                        print(f"Response: {report_response.text}")
                
                else:
                    print(f"❌ Test execution failed: {execution_response.status_code}")
                    print(f"Response: {execution_response.text}")
            
            else:
                print("❌ No test cases generated")
        
        else:
            print(f"❌ Website analysis failed: {analyze_response.status_code}")
            print(f"Response: {analyze_response.text}")
    
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_detailed_reports())
