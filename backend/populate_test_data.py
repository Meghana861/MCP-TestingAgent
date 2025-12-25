#!/usr/bin/env python3
"""
Populate test data for live reports to test the frontend display
"""
import sys
import os
from datetime import datetime

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the storage variables from main
from main import live_reports, persistent_live_reports_storage, all_test_reports_storage

def create_sample_live_report(test_id: int):
    """Create a sample live report for testing"""
    execution_id = f"test-execution-{test_id:03d}"
    report_id = f"live-report-{test_id:03d}"
    
    live_report = {
        "execution_id": execution_id,
        "test_case_title": f"Sample Test Case {test_id}",
        "test_case_id": f"tc-{test_id:03d}",
        "overall_status": "passed" if test_id % 3 != 0 else "failed",
        "timestamp": datetime.now().isoformat(),
        "created_at": datetime.now().isoformat(),
        "qa_detailed_report": {
            "execution_summary": {
                "total_steps": 5 + (test_id % 3),
                "passed": 4 + (test_id % 2),
                "failed": 1 if test_id % 3 == 0 else 0,
                "healed": 1 if test_id % 2 == 0 else 0,
                "success_rate": "100%" if test_id % 3 != 0 else "80%"
            }
        },
        "performance_metrics": {
            "total_execution_time": 15.5 + (test_id * 2.3),
            "average_step_time": 3.1 + (test_id * 0.2),
            "healing_success_rate": 95.0 if test_id % 2 == 0 else 0
        },
        "self_healing_analysis": {
            "healing_status": "Applied" if test_id % 2 == 0 else "Not Applied",
            "healing_steps": [
                {
                    "step": 1,
                    "original_action": "click",
                    "healed_action": "wait_and_click",
                    "reason": "Element not immediately clickable"
                }
            ] if test_id % 2 == 0 else []
        },
        "evidence_links": {
            "has_video": test_id % 4 == 0,
            "has_screenshots": True,
            "screenshots": [f"screenshot_{test_id}_step_{i}.png" for i in range(1, 4)],
            "video_path": f"test_execution_{test_id}.mp4" if test_id % 4 == 0 else "",
            "evidence_folder": f"evidence/test_{test_id}"
        },
        "business_summary": {
            "test_objective": f"Verify functionality of feature {test_id}",
            "business_impact": "High" if test_id % 2 == 0 else "Medium",
            "critical_findings": [
                "All primary flows working correctly",
                "No blocking issues found"
            ] if test_id % 3 != 0 else [
                "Minor issue detected in error handling",
                "Requires follow-up testing"
            ]
        },
        "live_console_logs": [
            f"[INFO] Starting test execution for case {test_id}",
            f"[INFO] Navigating to test page",
            f"[INFO] Performing actions on elements",
            f"[SUCCESS] Test case {test_id} completed" if test_id % 3 != 0 else f"[ERROR] Test case {test_id} failed"
        ]
    }
    
    return live_report

def populate_live_reports():
    """Populate storage with sample live reports"""
    print("🔄 Populating live reports with sample data...")
    
    # Clear existing data
    live_reports.clear()
    persistent_live_reports_storage.clear()
    all_test_reports_storage.clear()
    
    # Create 10 sample live reports
    for i in range(1, 11):
        live_report = create_sample_live_report(i)
        
        # Add to live_reports
        live_reports.append(live_report)
        
        # Add to persistent storage
        report_id = f"live-report-{i:03d}"
        persistent_live_reports_storage[report_id] = {
            **live_report,
            'report_id': report_id,
            'report_type': 'live_dynamic'
        }
    
    # Create a comprehensive execution report
    execution_id = "comprehensive-execution-001"
    all_test_reports_storage[execution_id] = {
        'execution_id': execution_id,
        'report_type': 'comprehensive',
        'total_tests': 10,
        'passed_tests': 7,
        'failed_tests': 3,
        'execution_time': 156.7,
        'created_at': datetime.now().isoformat(),
        'results': [],  # Would contain TestCaseResponse objects in real scenario
        'live_reports': live_reports.copy(),
        'has_live_reports': True
    }
    
    print(f"✅ Created {len(live_reports)} live reports")
    print(f"✅ Created {len(persistent_live_reports_storage)} persistent live reports")
    print(f"✅ Created {len(all_test_reports_storage)} comprehensive reports")
    
    return {
        'live_reports_count': len(live_reports),
        'persistent_count': len(persistent_live_reports_storage),
        'comprehensive_count': len(all_test_reports_storage)
    }

if __name__ == "__main__":
    result = populate_live_reports()
    print("\n📊 Summary:")
    print(f"Live reports: {result['live_reports_count']}")
    print(f"Persistent reports: {result['persistent_count']}")
    print(f"Comprehensive reports: {result['comprehensive_count']}")
