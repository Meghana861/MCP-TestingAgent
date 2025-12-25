"""
Dynamic Live Report Generator for Integrated Self-Healing
Generates reports in the exact format specified by business requirements
"""

from typing import Dict, Any, List
from datetime import datetime
import json

class DynamicLiveReportGenerator:
    """Generate dynamic live reports with exact formatting as specified"""
    
    def __init__(self):
        self.report_timestamp = datetime.now().isoformat()
    
    def generate_live_report_for_frontend(self, execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate complete live report for frontend display"""
        
        # Extract data from execution result
        business_summary = execution_result.get("business_summary", {})
        qa_detailed = execution_result.get("qa_detailed_report", {})
        healing_analysis = execution_result.get("self_healing_analysis", {})
        live_logs = execution_result.get("live_logs", [])
        evidence = execution_result.get("evidence", {})
        
        return {
            "execution_id": execution_result.get("execution_id"),
            "timestamp": self.report_timestamp,
            "test_case_title": execution_result.get("test_case", {}).get("title", "Unknown Test"),
            "overall_status": self._determine_overall_status(execution_result),
            "business_summary": self._format_business_summary(business_summary),
            "qa_detailed_report": self._format_qa_detailed_report(qa_detailed),
            "self_healing_analysis": self._format_healing_analysis(healing_analysis),
            "live_console_logs": self._format_live_logs(live_logs),
            "evidence_links": self._format_evidence_links(evidence),
            "performance_metrics": self._extract_performance_metrics(execution_result)
        }
    
    def _determine_overall_status(self, execution_result: Dict[str, Any]) -> str:
        """Determine overall test status"""
        summary = execution_result.get("execution_summary", {})
        success_rate = summary.get("success_rate", 0)
        
        if success_rate == 100:
            if summary.get("healed_steps", 0) > 0:
                return "passed_with_healing"
            else:
                return "passed"
        else:
            return "failed"
    
    def _format_business_summary(self, business_summary: Dict[str, Any]) -> Dict[str, Any]:
        """Format business summary exactly as specified"""
        return {
            "test_result": business_summary.get("test_result", ""),
            "self_healing": business_summary.get("self_healing", ""),
            "what_tested": business_summary.get("what_tested", ""),
            "performance_snapshot": business_summary.get("performance_snapshot", ""),
            "business_impact": business_summary.get("business_impact", "")
        }
    
    def _format_qa_detailed_report(self, qa_detailed: Dict[str, Any]) -> Dict[str, Any]:
        """Format QA detailed report exactly as specified"""
        return {
            "test_title": qa_detailed.get("test_title", ""),
            "steps": qa_detailed.get("steps", []),
            "execution_summary": qa_detailed.get("execution_summary", {}),
            "formatted_for_display": True
        }
    
    def _format_healing_analysis(self, healing_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Format self-healing analysis exactly as specified"""
        return {
            "healing_status": healing_analysis.get("healing_status", ""),
            "healing_steps": healing_analysis.get("healing_steps", []),
            "recovery_outcome": healing_analysis.get("recovery_outcome", ""),
            "evidence": healing_analysis.get("evidence", {}),
            "detailed_strategies": True
        }
    
    def _format_live_logs(self, live_logs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format live console logs for display"""
        formatted_logs = []
        
        for log in live_logs:
            formatted_log = {
                "timestamp": log.get("timestamp", ""),
                "level": log.get("level", "info"),
                "message": log.get("message", ""),
                "step_number": log.get("step_number"),
                "execution_time": log.get("execution_time", 0),
                "formatted_message": self._format_log_message(log)
            }
            formatted_logs.append(formatted_log)
        
        return formatted_logs
    
    def _format_log_message(self, log: Dict[str, Any]) -> str:
        """Format individual log message with icons and timing"""
        level = log.get("level", "info")
        message = log.get("message", "")
        execution_time = log.get("execution_time", 0)
        step_number = log.get("step_number")
        
        # Icon mapping
        icons = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌",
            "healing": "🩹",
            "evidence": "📸"
        }
        
        icon = icons.get(level, "📋")
        time_display = f"({execution_time:.1f}s)" if execution_time > 0 else ""
        step_display = f"Step {step_number}: " if step_number else ""
        
        return f"{icon} {step_display}{message} {time_display}".strip()
    
    def _format_evidence_links(self, evidence: Dict[str, Any]) -> Dict[str, Any]:
        """Format evidence links for display"""
        return {
            "video_path": evidence.get("video_path", ""),
            "screenshots": evidence.get("screenshots", []),
            "evidence_folder": evidence.get("evidence_folder", ""),
            "has_video": bool(evidence.get("video_path")),
            "has_screenshots": len(evidence.get("screenshots", [])) > 0
        }
    
    def _extract_performance_metrics(self, execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """Extract performance metrics for display"""
        summary = execution_result.get("execution_summary", {})
        
        return {
            "total_execution_time": summary.get("total_execution_time", 0),
            "total_steps": summary.get("total_steps", 0),
            "passed_steps": summary.get("passed_steps", 0),
            "healed_steps": summary.get("healed_steps", 0),
            "failed_steps": summary.get("failed_steps", 0),
            "success_rate": summary.get("success_rate", 0),
            "healing_success_rate": summary.get("healing_success_rate", 0),
            "average_step_time": summary.get("total_execution_time", 0) / max(summary.get("total_steps", 1), 1)
        }

    def generate_step_update(self, step_result: Dict[str, Any]) -> Dict[str, Any]:
        """Generate real-time step update for live display"""
        status_icon = "✅ HEALED" if step_result["status"] == "healed" else "✅ PASS" if step_result["status"] == "passed" else "❌ FAIL"
        execution_time = f"({step_result['execution_time']:.0f}ms)"
        
        return {
            "step_number": step_result.get("step_number", 0),
            "description": step_result.get("description", ""),
            "status": step_result.get("status", ""),
            "execution_time": step_result.get("execution_time", 0),
            "formatted_display": f"{step_result.get('description', '')} → {status_icon} {execution_time}",
            "healing_applied": step_result.get("healing_applied", False),
            "error_details": step_result.get("error_details", ""),
            "healing_details": step_result.get("healing_details", {}),
            "evidence": step_result.get("evidence", {})
        }

    def generate_healing_event_update(self, healing_event: Dict[str, Any]) -> Dict[str, Any]:
        """Generate real-time healing event update"""
        return {
            "step_number": healing_event.get("step_number", 0),
            "step_description": healing_event.get("step_description", ""),
            "problem": f"🔍 Problem: {healing_event.get('problem', '')}",
            "action": f"⚡ Action: {healing_event.get('action', '')}",
            "outcome": f"✅ Success: {healing_event.get('outcome', '')}",
            "strategy": healing_event.get("strategy", ""),
            "alternative_locator": healing_event.get("alternative_locator", ""),
            "healing_time": healing_event.get("healing_time", 0),
            "timestamp": datetime.now().isoformat()
        }
