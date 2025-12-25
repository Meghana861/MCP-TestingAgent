#!/usr/bin/env python3
"""
Debug Report Structure
"""

import requests
import json
import time

def debug_report_structure():
    print("🔍 Debugging Report Structure")
    print("=" * 50)
    
    # Step 1: Analyze website
    analyze_response = requests.post(
        "http://localhost:9000/analyze-website",
        json={"url": "https://supabase.com/"},
        timeout=30
    )
    
    if analyze_response.status_code == 200:
        analysis_result = analyze_response.json()
        test_cases = analysis_result.get('testCases', [])
        
        if test_cases:
            # Execute first test
            execution_response = requests.post(
                "http://localhost:9000/execute-testcases",
                json={"testCases": [test_cases[0]]},
                timeout=120
            )
            
            if execution_response.status_code == 200:
                execution_result = execution_response.json()
                execution_id = execution_result.get('executionId')
                
                print(f"Execution ID: {execution_id}")
                
                # Wait for completion
                time.sleep(10)
                
                # Get detailed report
                report_response = requests.get(
                    f"http://localhost:9000/execution-report/{execution_id}",
                    timeout=30
                )
                
                if report_response.status_code == 200:
                    report_data = report_response.json()
                    
                    print("\n🔍 FULL REPORT STRUCTURE:")
                    print(json.dumps(report_data, indent=2)[:2000] + "...")
                    
                    # Check if detailedReports exists
                    detailed_reports = report_data.get('detailedReports', [])
                    if detailed_reports:
                        print(f"\n🔍 DETAILED REPORTS COUNT: {len(detailed_reports)}")
                        if detailed_reports[0]:
                            print("🔍 FIRST DETAILED REPORT KEYS:")
                            print(list(detailed_reports[0].keys()))
                            
                            # Check for actualResult
                            if 'actualResult' in detailed_reports[0]:
                                print("\n📋 USER-FRIENDLY SUMMARY:")
                                print("-" * 40)
                                print(detailed_reports[0]['actualResult'])
                            
                            # Check for qaDetailedReport
                            if 'qaDetailedReport' in detailed_reports[0]:
                                print("\n📋 QA DETAILED REPORT:")
                                print("-" * 40)
                                print(detailed_reports[0]['qaDetailedReport'])
                    
                    else:
                        print("❌ No detailedReports found")
                
                else:
                    print(f"❌ Report fetch failed: {report_response.status_code}")
            
            else:
                print(f"❌ Execution failed: {execution_response.status_code}")
        
        else:
            print("❌ No test cases generated")
    
    else:
        print(f"❌ Analysis failed: {analyze_response.status_code}")

if __name__ == "__main__":
    debug_report_structure()
