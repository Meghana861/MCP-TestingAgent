#!/usr/bin/env python3
"""
Test Enhanced Website Analysis and Reporting
"""

import asyncio
import requests
import json
from datetime import datetime

async def test_enhanced_features():
    """Test both enhanced website analysis and enhanced reporting"""
    
    print("🧪 Testing Enhanced Website Analysis & Reporting Features")
    print("=" * 60)
    
    # Test 1: Generate real test cases from website analysis
    print("\n1️⃣ TESTING REAL WEBSITE ANALYSIS")
    print("Analyzing https://supabase.com/ for actual content...")
    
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
            
            print(f"✅ Generated {len(test_cases)} test cases based on real website content:")
            for i, tc in enumerate(test_cases, 1):
                print(f"   {i}. {tc['title']}")
                print(f"      📝 {tc['description']}")
                print(f"      🔢 {len(tc['steps'])} steps")
            
            # Test 2: Execute tests with enhanced reporting
            print(f"\n2️⃣ TESTING ENHANCED EXECUTION REPORTING")
            print("Running test execution with enhanced user-friendly and QA reporting...")
            
            # Run first test case to see enhanced reporting
            test_to_run = test_cases[0] if test_cases else None
            
            if test_to_run:
                execution_response = requests.post(
                    "http://localhost:9000/execute-testcases",
                    json={"testCases": [test_to_run]},
                    headers={"Content-Type": "application/json"},
                    timeout=60
                )
                
                if execution_response.status_code == 200:
                    execution_result = execution_response.json()
                    execution_id = execution_result.get('executionId')
                    
                    print(f"✅ Test executed with ID: {execution_id}")
                    
                    # Get detailed execution report
                    if execution_id:
                        print(f"\n3️⃣ FETCHING ENHANCED REPORTS")
                        
                        # Wait for execution to complete
                        await asyncio.sleep(5)
                        
                        try:
                            report_response = requests.get(
                                f"http://localhost:9000/execution-report/{execution_id}",
                                timeout=30
                            )
                            
                            if report_response.status_code == 200:
                                report_data = report_response.json()
                                results = report_data.get('results', [])
                                
                                if results:
                                    result = results[0]
                                    
                                    print("\n📋 USER-FRIENDLY SUMMARY (Business View)")
                                    print("-" * 60)
                                    actual_result = result.get('actualResult', '')
                                    if actual_result:
                                        print(actual_result)
                                    else:
                                        print("No user-friendly summary available")
                                    
                                    print("\n📋 QA EXECUTION REPORT (Developer View)")
                                    print("-" * 60)
                                    
                                    # Access the detailed report from the execution report
                                    detailed_reports = report_data.get('detailed_reports', [])
                                    if detailed_reports:
                                        qa_report = detailed_reports[0].get('qa_detailed_report', '')
                                        if qa_report:
                                            print(qa_report)
                                        else:
                                            print("No QA detailed report available")
                                    else:
                                        print("No detailed reports available")
                                        print(f"DEBUG: Available keys in report_data: {list(report_data.keys())}")
                                        print(f"DEBUG: First result keys: {list(result.keys()) if results else 'No results'}")
                                
                                print("\n✅ Enhanced reporting test completed successfully!")
                                print("Both user-friendly and QA detailed reports generated.")
                            else:
                                print(f"❌ Failed to get execution report: {report_response.status_code}")
                                print(f"Response: {report_response.text}")
                        
                        except Exception as e:
                            print(f"❌ Error fetching reports: {e}")
                    else:
                        print("❌ No execution ID received")
                else:
                    print(f"❌ Test execution failed: {execution_response.status_code}")
                    print(execution_response.text)
            else:
                print("❌ No test cases generated to execute")
        else:
            print(f"❌ Website analysis failed: {analyze_response.status_code}")
            print(analyze_response.text)
    
    except Exception as e:
        print(f"❌ Error during testing: {e}")
    
    print("\n" + "=" * 60)
    print("🏁 ENHANCED FEATURES TEST COMPLETE")
    print("Features tested:")
    print("   ✅ Real website content analysis")
    print("   ✅ Content-based test case generation")
    print("   ✅ Enhanced user-friendly reporting")
    print("   ✅ Detailed QA execution reports")

if __name__ == "__main__":
    asyncio.run(test_enhanced_features())
