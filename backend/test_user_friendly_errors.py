#!/usr/bin/env python3
"""
Test script to verify user-friendly error message generation
"""

import asyncio
import sys
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from models.schemas import TestCase, FailureDetails
from services.enhanced_selenium_executor import EnhancedSeleniumExecutor

async def test_user_friendly_messages():
    """Test that user-friendly error messages are generated correctly"""
    
    print("🧪 Testing User-Friendly Error Message Generation")
    print("=" * 60)
    
    executor = EnhancedSeleniumExecutor()
    
    # Test different types of errors
    test_errors = [
        {
            "name": "Stale Element Error",
            "error": Exception("stale element reference: element is not attached to the page document"),
            "expected_contains": "webpage updated while we were testing"
        },
        {
            "name": "Element Not Found Error", 
            "error": Exception("no such element: Unable to locate element"),
            "expected_contains": "couldn't find an element"
        },
        {
            "name": "Timeout Error",
            "error": Exception("timeout: Timed out receiving message from renderer"),
            "expected_contains": "took too long to respond"
        },
        {
            "name": "Element Not Clickable Error",
            "error": Exception("element click intercepted: element not clickable at point"),
            "expected_contains": "couldn't click it because something is covering"
        }
    ]
    
    # Create a dummy test case
    test_case = TestCase(
        id="test-001",
        title="User Friendly Error Test",
        description="Testing user-friendly error messages",
        steps=["Navigate to https://example.com", "Click button"],
        expectedResult="Should show user-friendly error",
        category="functional"
    )
    
    print("\n🔍 Testing Error Message Generation:")
    print("-" * 40)
    
    for test_error in test_errors:
        print(f"\n📋 {test_error['name']}:")
        
        try:
            # Create failure details using the enhanced executor
            failure_details = executor._create_failure_details(test_error['error'], test_case)
            
            print(f"  ✅ Category: {failure_details.category}")
            print(f"  ✅ Error Type: {failure_details.errorType}")
            
            if failure_details.userFriendlyMessage:
                print(f"  ✅ User-Friendly Message: {failure_details.userFriendlyMessage}")
                
                # Check if the expected content is in the user-friendly message
                if test_error['expected_contains'].lower() in failure_details.userFriendlyMessage.lower():
                    print(f"  ✅ Message contains expected content: '{test_error['expected_contains']}'")
                else:
                    print(f"  ❌ Message does NOT contain expected content: '{test_error['expected_contains']}'")
            else:
                print(f"  ❌ NO USER-FRIENDLY MESSAGE GENERATED!")
                
            if failure_details.suggestedFix:
                print(f"  ✅ Suggested Fix: {failure_details.suggestedFix}")
            
            print(f"  📝 Technical Details: {failure_details.reason[:100]}...")
            
        except Exception as e:
            print(f"  ❌ Error creating failure details: {e}")
    
    print("\n" + "=" * 60)
    print("✅ User-Friendly Error Message Test Complete!")

if __name__ == "__main__":
    asyncio.run(test_user_friendly_messages())
