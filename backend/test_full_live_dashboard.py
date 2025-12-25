#!/usr/bin/env python3

import requests
import json
import time
import asyncio
import websockets

def test_full_live_dashboard():
    """Demonstrate full live execution with dashboard updates"""
    
    print("🚀 TESTING FULL LIVE DASHBOARD EXECUTION")
    print("=" * 50)
    
    # Test website analysis with a more interesting site
    websites = [
        "https://paytm.com/",
        "https://www.amazon.com/",
        "https://www.flipkart.com/"
    ]
    
    for website in websites:
        try:
            print(f"\n📊 Testing Website: {website}")
            print("-" * 30)
            
            # Step 1: Analyze website
            print("🔍 Step 1: Analyzing website...")
            analyze_data = {"url": website}
            
            analyze_response = requests.post(
                "http://localhost:9000/analyze-website",
                json=analyze_data,
                timeout=30
            )
            
            if analyze_response.status_code == 200:
                result = analyze_response.json()
                test_cases = result.get('testCases', [])
                print(f"✅ Generated {len(test_cases)} test cases")
                
                if test_cases:
                    # Step 2: Execute first 10 test cases for demo
                    print("🔥 Step 2: Executing test cases with live results...")
                    
                    execute_data = {
                        "testCases": test_cases[:10]  # First 10 for quick demo
                    }
                    
                    print(f"🎯 Executing {len(execute_data['testCases'])} test cases...")
                    print("👁️  Watch the dashboard at http://localhost:3001 for live updates!")
                    
                    execute_response = requests.post(
                        "http://localhost:9000/execute-testcases",
                        json=execute_data,
                        timeout=120  # Allow more time for real execution
                    )
                    
                    if execute_response.status_code == 200:
                        exec_result = execute_response.json()
                        execution_id = exec_result.get('executionId', 'Unknown')
                        results = exec_result.get('results', [])
                        
                        # Count results
                        passed = len([r for r in results if r.get('status') == 'passed'])
                        failed = len([r for r in results if r.get('status') == 'failed'])
                        pending = len([r for r in results if r.get('status') == 'pending'])
                        
                        print(f"\n📈 EXECUTION COMPLETE!")
                        print(f"🆔 Execution ID: {execution_id}")
                        print(f"✅ Passed: {passed}")
                        print(f"❌ Failed: {failed}")
                        print(f"⏳ Pending: {pending}")
                        print(f"📊 Total: {len(results)}")
                        
                        # Show detailed results
                        print(f"\n📋 DETAILED RESULTS:")
                        for i, result in enumerate(results):
                            status = result.get('status', 'unknown')
                            title = result.get('title', 'No title')
                            actual_result = result.get('actualResult', 'No result')
                            
                            status_icon = "✅" if status == 'passed' else "❌" if status == 'failed' else "⏳"
                            print(f"{i+1:2d}. {status_icon} {status.upper()}: {title}")
                            
                            # Show truncated result
                            if actual_result and len(actual_result) > 100:
                                print(f"     └─ {actual_result[:100]}...")
                            elif actual_result:
                                print(f"     └─ {actual_result}")
                        
                        print(f"\n🎉 SUCCESS: Live test execution completed for {website}")
                        
                    else:
                        print(f"❌ Test execution failed: {execute_response.status_code}")
                        print(f"Response: {execute_response.text}")
                else:
                    print("❌ No test cases generated")
            else:
                print(f"❌ Website analysis failed: {analyze_response.status_code}")
                print(f"Response: {analyze_response.text}")
                
            print(f"\n{'='*50}")
            
            # Wait between websites to see results
            if website != websites[-1]:
                print("⏱️  Waiting 5 seconds before next website...")
                time.sleep(5)
                
        except Exception as e:
            print(f"❌ Error testing {website}: {e}")
            continue
    
    print("\n🎊 ALL TESTS COMPLETED!")
    print("🌐 Check the dashboard at http://localhost:3001 for full live results")
    print("📊 All test executions are now visible in the sidebar with live status updates")

if __name__ == "__main__":
    test_full_live_dashboard()
