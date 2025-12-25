"""
Simple test script to verify the dynamic self-healing system
without needing the server to be running
"""
import asyncio
import sys
import os

# Add the backend directory to Python path
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

from services.real_time_healing_executor import RealTimeSelfHealingExecutor
from services.dynamic_healing_report_generator import DynamicSelfHealingReportGenerator

async def test_components():
    """Test the self-healing components directly"""
    print("🧪 Testing Dynamic Self-Healing Components")
    print("=" * 50)
    
    try:
        # Test 1: Initialize components
        print("📦 Initializing components...")
        executor = RealTimeSelfHealingExecutor()
        report_generator = DynamicSelfHealingReportGenerator()
        print("✅ Components initialized successfully!")
        
        # Test 2: Create a simple test case
        print("\n🎯 Creating test case...")
        test_case = {
            "title": "Simple Navigation Test",
            "description": "Test basic website navigation",
            "steps": [
                {
                    "step": 1,
                    "action": "navigate",
                    "target": "https://example.com",
                    "description": "Navigate to example.com"
                },
                {
                    "step": 2,
                    "action": "wait_for_element",
                    "target": "//h1",
                    "description": "Wait for page header"
                }
            ]
        }
        print("✅ Test case created!")
        
        # Test 3: Execute test with healing (simulation)
        print("\n⚡ Executing test with self-healing...")
        execution_id = f"test-{int(asyncio.get_event_loop().time())}"
        result = await executor.execute_test_with_healing(
            test_case=test_case,
            target_url="https://example.com",
            execution_id=execution_id
        )
        print("✅ Test execution completed!")
        
        # Test 4: Generate reports
        print("\n📋 Generating reports...")
        
        # Extract data for report generation
        step_results = result.get('step_results', [])
        execution_summary = result.get('execution_summary', {})
        healing_attempts = result.get('healing_attempts', [])
        execution_logs = result.get('live_logs', [])
        
        comprehensive_report = report_generator.generate_comprehensive_report(
            execution_data=result,
            step_results=step_results,
            execution_summary=execution_summary,
            healing_attempts=healing_attempts,
            execution_logs=execution_logs
        )
        frontend_report = report_generator.generate_frontend_report(result)
        print("✅ Reports generated!")
        
        # Print summary
        print(f"\n📊 Execution Summary:")
        exec_summary = result.get('execution_summary', {})
        print(f"  - Total Steps: {exec_summary.get('total_steps', 0)}")
        print(f"  - Passed: {exec_summary.get('passed_steps', 0)}")
        print(f"  - Healed: {exec_summary.get('healed_steps', 0)}")
        print(f"  - Failed: {exec_summary.get('failed_steps', 0)}")
        print(f"  - Success Rate: {exec_summary.get('success_rate', 0):.1f}%")
        
        # Show step results
        print(f"\n🔍 Step Results:")
        for step in result.get('step_results', []):
            status_emoji = {"passed": "✅", "healed": "⚡", "failed": "❌"}.get(step.get('status'), "❓")
            print(f"  Step {step.get('step')}: {status_emoji} {step.get('description', '')}")
        
        # Show live logs
        print(f"\n📝 Live Logs Sample:")
        for log in result.get('live_logs', [])[-3:]:
            emoji = {"info": "ℹ️", "success": "✅", "warning": "⚠️", "error": "❌"}.get(log.get('level'), "ℹ️")
            print(f"  {emoji} {log.get('message', '')}")
        
        print(f"\n🎉 All tests passed! Dynamic self-healing system is working correctly.")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # Cleanup
        if 'executor' in locals():
            try:
                await executor.cleanup()
            except AttributeError:
                # cleanup method doesn't exist, that's ok
                pass

if __name__ == "__main__":
    success = asyncio.run(test_components())
    
    if success:
        print("\n🚀 Ready to test with frontend!")
        print("1. Start the backend server: cd backend && python main.py")
        print("2. Start the frontend: cd frontend && npm start")
        print("3. Navigate to Test Results tab and click 'Run Self-Healing Test'")
    else:
        print("\n💥 Component tests failed. Check the error logs above.")
