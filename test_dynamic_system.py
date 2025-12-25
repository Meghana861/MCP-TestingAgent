"""
Test Dynamic Integrated Self-Healing System
Demonstrates the complete dynamic reporting with live evidence capture
"""

import asyncio
import requests
import json
from datetime import datetime

# Backend URL
BACKEND_URL = "http://localhost:9001"

async def test_dynamic_system():
    """Test the dynamic integrated self-healing system"""
    
    print("🚀 Testing Dynamic Integrated Self-Healing System")
    print("=" * 60)
    
    # Test case with healing scenarios
    test_cases = [
        {
            "id": "test-001",
            "title": "Account Settings Feature Test",
            "description": "Test user authentication and account management functionality",
            "category": "functional",
            "priority": "Medium",
            "steps": [
                "Navigate to https://supabase.com",
                "Click on Sign In button",
                "Enter username: testuser@example.com",
                "Enter password: password123",
                "Click on Dashboard link",
                "Verify account settings page loads"
            ],
            "expectedResult": "User should be able to access account settings successfully"
        }
    ]
    
    # Execute test cases with dynamic self-healing
    print("📋 Executing test cases with dynamic integrated self-healing...")
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/execute-testcases",
            json={"testCases": test_cases},
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Test execution completed successfully!")
            print(f"📊 Execution ID: {result.get('executionId', 'N/A')}")
            print(f"📈 Results: {len(result.get('results', []))} test cases executed")
            
            # Display results summary
            for i, test_result in enumerate(result.get('results', []), 1):
                status_icon = "✅" if test_result.get('status') == 'passed' else "❌"
                healing_info = " (with healing)" if test_result.get('healingApplied') else ""
                print(f"  {i}. {status_icon} {test_result.get('title', 'Unknown')}{healing_info}")
                print(f"     Execution time: {test_result.get('executionTime', 0)}ms")
                if test_result.get('healingApplied'):
                    print(f"     🩹 Self-healing was applied")
            
            return True
        else:
            print(f"❌ Test execution failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("⏰ Test execution timed out (this is normal for browser automation)")
        return False
    except Exception as e:
        print(f"❌ Error executing tests: {str(e)}")
        return False

def test_analyze_website():
    """Test website analysis for maximum test generation"""
    
    print("\n🔍 Testing Website Analysis for Maximum Test Generation")
    print("=" * 60)
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/analyze-website-maximum",
            json={"url": "https://supabase.com"},
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Website analysis completed successfully!")
            
            # Display analysis summary
            if 'testCases' in result:
                test_cases = result['testCases']
                print(f"📋 Generated {len(test_cases)} test cases")
                
                # Show first few test cases
                for i, tc in enumerate(test_cases[:3], 1):
                    print(f"  {i}. {tc.get('title', 'Unknown Test')}")
                    print(f"     Category: {tc.get('category', 'N/A')}")
                    print(f"     Priority: {tc.get('priority', 'N/A')}")
                    print(f"     Steps: {len(tc.get('steps', []))} steps")
                
                if len(test_cases) > 3:
                    print(f"  ... and {len(test_cases) - 3} more test cases")
            
            return True
        else:
            print(f"❌ Website analysis failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error analyzing website: {str(e)}")
        return False

def check_backend_status():
    """Check if backend is running"""
    
    print("🔧 Checking Backend Status")
    print("=" * 30)
    
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running and healthy")
            return True
        else:
            print(f"⚠️ Backend responded with status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Backend is not running or not accessible")
        print("   Please start the backend server: python main.py")
        return False
    except Exception as e:
        print(f"❌ Error checking backend: {str(e)}")
        return False

async def main():
    """Main test function"""
    
    print("🧪 DYNAMIC INTEGRATED SELF-HEALING TEST SUITE")
    print("=" * 70)
    print(f"🕒 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Check backend status
    if not check_backend_status():
        print("\n❌ Cannot proceed without backend. Please start the backend server first.")
        return
    
    print()
    
    # Test website analysis
    analysis_success = test_analyze_website()
    
    # Test dynamic execution (if analysis succeeded)
    if analysis_success:
        execution_success = await test_dynamic_system()
        
        if execution_success:
            print("\n🎉 All tests completed successfully!")
            print("\n📖 Instructions:")
            print("1. Open your browser to http://localhost:3001")
            print("2. Go to the Test Results tab")
            print("3. Switch to 'Dynamic Live' view mode")
            print("4. See the dynamic reports with:")
            print("   • Business Summary in exact format")
            print("   • QA-Detailed Report with step-by-step results")
            print("   • Self-Healing Analysis with detailed strategies")
            print("   • Live Console Logs with timing")
            print("   • Evidence & Screenshots")
        else:
            print("\n⚠️ Test execution had issues, but this may be normal for browser automation")
    else:
        print("\n⚠️ Website analysis had issues")
    
    print(f"\n🕒 Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    asyncio.run(main())
