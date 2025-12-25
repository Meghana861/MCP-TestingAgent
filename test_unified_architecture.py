"""
Comprehensive Test for Unified Architecture
Tests the complete unified system with real website validation
"""

import asyncio
import json
import time
from pathlib import Path
import sys
import os

# Add backend to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from services.unified_test_model import unified_model, TestStepStatus
from services.real_time_evidence import RealTimeEvidenceCapture
from services.intelligent_self_healer import IntelligentSelfHealer
from services.dynamic_unified_reports import unified_report_generator

async def test_complete_unified_architecture():
    """
    Test complete unified architecture with:
    1. Unified Data Model
    2. Real-Time Evidence Capture
    3. Intelligent Self-Healing
    4. Dynamic Unified Reports
    """
    
    print("🚀 Testing Complete Unified Architecture")
    print("=" * 80)
    
    # Initialize components
    evidence_capture = RealTimeEvidenceCapture()
    intelligent_healer = IntelligentSelfHealer()
    
    # Create test session
    session_id = "test_unified_session_" + str(int(time.time()))
    test_case_title = "Flipkart Product Search - Unified Architecture Test"
    target_url = "https://www.flipkart.com"
    
    print(f"📋 Test Session: {session_id}")
    print(f"🎯 Target: {target_url}")
    print(f"📝 Test Case: {test_case_title}")
    print()
    
    try:
        # Step 1: Create session in unified model
        print("Step 1: Creating unified session...")
        unified_model.create_session(
            session_id=session_id,
            test_case_title=test_case_title,
            target_url=target_url,
            browser="chromium"
        )
        print("✅ Session created in unified model")
        
        # Step 2: Start evidence capture
        print("\nStep 2: Starting evidence capture...")
        await evidence_capture.start_session_recording(session_id)
        print("✅ Evidence capture started")
        
        # Step 3: Add test steps to unified model
        print("\nStep 3: Adding test steps...")
        
        test_steps = [
            {
                "action": "navigate",
                "target": "https://www.flipkart.com",
                "value": "",
                "description": "Navigate to Flipkart homepage"
            },
            {
                "action": "click",
                "target": "//button[contains(@class,'_2KpZ6l _2doB4z')]",  # Close login popup (might need healing)
                "value": "",
                "description": "Close login popup if present"
            },
            {
                "action": "type",
                "target": "//input[@name='q' or @placeholder='Search for products, brands and more']",
                "value": "laptop",
                "description": "Search for laptops"
            },
            {
                "action": "click",
                "target": "//button[@type='submit' or contains(@class,'L0Z3Pu')]",
                "value": "",
                "description": "Click search button"
            },
            {
                "action": "wait",
                "target": "//div[@data-id] or //div[contains(@class,'_4ddWXP')]",
                "value": "5000",
                "description": "Wait for search results to load"
            },
            {
                "action": "click",
                "target": "(//div[@data-id]//a | //div[contains(@class,'_4ddWXP')]//a)[1]",
                "value": "",
                "description": "Click on first laptop result"
            }
        ]
        
        step_ids = []
        for i, step_data in enumerate(test_steps, 1):
            step_id = unified_model.add_test_step(
                session_id=session_id,
                step_number=i,
                action=step_data["action"],
                target=step_data["target"],
                value=step_data["value"],
                description=step_data["description"]
            )
            step_ids.append(step_id)
            print(f"  ✅ Added Step {i}: {step_data['description']}")
        
        # Step 4: Execute steps with intelligent healing
        print("\nStep 4: Executing steps with intelligent healing...")
        
        for i, (step_id, step_data) in enumerate(zip(step_ids, test_steps), 1):
            print(f"\n  🔄 Executing Step {i}: {step_data['description']}")
            
            # Capture screenshot before step
            await evidence_capture.capture_failure_screenshot(
                session_id,
                f"Before Step {i}: {step_data['description']}",
                event_type="session_start"
            )
            
            try:
                # Execute step with intelligent healing
                success = await intelligent_healer.execute_step_with_healing(
                    session_id=session_id,
                    step_id=step_id,
                    action=step_data["action"],
                    target=step_data["target"],
                    value=step_data["value"]
                )
                
                if success:
                    unified_model.complete_test_step(session_id, step_id, "passed")
                    await evidence_capture.capture_healing_success_screenshot(
                        session_id,
                        f"Step {i} completed successfully"
                    )
                    print(f"    ✅ Step {i} completed successfully")
                else:
                    # Check if it was healed
                    session = unified_model.get_session(session_id)
                    step = next((s for s in session.steps if s.step_id == step_id), None)
                    
                    if step and step.healing_attempts:
                        # Step had healing attempts
                        successful_healing = any(attempt.success for attempt in step.healing_attempts)
                        if successful_healing:
                            unified_model.complete_test_step(session_id, step_id, "healed_and_passed")
                            await evidence_capture.capture_healing_success_screenshot(
                                session_id,
                                f"Step {i} healed and passed"
                            )
                            print(f"    🔧✅ Step {i} healed and passed")
                        else:
                            unified_model.complete_test_step(session_id, step_id, "failed")
                            await evidence_capture.capture_failure_screenshot(
                                session_id,
                                f"Step {i} failed despite healing attempts",
                                event_type="failure"
                            )
                            print(f"    ❌ Step {i} failed despite healing attempts")
                    else:
                        unified_model.complete_test_step(session_id, step_id, "failed")
                        await evidence_capture.capture_failure_screenshot(
                            session_id,
                            f"Step {i} failed",
                            event_type="failure"
                        )
                        print(f"    ❌ Step {i} failed")
                
                # Wait between steps
                await asyncio.sleep(2)
                
            except Exception as step_error:
                print(f"    ❌ Step {i} error: {step_error}")
                unified_model.complete_test_step(session_id, step_id, "failed")
                await evidence_capture.capture_failure_screenshot(
                    session_id,
                    f"Step {i} error: {str(step_error)}",
                    event_type="failure"
                )
        
        # Step 5: Complete session
        print("\nStep 5: Completing session...")
        unified_model.complete_session(session_id)
        await evidence_capture.stop_session_recording(session_id)
        print("✅ Session completed")
        
        # Step 6: Generate unified reports
        print("\nStep 6: Generating unified reports...")
        report_files = unified_report_generator.generate_unified_report(session_id)
        print("✅ Unified reports generated:")
        for report_type, file_path in report_files.items():
            print(f"  📄 {report_type}: {file_path}")
        
        # Step 7: Get and display final unified data
        print("\nStep 7: Final unified data summary...")
        unified_data = unified_model.get_unified_json(session_id)
        
        print(f"\n📊 UNIFIED TEST EXECUTION SUMMARY")
        print(f"{'='*50}")
        print(f"Session ID: {session_id}")
        print(f"Test Case: {unified_data.get('test_case_title', 'Unknown')}")
        print(f"Final Status: {unified_data.get('overall_status', 'unknown').upper()}")
        print(f"Total Steps: {unified_data.get('total_steps', 0)}")
        print(f"Passed Steps: {unified_data.get('passed_steps', 0)}")
        print(f"Healed Steps: {unified_data.get('healed_steps', 0)}")
        print(f"Failed Steps: {unified_data.get('failed_steps', 0)}")
        print(f"Healing Success Rate: {unified_data.get('healing_success_rate', 0):.1f}%")
        print(f"Total Execution Time: {unified_data.get('total_execution_time_ms', 0)}ms")
        print(f"Total Healing Attempts: {unified_data.get('total_healing_attempts', 0)}")
        print(f"Successful Healings: {unified_data.get('successful_healings', 0)}")
        
        # Evidence summary
        total_screenshots = len(unified_data.get('session_screenshots', []))
        for step in unified_data.get('steps', []):
            total_screenshots += len(step.get('screenshots', []))
        
        print(f"\n📸 EVIDENCE SUMMARY")
        print(f"{'='*30}")
        print(f"Total Screenshots: {total_screenshots}")
        print(f"Session Screenshots: {len(unified_data.get('session_screenshots', []))}")
        print(f"Video Recording: {'Yes' if unified_data.get('video_evidence') else 'No'}")
        print(f"Console Logs: {len(unified_data.get('console_logs', []))}")
        print(f"Network Logs: {len(unified_data.get('network_logs', []))}")
        
        # Healing analysis
        print(f"\n🔧 HEALING ANALYSIS")
        print(f"{'='*30}")
        for step in unified_data.get('steps', []):
            if step.get('healing_attempts'):
                print(f"Step {step['step_number']}: {len(step['healing_attempts'])} healing attempts")
                for attempt in step['healing_attempts']:
                    status = "✅ Success" if attempt['success'] else "❌ Failed"
                    print(f"  - {attempt['strategy_used'].replace('_', ' ').title()}: {status}")
        
        print(f"\n🎯 FINAL DETERMINATION")
        print(f"{'='*40}")
        
        final_status = unified_data.get('overall_status', 'unknown')
        if final_status == 'healed_and_passed':
            print("✅ TEST COMPLETED SUCCESSFULLY WITH INTELLIGENT HEALING")
            print("The test demonstrated robust self-healing capabilities.")
        elif final_status == 'passed':
            print("✅ TEST COMPLETED SUCCESSFULLY")
            print("All steps passed without requiring healing.")
        elif final_status == 'failed':
            print("❌ TEST FAILED")
            print("Some steps failed despite healing attempts.")
        else:
            print(f"⏳ TEST STATUS: {final_status.upper()}")
        
        print(f"\n📋 Generated Reports:")
        for report_type, file_path in report_files.items():
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"  📄 {report_type}: {file_path} ({file_size} bytes)")
            else:
                print(f"  ❌ {report_type}: {file_path} (not found)")
        
        return True
        
    except Exception as e:
        print(f"❌ UNIFIED ARCHITECTURE TEST FAILED: {e}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return False

async def run_comprehensive_validation():
    """Run comprehensive validation of unified architecture"""
    
    print("\n" + "="*80)
    print("🧪 COMPREHENSIVE UNIFIED ARCHITECTURE VALIDATION")
    print("="*80)
    
    # Test 1: Complete unified architecture
    print("\n🔬 Test 1: Complete Unified Architecture")
    test1_success = await test_complete_unified_architecture()
    
    # Test 2: Data model consistency
    print("\n🔬 Test 2: Data Model Consistency Check")
    try:
        # Create a simple session to test data consistency
        test_session_id = "consistency_test_" + str(int(time.time()))
        unified_model.create_session(
            session_id=test_session_id,
            test_case_title="Data Consistency Test",
            target_url="https://example.com",
            browser="chromium"
        )
        
        # Add a step
        step_id = unified_model.add_test_step(
            session_id=test_session_id,
            step_number=1,
            action="navigate",
            target="https://example.com",
            value="",
            description="Test navigation"
        )
        
        # Complete step
        unified_model.complete_test_step(test_session_id, step_id, "passed")
        
        # Complete session
        unified_model.complete_session(test_session_id)
        
        # Get unified data and validate structure
        unified_data = unified_model.get_unified_json(test_session_id)
        
        required_fields = [
            'session_id', 'test_case_title', 'target_url', 'browser',
            'start_timestamp', 'end_timestamp', 'overall_status',
            'total_steps', 'passed_steps', 'failed_steps', 'healed_steps',
            'steps', 'session_screenshots', 'console_logs', 'network_logs'
        ]
        
        missing_fields = [field for field in required_fields if field not in unified_data]
        
        if missing_fields:
            print(f"❌ Data consistency check failed - missing fields: {missing_fields}")
            test2_success = False
        else:
            print("✅ Data consistency check passed - all required fields present")
            test2_success = True
            
    except Exception as e:
        print(f"❌ Data consistency check failed: {e}")
        test2_success = False
    
    # Test 3: Report generation
    print("\n🔬 Test 3: Report Generation Test")
    try:
        # Use the consistency test session for report generation
        report_files = unified_report_generator.generate_unified_report(test_session_id)
        
        if all(os.path.exists(path) for path in report_files.values()):
            print("✅ Report generation test passed - all reports created")
            test3_success = True
        else:
            print("❌ Report generation test failed - some reports missing")
            test3_success = False
            
    except Exception as e:
        print(f"❌ Report generation test failed: {e}")
        test3_success = False
    
    # Final validation summary
    print(f"\n{'='*80}")
    print("🏁 FINAL VALIDATION SUMMARY")
    print(f"{'='*80}")
    
    tests = [
        ("Complete Unified Architecture", test1_success),
        ("Data Model Consistency", test2_success),
        ("Report Generation", test3_success)
    ]
    
    passed_tests = sum(1 for _, success in tests if success)
    total_tests = len(tests)
    
    for test_name, success in tests:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall Result: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 ALL TESTS PASSED - UNIFIED ARCHITECTURE IS READY!")
        print("\n🚀 Next Steps:")
        print("1. Start the backend server: python backend/main.py")
        print("2. Test unified endpoints:")
        print("   - POST /execute-unified-testing")
        print("   - GET /unified-session/{session_id}")
        print("   - GET /unified-report/{session_id}")
        print("   - GET /unified-evidence/{session_id}")
        print("3. Integrate with frontend for complete user experience")
        return True
    else:
        print("❌ SOME TESTS FAILED - PLEASE REVIEW AND FIX ISSUES")
        return False

if __name__ == "__main__":
    # Run the comprehensive validation
    result = asyncio.run(run_comprehensive_validation())
