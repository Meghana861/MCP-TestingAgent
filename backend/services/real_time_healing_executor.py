"""
Dynamic Real-Time Self-Healing Executor
Provides accurate, real-time self-healing with live logging and dynamic reports
"""

import asyncio
import time
import uuid
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from playwright.async_api import Page, Browser, Playwright, async_playwright
from playwright.async_api import TimeoutError as PlaywrightTimeoutError
import json
import base64
import os

class RealTimeSelfHealingExecutor:
    """
    Dynamic self-healing executor that provides real-time logging,
    accurate failure detection, and genuine healing attempts
    """
    
    def __init__(self):
        self.execution_logs: Dict[str, List[Dict]] = {}
        self.healing_attempts: Dict[str, List[Dict]] = {}
        self.screenshots: Dict[str, List[str]] = {}
        self.execution_data: Dict[str, Dict] = {}
        
    async def execute_test_with_healing(
        self,
        test_case: Dict[str, Any],
        target_url: str,
        execution_id: str,
        emit_log_callback=None,
        emit_progress_callback=None
    ) -> Dict[str, Any]:
        """
        Execute test case with real-time self-healing and dynamic logging
        """
        
        # Initialize execution tracking
        self.execution_logs[execution_id] = []
        self.healing_attempts[execution_id] = []
        self.screenshots[execution_id] = []
        self.execution_data[execution_id] = {
            "test_case": test_case,
            "target_url": target_url,
            "start_time": datetime.now().isoformat(),
            "status": "running"
        }
        
        await self._log(execution_id, "info", f"🚀 Starting test execution: {test_case.get('title', 'Unknown Test')}")
        await self._log(execution_id, "info", f"🌐 Target URL: {target_url}")
        
        playwright = None
        browser = None
        page = None
        
        try:
            # Launch browser
            playwright = await async_playwright().start()
            await self._log(execution_id, "info", "🔧 Launching browser...")
            
            browser = await playwright.chromium.launch(
                headless=False,
                args=['--no-sandbox', '--disable-dev-shm-usage']
            )
            page = await browser.new_page()
            
            # Set viewport and configure page
            await page.set_viewport_size({"width": 1280, "height": 720})
            await self._log(execution_id, "success", "✅ Browser launched successfully")
            
            # Execute steps
            steps = test_case.get('steps', [])
            step_results = []
            total_steps = len(steps)
            
            for i, step in enumerate(steps):
                step_num = step.get('step', i + 1)
                action = step.get('action', '')
                target = step.get('target', '')
                value = step.get('value', '')
                description = step.get('description', '')
                
                await self._log(execution_id, "info", f"🔧 Step {step_num}: {description or action}")
                
                if emit_progress_callback:
                    await emit_progress_callback(i + 1, total_steps, f"Executing step {step_num}")
                
                # Take screenshot before step
                screenshot_before = await self._take_screenshot(page, f"step_{step_num}_before")
                
                # Execute step with healing
                step_result = await self._execute_step_with_healing(
                    execution_id, page, step_num, action, target, value, description
                )
                
                # Take screenshot after step
                screenshot_after = await self._take_screenshot(page, f"step_{step_num}_after")
                
                # Add screenshots to step result
                step_result["screenshot_before"] = screenshot_before
                step_result["screenshot_after"] = screenshot_after
                
                step_results.append(step_result)
                
                # Log step result
                if step_result["status"] == "passed":
                    await self._log(execution_id, "success", f"✅ Step {step_num}: PASS")
                elif step_result["status"] == "healed":
                    await self._log(execution_id, "warning", f"⚡ Step {step_num}: HEALED")
                else:
                    await self._log(execution_id, "error", f"❌ Step {step_num}: FAIL")
                    
                # Small delay between steps
                await asyncio.sleep(1)
            
            # Calculate final results
            execution_summary = await self._calculate_execution_summary(execution_id, step_results)
            
            await self._log(execution_id, "info", "🏁 Test execution completed")
            
            return {
                "success": True,
                "execution_id": execution_id,
                "test_case": test_case,
                "target_url": target_url,
                "step_results": step_results,
                "execution_summary": execution_summary,
                "execution_logs": self.execution_logs[execution_id],
                "healing_attempts": self.healing_attempts[execution_id],
                "screenshots": self.screenshots[execution_id]
            }
            
        except Exception as e:
            await self._log(execution_id, "error", f"❌ Fatal error during execution: {str(e)}")
            
            return {
                "success": False,
                "execution_id": execution_id,
                "error": str(e),
                "execution_logs": self.execution_logs.get(execution_id, []),
                "healing_attempts": self.healing_attempts.get(execution_id, [])
            }
            
        finally:
            # Cleanup
            if page:
                await page.close()
            if browser:
                await browser.close()
            if playwright:
                await playwright.stop()
                
            # Mark execution as completed
            if execution_id in self.execution_data:
                self.execution_data[execution_id]["end_time"] = datetime.now().isoformat()
                self.execution_data[execution_id]["status"] = "completed"
    
    async def _execute_step_with_healing(
        self,
        execution_id: str,
        page: Page,
        step_num: int,
        action: str,
        target: str,
        value: str,
        description: str
    ) -> Dict[str, Any]:
        """
        Execute a single step with real-time healing capabilities
        """
        
        step_start_time = datetime.now()
        
        # First attempt - try original action
        try:
            success = await self._execute_action(page, action, target, value)
            
            if success:
                return {
                    "step": step_num,
                    "action": action,
                    "target": target,
                    "value": value,
                    "description": description,
                    "status": "passed",
                    "execution_time": (datetime.now() - step_start_time).total_seconds(),
                    "attempts": 1,
                    "healing_applied": False
                }
        
        except Exception as original_error:
            await self._log(execution_id, "warning", f"⚠️ Step {step_num} failed: {str(original_error)}")
            
            # Attempt self-healing
            healing_result = await self._attempt_healing(
                execution_id, page, step_num, action, target, value, str(original_error)
            )
            
            if healing_result["success"]:
                await self._log(execution_id, "success", f"⚡ Step {step_num} healed successfully!")
                
                return {
                    "step": step_num,
                    "action": action,
                    "target": target,
                    "value": value,
                    "description": description,
                    "status": "healed",
                    "execution_time": (datetime.now() - step_start_time).total_seconds(),
                    "attempts": healing_result["total_attempts"],
                    "healing_applied": True,
                    "healing_details": healing_result["healing_details"],
                    "original_error": str(original_error),
                    "successful_strategy": healing_result["successful_strategy"]
                }
            else:
                await self._log(execution_id, "error", f"❌ Step {step_num} failed after healing attempts")
                
                return {
                    "step": step_num,
                    "action": action,
                    "target": target,
                    "value": value,
                    "description": description,
                    "status": "failed",
                    "execution_time": (datetime.now() - step_start_time).total_seconds(),
                    "attempts": healing_result["total_attempts"],
                    "healing_applied": True,
                    "healing_details": healing_result["healing_details"],
                    "original_error": str(original_error),
                    "final_error": healing_result["final_error"]
                }
    
    async def _attempt_healing(
        self,
        execution_id: str,
        page: Page,
        step_num: int,
        action: str,
        original_target: str,
        value: str,
        original_error: str
    ) -> Dict[str, Any]:
        """
        Attempt multiple healing strategies for a failed step
        """
        
        await self._log(execution_id, "info", f"🔍 [Self-Healing triggered] Analyzing failure for step {step_num}")
        
        healing_details = []
        total_attempts = 1  # Original attempt
        
        # Define healing strategies based on action type
        strategies = self._get_healing_strategies(action, original_target, original_error)
        
        for strategy in strategies:
            total_attempts += 1
            strategy_start_time = datetime.now()
            
            await self._log(execution_id, "info", f"⚡ Trying healing strategy: {strategy['name']}")
            
            healing_detail = {
                "strategy": strategy['name'],
                "description": strategy['description'],
                "new_target": strategy['new_target'],
                "start_time": strategy_start_time.isoformat()
            }
            
            try:
                # Try the healing strategy
                success = await self._execute_action(page, action, strategy['new_target'], value)
                
                if success:
                    healing_detail["status"] = "success"
                    healing_detail["execution_time"] = (datetime.now() - strategy_start_time).total_seconds()
                    healing_details.append(healing_detail)
                    
                    # Log successful healing
                    healing_attempt = {
                        "step": step_num,
                        "original_target": original_target,
                        "original_error": original_error,
                        "successful_strategy": strategy['name'],
                        "new_target": strategy['new_target'],
                        "healing_details": healing_details,
                        "timestamp": datetime.now().isoformat()
                    }
                    
                    self.healing_attempts[execution_id].append(healing_attempt)
                    
                    await self._log(execution_id, "success", f"✅ Healing successful with strategy: {strategy['name']}")
                    
                    return {
                        "success": True,
                        "total_attempts": total_attempts,
                        "healing_details": healing_details,
                        "successful_strategy": strategy['name']
                    }
                
                else:
                    healing_detail["status"] = "failed"
                    healing_detail["error"] = "Action did not complete successfully"
                    healing_detail["execution_time"] = (datetime.now() - strategy_start_time).total_seconds()
                    
            except Exception as strategy_error:
                healing_detail["status"] = "failed"
                healing_detail["error"] = str(strategy_error)
                healing_detail["execution_time"] = (datetime.now() - strategy_start_time).total_seconds()
                
                await self._log(execution_id, "warning", f"⚠️ Strategy '{strategy['name']}' failed: {str(strategy_error)}")
            
            healing_details.append(healing_detail)
            
            # Small delay between strategies
            await asyncio.sleep(0.5)
        
        # All healing strategies failed
        final_error = f"All {len(strategies)} healing strategies failed"
        
        # Log failed healing attempt
        healing_attempt = {
            "step": step_num,
            "original_target": original_target,
            "original_error": original_error,
            "healing_status": "failed",
            "strategies_tried": len(strategies),
            "healing_details": healing_details,
            "timestamp": datetime.now().isoformat()
        }
        
        self.healing_attempts[execution_id].append(healing_attempt)
        
        await self._log(execution_id, "error", f"❌ All healing strategies exhausted for step {step_num}")
        
        return {
            "success": False,
            "total_attempts": total_attempts,
            "healing_details": healing_details,
            "final_error": final_error
        }
    
    def _get_healing_strategies(self, action: str, original_target: str, error: str) -> List[Dict[str, str]]:
        """
        Get appropriate healing strategies based on action type and error
        """
        
        strategies = []
        
        if "click" in action.lower():
            strategies.extend([
                {
                    "name": "Text-based fallback",
                    "description": "Using text content to locate clickable element",
                    "new_target": f"text='{self._extract_text_from_target(original_target)}'"
                },
                {
                    "name": "Role-based selector",
                    "description": "Using ARIA role to locate interactive element",
                    "new_target": "role=button"
                },
                {
                    "name": "Partial text match",
                    "description": "Using partial text matching for flexible selection",
                    "new_target": f"text=/.*{self._extract_text_from_target(original_target)}.*/i"
                },
                {
                    "name": "CSS containment strategy",
                    "description": "Looking for parent container with target element",
                    "new_target": f"{original_target}, {original_target} *"
                }
            ])
        
        elif "type" in action.lower() or "input" in action.lower():
            strategies.extend([
                {
                    "name": "Input type fallback",
                    "description": "Using input type attribute for selection",
                    "new_target": "input[type='text'], input[type='search'], textarea"
                },
                {
                    "name": "Placeholder text strategy",
                    "description": "Using placeholder text to locate input field",
                    "new_target": f"input[placeholder*='{self._extract_text_from_target(original_target)}']"
                },
                {
                    "name": "Label association",
                    "description": "Finding input by associated label text",
                    "new_target": f"label:has-text('{self._extract_text_from_target(original_target)}') input"
                }
            ])
        
        elif "navigate" in action.lower():
            strategies.extend([
                {
                    "name": "URL correction",
                    "description": "Adding protocol if missing",
                    "new_target": original_target if original_target.startswith('http') else f"https://{original_target}"
                },
                {
                    "name": "Redirect handling",
                    "description": "Following redirects and handling HTTPS upgrade",
                    "new_target": original_target.replace('http://', 'https://')
                }
            ])
        
        # Add generic strategies for all action types
        strategies.extend([
            {
                "name": "Wait and retry",
                "description": "Waiting for element to become available",
                "new_target": original_target
            },
            {
                "name": "Relaxed selector",
                "description": "Using more flexible CSS selector",
                "new_target": self._relax_selector(original_target)
            }
        ])
        
        return strategies[:5]  # Limit to 5 strategies
    
    def _extract_text_from_target(self, target: str) -> str:
        """Extract meaningful text from a selector for healing strategies"""
        # Simple text extraction - in real implementation, this would be more sophisticated
        if '#' in target:
            return target.split('#')[1].replace('-', ' ').replace('_', ' ')
        elif '.' in target:
            return target.split('.')[-1].replace('-', ' ').replace('_', ' ')
        elif '[' in target and ']' in target:
            # Extract from attribute selector
            attr_content = target[target.find('[')+1:target.find(']')]
            if '=' in attr_content:
                return attr_content.split('=')[1].strip('\'"')
        return 'button'
    
    def _relax_selector(self, original_target: str) -> str:
        """Create a more relaxed version of the original selector"""
        # Remove specific classes/IDs and make more generic
        if original_target.startswith('#'):
            return '*[id*="' + original_target[1:] + '"]'
        elif original_target.startswith('.'):
            return '*[class*="' + original_target[1:] + '"]'
        return original_target
    
    async def _execute_action(self, page: Page, action: str, target: str, value: str = "") -> bool:
        """
        Execute a specific action on the page
        """
        
        action_lower = action.lower()
        
        if "navigate" in action_lower:
            await page.goto(target, wait_until="networkidle", timeout=30000)
            return True
            
        elif "click" in action_lower:
            element = await page.wait_for_selector(target, timeout=5000)
            await element.click()
            return True
            
        elif "type" in action_lower or "input" in action_lower:
            element = await page.wait_for_selector(target, timeout=5000)
            await element.fill(value)
            return True
            
        elif "wait" in action_lower:
            await page.wait_for_selector(target, timeout=10000)
            return True
            
        elif "verify" in action_lower or "check" in action_lower:
            element = await page.wait_for_selector(target, timeout=5000)
            return element is not None
            
        else:
            # Generic element interaction
            element = await page.wait_for_selector(target, timeout=5000)
            return element is not None
    
    async def _take_screenshot(self, page: Page, name: str) -> str:
        """Take a screenshot and return base64 encoded string"""
        try:
            screenshot_bytes = await page.screenshot(full_page=False)
            screenshot_b64 = base64.b64encode(screenshot_bytes).decode('utf-8')
            return f"data:image/png;base64,{screenshot_b64}"
        except:
            return ""
    
    async def _log(self, execution_id: str, level: str, message: str):
        """Add a log entry for the execution"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "message": message
        }
        
        if execution_id not in self.execution_logs:
            self.execution_logs[execution_id] = []
            
        self.execution_logs[execution_id].append(log_entry)
        
        # Print to console for debugging
        print(f"[{level.upper()}] {message}")
    
    async def _calculate_execution_summary(self, execution_id: str, step_results: List[Dict]) -> Dict[str, Any]:
        """Calculate execution summary with accurate statistics"""
        
        total_steps = len(step_results)
        passed_steps = len([s for s in step_results if s["status"] == "passed"])
        healed_steps = len([s for s in step_results if s["status"] == "healed"])
        failed_steps = len([s for s in step_results if s["status"] == "failed"])
        
        success_rate = ((passed_steps + healed_steps) / total_steps * 100) if total_steps > 0 else 0
        
        return {
            "total_steps": total_steps,
            "passed_steps": passed_steps,
            "healed_steps": healed_steps,
            "failed_steps": failed_steps,
            "success_rate": round(success_rate, 1),
            "healing_attempts": len(self.healing_attempts.get(execution_id, [])),
            "execution_start": self.execution_data[execution_id]["start_time"],
            "execution_end": datetime.now().isoformat()
        }
    
    def get_dynamic_report(self, execution_id: str) -> Dict[str, Any]:
        """Generate a dynamic, accurate report for the frontend"""
        
        if execution_id not in self.execution_data:
            return {"error": "Execution not found"}
        
        execution_data = self.execution_data[execution_id]
        logs = self.execution_logs.get(execution_id, [])
        healing_attempts = self.healing_attempts.get(execution_id, [])
        
        return {
            "execution_id": execution_id,
            "test_case": execution_data["test_case"],
            "target_url": execution_data["target_url"],
            "logs": logs,
            "healing_attempts": healing_attempts,
            "screenshots": self.screenshots.get(execution_id, []),
            "status": execution_data["status"],
            "start_time": execution_data["start_time"],
            "end_time": execution_data.get("end_time")
        }

# Global instance
real_time_healing_executor = RealTimeSelfHealingExecutor()
