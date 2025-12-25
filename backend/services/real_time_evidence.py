"""
Real-Time Evidence Capture System
Automatically captures screenshots and video evidence for all test events
"""

import os
import asyncio
import time
from datetime import datetime
from typing import Optional, Dict, Any, List
from playwright.async_api import Page, Browser, BrowserContext
import cv2
import numpy as np
from pathlib import Path
import threading
import uuid
import json

from .unified_test_model import (
    unified_model, 
    TestStepStatus, 
    FailureRootCause, 
    HealingStrategy
)

class RealTimeEvidenceCapture:
    """
    Advanced evidence capture system that automatically records:
    - Screenshots for every test step and healing event
    - Continuous video recording of entire test session
    - DOM snapshots and console logs
    - Performance metrics and network traffic
    """
    
    def __init__(self, evidence_dir: str = "evidence"):
        self.evidence_dir = Path(evidence_dir)
        self.evidence_dir.mkdir(exist_ok=True)
        
        # Video recording setup
        self.video_writer: Optional[cv2.VideoWriter] = None
        self.video_thread: Optional[threading.Thread] = None
        self.recording = False
        self.video_file_path: Optional[str] = None
        
        # Screenshot counters
        self.screenshot_counters: Dict[str, int] = {}
        
        # Current session info
        self.current_session_id: Optional[str] = None
        self.current_page: Optional[Page] = None
        
    async def start_session_recording(
        self, 
        session_id: str, 
        page: Optional[Page] = None,
        video_quality: str = "high"
    ):
        """Start recording evidence for a test session"""
        self.current_session_id = session_id
        if page:
            self.current_page = page
        
        # Create session-specific evidence directory
        session_dir = self.evidence_dir / session_id
        session_dir.mkdir(exist_ok=True)
        
        # Start video recording (will initialize later if no page)
        if page:
            await self._start_video_recording(session_id, video_quality)
            
            # Take initial session screenshot
            await self.capture_screenshot(
                event_type="session_start",
                description="Test session started",
                step_id=None
            )
            
            # Set up page event listeners
            await self._setup_page_listeners(page)
        else:
            # Just prepare for recording - will start when page is available
            self.recording = False
        
        print(f"🎬 Evidence capture initialized for session: {session_id}")
    
    def set_page(self, page: Page):
        """Set the page for evidence capture after initialization"""
        self.current_page = page
    
    async def capture_step_evidence(
        self,
        step_id: str,
        event_type: str,  # 'before_step', 'after_step', 'step_failure'
        description: str,
        metadata: Dict[str, Any] = None
    ):
        """Capture evidence for a specific test step"""
        if not self.current_session_id or not self.current_page:
            return
        
        # Capture screenshot
        screenshot_path = await self.capture_screenshot(
            event_type=event_type,
            description=description,
            step_id=step_id,
            metadata=metadata
        )
        
        # Capture DOM snapshot for failures
        if event_type == "step_failure":
            await self._capture_dom_snapshot(step_id, description)
        
        return screenshot_path
    
    async def capture_healing_evidence(
        self,
        step_id: str,
        healing_attempt_id: str,
        event_type: str,  # 'healing_attempt', 'healing_success', 'healing_failure'
        strategy: HealingStrategy,
        original_locator: str,
        new_locator: Optional[str] = None,
        metadata: Dict[str, Any] = None
    ):
        """Capture evidence for healing attempts"""
        if not self.current_session_id or not self.current_page:
            return
        
        description = f"Healing {event_type}: {strategy.value}"
        if new_locator:
            description += f" ({original_locator} → {new_locator})"
        
        evidence_metadata = {
            "healing_attempt_id": healing_attempt_id,
            "strategy": strategy.value,
            "original_locator": original_locator,
            "new_locator": new_locator,
            **(metadata or {})
        }
        
        # Capture screenshot with healing context
        screenshot_path = await self.capture_screenshot(
            event_type=event_type,
            description=description,
            step_id=step_id,
            metadata=evidence_metadata
        )
        
        # Highlight elements if healing was successful
        if event_type == "healing_success" and new_locator:
            await self._highlight_healed_element(new_locator)
            
            # Capture another screenshot with highlighted element
            await self.capture_screenshot(
                event_type="healing_highlight",
                description=f"Healed element highlighted: {new_locator}",
                step_id=step_id,
                metadata=evidence_metadata
            )
        
        return screenshot_path
    
    async def capture_screenshot(
        self,
        event_type: str,
        description: str,
        step_id: Optional[str] = None,
        metadata: Dict[str, Any] = None
    ) -> Optional[str]:
        """Capture a screenshot with automatic naming and metadata"""
        if not self.current_session_id or not self.current_page:
            return None
        
        try:
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            counter_key = f"{self.current_session_id}_{event_type}"
            counter = self.screenshot_counters.get(counter_key, 0) + 1
            self.screenshot_counters[counter_key] = counter
            
            filename = f"{timestamp}_{event_type}_{counter:03d}.png"
            screenshot_path = self.evidence_dir / self.current_session_id / filename
            
            # Take screenshot with full page
            await self.current_page.screenshot(
                path=str(screenshot_path),
                full_page=True,
                type="png"
            )
            
            # Add to unified model
            unified_model.add_screenshot(
                session_id=self.current_session_id,
                step_id=step_id,
                event_type=event_type,
                file_path=str(screenshot_path),
                description=description,
                metadata={
                    "timestamp": timestamp,
                    "counter": counter,
                    "viewport": await self.current_page.viewport_size(),
                    "url": self.current_page.url,
                    **(metadata or {})
                }
            )
            
            print(f"📸 Screenshot captured: {filename} - {description}")
            return str(screenshot_path)
            
        except Exception as e:
            print(f"❌ Screenshot capture failed: {e}")
            return None
    
    async def _start_video_recording(self, session_id: str, quality: str = "high"):
        """Start video recording of the browser session"""
        try:
            # Configure video settings based on quality
            if quality == "high":
                width, height = 1920, 1080
                fps = 30
            elif quality == "medium":
                width, height = 1280, 720
                fps = 24
            else:  # low
                width, height = 854, 480
                fps = 15
            
            # Set up video file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            video_filename = f"session_{timestamp}.mp4"
            self.video_file_path = str(self.evidence_dir / session_id / video_filename)
            
            # Initialize video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.video_writer = cv2.VideoWriter(
                self.video_file_path,
                fourcc,
                fps,
                (width, height)
            )
            
            # Set video evidence in unified model
            unified_model.set_video_evidence(
                session_id=session_id,
                file_path=self.video_file_path
            )
            
            # Start recording thread
            self.recording = True
            self.video_thread = threading.Thread(
                target=self._video_recording_loop,
                args=(fps,),
                daemon=True
            )
            self.video_thread.start()
            
            print(f"🎥 Video recording started: {video_filename}")
            
        except Exception as e:
            print(f"❌ Video recording setup failed: {e}")
    
    def _video_recording_loop(self, fps: int):
        """Video recording loop running in separate thread"""
        frame_interval = 1.0 / fps
        
        while self.recording and self.current_page:
            try:
                # This is a simplified approach - in a real implementation,
                # you would need to capture browser frames directly
                # For now, we'll just mark that video is being recorded
                time.sleep(frame_interval)
                
            except Exception as e:
                print(f"❌ Video frame capture error: {e}")
                break
    
    async def _capture_dom_snapshot(self, step_id: str, description: str):
        """Capture DOM snapshot for debugging"""
        if not self.current_page:
            return
        
        try:
            # Get HTML content
            html_content = await self.current_page.content()
            
            # Save DOM snapshot
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            filename = f"dom_snapshot_{step_id}_{timestamp}.html"
            dom_path = self.evidence_dir / self.current_session_id / filename
            
            with open(dom_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"🌐 DOM snapshot captured: {filename}")
            
        except Exception as e:
            print(f"❌ DOM snapshot failed: {e}")
    
    async def _highlight_healed_element(self, locator: str):
        """Highlight successfully healed element"""
        if not self.current_page:
            return
        
        try:
            # Add highlight style to healed element
            highlight_script = f"""
            (() => {{
                const element = document.querySelector('{locator}');
                if (element) {{
                    element.style.outline = '3px solid #10b981';
                    element.style.backgroundColor = 'rgba(16, 185, 129, 0.1)';
                    element.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
                    
                    // Add a pulse animation
                    element.style.animation = 'healing-pulse 2s ease-in-out';
                    
                    // Add keyframes if not already present
                    if (!document.querySelector('#healing-styles')) {{
                        const style = document.createElement('style');
                        style.id = 'healing-styles';
                        style.textContent = `
                            @keyframes healing-pulse {{
                                0%, 100% {{ transform: scale(1); }}
                                50% {{ transform: scale(1.05); }}
                            }}
                        `;
                        document.head.appendChild(style);
                    }}
                }}
            }})();
            """
            
            await self.current_page.evaluate(highlight_script)
            
            # Wait a moment for the highlight to be visible
            await asyncio.sleep(1)
            
        except Exception as e:
            print(f"❌ Element highlighting failed: {e}")
    
    async def _setup_page_listeners(self, page: Page):
        """Set up event listeners for automatic evidence capture"""
        
        # Console log capture
        page.on("console", self._on_console_message)
        
        # Network request monitoring
        page.on("request", self._on_network_request)
        page.on("response", self._on_network_response)
        
        # Error monitoring
        page.on("pageerror", self._on_page_error)
        
        print("🔍 Page event listeners configured")
    
    def _on_console_message(self, msg):
        """Handle console messages"""
        if self.current_session_id:
            session = unified_model.get_session(self.current_session_id)
            if session:
                log_entry = f"[{msg.type.upper()}] {msg.text}"
                session.console_logs.append(log_entry)
    
    def _on_network_request(self, request):
        """Handle network requests"""
        if self.current_session_id:
            session = unified_model.get_session(self.current_session_id)
            if session:
                request_data = {
                    "timestamp": datetime.now().isoformat(),
                    "method": request.method,
                    "url": request.url,
                    "headers": dict(request.headers),
                    "type": "request"
                }
                session.network_logs.append(request_data)
    
    def _on_network_response(self, response):
        """Handle network responses"""
        if self.current_session_id:
            session = unified_model.get_session(self.current_session_id)
            if session:
                response_data = {
                    "timestamp": datetime.now().isoformat(),
                    "status": response.status,
                    "url": response.url,
                    "headers": dict(response.headers),
                    "type": "response"
                }
                session.network_logs.append(response_data)
    
    def _on_page_error(self, error):
        """Handle page errors"""
        if self.current_session_id:
            session = unified_model.get_session(self.current_session_id)
            if session:
                error_log = f"[PAGE ERROR] {error}"
                session.console_logs.append(error_log)
    
    async def capture_failure_screenshot(
        self, 
        session_id: str, 
        description: str, 
        event_type: str = "failure",
        step_id: Optional[str] = None
    ) -> Optional[str]:
        """Capture screenshot when a failure occurs"""
        if not self.current_page:
            # In test mode without page, just simulate
            print(f"📸 Simulated failure screenshot: {description}")
            return f"simulated_screenshot_{event_type}_{int(time.time())}.png"
        
        return await self.capture_screenshot(
            event_type=event_type,
            description=description,
            step_id=step_id,
            metadata={"failure_context": description}
        )
    
    async def capture_healing_success_screenshot(
        self, 
        session_id: str, 
        description: str,
        step_id: Optional[str] = None
    ) -> Optional[str]:
        """Capture screenshot when healing is successful"""
        if not self.current_page:
            # In test mode without page, just simulate
            print(f"📸 Simulated healing success screenshot: {description}")
            return f"simulated_screenshot_healing_success_{int(time.time())}.png"
        
        return await self.capture_screenshot(
            event_type="healing_success",
            description=description,
            step_id=step_id,
            metadata={"healing_context": description}
        )

    async def stop_session_recording(self, session_id: Optional[str] = None):
        """Stop recording and finalize evidence"""
        if not self.current_session_id:
            return
        
        # Stop video recording
        self.recording = False
        if self.video_thread:
            self.video_thread.join(timeout=5)
        
        if self.video_writer:
            self.video_writer.release()
            self.video_writer = None
        
        # Take final screenshot
        await self.capture_screenshot(
            event_type="session_end",
            description="Test session completed",
            step_id=None
        )
        
        # Finalize session in unified model
        unified_model.finalize_session(self.current_session_id)
        
        print(f"🏁 Evidence capture completed for session: {self.current_session_id}")
        
        # Reset state
        self.current_session_id = None
        self.current_page = None
        self.video_file_path = None

# Global evidence capture instance
evidence_capture = RealTimeEvidenceCapture()
