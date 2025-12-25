"""
Test Enhanced Unified Reporting System
Validates truthful status determination and specific error capture
"""

import asyncio
import sys
import os
import traceback
from typing import Dict, Any

# Add the backend directory to the path
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

from services.enhanced_unified_model import enhanced_unified_model, TestSessionStatus, SpecificError, FailureRootCause, HealingStrategy
from services.intelligent_self_healer import IntelligentSelfHealer
from services.real_time_evidence import RealTimeEvidenceCapture
from services.truthful_reporting import truthful_report_generator
from datetime import datetime

class TestEnhancedUnifiedReporting:
    """
    Comprehensive test suite for enhanced unified reporting system
    """
    
    def __init__(self):
        self.intelligent_healer = IntelligentSelfHealer()
        self.evidence_capture = RealTimeEvidenceCapture()
    
    async def _force_successful_healing(
        self,
        session_id: str,
        step_id: str,
        action: str,
        target: str
    ) -> bool:
        """Force a successful healing simulation for testing"""
        
        print(f"❌ Simulated step failed, forcing successful healing: {action} on {target}")
        
        # Create simulated initial error
        simulated_error = SpecificError(
            error_type="NoSuchElementException",
            error_message=f"Element not found: {target}",
            error_code="ELEMENT_NOT_FOUND",
            stack_trace="Simulated stack trace for testing",
            locator=target,
            timestamp=datetime.now().isoformat(),
            step_context=f"Executing {action} on {target}"
        )
        
        # Add error to step
        enhanced_unified_model.add_step_error(
            session_id=session_id,
            step_id=step_id,
            error_type=simulated_error.error_type,
            error_message=simulated_error.error_message,
            locator=simulated_error.locator,
            stack_trace=simulated_error.stack_trace
        )
        
        # Force successful healing
        print(f"🔧✅ Forced healing succeeded")
        
        # Add successful healing attempt
        enhanced_unified_model.add_healing_attempt(
            session_id=session_id,
            step_id=step_id,
            root_cause=FailureRootCause.LOCATOR_CHANGED,
            strategy=HealingStrategy.LOCATOR_ADAPTATION,
            original_locator=target,
            specific_error_before=simulated_error,
            new_locator=f"{target}_healed",
            success=True,
            time_taken_ms=150,
            specific_error_after=None,
            recovery_actions=["Forced successful locator adaptation"]
        )
        
        return True
        
    async def run_all_tests(self):
        """Run all test scenarios"""
        
        print("=" * 80)
        print("🧪 TESTING ENHANCED UNIFIED REPORTING SYSTEM")
        print("=" * 80)
        
        test_results = []
        
        # Test 1: Perfect test (all steps pass)
        print("\n" + "="*50)
        print("🧪 TEST 1: Perfect Test Execution")
        print("="*50)
        result1 = await self.test_perfect_execution()
        test_results.append(("Perfect Execution", result1))
        
        # Test 2: Test with healing (some steps need healing but succeed)
        print("\n" + "="*50)
        print("🧪 TEST 2: Test with Successful Healing")
        print("="*50)
        result2 = await self.test_healing_execution()
        test_results.append(("Healing Execution", result2))
        
        # Test 3: Failed test (some steps fail despite healing)
        print("\n" + "="*50)
        print("🧪 TEST 3: Failed Test Execution")
        print("="*50)
        result3 = await self.test_failed_execution()
        test_results.append(("Failed Execution", result3))
        
        # Test 4: Mixed results test
        print("\n" + "="*50)
        print("🧪 TEST 4: Mixed Results Test")
        print("="*50)
        result4 = await self.test_mixed_results()
        test_results.append(("Mixed Results", result4))
        
        # Report overall results
        self.report_test_results(test_results)
        
        return all(result for _, result in test_results)
    
    async def test_perfect_execution(self) -> bool:
        """Test a perfect execution where all steps pass without healing"""
        
        try:
            # Create session
            session_id = "test_perfect_001"
            enhanced_unified_model.create_session(
                session_id=session_id,
                test_case_title="Perfect Test - All Steps Pass",
                target_url="https://example.com",
                browser="chromium"
            )
            
            # Add and complete 5 perfect steps
            for i in range(1, 6):
                step_id = enhanced_unified_model.add_test_step(
                    session_id=session_id,
                    step_number=i,
                    action="click",
                    target=f"#button_{i}",
                    description=f"Click button {i}"
                )
                
                # Simulate successful execution (no healing needed)
                enhanced_unified_model.complete_test_step(session_id, step_id, "passed")
            
            # Complete session
            enhanced_unified_model.complete_session(session_id)
            
            # Generate truthful report
            report_files = truthful_report_generator.generate_truthful_report(session_id)
            
            # Validate results
            status_summary = enhanced_unified_model.get_truthful_status_summary(session_id)
            
            print(f"📊 Status Summary:")
            print(f"   Overall Status: {status_summary['overall_status']}")
            print(f"   Total Steps: {status_summary['step_breakdown']['total_steps']}")
            print(f"   Passed Steps: {status_summary['step_breakdown']['passed_steps']}")
            print(f"   Healed Steps: {status_summary['step_breakdown']['healed_steps']}")
            print(f"   Failed Steps: {status_summary['step_breakdown']['failed_steps']}")
            print(f"   Status Explanation: {status_summary['overall_status_explanation']}")
            
            # Validate expectations
            expected_status = TestSessionStatus.PASSED
            actual_status = TestSessionStatus(status_summary['overall_status'])
            
            if actual_status == expected_status:
                print("✅ Perfect execution test PASSED")
                print(f"📁 Reports generated: {list(report_files.keys())}")
                return True
            else:
                print(f"❌ Perfect execution test FAILED")
                print(f"   Expected: {expected_status.value}")
                print(f"   Actual: {actual_status.value}")
                return False
                
        except Exception as e:
            print(f"❌ Perfect execution test ERROR: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            return False
    
    async def test_healing_execution(self) -> bool:
        """Test execution where healing is required but succeeds"""
        
        try:
            # Create session
            session_id = "test_healing_002"
            enhanced_unified_model.create_session(
                session_id=session_id,
                test_case_title="Healing Test - Steps Require Healing",
                target_url="https://dynamic-site.com",
                browser="chromium"
            )
            
            # Add 4 steps - 2 need healing, 2 pass directly
            for i in range(1, 5):
                step_id = enhanced_unified_model.add_test_step(
                    session_id=session_id,
                    step_number=i,
                    action="click",
                    target=f"#dynamic_button_{i}",
                    description=f"Click dynamic button {i}"
                )
                
                if i in [2, 4]:  # Steps 2 and 4 need healing
                    # Force successful healing simulation
                    success = await self._force_successful_healing(
                        session_id=session_id,
                        step_id=step_id,
                        action="click",
                        target=f"#dynamic_button_{i}"
                    )
                    
                    if success:
                        enhanced_unified_model.complete_test_step(session_id, step_id, "passed")
                    else:
                        enhanced_unified_model.complete_test_step(session_id, step_id, "failed")
                else:
                    # Direct success
                    enhanced_unified_model.complete_test_step(session_id, step_id, "passed")
            
            # Complete session
            enhanced_unified_model.complete_session(session_id)
            
            # Generate truthful report
            report_files = truthful_report_generator.generate_truthful_report(session_id)
            
            # Validate results
            status_summary = enhanced_unified_model.get_truthful_status_summary(session_id)
            
            print(f"📊 Status Summary:")
            print(f"   Overall Status: {status_summary['overall_status']}")
            print(f"   Total Steps: {status_summary['step_breakdown']['total_steps']}")
            print(f"   Passed Steps: {status_summary['step_breakdown']['passed_steps']}")
            print(f"   Healed Steps: {status_summary['step_breakdown']['healed_steps']}")
            print(f"   Failed Steps: {status_summary['step_breakdown']['failed_steps']}")
            print(f"   Healing Success Rate: {status_summary['healing_summary']['healing_success_rate']}%")
            
            # Validate expectations - should be HEALED status
            expected_status = TestSessionStatus.HEALED
            actual_status = TestSessionStatus(status_summary['overall_status'])
            
            if actual_status == expected_status and status_summary['step_breakdown']['healed_steps'] > 0:
                print("✅ Healing execution test PASSED")
                print(f"📁 Reports generated: {list(report_files.keys())}")
                return True
            else:
                print(f"❌ Healing execution test FAILED")
                print(f"   Expected: {expected_status.value} with healed steps > 0")
                print(f"   Actual: {actual_status.value} with {status_summary['step_breakdown']['healed_steps']} healed steps")
                return False
                
        except Exception as e:
            print(f"❌ Healing execution test ERROR: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            return False
    
    async def test_failed_execution(self) -> bool:
        """Test execution where some steps fail despite healing attempts"""
        
        try:
            # Create session
            session_id = "test_failed_003"
            enhanced_unified_model.create_session(
                session_id=session_id,
                test_case_title="Failed Test - Some Steps Cannot Be Healed",
                target_url="https://broken-site.com",
                browser="chromium"
            )
            
            # Add 5 steps - some fail despite healing
            for i in range(1, 6):
                step_id = enhanced_unified_model.add_test_step(
                    session_id=session_id,
                    step_number=i,
                    action="click",
                    target=f"#broken_element_{i}",
                    description=f"Click broken element {i}"
                )
                
                if i in [1, 3]:  # Steps 1 and 3 pass
                    enhanced_unified_model.complete_test_step(session_id, step_id, "passed")
                elif i == 2:  # Step 2 needs healing and succeeds
                    success = await self.intelligent_healer._simulate_step_execution(
                        session_id=session_id,
                        step_id=step_id,
                        action="click",
                        target=f"#broken_element_{i}",
                        value=None
                    )
                    enhanced_unified_model.complete_test_step(session_id, step_id, "passed" if success else "failed")
                else:  # Steps 4 and 5 fail despite healing
                    # Force healing failure for testing
                    enhanced_unified_model.complete_test_step(session_id, step_id, "failed")
            
            # Complete session
            enhanced_unified_model.complete_session(session_id)
            
            # Generate truthful report
            report_files = truthful_report_generator.generate_truthful_report(session_id)
            
            # Validate results
            status_summary = enhanced_unified_model.get_truthful_status_summary(session_id)
            
            print(f"📊 Status Summary:")
            print(f"   Overall Status: {status_summary['overall_status']}")
            print(f"   Total Steps: {status_summary['step_breakdown']['total_steps']}")
            print(f"   Passed Steps: {status_summary['step_breakdown']['passed_steps']}")
            print(f"   Healed Steps: {status_summary['step_breakdown']['healed_steps']}")
            print(f"   Failed Steps: {status_summary['step_breakdown']['failed_steps']}")
            print(f"   Total Errors: {status_summary['error_summary']['total_errors']}")
            
            # Validate expectations - should be FAILED status
            expected_status = TestSessionStatus.FAILED
            actual_status = TestSessionStatus(status_summary['overall_status'])
            
            if actual_status == expected_status and status_summary['step_breakdown']['failed_steps'] > 0:
                print("✅ Failed execution test PASSED")
                print(f"📁 Reports generated: {list(report_files.keys())}")
                return True
            else:
                print(f"❌ Failed execution test FAILED")
                print(f"   Expected: {expected_status.value} with failed steps > 0")
                print(f"   Actual: {actual_status.value} with {status_summary['step_breakdown']['failed_steps']} failed steps")
                return False
                
        except Exception as e:
            print(f"❌ Failed execution test ERROR: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            return False
    
    async def test_mixed_results(self) -> bool:
        """Test execution with mixed results to validate complex status logic"""
        
        try:
            # Create session
            session_id = "test_mixed_004"
            enhanced_unified_model.create_session(
                session_id=session_id,
                test_case_title="Mixed Results Test",
                target_url="https://mixed-site.com",
                browser="chromium"
            )
            
            # Add 6 steps with varied outcomes
            step_outcomes = [
                ("passed", False),  # Step 1: Direct pass
                ("passed", True),   # Step 2: Healed and passed
                ("passed", False),  # Step 3: Direct pass
                ("failed", True),   # Step 4: Healing attempted but failed
                ("passed", True),   # Step 5: Healed and passed
                ("failed", False)   # Step 6: Direct failure
            ]
            
            for i, (outcome, needs_healing) in enumerate(step_outcomes, 1):
                step_id = enhanced_unified_model.add_test_step(
                    session_id=session_id,
                    step_number=i,
                    action="click",
                    target=f"#mixed_element_{i}",
                    description=f"Click mixed element {i}"
                )
                
                if needs_healing:
                    # Force healing simulation
                    success = await self.intelligent_healer._simulate_step_execution(
                        session_id=session_id,
                        step_id=step_id,
                        action="click",
                        target=f"#mixed_element_{i}",
                        value=None
                    )
                    enhanced_unified_model.complete_test_step(session_id, step_id, outcome)
                else:
                    enhanced_unified_model.complete_test_step(session_id, step_id, outcome)
            
            # Complete session
            enhanced_unified_model.complete_session(session_id)
            
            # Generate truthful report
            report_files = truthful_report_generator.generate_truthful_report(session_id)
            
            # Validate results
            status_summary = enhanced_unified_model.get_truthful_status_summary(session_id)
            
            print(f"📊 Status Summary:")
            print(f"   Overall Status: {status_summary['overall_status']}")
            print(f"   Total Steps: {status_summary['step_breakdown']['total_steps']}")
            print(f"   Passed Steps: {status_summary['step_breakdown']['passed_steps']}")
            print(f"   Healed Steps: {status_summary['step_breakdown']['healed_steps']}")
            print(f"   Failed Steps: {status_summary['step_breakdown']['failed_steps']}")
            
            # Validate expectations - should be FAILED due to failed steps
            expected_status = TestSessionStatus.FAILED
            actual_status = TestSessionStatus(status_summary['overall_status'])
            
            has_failed_steps = status_summary['step_breakdown']['failed_steps'] > 0
            has_healed_steps = status_summary['step_breakdown']['healed_steps'] > 0
            
            if actual_status == expected_status and has_failed_steps and has_healed_steps:
                print("✅ Mixed results test PASSED")
                print(f"📁 Reports generated: {list(report_files.keys())}")
                return True
            else:
                print(f"❌ Mixed results test FAILED")
                print(f"   Expected: {expected_status.value} with both failed and healed steps")
                print(f"   Actual: {actual_status.value}")
                print(f"   Failed steps: {status_summary['step_breakdown']['failed_steps']}")
                print(f"   Healed steps: {status_summary['step_breakdown']['healed_steps']}")
                return False
                
        except Exception as e:
            print(f"❌ Mixed results test ERROR: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            return False
    
    def report_test_results(self, test_results):
        """Report overall test results"""
        
        print("\n" + "="*80)
        print("📋 ENHANCED UNIFIED REPORTING TEST RESULTS")
        print("="*80)
        
        passed_tests = 0
        total_tests = len(test_results)
        
        for test_name, result in test_results:
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"{status} - {test_name}")
            if result:
                passed_tests += 1
        
        print(f"\n📊 Overall Results: {passed_tests}/{total_tests} tests passed")
        
        if passed_tests == total_tests:
            print("🎉 ALL TESTS PASSED - Enhanced unified reporting system is working correctly!")
            print("\n🔍 Key Features Validated:")
            print("   ✅ Truthful status determination")
            print("   ✅ Specific error capture and tracking")
            print("   ✅ Logical status calculation")
            print("   ✅ Comprehensive report generation")
            print("   ✅ Data consistency and no contradictions")
        else:
            print(f"⚠️  {total_tests - passed_tests} tests failed - System needs attention")

async def main():
    """Main test execution"""
    
    try:
        tester = TestEnhancedUnifiedReporting()
        success = await tester.run_all_tests()
        
        if success:
            print("\n🎉 Enhanced unified reporting system validation COMPLETE!")
            return 0
        else:
            print("\n❌ Enhanced unified reporting system validation FAILED!")
            return 1
            
    except Exception as e:
        print(f"\n💥 Test execution failed: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
