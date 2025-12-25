import asyncio
import json
from services.real_time_healing_executor import RealTimeSelfHealingExecutor
from services.dynamic_healing_report_generator import DynamicSelfHealingReportGenerator

async def test_dynamic_self_healing():
    """Test the dynamic self-healing system end-to-end"""
    print("🧪 Starting Dynamic Self-Healing Test...")
    
    # Initialize components
    executor = RealTimeSelfHealingExecutor()
    report_generator = DynamicSelfHealingReportGenerator()
    
    # Test URL
    test_url = "https://supabase.com"
    
    # Test case definition
    test_case = {
        "title": "Supabase Website Navigation Test",
        "description": "Test basic navigation and element interaction on Supabase website",
        "steps": [
            {
                "step": 1,
                "action": "navigate",
                "target": test_url,
                "description": f"Navigate to {test_url}"
            },
            {
                "step": 2,
                "action": "click",
                "target": "//a[contains(text(), 'Developers')]",
                "description": "Click on 'Developers' link"
            },
            {
                "step": 3,
                "action": "wait_for_element",
                "target": "//h1[contains(text(), 'Developer')]",
                "description": "Wait for developer page to load"
            },
            {
                "step": 4,
                "action": "click", 
                "target": "//a[contains(text(), 'Documentation')]",
                "description": "Click on 'Documentation' link"
            },
            {
                "step": 5,
                "action": "verify_element",
                "target": "//h1 | //h2",
                "description": "Verify documentation page loaded"
            }
        ]
    }
    
    try:
        # Execute test with self-healing
        print(f"🎯 Executing test case: {test_case['title']}")
        execution_result = await executor.execute_test_with_healing(
            test_case=test_case,
            target_url=test_url
        )
        
        print("✅ Test execution completed!")
        print(f"📊 Execution Summary:")
        print(f"  - Total Steps: {execution_result['execution_summary']['total_steps']}")
        print(f"  - Passed: {execution_result['execution_summary']['passed_steps']}")
        print(f"  - Healed: {execution_result['execution_summary']['healed_steps']}")
        print(f"  - Failed: {execution_result['execution_summary']['failed_steps']}")
        print(f"  - Success Rate: {execution_result['execution_summary']['success_rate']:.1f}%")
        print(f"  - Healing Rate: {execution_result['execution_summary']['healing_success_rate']:.1f}%")
        
        # Generate comprehensive report
        print("\n📋 Generating comprehensive report...")
        comprehensive_report = report_generator.generate_comprehensive_report(execution_result)
        
        # Generate frontend-optimized report
        print("🎨 Generating frontend report...")
        frontend_report = report_generator.generate_frontend_report(execution_result)
        
        # Print live logs sample
        print("\n📝 Live Logs Sample (last 5 entries):")
        for log in execution_result.get('live_logs', [])[-5:]:
            emoji = {"info": "ℹ️", "success": "✅", "warning": "⚠️", "error": "❌"}.get(log['level'], "ℹ️")
            print(f"  {emoji} {log['timestamp']}: {log['message']}")
        
        # Print step results summary
        print("\n🔍 Step Results Summary:")
        for step_result in execution_result.get('step_results', []):
            status_emoji = {"passed": "✅", "healed": "⚡", "failed": "❌"}.get(step_result['status'], "❓")
            healing_note = " (Self-Healing Applied)" if step_result.get('healing_applied') else ""
            print(f"  Step {step_result['step']}: {status_emoji} {step_result['description']}{healing_note}")
            
            if step_result.get('healing_details'):
                for detail in step_result['healing_details']:
                    strategy_status = "✅" if detail['status'] == 'success' else "❌"
                    print(f"    └─ {strategy_status} {detail['strategy']}: {detail['description']}")
        
        # Print healing analysis if available
        if execution_result.get('healing_analysis', {}).get('healing_occurred'):
            print("\n⚡ Self-Healing Analysis:")
            healing_analysis = execution_result['healing_analysis']
            print(f"  - Total Healing Attempts: {healing_analysis.get('total_healing_attempts', 0)}")
            print(f"  - Successful Healings: {healing_analysis.get('successful_healings', 0)}")
            print(f"  - Healing Success Rate: {healing_analysis.get('healing_success_rate', 0):.1f}%")
        
        # Save reports for inspection
        with open('test_dynamic_healing_result.json', 'w') as f:
            json.dump(execution_result, f, indent=2, default=str)
        
        with open('test_comprehensive_report.json', 'w') as f:
            json.dump(comprehensive_report, f, indent=2, default=str)
            
        with open('test_frontend_report.json', 'w') as f:
            json.dump(frontend_report, f, indent=2, default=str)
        
        print("\n💾 Reports saved:")
        print("  - test_dynamic_healing_result.json")
        print("  - test_comprehensive_report.json") 
        print("  - test_frontend_report.json")
        
        return execution_result
        
    except Exception as e:
        print(f"❌ Test execution failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        # Cleanup
        await executor.cleanup()

if __name__ == "__main__":
    print("🚀 Dynamic Self-Healing Test System")
    print("=" * 50)
    
    result = asyncio.run(test_dynamic_self_healing())
    
    if result:
        print("\n🎉 Test completed successfully!")
        print("Check the generated JSON files for detailed reports.")
    else:
        print("\n💥 Test failed. Check the error logs above.")
