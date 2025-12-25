"""
Video Recording Service for Test Execution
Captures screen recordings and screenshots during test execution
"""

import os
import cv2
import time
import threading
import numpy as np
from datetime import datetime
from PIL import ImageGrab, Image
import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

class VideoRecorder:
    """Video recorder for capturing test execution with screenshots and video"""
    
    def __init__(self, output_dir: str = "test_evidence"):
        self.output_dir = output_dir
        self.screenshots_dir = os.path.join(output_dir, "screenshots")
        self.videos_dir = os.path.join(output_dir, "videos")
        self.scripts_dir = os.path.join(output_dir, "scripts")
        
        # Create directories if they don't exist
        os.makedirs(self.screenshots_dir, exist_ok=True)
        os.makedirs(self.videos_dir, exist_ok=True)
        os.makedirs(self.scripts_dir, exist_ok=True)
        
        self.is_recording = False
        self.video_writer = None
        self.recording_thread = None
        self.screenshot_count = 0
        self.current_execution_id = None
        self.fps = 10  # Frames per second for video
        
    def start_recording(self, execution_id: str, test_name: str) -> str:
        """Start video recording for a test execution"""
        self.current_execution_id = execution_id
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create execution-specific directory
        execution_dir = os.path.join(self.output_dir, f"execution_{execution_id}")
        os.makedirs(execution_dir, exist_ok=True)
        os.makedirs(os.path.join(execution_dir, "screenshots"), exist_ok=True)
        os.makedirs(os.path.join(execution_dir, "videos"), exist_ok=True)
        os.makedirs(os.path.join(execution_dir, "scripts"), exist_ok=True)
        
        video_filename = f"{test_name}_{timestamp}.mp4"
        video_path = os.path.join(execution_dir, "videos", video_filename)
        
        try:
            # Get screen dimensions
            screen = ImageGrab.grab()
            width, height = screen.size
            
            # Initialize video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.video_writer = cv2.VideoWriter(video_path, fourcc, self.fps, (width, height))
            
            self.is_recording = True
            self.screenshot_count = 0
            
            # Start recording thread
            self.recording_thread = threading.Thread(target=self._record_frames)
            self.recording_thread.daemon = True
            self.recording_thread.start()
            
            logger.info(f"📹 Started video recording: {video_path}")
            return video_path
            
        except Exception as e:
            logger.error(f"❌ Failed to start video recording: {str(e)}")
            return ""
    
    def stop_recording(self) -> Dict[str, Any]:
        """Stop video recording and return evidence summary"""
        if not self.is_recording:
            return {"video_path": "", "screenshots": [], "has_video": False, "has_screenshots": False}
        
        self.is_recording = False
        
        # Wait for recording thread to finish
        if self.recording_thread and self.recording_thread.is_alive():
            self.recording_thread.join(timeout=5)
        
        # Release video writer
        if self.video_writer:
            self.video_writer.release()
            self.video_writer = None
        
        # Get evidence summary
        execution_dir = os.path.join(self.output_dir, f"execution_{self.current_execution_id}")
        
        # Get video files
        videos_dir = os.path.join(execution_dir, "videos")
        video_files = []
        if os.path.exists(videos_dir):
            video_files = [f for f in os.listdir(videos_dir) if f.endswith('.mp4')]
        
        # Get screenshot files
        screenshots_dir = os.path.join(execution_dir, "screenshots")
        screenshot_files = []
        if os.path.exists(screenshots_dir):
            screenshot_files = [f for f in os.listdir(screenshots_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
        
        evidence_summary = {
            "video_path": os.path.join(videos_dir, video_files[0]) if video_files else "",
            "screenshots": [os.path.join(screenshots_dir, f) for f in screenshot_files],
            "has_video": len(video_files) > 0,
            "has_screenshots": len(screenshot_files) > 0,
            "total_screenshots": len(screenshot_files),
            "execution_dir": execution_dir
        }
        
        logger.info(f"📹 Stopped video recording. Evidence: {len(screenshot_files)} screenshots, {len(video_files)} videos")
        return evidence_summary
    
    def capture_screenshot(self, step_name: str = None) -> str:
        """Capture a screenshot during test execution"""
        if not self.current_execution_id:
            return ""
        
        try:
            execution_dir = os.path.join(self.output_dir, f"execution_{self.current_execution_id}")
            screenshots_dir = os.path.join(execution_dir, "screenshots")
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]  # Include milliseconds
            self.screenshot_count += 1
            
            if step_name:
                filename = f"step_{self.screenshot_count:03d}_{step_name}_{timestamp}.png"
            else:
                filename = f"screenshot_{self.screenshot_count:03d}_{timestamp}.png"
            
            screenshot_path = os.path.join(screenshots_dir, filename)
            
            # Capture screenshot
            screenshot = ImageGrab.grab()
            screenshot.save(screenshot_path, "PNG")
            
            logger.info(f"📸 Screenshot captured: {filename}")
            return screenshot_path
            
        except Exception as e:
            logger.error(f"❌ Failed to capture screenshot: {str(e)}")
            return ""
    
    def _record_frames(self):
        """Internal method to record video frames"""
        try:
            while self.is_recording:
                # Capture screen
                screen = ImageGrab.grab()
                
                # Convert PIL image to OpenCV format
                frame = cv2.cvtColor(np.array(screen), cv2.COLOR_RGB2BGR)
                
                # Write frame to video
                if self.video_writer:
                    self.video_writer.write(frame)
                
                # Control frame rate
                time.sleep(1.0 / self.fps)
                
        except Exception as e:
            logger.error(f"❌ Error in video recording thread: {str(e)}")
    
    def save_test_script(self, test_case: Dict[str, Any], generated_code: str) -> str:
        """Save the generated test script for a test case"""
        if not self.current_execution_id:
            return ""
        
        try:
            execution_dir = os.path.join(self.output_dir, f"execution_{self.current_execution_id}")
            scripts_dir = os.path.join(execution_dir, "scripts")
            
            # Create safe filename
            safe_title = "".join(c for c in test_case.get('title', 'test') if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title.replace(' ', '_')
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{safe_title}_{timestamp}.py"
            script_path = os.path.join(scripts_dir, filename)
            
            # Generate comprehensive test script
            script_content = self._generate_script_content(test_case, generated_code)
            
            with open(script_path, 'w', encoding='utf-8') as f:
                f.write(script_content)
            
            logger.info(f"💾 Test script saved: {filename}")
            return script_path
            
        except Exception as e:
            logger.error(f"❌ Failed to save test script: {str(e)}")
            return ""
    
    def _generate_script_content(self, test_case: Dict[str, Any], generated_code: str) -> str:
        """Generate comprehensive test script content"""
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        script_content = f'''"""
Test Script: {test_case.get('title', 'Test Case')}
Generated on: {timestamp}
Category: {test_case.get('category', 'FUNCTIONAL')}
Priority: {test_case.get('priority', 'Medium')}

Test Description:
{test_case.get('description', 'No description available')}

Expected Result:
{test_case.get('expectedResult', 'No expected result specified')}
"""

import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class Test{test_case.get('title', 'TestCase').replace(' ', '').replace('-', '').replace('_', '')}:
    """
    Test Case: {test_case.get('title', 'Test Case')}
    Category: {test_case.get('category', 'FUNCTIONAL')}
    """
    
    def setup_method(self):
        """Setup method for test initialization"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, 10)
    
    def teardown_method(self):
        """Cleanup method"""
        if hasattr(self, 'driver'):
            self.driver.quit()
    
    def test_{test_case.get('title', 'test_case').lower().replace(' ', '_').replace('-', '_')}(self):
        """
        Test Steps:
'''

        # Add test steps
        steps = test_case.get('steps', [])
        if isinstance(steps, str):
            steps = [steps]
        
        for i, step in enumerate(steps, 1):
            script_content += f"        # Step {i}: {step}\n"
        
        script_content += f'''
        
        Expected Result: {test_case.get('expectedResult', 'Test should pass')}
        """
        try:
            # Generated test code starts here
{generated_code}
            
            # Test completed successfully
            print("✅ Test completed successfully")
            assert True, "Test execution completed"
            
        except Exception as e:
            print(f"❌ Test failed: {{str(e)}}")
            # Take screenshot on failure
            self.driver.save_screenshot(f"failure_screenshot_{{int(time.time())}}.png")
            raise AssertionError(f"Test failed: {{str(e)}}")


if __name__ == "__main__":
    # Run the test
    test_instance = Test{test_case.get('title', 'TestCase').replace(' ', '').replace('-', '').replace('_', '')}()
    test_instance.setup_method()
    try:
        test_instance.test_{test_case.get('title', 'test_case').lower().replace(' ', '_').replace('-', '_')}()
        print("✅ Test PASSED")
    except Exception as e:
        print(f"❌ Test FAILED: {{e}}")
    finally:
        test_instance.teardown_method()
'''
        
        return script_content
    
    def get_execution_evidence(self, execution_id: str) -> Dict[str, Any]:
        """Get all evidence for a specific execution"""
        execution_dir = os.path.join(self.output_dir, f"execution_{execution_id}")
        
        if not os.path.exists(execution_dir):
            return {"videos": [], "screenshots": [], "scripts": [], "has_evidence": False}
        
        evidence = {
            "videos": [],
            "screenshots": [],
            "scripts": [],
            "has_evidence": False
        }
        
        # Get videos
        videos_dir = os.path.join(execution_dir, "videos")
        if os.path.exists(videos_dir):
            evidence["videos"] = [
                {
                    "filename": f,
                    "path": os.path.join(videos_dir, f),
                    "size": os.path.getsize(os.path.join(videos_dir, f)),
                    "created": datetime.fromtimestamp(os.path.getctime(os.path.join(videos_dir, f))).isoformat()
                }
                for f in os.listdir(videos_dir) if f.endswith('.mp4')
            ]
        
        # Get screenshots
        screenshots_dir = os.path.join(execution_dir, "screenshots")
        if os.path.exists(screenshots_dir):
            evidence["screenshots"] = [
                {
                    "filename": f,
                    "path": os.path.join(screenshots_dir, f),
                    "size": os.path.getsize(os.path.join(screenshots_dir, f)),
                    "created": datetime.fromtimestamp(os.path.getctime(os.path.join(screenshots_dir, f))).isoformat()
                }
                for f in os.listdir(screenshots_dir) if f.endswith(('.png', '.jpg', '.jpeg'))
            ]
        
        # Get scripts
        scripts_dir = os.path.join(execution_dir, "scripts")
        if os.path.exists(scripts_dir):
            evidence["scripts"] = [
                {
                    "filename": f,
                    "path": os.path.join(scripts_dir, f),
                    "size": os.path.getsize(os.path.join(scripts_dir, f)),
                    "created": datetime.fromtimestamp(os.path.getctime(os.path.join(scripts_dir, f))).isoformat()
                }
                for f in os.listdir(scripts_dir) if f.endswith('.py')
            ]
        
        evidence["has_evidence"] = len(evidence["videos"]) > 0 or len(evidence["screenshots"]) > 0 or len(evidence["scripts"]) > 0
        
        return evidence

# Global video recorder instance
video_recorder = VideoRecorder()
