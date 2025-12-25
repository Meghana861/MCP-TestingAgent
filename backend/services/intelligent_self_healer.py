"""
Enhanced Self-Healing Logic with Intelligent Root Cause Analysis
Goes beyond simple retries to dynamically learn and identify failure causes
"""

import asyncio
import time
import re
from typing import Dict, List, Any, Optional, Tuple
from playwright.async_api import Page, ElementHandle, TimeoutError as PlaywrightTimeoutError
from datetime import datetime
import json

from .enhanced_unified_model import (
    enhanced_unified_model,
    TestStepStatus,
    FailureRootCause,
    HealingStrategy,
    SpecificError
)
from .real_time_evidence import evidence_capture

class IntelligentSelfHealer:
    """
    Advanced self-healing system that:
    1. Analyzes failure patterns to identify root causes
    2. Applies targeted recovery strategies based on root cause
    3. Learns from successful healing attempts
    4. Adapts healing strategies based on historical data
    """
    
    def __init__(self):
        self.healing_history: Dict[str, List[Dict[str, Any]]] = {}
        self.strategy_success_rates: Dict[HealingStrategy, float] = {
            strategy: 0.5 for strategy in HealingStrategy
        }
        self.locator_patterns: Dict[str, List[str]] = {}
        
    async def execute_step_with_healing(
        self,
        session_id: str,
        step_id: str,
        action: str,
        target: str,
        value: Optional[str] = None,
        page: Optional[Page] = None
    ) -> bool:
        """
        Execute a test step with intelligent self-healing capability
        Returns True if step succeeds (with or without healing)
        """
        
        print(f"🔧 Executing step with healing: {action} on {target}")
        
        # For testing mode, simulate execution
        if not page:
            return await self._simulate_step_execution(
                session_id, step_id, action, target, value
            )
        
        try:
            # First attempt - try original locator
            success = await self._test_action(page, target, action, value)
            if success:
                print(f"✅ Step succeeded on first attempt")
                return True
            
            # Failed - attempt intelligent healing
            print(f"❌ Initial attempt failed, starting healing process")
            
            # Create specific error for the failure
            initial_error = SpecificError(
                error_type="ElementNotInteractableException",
                error_message=f"Could not {action} on element: {target}",
                error_code="ELEMENT_NOT_INTERACTABLE",
                stack_trace="Stack trace for initial failure",
                locator=target,
                timestamp=datetime.now().isoformat(),
                step_context=f"Initial attempt: {action} on {target}"
            )
            
            # Add initial error to step
            enhanced_unified_model.add_step_error(
                session_id=session_id,
                step_id=step_id,
                error_type=initial_error.error_type,
                error_message=initial_error.error_message,
                locator=initial_error.locator,
                stack_trace=initial_error.stack_trace
            )
            
            # Attempt healing
            healing_success, new_locator, healing_attempts = await self.attempt_healing(
                page=page,
                session_id=session_id,
                step_id=step_id,
                action=action,
                original_locator=target,
                value=value,
                original_error=initial_error.error_message
            )
            
            return healing_success
            
        except Exception as e:
            print(f"❌ Step execution error: {e}")
            
            # Create specific error
            specific_error = SpecificError(
                error_type=type(e).__name__,
                error_message=str(e),
                error_code="EXECUTION_ERROR",
                stack_trace=str(e),
                locator=target,
                timestamp=datetime.now().isoformat(),
                step_context=f"Error during: {action} on {target}"
            )
            
            # Add error to step
            enhanced_unified_model.add_step_error(
                session_id=session_id,
                step_id=step_id,
                error_type=specific_error.error_type,
                error_message=specific_error.error_message,
                locator=specific_error.locator,
                stack_trace=specific_error.stack_trace
            )
            
            return False
    
    async def _simulate_step_execution(
        self,
        session_id: str,
        step_id: str,
        action: str,
        target: str,
        value: Optional[str] = None
    ) -> bool:
        """
        Simulate step execution for testing purposes
        This method simulates that healing is needed and attempts healing
        """
        
        print(f"❌ Simulated step failed, attempting healing: {action} on {target}")
        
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
        
        # Simulate healing attempt (70% success rate)
        import random
        healing_success = random.random() < 0.7
        
        if healing_success:
            print(f"🔧✅ Simulated healing succeeded")
            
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
                recovery_actions=["Simulated locator adaptation"]
            )
        else:
            print(f"🔧❌ Simulated healing failed")
            
            # Add failed healing attempt
            healing_error = SpecificError(
                error_type="TimeoutException",
                error_message="Healing attempt timed out",
                error_code="HEALING_TIMEOUT",
                stack_trace="Simulated healing failure stack trace",
                locator=target,
                timestamp=datetime.now().isoformat(),
                step_context=f"Healing {action} on {target}"
            )
            
            enhanced_unified_model.add_healing_attempt(
                session_id=session_id,
                step_id=step_id,
                root_cause=FailureRootCause.LOCATOR_CHANGED,
                strategy=HealingStrategy.LOCATOR_ADAPTATION,
                original_locator=target,
                specific_error_before=simulated_error,
                new_locator=None,
                success=False,
                time_taken_ms=200,
                specific_error_after=healing_error,
                recovery_actions=["Simulated locator adaptation failed"]
            )
            
            # Add healing error to step
            enhanced_unified_model.add_step_error(
                session_id=session_id,
                step_id=step_id,
                error_type=healing_error.error_type,
                error_message=healing_error.error_message,
                locator=healing_error.locator,
                stack_trace=healing_error.stack_trace
            )
        
        return healing_success
        
    async def attempt_healing(
        self,
        page: Page,
        session_id: str,
        step_id: str,
        action: str,
        original_locator: str,
        value: Optional[str] = None,
        original_error: str = "",
        max_attempts: int = 5
    ) -> Tuple[bool, Optional[str], List[Dict[str, Any]]]:
        """
        Intelligent healing attempt with root cause analysis
        Returns: (success, new_locator, healing_attempts_data)
        """
        
        print(f"🔧 Starting intelligent healing for: {original_locator}")
        
        # Analyze root cause of failure
        root_cause = await self._analyze_root_cause(
            page, original_locator, action, original_error
        )
        
        print(f"🔍 Root cause identified: {root_cause.value}")
        
        # Get optimal healing strategies based on root cause and history
        strategies = self._get_optimal_strategies(root_cause, original_locator)
        
        healing_attempts = []
        
        for attempt_num, strategy in enumerate(strategies[:max_attempts], 1):
            print(f"🔧 Healing attempt {attempt_num}/{max_attempts}: {strategy.value}")
            
            start_time = time.time()
            
            # Capture evidence before healing attempt
            await evidence_capture.capture_healing_evidence(
                step_id=step_id,
                healing_attempt_id=f"{step_id}_healing_{attempt_num}",
                event_type="healing_attempt",
                strategy=strategy,
                original_locator=original_locator,
                metadata={"attempt_number": attempt_num, "root_cause": root_cause.value}
            )
            
            # Execute healing strategy
            success, new_locator, recovery_actions = await self._execute_healing_strategy(
                page, strategy, original_locator, action, value, root_cause
            )
            
            execution_time = int((time.time() - start_time) * 1000)
            
            # Record healing attempt
            attempt_data = {
                "attempt_number": attempt_num,
                "strategy": strategy.value,
                "root_cause": root_cause.value,
                "success": success,
                "new_locator": new_locator,
                "execution_time_ms": execution_time,
                "recovery_actions": recovery_actions
            }
            healing_attempts.append(attempt_data)
            
            # Add to enhanced unified model
            enhanced_unified_model.add_healing_attempt(
                session_id=session_id,
                step_id=step_id,
                root_cause=root_cause,
                strategy=strategy,
                original_locator=original_locator,
                new_locator=new_locator,
                success=success,
                time_taken_ms=execution_time,
                error_before=original_error,
                error_after=None if success else "Healing attempt failed",
                recovery_actions=recovery_actions
            )
            
            # Capture evidence after healing attempt
            event_type = "healing_success" if success else "healing_failure"
            await evidence_capture.capture_healing_evidence(
                step_id=step_id,
                healing_attempt_id=f"{step_id}_healing_{attempt_num}",
                event_type=event_type,
                strategy=strategy,
                original_locator=original_locator,
                new_locator=new_locator,
                metadata={
                    "attempt_number": attempt_num,
                    "success": success,
                    "execution_time_ms": execution_time
                }
            )
            
            if success:
                # Update success rates and learning data
                self._update_learning_data(strategy, root_cause, True, new_locator)
                
                print(f"✅ Healing successful! New locator: {new_locator}")
                return True, new_locator, healing_attempts
            else:
                # Update failure data for learning
                self._update_learning_data(strategy, root_cause, False, None)
                
                # Wait before next attempt with adaptive delay
                if attempt_num < len(strategies):
                    delay = self._calculate_adaptive_delay(attempt_num, strategy, root_cause)
                    await asyncio.sleep(delay)
        
        print(f"❌ All healing attempts failed for: {original_locator}")
        return False, None, healing_attempts
    
    async def _analyze_root_cause(
        self,
        page: Page,
        locator: str,
        action: str,
        error_message: str
    ) -> FailureRootCause:
        """Analyze the root cause of test failure"""
        
        # Error message analysis
        error_lower = error_message.lower()
        
        # Network-related issues
        if any(keyword in error_lower for keyword in [
            'timeout', 'network', 'connection', 'failed to fetch', 'load'
        ]):
            return FailureRootCause.NETWORK_TIMEOUT
        
        # Browser-specific errors
        if any(keyword in error_lower for keyword in [
            'browser', 'crashed', 'disconnected', 'protocol'
        ]):
            return FailureRootCause.BROWSER_ERROR
        
        # Page loading issues
        if any(keyword in error_lower for keyword in [
            'navigation', 'page not loaded', 'document not ready'
        ]):
            return FailureRootCause.PAGE_NOT_LOADED
        
        # Element visibility analysis
        try:
            element = await page.query_selector(locator)
            if element:
                is_visible = await element.is_visible()
                if not is_visible:
                    return FailureRootCause.ELEMENT_NOT_VISIBLE
                
                # Check if element is in DOM but properties changed
                tag_name = await element.evaluate("el => el.tagName")
                if tag_name:
                    return FailureRootCause.DYNAMIC_CONTENT
            else:
                # Element not found - likely locator changed
                return FailureRootCause.LOCATOR_CHANGED
                
        except Exception:
            pass
        
        # Timing-related issues (common with dynamic content)
        if any(keyword in error_lower for keyword in [
            'timing', 'race condition', 'not ready', 'still loading'
        ]):
            return FailureRootCause.TIMING_ISSUE
        
        # Default to locator changed if no specific pattern found
        return FailureRootCause.LOCATOR_CHANGED
    
    def _get_optimal_strategies(
        self,
        root_cause: FailureRootCause,
        locator: str
    ) -> List[HealingStrategy]:
        """Get optimal healing strategies based on root cause and historical data"""
        
        # Base strategy mapping
        strategy_map = {
            FailureRootCause.LOCATOR_CHANGED: [
                HealingStrategy.LOCATOR_ADAPTATION,
                HealingStrategy.ELEMENT_DISCOVERY,
                HealingStrategy.SMART_FALLBACK
            ],
            FailureRootCause.ELEMENT_NOT_VISIBLE: [
                HealingStrategy.DOM_WAIT,
                HealingStrategy.ELEMENT_DISCOVERY,
                HealingStrategy.BROWSER_REFRESH
            ],
            FailureRootCause.NETWORK_TIMEOUT: [
                HealingStrategy.NETWORK_RECOVERY,
                HealingStrategy.RETRY_WITH_WAIT,
                HealingStrategy.BROWSER_REFRESH
            ],
            FailureRootCause.PAGE_NOT_LOADED: [
                HealingStrategy.BROWSER_REFRESH,
                HealingStrategy.DOM_WAIT,
                HealingStrategy.NETWORK_RECOVERY
            ],
            FailureRootCause.DYNAMIC_CONTENT: [
                HealingStrategy.DOM_WAIT,
                HealingStrategy.ELEMENT_DISCOVERY,
                HealingStrategy.LOCATOR_ADAPTATION
            ],
            FailureRootCause.TIMING_ISSUE: [
                HealingStrategy.DOM_WAIT,
                HealingStrategy.RETRY_WITH_WAIT,
                HealingStrategy.ELEMENT_DISCOVERY
            ],
            FailureRootCause.BROWSER_ERROR: [
                HealingStrategy.BROWSER_REFRESH,
                HealingStrategy.NETWORK_RECOVERY,
                HealingStrategy.RETRY_WITH_WAIT
            ]
        }
        
        base_strategies = strategy_map.get(root_cause, [
            HealingStrategy.LOCATOR_ADAPTATION,
            HealingStrategy.RETRY_WITH_WAIT,
            HealingStrategy.SMART_FALLBACK
        ])
        
        # Sort by historical success rates
        strategies_with_scores = [
            (strategy, self.strategy_success_rates.get(strategy, 0.5))
            for strategy in base_strategies
        ]
        
        # Sort by success rate (descending)
        strategies_with_scores.sort(key=lambda x: x[1], reverse=True)
        
        return [strategy for strategy, _ in strategies_with_scores]
    
    async def _execute_healing_strategy(
        self,
        page: Page,
        strategy: HealingStrategy,
        locator: str,
        action: str,
        value: Optional[str],
        root_cause: FailureRootCause
    ) -> Tuple[bool, Optional[str], List[str]]:
        """Execute specific healing strategy"""
        
        recovery_actions = []
        
        try:
            if strategy == HealingStrategy.LOCATOR_ADAPTATION:
                return await self._heal_with_locator_adaptation(
                    page, locator, action, value, recovery_actions
                )
            
            elif strategy == HealingStrategy.ELEMENT_DISCOVERY:
                return await self._heal_with_element_discovery(
                    page, locator, action, value, recovery_actions
                )
            
            elif strategy == HealingStrategy.DOM_WAIT:
                return await self._heal_with_dom_wait(
                    page, locator, action, value, recovery_actions
                )
            
            elif strategy == HealingStrategy.RETRY_WITH_WAIT:
                return await self._heal_with_retry(
                    page, locator, action, value, recovery_actions
                )
            
            elif strategy == HealingStrategy.BROWSER_REFRESH:
                return await self._heal_with_browser_refresh(
                    page, locator, action, value, recovery_actions
                )
            
            elif strategy == HealingStrategy.NETWORK_RECOVERY:
                return await self._heal_with_network_recovery(
                    page, locator, action, value, recovery_actions
                )
            
            elif strategy == HealingStrategy.SMART_FALLBACK:
                return await self._heal_with_smart_fallback(
                    page, locator, action, value, recovery_actions
                )
            
        except Exception as e:
            recovery_actions.append(f"Strategy failed with error: {str(e)}")
            return False, None, recovery_actions
        
        return False, None, recovery_actions
    
    async def _heal_with_locator_adaptation(
        self,
        page: Page,
        locator: str,
        action: str,
        value: Optional[str],
        recovery_actions: List[str]
    ) -> Tuple[bool, Optional[str], List[str]]:
        """Heal by adapting the locator using intelligent patterns"""
        
        recovery_actions.append("Attempting locator adaptation")
        
        # Generate alternative locators
        alternative_locators = self._generate_alternative_locators(locator)
        
        for new_locator in alternative_locators:
            try:
                recovery_actions.append(f"Trying locator: {new_locator}")
                
                # Test if element exists and is actionable
                element = await page.wait_for_selector(new_locator, timeout=2000)
                if element and await element.is_visible():
                    
                    # Test the action
                    success = await self._test_action(page, new_locator, action, value)
                    if success:
                        recovery_actions.append(f"Success with locator: {new_locator}")
                        return True, new_locator, recovery_actions
                
            except Exception:
                continue
        
        recovery_actions.append("Locator adaptation failed")
        return False, None, recovery_actions
    
    async def _heal_with_element_discovery(
        self,
        page: Page,
        locator: str,
        action: str,
        value: Optional[str],
        recovery_actions: List[str]
    ) -> Tuple[bool, Optional[str], List[str]]:
        """Discover elements by content, attributes, or position"""
        
        recovery_actions.append("Attempting element discovery")
        
        # Extract meaningful parts from original locator
        search_patterns = self._extract_search_patterns(locator)
        
        for pattern in search_patterns:
            try:
                # Search by text content
                if pattern.get('text'):
                    new_locator = f"text={pattern['text']}"
                    if await self._test_locator(page, new_locator):
                        success = await self._test_action(page, new_locator, action, value)
                        if success:
                            recovery_actions.append(f"Found by text: {new_locator}")
                            return True, new_locator, recovery_actions
                
                # Search by attributes
                if pattern.get('attributes'):
                    for attr, val in pattern['attributes'].items():
                        new_locator = f"[{attr}*='{val}']"
                        if await self._test_locator(page, new_locator):
                            success = await self._test_action(page, new_locator, action, value)
                            if success:
                                recovery_actions.append(f"Found by attribute: {new_locator}")
                                return True, new_locator, recovery_actions
                
            except Exception:
                continue
        
        recovery_actions.append("Element discovery failed")
        return False, None, recovery_actions
    
    async def _heal_with_dom_wait(
        self,
        page: Page,
        locator: str,
        action: str,
        value: Optional[str],
        recovery_actions: List[str]
    ) -> Tuple[bool, Optional[str], List[str]]:
        """Wait for DOM stabilization and retry"""
        
        recovery_actions.append("Waiting for DOM stabilization")
        
        # Progressive wait strategy
        wait_times = [1, 3, 5]
        
        for wait_time in wait_times:
            try:
                recovery_actions.append(f"Waiting {wait_time} seconds")
                await asyncio.sleep(wait_time)
                
                # Check if element is now available
                element = await page.wait_for_selector(locator, timeout=2000)
                if element and await element.is_visible():
                    success = await self._test_action(page, locator, action, value)
                    if success:
                        recovery_actions.append(f"Success after {wait_time}s wait")
                        return True, locator, recovery_actions
                
            except Exception:
                continue
        
        recovery_actions.append("DOM wait strategy failed")
        return False, None, recovery_actions
    
    async def _heal_with_retry(
        self,
        page: Page,
        locator: str,
        action: str,
        value: Optional[str],
        recovery_actions: List[str]
    ) -> Tuple[bool, Optional[str], List[str]]:
        """Simple retry with exponential backoff"""
        
        recovery_actions.append("Attempting retry with backoff")
        
        for attempt in range(3):
            try:
                wait_time = 2 ** attempt  # Exponential backoff
                recovery_actions.append(f"Retry {attempt + 1} after {wait_time}s")
                
                await asyncio.sleep(wait_time)
                
                success = await self._test_action(page, locator, action, value)
                if success:
                    recovery_actions.append(f"Success on retry {attempt + 1}")
                    return True, locator, recovery_actions
                
            except Exception:
                continue
        
        recovery_actions.append("Retry strategy failed")
        return False, None, recovery_actions
    
    async def _heal_with_browser_refresh(
        self,
        page: Page,
        locator: str,
        action: str,
        value: Optional[str],
        recovery_actions: List[str]
    ) -> Tuple[bool, Optional[str], List[str]]:
        """Refresh page and retry"""
        
        recovery_actions.append("Refreshing page")
        
        try:
            current_url = page.url
            await page.reload(wait_until="networkidle")
            recovery_actions.append("Page refreshed successfully")
            
            # Wait for page to stabilize
            await asyncio.sleep(2)
            
            # Test original action
            success = await self._test_action(page, locator, action, value)
            if success:
                recovery_actions.append("Success after page refresh")
                return True, locator, recovery_actions
            
        except Exception as e:
            recovery_actions.append(f"Page refresh failed: {str(e)}")
        
        return False, None, recovery_actions
    
    async def _heal_with_network_recovery(
        self,
        page: Page,
        locator: str,
        action: str,
        value: Optional[str],
        recovery_actions: List[str]
    ) -> Tuple[bool, Optional[str], List[str]]:
        """Recover from network issues"""
        
        recovery_actions.append("Attempting network recovery")
        
        try:
            # Wait for network to stabilize
            recovery_actions.append("Waiting for network stability")
            await page.wait_for_load_state("networkidle", timeout=10000)
            
            # Test action after network recovery
            success = await self._test_action(page, locator, action, value)
            if success:
                recovery_actions.append("Success after network recovery")
                return True, locator, recovery_actions
            
        except Exception as e:
            recovery_actions.append(f"Network recovery failed: {str(e)}")
        
        return False, None, recovery_actions
    
    async def _heal_with_smart_fallback(
        self,
        page: Page,
        locator: str,
        action: str,
        value: Optional[str],
        recovery_actions: List[str]
    ) -> Tuple[bool, Optional[str], List[str]]:
        """Smart fallback using multiple techniques"""
        
        recovery_actions.append("Attempting smart fallback")
        
        # Try different approaches
        fallback_strategies = [
            ("xpath", self._convert_to_xpath),
            ("css", self._convert_to_css),
            ("role", self._convert_to_role_selector)
        ]
        
        for strategy_name, converter in fallback_strategies:
            try:
                new_locator = converter(locator)
                if new_locator and new_locator != locator:
                    recovery_actions.append(f"Trying {strategy_name}: {new_locator}")
                    
                    success = await self._test_action(page, new_locator, action, value)
                    if success:
                        recovery_actions.append(f"Success with {strategy_name} fallback")
                        return True, new_locator, recovery_actions
                
            except Exception:
                continue
        
        recovery_actions.append("Smart fallback failed")
        return False, None, recovery_actions
    
    def _generate_alternative_locators(self, locator: str) -> List[str]:
        """Generate alternative locators based on patterns"""
        alternatives = []
        
        # CSS selector variations
        if locator.startswith('#'):
            # ID variations
            id_value = locator[1:]
            alternatives.extend([
                f"[id='{id_value}']",
                f"[id*='{id_value}']",
                f"*[id='{id_value}']"
            ])
        
        elif locator.startswith('.'):
            # Class variations
            class_value = locator[1:]
            alternatives.extend([
                f"[class*='{class_value}']",
                f"*[class*='{class_value}']"
            ])
        
        elif '[' in locator:
            # Attribute selector variations
            alternatives.extend([
                locator.replace('=', '*='),
                locator.replace('=', '^='),
                locator.replace('=', '$=')
            ])
        
        # XPath variations
        if locator.startswith('//'):
            alternatives.extend([
                locator.replace('//', '//*//'),
                locator + '[1]',
                f"({locator})[1]"
            ])
        
        return alternatives
    
    def _extract_search_patterns(self, locator: str) -> List[Dict[str, Any]]:
        """Extract searchable patterns from locator"""
        patterns = []
        
        # Extract text content patterns
        text_match = re.search(r'text\s*[=:]\s*["\']([^"\']+)["\']', locator, re.IGNORECASE)
        if text_match:
            patterns.append({'text': text_match.group(1)})
        
        # Extract attribute patterns
        attr_matches = re.findall(r'\[([^=\]]+)[=*^$~|]*["\']?([^"\'\]]+)["\']?\]', locator)
        if attr_matches:
            attributes = {attr.strip(): val.strip() for attr, val in attr_matches}
            patterns.append({'attributes': attributes})
        
        return patterns
    
    async def _test_locator(self, page: Page, locator: str) -> bool:
        """Test if locator finds a valid element"""
        try:
            element = await page.query_selector(locator)
            return element is not None and await element.is_visible()
        except Exception:
            return False
    
    async def _test_action(
        self,
        page: Page,
        locator: str,
        action: str,
        value: Optional[str]
    ) -> bool:
        """Test if action can be performed on element"""
        try:
            element = await page.wait_for_selector(locator, timeout=2000)
            if not element:
                return False
            
            if action == "click":
                await element.click(timeout=2000)
            elif action == "fill" and value:
                await element.fill(value, timeout=2000)
            elif action == "type" and value:
                await element.type(value, timeout=2000)
            elif action == "check":
                await element.check(timeout=2000)
            elif action == "uncheck":
                await element.uncheck(timeout=2000)
            
            return True
            
        except Exception:
            return False
    
    def _convert_to_xpath(self, locator: str) -> Optional[str]:
        """Convert CSS selector to XPath"""
        # Basic conversion - would need more sophisticated logic
        if locator.startswith('#'):
            return f"//*[@id='{locator[1:]}']"
        elif locator.startswith('.'):
            return f"//*[contains(@class, '{locator[1:]}')]"
        return None
    
    def _convert_to_css(self, locator: str) -> Optional[str]:
        """Convert XPath to CSS selector"""
        # Basic conversion - would need more sophisticated logic
        if locator.startswith("//") and "@id=" in locator:
            id_match = re.search(r"@id='([^']+)'", locator)
            if id_match:
                return f"#{id_match.group(1)}"
        return None
    
    def _convert_to_role_selector(self, locator: str) -> Optional[str]:
        """Convert to role-based selector"""
        # This would require analysis of element type and common patterns
        if 'button' in locator.lower():
            return "role=button"
        elif 'input' in locator.lower():
            return "role=textbox"
        return None
    
    def _calculate_adaptive_delay(
        self,
        attempt_num: int,
        strategy: HealingStrategy,
        root_cause: FailureRootCause
    ) -> float:
        """Calculate adaptive delay between healing attempts"""
        
        base_delay = {
            HealingStrategy.RETRY_WITH_WAIT: 1.0,
            HealingStrategy.DOM_WAIT: 2.0,
            HealingStrategy.NETWORK_RECOVERY: 3.0,
            HealingStrategy.BROWSER_REFRESH: 5.0
        }.get(strategy, 1.0)
        
        # Increase delay for network/timing issues
        if root_cause in [FailureRootCause.NETWORK_TIMEOUT, FailureRootCause.TIMING_ISSUE]:
            base_delay *= 2
        
        # Exponential backoff
        return base_delay * (1.5 ** (attempt_num - 1))
    
    def _update_learning_data(
        self,
        strategy: HealingStrategy,
        root_cause: FailureRootCause,
        success: bool,
        new_locator: Optional[str]
    ):
        """Update learning data for future healing attempts"""
        
        # Update strategy success rates
        current_rate = self.strategy_success_rates.get(strategy, 0.5)
        if success:
            self.strategy_success_rates[strategy] = min(1.0, current_rate + 0.1)
        else:
            self.strategy_success_rates[strategy] = max(0.1, current_rate - 0.05)
        
        # Store healing history
        history_key = f"{root_cause.value}_{strategy.value}"
        if history_key not in self.healing_history:
            self.healing_history[history_key] = []
        
        self.healing_history[history_key].append({
            "timestamp": datetime.now().isoformat(),
            "success": success,
            "new_locator": new_locator
        })
        
        # Store successful locator patterns
        if success and new_locator:
            pattern_key = root_cause.value
            if pattern_key not in self.locator_patterns:
                self.locator_patterns[pattern_key] = []
            self.locator_patterns[pattern_key].append(new_locator)

# Global intelligent healer instance
intelligent_healer = IntelligentSelfHealer()
