#!/usr/bin/env python3
"""
Start backend server with pre-populated live reports data
"""
import sys
import os
from datetime import datetime
import uvicorn

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def populate_storage():
    """Populate storage with sample live reports"""
    from main import live_reports, persistent_live_reports_storage, all_test_reports_storage
    
    print("🔄 Populating backend with sample live reports...")
    
    # Clear existing data
    live_reports.clear()
    persistent_live_reports_storage.clear()
    all_test_reports_storage.clear()
    
    # Create sample live reports
    for i in range(1, 16):  # Create 15 reports
        execution_id = f"test-execution-{i:03d}"
        report_id = f"live-report-{i:03d}"
        
        live_report = {
            "execution_id": execution_id,
            "test_case_title": f"Dynamic Test Case {i} - Feature Validation",
            "test_case_id": f"tc-{i:03d}",
            "overall_status": "passed" if i % 4 != 0 else "failed",
            "timestamp": datetime.now().isoformat(),
            "created_at": datetime.now().isoformat(),
            "qa_detailed_report": {
                "execution_summary": {
                    "total_steps": 5 + (i % 4),
                    "passed": 4 + (i % 3),
                    "failed": 1 if i % 4 == 0 else 0,
                    "healed": 1 if i % 3 == 0 else 0,
                    "success_rate": "100%" if i % 4 != 0 else "85%"
                }
            },
            "performance_metrics": {
                "total_execution_time": 12.5 + (i * 1.8),
                "average_step_time": 2.8 + (i * 0.15),
                "healing_success_rate": 92.0 if i % 3 == 0 else 0
            },
            "self_healing_analysis": {
                "healing_status": "Applied" if i % 3 == 0 else "Not Applied",
                "healing_steps": [
                    {
                        "step": 1,
                        "original_action": "click",
                        "healed_action": "wait_and_click",
                        "reason": "Element not immediately clickable",
                        "success": True
                    },
                    {
                        "step": 2,
                        "original_action": "fill",
                        "healed_action": "clear_and_fill",
                        "reason": "Input field had existing content",
                        "success": True
                    }
                ] if i % 3 == 0 else []
            },
            "evidence_links": {
                "has_video": i % 5 == 0,
                "has_screenshots": True,
                "screenshots": [f"screenshot_{i}_step_{j}.png" for j in range(1, 6)],
                "video_path": f"test_execution_{i}.mp4" if i % 5 == 0 else "",
                "evidence_folder": f"evidence/test_{i}"
            },
            "business_summary": {
                "test_objective": f"Validate critical user journey #{i}",
                "business_impact": "High" if i % 2 == 0 else "Medium",
                "critical_findings": [
                    "All primary user flows functioning correctly",
                    "No performance degradation detected",
                    "Security validations passed"
                ] if i % 4 != 0 else [
                    "Minor UI inconsistency detected",
                    "Non-critical error handling improvement needed",
                    "Follow-up testing recommended"
                ],
                "recommendations": [
                    "Continue with production deployment",
                    "Monitor performance metrics"
                ] if i % 4 != 0 else [
                    "Address UI inconsistencies before release",
                    "Implement additional error handling"
                ]
            },
            "live_console_logs": [
                f"[INFO] {datetime.now().strftime('%H:%M:%S')} Starting test execution for case {i}",
                f"[INFO] {datetime.now().strftime('%H:%M:%S')} Initializing browser and navigation",
                f"[INFO] {datetime.now().strftime('%H:%M:%S')} Performing user interaction steps",
                f"[INFO] {datetime.now().strftime('%H:%M:%S')} Validating expected outcomes",
                f"[SUCCESS] {datetime.now().strftime('%H:%M:%S')} Test case {i} completed successfully" if i % 4 != 0 else f"[ERROR] {datetime.now().strftime('%H:%M:%S')} Test case {i} encountered validation failure"
            ]
        }
        
        # Add to live_reports
        live_reports.append(live_report)
        
        # Add to persistent storage
        persistent_live_reports_storage[report_id] = {
            **live_report,
            'report_id': report_id,
            'report_type': 'live_dynamic'
        }
    
    # Create comprehensive execution reports
    for exec_num in range(1, 4):
        execution_id = f"comprehensive-execution-{exec_num:03d}"
        all_test_reports_storage[execution_id] = {
            'execution_id': execution_id,
            'report_type': 'comprehensive',
            'total_tests': 5,
            'passed_tests': 4 if exec_num % 2 == 0 else 3,
            'failed_tests': 1 if exec_num % 2 == 0 else 2,
            'execution_time': 87.5 + (exec_num * 25.3),
            'created_at': datetime.now().isoformat(),
            'results': [],  # Would contain TestCaseResponse objects in real scenario
            'live_reports': live_reports[-5:],  # Last 5 live reports for this execution
            'has_live_reports': True
        }
    
    print(f"✅ Populated storage with:")
    print(f"   📊 {len(live_reports)} live reports")
    print(f"   💾 {len(persistent_live_reports_storage)} persistent live reports")
    print(f"   📁 {len(all_test_reports_storage)} comprehensive execution reports")
    
    return len(live_reports), len(persistent_live_reports_storage), len(all_test_reports_storage)

if __name__ == "__main__":
    print("🚀 Starting Backend Server with Live Reports Data")
    print("="*55)
    
    # Populate storage first
    live_count, persistent_count, comprehensive_count = populate_storage()
    
    # Import the socket app after populating data
    from main import socket_app
    
    print("\n🌐 Starting server on http://localhost:9000")
    print("📊 Available endpoints:")
    print("   GET /live-reports           - Live dynamic reports")
    print("   GET /all-test-reports       - All reports (regular + live)")
    print("   GET /latest-dynamic-reports - Latest reports")
    print("\n🎯 Expected Frontend Results:")
    print(f"   Live Dynamic Reports Tab: {persistent_count} reports")
    print(f"   All Test Reports Tab: {live_count + comprehensive_count} total reports")
    print(f"   Regular Reports Tab: {comprehensive_count} reports")
    print("\n" + "="*55)
    
    # Start the server
    try:
        uvicorn.run(socket_app, host="0.0.0.0", port=9000, log_level="info")
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Server error: {e}")
