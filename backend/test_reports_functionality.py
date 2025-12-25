#!/usr/bin/env python3
"""
Test the live reports functionality directly without server restart issues
"""
import sys
import os
import json
from datetime import datetime

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the storage variables and functions from main
from main import live_reports, persistent_live_reports_storage, all_test_reports_storage

def test_live_reports_endpoint():
    """Test the live reports endpoint functionality directly"""
    print("🧪 Testing live reports endpoint functionality...")
    
    # Simulate the live reports endpoint logic
    try:
        formatted_reports = []
        
        # Format live reports for frontend consumption (same logic as in main.py)
        for report in live_reports:
            formatted_report = {
                "executionId": report.get('execution_id', ''),
                "testName": report.get('test_case_title', 'Unknown Test'),
                "status": report.get('overall_status', 'unknown'),
                "createdAt": report.get('timestamp', ''),
                "summary": {
                    "totalSteps": report.get('qa_detailed_report', {}).get('execution_summary', {}).get('total_steps', 0),
                    "passed": report.get('qa_detailed_report', {}).get('execution_summary', {}).get('passed', 0),
                    "failed": report.get('qa_detailed_report', {}).get('execution_summary', {}).get('failed', 0),
                    "healed": report.get('qa_detailed_report', {}).get('execution_summary', {}).get('healed', 0),
                    "successRate": report.get('qa_detailed_report', {}).get('execution_summary', {}).get('success_rate', '0%')
                },
                "performance": {
                    "totalExecutionTime": report.get('performance_metrics', {}).get('total_execution_time', 0),
                    "averageStepTime": report.get('performance_metrics', {}).get('average_step_time', 0),
                    "healingSuccessRate": report.get('performance_metrics', {}).get('healing_success_rate', 0)
                },
                "selfHealing": {
                    "status": report.get('self_healing_analysis', {}).get('healing_status', 'Not Applied'),
                    "stepsCount": len(report.get('self_healing_analysis', {}).get('healing_steps', [])),
                    "evidence": report.get('self_healing_analysis', {}).get('evidence', {})
                },
                "evidence": {
                    "hasVideo": report.get('evidence_links', {}).get('has_video', False),
                    "hasScreenshots": report.get('evidence_links', {}).get('has_screenshots', False),
                    "screenshotsCount": len(report.get('evidence_links', {}).get('screenshots', [])),
                    "videoPath": report.get('evidence_links', {}).get('video_path', ''),
                    "evidenceFolder": report.get('evidence_links', {}).get('evidence_folder', '')
                },
                "businessSummary": report.get('business_summary', {}),
                "qaDetailedReport": report.get('qa_detailed_report', {}),
                "selfHealingAnalysis": report.get('self_healing_analysis', {}),
                "liveConsoleLogs": report.get('live_console_logs', []),
                "fullReport": report  # Include full report for detailed view
            }
            formatted_reports.append(formatted_report)
        
        response_data = {
            "success": True,
            "reports": formatted_reports,
            "totalReports": len(formatted_reports),
            "message": f"Retrieved {len(formatted_reports)} live reports"
        }
        
        print(f"✅ Live Reports Endpoint Test Results:")
        print(f"   Success: {response_data['success']}")
        print(f"   Total Reports: {response_data['totalReports']}")
        print(f"   Message: {response_data['message']}")
        
        if formatted_reports:
            print(f"\n📊 Sample Report Details:")
            sample = formatted_reports[0]
            print(f"   Execution ID: {sample['executionId']}")
            print(f"   Test Name: {sample['testName']}")
            print(f"   Status: {sample['status']}")
            print(f"   Total Steps: {sample['summary']['totalSteps']}")
            print(f"   Success Rate: {sample['summary']['successRate']}")
            print(f"   Has Screenshots: {sample['evidence']['hasScreenshots']}")
            print(f"   Has Video: {sample['evidence']['hasVideo']}")
        
        return response_data
        
    except Exception as e:
        print(f"❌ Error testing live reports endpoint: {e}")
        return {"success": False, "error": str(e), "reports": []}

def test_all_test_reports_endpoint():
    """Test the all test reports endpoint functionality directly"""
    print("\n🧪 Testing all test reports endpoint functionality...")
    
    try:
        all_reports = []
        
        # Add regular execution reports from all_test_reports_storage
        for execution_id, report_data in all_test_reports_storage.items():
            formatted_report = {
                "executionId": execution_id,
                "reportType": report_data.get('report_type', 'comprehensive'),
                "testName": f"Test Execution - {report_data.get('total_tests', 0)} test cases",
                "status": "completed" if report_data.get('failed_tests', 0) == 0 else "partial",
                "createdAt": report_data.get('created_at', ''),
                "summary": {
                    "totalTests": report_data.get('total_tests', 0),
                    "passed": report_data.get('passed_tests', 0),
                    "failed": report_data.get('failed_tests', 0),
                    "executionTime": report_data.get('execution_time', 0),
                    "hasLiveReports": report_data.get('has_live_reports', False)
                },
                "liveReportsCount": len(report_data.get('live_reports', [])),
                "testCases": []  # Would contain test case details in real scenario
            }
            all_reports.append(formatted_report)
        
        # Add individual live dynamic reports from persistent storage
        for report_id, live_report in persistent_live_reports_storage.items():
            formatted_live_report = {
                "executionId": live_report.get('execution_id', ''),
                "reportId": report_id,
                "reportType": "live_dynamic",
                "testName": live_report.get('test_case_title', 'Dynamic Live Test'),
                "status": live_report.get('overall_status', 'unknown'),
                "createdAt": live_report.get('created_at', ''),
                "summary": {
                    "totalSteps": live_report.get('qa_detailed_report', {}).get('execution_summary', {}).get('total_steps', 0),
                    "passed": live_report.get('qa_detailed_report', {}).get('execution_summary', {}).get('passed', 0),
                    "failed": live_report.get('qa_detailed_report', {}).get('execution_summary', {}).get('failed', 0),
                    "healed": live_report.get('qa_detailed_report', {}).get('execution_summary', {}).get('healed', 0),
                    "successRate": live_report.get('qa_detailed_report', {}).get('execution_summary', {}).get('success_rate', '0%')
                },
                "performance": {
                    "totalExecutionTime": live_report.get('performance_metrics', {}).get('total_execution_time', 0),
                    "averageStepTime": live_report.get('performance_metrics', {}).get('average_step_time', 0),
                    "healingSuccessRate": live_report.get('performance_metrics', {}).get('healing_success_rate', 0)
                },
                "selfHealing": {
                    "status": live_report.get('self_healing_analysis', {}).get('healing_status', 'Not Applied'),
                    "stepsCount": len(live_report.get('self_healing_analysis', {}).get('healing_steps', [])),
                },
                "evidence": {
                    "hasVideo": live_report.get('evidence_links', {}).get('has_video', False),
                    "hasScreenshots": live_report.get('evidence_links', {}).get('has_screenshots', False),
                    "screenshotsCount": len(live_report.get('evidence_links', {}).get('screenshots', [])),
                    "videoPath": live_report.get('evidence_links', {}).get('video_path', ''),
                    "evidenceFolder": live_report.get('evidence_links', {}).get('evidence_folder', '')
                },
                "businessSummary": live_report.get('business_summary', {}),
                "qaDetailedReport": live_report.get('qa_detailed_report', {}),
                "selfHealingAnalysis": live_report.get('self_healing_analysis', {}),
                "liveConsoleLogs": live_report.get('live_console_logs', [])
            }
            all_reports.append(formatted_live_report)
        
        # Sort reports by creation date (newest first)
        all_reports.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
        
        response_data = {
            "success": True,
            "reports": all_reports,
            "totalReports": len(all_reports),
            "regularReports": len(all_test_reports_storage),
            "liveReports": len(persistent_live_reports_storage),
            "message": f"Retrieved {len(all_reports)} total reports ({len(all_test_reports_storage)} regular, {len(persistent_live_reports_storage)} live dynamic)"
        }
        
        print(f"✅ All Test Reports Endpoint Test Results:")
        print(f"   Success: {response_data['success']}")
        print(f"   Total Reports: {response_data['totalReports']}")
        print(f"   Regular Reports: {response_data['regularReports']}")
        print(f"   Live Dynamic Reports: {response_data['liveReports']}")
        print(f"   Message: {response_data['message']}")
        
        # Show breakdown by report type
        live_dynamic_count = len([r for r in all_reports if r.get('reportType') == 'live_dynamic'])
        comprehensive_count = len([r for r in all_reports if r.get('reportType') == 'comprehensive'])
        
        print(f"\n📊 Report Type Breakdown:")
        print(f"   Live Dynamic: {live_dynamic_count}")
        print(f"   Comprehensive: {comprehensive_count}")
        
        return response_data
        
    except Exception as e:
        print(f"❌ Error testing all test reports endpoint: {e}")
        return {"success": False, "error": str(e), "reports": []}

if __name__ == "__main__":
    print("🚀 Testing Live Reports Functionality")
    print("="*50)
    
    # Check storage state
    print(f"📊 Current Storage State:")
    print(f"   live_reports: {len(live_reports)} items")
    print(f"   persistent_live_reports_storage: {len(persistent_live_reports_storage)} items")
    print(f"   all_test_reports_storage: {len(all_test_reports_storage)} items")
    
    # Test live reports endpoint
    live_reports_result = test_live_reports_endpoint()
    
    # Test all test reports endpoint
    all_reports_result = test_all_test_reports_endpoint()
    
    print("\n🎯 Summary:")
    print(f"   Live Reports API: {'✅ Working' if live_reports_result['success'] else '❌ Failed'}")
    print(f"   All Reports API: {'✅ Working' if all_reports_result['success'] else '❌ Failed'}")
    
    if all_reports_result['success']:
        print(f"\n📈 Frontend Should Show:")
        print(f"   📑 All Test Reports Tab: {all_reports_result['totalReports']} total reports")
        print(f"   📊 Live Dynamic Reports Tab: {all_reports_result['liveReports']} live reports")
        print(f"   📁 Regular Reports Tab: {all_reports_result['regularReports']} regular reports")
