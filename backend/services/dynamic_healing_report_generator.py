"""
Dynamic Report Generator for Real-Time Self-Healing
Generates accurate, detailed reports that match actual test execution
"""

from typing import Dict, List, Any
from datetime import datetime
import json

class DynamicSelfHealingReportGenerator:
    """
    Generates dynamic reports that accurately reflect test execution and healing attempts
    """
    
    def generate_comprehensive_report(
        self,
        execution_data: Dict[str, Any],
        step_results: List[Dict[str, Any]],
        execution_summary: Dict[str, Any],
        healing_attempts: List[Dict[str, Any]],
        execution_logs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate a comprehensive, dynamic report
        """
        
        # Generate QA Execution Report
        qa_report = self._generate_qa_execution_report(
            execution_data, step_results, execution_summary
        )
        
        # Generate Self-Healing Analysis
        healing_analysis = self._generate_healing_analysis(
            healing_attempts, step_results
        )
        
        # Generate Live Logs Section
        live_logs = self._generate_live_logs_section(execution_logs)
        
        # Generate Evidence Section
        evidence_section = self._generate_evidence_section(step_results)
        
        return {
            "execution_id": execution_data.get("execution_id"),
            "timestamp": datetime.now().isoformat(),
            "test_case_title": execution_data.get("test_case", {}).get("title", "Unknown Test"),
            "target_url": execution_data.get("target_url"),
            "qa_execution_report": qa_report,
            "self_healing_analysis": healing_analysis,
            "live_logs": live_logs,
            "evidence": evidence_section,
            "raw_data": {
                "step_results": step_results,
                "execution_summary": execution_summary,
                "healing_attempts": healing_attempts,
                "execution_logs": execution_logs
            }
        }
    
    def _generate_qa_execution_report(
        self,
        execution_data: Dict[str, Any],
        step_results: List[Dict[str, Any]],
        execution_summary: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate the QA execution report section
        """
        
        steps_detail = []
        
        for step_result in step_results:
            step_num = step_result.get("step", 0)
            description = step_result.get("description", step_result.get("action", "Unknown action"))
            status = step_result.get("status", "unknown")
            
            # Determine status emoji and text
            if status == "passed":
                status_display = "✅ PASS"
                status_class = "success"
            elif status == "healed":
                status_display = "⚡ PASS (after healing)"
                status_class = "healed"
            elif status == "failed":
                status_display = "❌ FAIL"
                status_class = "failed"
            else:
                status_display = "❓ UNKNOWN"
                status_class = "unknown"
            
            step_detail = {
                "step_number": step_num,
                "description": description,
                "status": status,
                "status_display": status_display,
                "status_class": status_class,
                "execution_time": step_result.get("execution_time", 0),
                "attempts": step_result.get("attempts", 1)
            }
            
            # Add error details if step failed
            if status == "failed":
                step_detail["error_details"] = {
                    "error_type": self._extract_error_type(step_result.get("original_error", "")),
                    "error_message": step_result.get("original_error", "Unknown error"),
                    "final_error": step_result.get("final_error", "")
                }
            
            # Add healing details if healing was applied
            if step_result.get("healing_applied", False):
                step_detail["healing_info"] = {
                    "healing_triggered": True,
                    "successful": status == "healed",
                    "strategy_used": step_result.get("successful_strategy", ""),
                    "attempts_made": step_result.get("attempts", 1) - 1
                }
            
            steps_detail.append(step_detail)
        
        return {
            "test_title": execution_data.get("test_case", {}).get("title", "Unknown Test"),
            "target_url": execution_data.get("target_url", ""),
            "execution_time": self._calculate_total_execution_time(step_results),
            "steps": steps_detail,
            "summary": {
                "total_steps": execution_summary.get("total_steps", 0),
                "passed_steps": execution_summary.get("passed_steps", 0),
                "healed_steps": execution_summary.get("healed_steps", 0),
                "failed_steps": execution_summary.get("failed_steps", 0),
                "success_rate": execution_summary.get("success_rate", 0)
            }
        }
    
    def _generate_healing_analysis(
        self,
        healing_attempts: List[Dict[str, Any]],
        step_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Generate the self-healing analysis section
        """
        
        if not healing_attempts:
            return {
                "healing_occurred": False,
                "message": "No healing attempts were required during this execution."
            }
        
        healing_details = []
        
        for attempt in healing_attempts:
            step_num = attempt.get("step", 0)
            original_error = attempt.get("original_error", "")
            
            # Find the corresponding step result
            step_result = next(
                (s for s in step_results if s.get("step") == step_num),
                {}
            )
            
            healing_detail = {
                "step_number": step_num,
                "problem_description": f"🔍 Problem: {self._extract_error_type(original_error)} detected on step {step_num}.",
                "original_error": original_error,
                "healing_status": attempt.get("healing_status", "failed"),
                "strategies_attempted": []
            }
            
            # Process healing strategies
            if "healing_details" in attempt:
                for strategy in attempt["healing_details"]:
                    strategy_detail = {
                        "strategy_name": strategy.get("strategy", "Unknown Strategy"),
                        "description": strategy.get("description", ""),
                        "action_taken": f"⚡ Action: {strategy.get('description', 'Applied healing strategy')}",
                        "new_target": strategy.get("new_target", ""),
                        "result": strategy.get("status", "failed"),
                        "execution_time": strategy.get("execution_time", 0)
                    }
                    
                    if strategy.get("status") == "success":
                        strategy_detail["success_message"] = f"✅ Success: Found element using '{strategy.get('strategy')}' strategy. Test continued."
                    else:
                        strategy_detail["failure_message"] = f"❌ Failed: {strategy.get('error', 'Strategy did not work')}"
                    
                    healing_detail["strategies_attempted"].append(strategy_detail)
            
            # Determine overall healing result
            if attempt.get("healing_status") == "failed":
                healing_detail["overall_result"] = {
                    "status": "Failed",
                    "message": f"❌ All {len(healing_detail['strategies_attempted'])} healing strategies failed for step {step_num}."
                }
            else:
                successful_strategy = attempt.get("successful_strategy", "")
                healing_detail["overall_result"] = {
                    "status": "Success",
                    "message": f"✅ Healing successful using '{successful_strategy}' strategy."
                }
            
            healing_details.append(healing_detail)
        
        # Calculate overall healing statistics
        total_healing_attempts = len(healing_attempts)
        successful_healings = len([a for a in healing_attempts if a.get("healing_status") != "failed"])
        healing_success_rate = (successful_healings / total_healing_attempts * 100) if total_healing_attempts > 0 else 0
        
        return {
            "healing_occurred": True,
            "total_healing_attempts": total_healing_attempts,
            "successful_healings": successful_healings,
            "healing_success_rate": round(healing_success_rate, 1),
            "healing_details": healing_details
        }
    
    def _generate_live_logs_section(self, execution_logs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate the live logs section
        """
        
        formatted_logs = []
        
        for log_entry in execution_logs:
            timestamp = log_entry.get("timestamp", "")
            level = log_entry.get("level", "info")
            message = log_entry.get("message", "")
            
            # Format timestamp for display
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                formatted_time = dt.strftime("%H:%M:%S.%f")[:-3]  # Include milliseconds
            except:
                formatted_time = timestamp
            
            # Determine log level styling
            level_config = {
                "info": {"emoji": "ℹ️", "class": "info"},
                "success": {"emoji": "✅", "class": "success"}, 
                "warning": {"emoji": "⚠️", "class": "warning"},
                "error": {"emoji": "❌", "class": "error"}
            }
            
            config = level_config.get(level, {"emoji": "📝", "class": "default"})
            
            formatted_logs.append({
                "timestamp": formatted_time,
                "level": level,
                "level_emoji": config["emoji"],
                "level_class": config["class"],
                "message": message,
                "raw_timestamp": timestamp
            })
        
        return {
            "total_logs": len(formatted_logs),
            "logs": formatted_logs
        }
    
    def _generate_evidence_section(self, step_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate the evidence section with screenshots
        """
        
        evidence_items = []
        
        for step_result in step_results:
            step_num = step_result.get("step", 0)
            description = step_result.get("description", "Unknown action")
            status = step_result.get("status", "unknown")
            
            evidence_item = {
                "step_number": step_num,
                "description": description,
                "status": status,
                "screenshots": {}
            }
            
            # Add screenshots if available
            if "screenshot_before" in step_result and step_result["screenshot_before"]:
                evidence_item["screenshots"]["before"] = {
                    "data": step_result["screenshot_before"],
                    "caption": f"Before step {step_num}: {description}"
                }
            
            if "screenshot_after" in step_result and step_result["screenshot_after"]:
                evidence_item["screenshots"]["after"] = {
                    "data": step_result["screenshot_after"],
                    "caption": f"After step {step_num}: {description}"
                }
            
            # Add healing evidence if applicable
            if step_result.get("healing_applied", False) and step_result.get("status") == "healed":
                evidence_item["healing_evidence"] = {
                    "original_target": step_result.get("target", ""),
                    "successful_strategy": step_result.get("successful_strategy", ""),
                    "healing_description": f"Element located using {step_result.get('successful_strategy', 'alternative strategy')}"
                }
            
            evidence_items.append(evidence_item)
        
        return {
            "total_evidence_items": len(evidence_items),
            "evidence_items": evidence_items
        }
    
    def _extract_error_type(self, error_message: str) -> str:
        """Extract the error type from an error message"""
        if "NoSuchElementException" in error_message:
            return "NoSuchElementException"
        elif "TimeoutError" in error_message:
            return "TimeoutError"
        elif "ElementNotInteractableException" in error_message:
            return "ElementNotInteractableException"
        elif "StaleElementReferenceException" in error_message:
            return "StaleElementReferenceException"
        else:
            return "UnknownError"
    
    def _calculate_total_execution_time(self, step_results: List[Dict[str, Any]]) -> float:
        """Calculate total execution time from step results"""
        return sum(step.get("execution_time", 0) for step in step_results)
    
    def generate_frontend_report(self, comprehensive_report: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a report specifically formatted for frontend consumption
        """
        
        qa_report = comprehensive_report.get("qa_execution_report", {})
        healing_analysis = comprehensive_report.get("self_healing_analysis", {})
        live_logs = comprehensive_report.get("live_logs", {})
        evidence = comprehensive_report.get("evidence", {})
        
        return {
            "executionId": comprehensive_report.get("execution_id"),
            "timestamp": comprehensive_report.get("timestamp"),
            "testCase": {
                "title": comprehensive_report.get("test_case_title"),
                "targetUrl": comprehensive_report.get("target_url")
            },
            "executionSummary": qa_report.get("summary", {}),
            "steps": qa_report.get("steps", []),
            "healingAnalysis": healing_analysis,
            "liveLogs": live_logs.get("logs", []),
            "evidence": evidence.get("evidence_items", []),
            "metadata": {
                "totalExecutionTime": qa_report.get("execution_time", 0),
                "healingOccurred": healing_analysis.get("healing_occurred", False),
                "totalLogs": live_logs.get("total_logs", 0),
                "evidenceItems": evidence.get("total_evidence_items", 0)
            }
        }

# Global instance
dynamic_report_generator = DynamicSelfHealingReportGenerator()
