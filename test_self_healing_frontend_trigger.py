#!/usr/bin/env python3
"""
Test self-healing functionality by triggering test execution with some failures
"""

import asyncio
import json
import aiohttp
import time

async def test_self_healing_frontend():
    """Test self-healing by generating tests and running them via API"""
    
    print("🩹 Testing self-healing functionality for frontend display")
    
    base_url = "http://localhost:9000"
    
    # First generate test cases 
    analyze_url = f"{base_url}/analyze-website-maximum"
    test_data = {
        "url": "https://supabase.com"
    }
    
    print(f"📡 Generating test cases for Supabase...")
    
    async with aiohttp.ClientSession() as session:
        # Generate test cases
        async with session.post(analyze_url, json=test_data) as response:
            if response.status == 200:
                result = await response.json()
                test_cases = result.get('testCases', [])
                print(f"✅ Generated {len(test_cases)} test cases")
                
                # Take only first 5 test cases for demo
                test_cases = test_cases[:5]
                
                # Execute test cases to trigger self-healing
                execute_url = f"{base_url}/execute-testcases"
                execute_data = {
                    "testCases": test_cases
                }
                
                print(f"🚀 Executing {len(test_cases)} test cases...")
                
                async with session.post(execute_url, json=execute_data) as exec_response:
                    if exec_response.status == 200:
                        result = await exec_response.json()
                        execution_id = result.get('executionId')
                        print(f"✅ Test execution completed!")
                        print(f"📊 Execution ID: {execution_id}")
                        
                        # Check for self-healing in results
                        results = result.get('results', [])
                        healing_count = 0
                        for test_result in results:
                            if hasattr(test_result, 'selfHealingAttempted') or (isinstance(test_result, dict) and test_result.get('selfHealingAttempted')):
                                healing_count += 1
                                healing_status = test_result.get('selfHealingStatus', 'Unknown') if isinstance(test_result, dict) else getattr(test_result, 'selfHealingStatus', 'Unknown')
                                print(f"  🩹 Self-healing: {healing_status}")
                        
                        print(f"🎯 Tests with self-healing: {healing_count}/{len(results)}")
                        print(f"💻 Check the frontend at http://localhost:3000 for blue healing status boxes!")
                        
                    else:
                        print(f"❌ Test execution failed: {exec_response.status}")
                        print(await exec_response.text())
            else:
                print(f"❌ Test generation failed: {response.status}")
                print(await response.text())

if __name__ == "__main__":
    asyncio.run(test_self_healing_frontend())
