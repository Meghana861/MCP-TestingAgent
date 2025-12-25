"""
Test the video recording and script generation functionality
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.video_recorder import video_recorder
from services.enhanced_selenium_executor import EnhancedSeleniumExecutor
from schemas import TestCase, TestCategory, TestPriority
import time

async def test_video_recording():
    """Test video recording during test execution"""
    
    print("🚀 Testing Video Recording and Script Generation")
    
    # Start video recording
    execution_id = "test_execution_123"
    video_path = video_recorder.start_recording(execution_id, "demo_test")
    print(f"📹 Started recording: {video_path}")
    
    # Create a test case
    test_case = TestCase(
        id="test_001",
        title="Sample Login Test",
        description="Test user login functionality",
        steps=["Navigate to login page", "Enter username", "Enter password", "Click login button"],
        expectedResult="User should be logged in successfully",
        category=TestCategory.FUNCTIONAL,
        priority=TestPriority.HIGH,
        url="https://httpbin.org",
        aiGenerated=True,
        generationSource="demo"
    )
    
    # Initialize executor
    executor = EnhancedSeleniumExecutor()
    executor.current_execution_id = execution_id
    
    try:
        # Simulate test execution with screenshots
        print("📸 Taking screenshots during test execution")
        video_recorder.capture_screenshot("test_start")
        
        # Execute the test case
        result = await executor.execute_test(test_case, "https://httpbin.org")
        print(f"✅ Test executed: {result.status}")
        
        video_recorder.capture_screenshot("test_end")
        
        # Simulate some time for video recording
        print("⏳ Simulating test execution (5 seconds)...")
        await asyncio.sleep(5)
        
    finally:
        # Stop recording
        evidence = video_recorder.stop_recording()
        print(f"📹 Recording stopped")
        print(f"📊 Evidence summary:")
        print(f"   - Video: {evidence.get('video_path', 'None')}")
        print(f"   - Screenshots: {evidence.get('total_screenshots', 0)}")
        print(f"   - Has video: {evidence.get('has_video', False)}")
        print(f"   - Generated scripts: {len(executor.generated_scripts)}")
        
        # Display script information
        if executor.generated_scripts:
            for script in executor.generated_scripts:
                print(f"   - Script: {script['title']} -> {script['script_path']}")
        
        return evidence

if __name__ == "__main__":
    asyncio.run(test_video_recording())
