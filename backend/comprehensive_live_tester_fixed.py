"""
Comprehensive Live Website Testing System - Windows Compatible Version
This system runs comprehensive tests against live websites with detailed reporting
"""

import asyncio
import aiohttp
import json
import os
import logging
import time
from datetime import datetime
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import base64

class ComprehensiveLiveTester:
    def __init__(self):
        self.session_id = f"live_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.base_dir = Path("test_reports") / self.session_id
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        # Backend API configuration
        self.backend_url = "http://localhost:9000"
        
        # Test websites
        self.test_websites = [
            "https://example.com",
            "https://httpbin.org/html",
            "https://jsonplaceholder.typicode.com",
            "https://reqres.in",
            "https://httpstat.us/200"
        ]
        
        # Results storage
        self.test_results = {}
        self.screenshots = {}
        
        # Setup logging
        self.logger = logging.getLogger(f'ComprehensiveTester_{self.session_id}')
        self.setup_logging()
        
        # WebDriver setup
        self.driver = None
        self.setup_webdriver()

    def setup_logging(self):
        """Setup comprehensive logging for the testing session"""
        log_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        
        # File handler for detailed logs
        log_file = os.path.join(self.base_dir, f"{self.session_id}.log")
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(log_formatter)
        file_handler.setLevel(logging.DEBUG)
        
        # Console handler for live feedback
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(log_formatter)
        console_handler.setLevel(logging.INFO)
        
        # Setup logger
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        self.logger.setLevel(logging.DEBUG)

    def setup_webdriver(self):
        """Setup Chrome WebDriver for UI testing and screenshots"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--disable-gpu")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.logger.info("WebDriver initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize WebDriver: {str(e)}")
            self.driver = None

    async def run_comprehensive_tests(self):
        """Run comprehensive tests on all websites"""
        self.logger.info(f"[START] Starting Comprehensive Live Testing Session: {self.session_id}")
        self.logger.info("=" * 80)
        
        for i, website in enumerate(self.test_websites, 1):
            self.logger.info(f"\n[WEBSITE] Testing Website {i}/{len(self.test_websites)}: {website}")
            self.logger.info("-" * 60)
            
            await self.test_single_website(website)
            
            # Small delay between websites
            await asyncio.sleep(2)
        
        # Generate final report
        await self.generate_comprehensive_report()
        
        # Cleanup
        if self.driver:
            self.driver.quit()
        
        self.logger.info(f"\n[COMPLETE] Testing session completed: {self.session_id}")

    async def test_single_website(self, url):
        """Run all test types for a single website"""
        website_results = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'tests': {}
        }
        
        # 1. Enhanced Analysis
        analysis_result = await self.run_enhanced_analysis(url)
        website_results['tests']['analysis'] = analysis_result
        
        # 2. Functional Tests
        functional_result = await self.run_functional_tests(url)
        website_results['tests']['functional'] = functional_result
        
        # 3. UI Tests with Screenshots
        ui_result = await self.run_ui_tests_with_screenshots(url)
        website_results['tests']['ui'] = ui_result
        
        # 4. API Tests
        api_result = await self.run_api_tests(url)
        website_results['tests']['api'] = api_result
        
        # 5. Performance Tests
        performance_result = await self.run_performance_tests(url)
        website_results['tests']['performance'] = performance_result
        
        # 6. Security Tests
        security_result = await self.run_security_tests(url)
        website_results['tests']['security'] = security_result
        
        # Store results
        self.test_results[url] = website_results
        
        self.logger.info(f"[SUMMARY] Completed all tests for: {url}")

    async def run_enhanced_analysis(self, url):
        """Run enhanced website analysis"""
        self.logger.info(f"[ANALYSIS] Running Enhanced Analysis for: {url}")
        
        try:
            async with aiohttp.ClientSession() as session:
                payload = {'url': url}
                async with session.post(f"{self.backend_url}/analyze", json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        self.logger.info(f"[SUCCESS] Analysis completed for {url}")
                        return result
                    else:
                        error_msg = f"Analysis failed with status {response.status}"
                        self.logger.error(f"[ERROR] {error_msg}")
                        return {'error': error_msg, 'status': response.status}
        except Exception as e:
            error_msg = f"Analysis exception: {str(e)}"
            self.logger.error(f"[ERROR] {error_msg}")
            return {'error': error_msg}

    async def run_functional_tests(self, url):
        """Run functional tests"""
        self.logger.info(f"[FUNCTIONAL] Running Functional Tests for: {url}")
        
        try:
            async with aiohttp.ClientSession() as session:
                payload = {'url': url, 'test_type': 'functional'}
                async with session.post(f"{self.backend_url}/test", json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        self.logger.info(f"[SUCCESS] Functional tests completed for {url}")
                        return result
                    else:
                        error_msg = f"Functional tests failed with status {response.status}"
                        self.logger.error(f"[ERROR] {error_msg}")
                        return {'error': error_msg, 'status': response.status}
        except Exception as e:
            error_msg = f"Functional tests exception: {str(e)}"
            self.logger.error(f"[ERROR] {error_msg}")
            return {'error': error_msg}

    async def run_ui_tests_with_screenshots(self, url):
        """Run UI tests and capture screenshots"""
        self.logger.info(f"[UI] Running UI Tests with Screenshots for: {url}")
        
        ui_result = {
            'screenshots': [],
            'ui_elements': [],
            'responsive_test': {},
            'accessibility': {}
        }
        
        if not self.driver:
            error_msg = "WebDriver not available for UI testing"
            self.logger.error(f"[ERROR] {error_msg}")
            return {'error': error_msg}
        
        try:
            # Load the page
            self.driver.get(url)
            
            # Wait for page load
            WebDriverWait(self.driver, 10).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            
            # Capture full page screenshot
            screenshot_path = self.base_dir / f"screenshot_{url.replace('://', '_').replace('/', '_')}.png"
            self.driver.save_screenshot(str(screenshot_path))
            ui_result['screenshots'].append(str(screenshot_path))
            
            # Test different viewport sizes
            viewports = [
                {'name': 'desktop', 'width': 1920, 'height': 1080},
                {'name': 'tablet', 'width': 768, 'height': 1024},
                {'name': 'mobile', 'width': 375, 'height': 667}
            ]
            
            for viewport in viewports:
                self.driver.set_window_size(viewport['width'], viewport['height'])
                time.sleep(2)  # Allow layout to adjust
                
                viewport_screenshot = self.base_dir / f"screenshot_{url.replace('://', '_').replace('/', '_')}_{viewport['name']}.png"
                self.driver.save_screenshot(str(viewport_screenshot))
                ui_result['screenshots'].append(str(viewport_screenshot))
                
                ui_result['responsive_test'][viewport['name']] = {
                    'width': viewport['width'],
                    'height': viewport['height'],
                    'screenshot': str(viewport_screenshot)
                }
            
            # Analyze UI elements
            elements = self.driver.find_elements(By.CSS_SELECTOR, "h1, h2, h3, button, a, input, form")
            ui_result['ui_elements'] = [
                {
                    'tag': elem.tag_name,
                    'text': elem.text[:100] if elem.text else '',
                    'visible': elem.is_displayed()
                }
                for elem in elements[:20]  # Limit to first 20 elements
            ]
            
            self.logger.info(f"[SUCCESS] UI tests completed for {url}, captured {len(ui_result['screenshots'])} screenshots")
            return ui_result
            
        except Exception as e:
            error_msg = f"UI tests exception: {str(e)}"
            self.logger.error(f"[ERROR] {error_msg}")
            return {'error': error_msg}

    async def run_api_tests(self, url):
        """Run API-related tests"""
        self.logger.info(f"[API] Running API Tests for: {url}")
        
        api_result = {
            'response_time': 0,
            'status_code': 0,
            'headers': {},
            'content_type': '',
            'content_length': 0
        }
        
        try:
            start_time = time.time()
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    end_time = time.time()
                    
                    api_result['response_time'] = round((end_time - start_time) * 1000, 2)  # ms
                    api_result['status_code'] = response.status
                    api_result['headers'] = dict(response.headers)
                    api_result['content_type'] = response.headers.get('content-type', '')
                    api_result['content_length'] = len(await response.read())
            
            self.logger.info(f"[SUCCESS] API tests completed for {url}")
            return api_result
            
        except Exception as e:
            error_msg = f"API tests exception: {str(e)}"
            self.logger.error(f"[ERROR] {error_msg}")
            return {'error': error_msg}

    async def run_performance_tests(self, url):
        """Run performance tests"""
        self.logger.info(f"[PERFORMANCE] Running Performance Tests for: {url}")
        
        performance_result = {
            'load_times': [],
            'average_load_time': 0,
            'min_load_time': 0,
            'max_load_time': 0
        }
        
        try:
            # Run multiple requests to get average
            load_times = []
            
            for i in range(5):  # 5 test runs
                start_time = time.time()
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(url) as response:
                        await response.read()  # Ensure full response is received
                        
                end_time = time.time()
                load_time = round((end_time - start_time) * 1000, 2)  # ms
                load_times.append(load_time)
                
                await asyncio.sleep(1)  # Small delay between requests
            
            performance_result['load_times'] = load_times
            performance_result['average_load_time'] = round(sum(load_times) / len(load_times), 2)
            performance_result['min_load_time'] = min(load_times)
            performance_result['max_load_time'] = max(load_times)
            
            self.logger.info(f"[SUCCESS] Performance tests completed for {url}")
            return performance_result
            
        except Exception as e:
            error_msg = f"Performance tests exception: {str(e)}"
            self.logger.error(f"[ERROR] {error_msg}")
            return {'error': error_msg}

    async def run_security_tests(self, url):
        """Run basic security tests"""
        self.logger.info(f"[SECURITY] Running Security Tests for: {url}")
        
        security_result = {
            'https': url.startswith('https://'),
            'security_headers': {},
            'vulnerabilities': []
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    headers = response.headers
                    
                    # Check for security headers
                    security_headers = [
                        'strict-transport-security',
                        'content-security-policy',
                        'x-frame-options',
                        'x-content-type-options',
                        'x-xss-protection'
                    ]
                    
                    for header in security_headers:
                        security_result['security_headers'][header] = headers.get(header, 'Missing')
                    
                    # Basic vulnerability checks
                    if not security_result['https']:
                        security_result['vulnerabilities'].append('Site not using HTTPS')
                    
                    if headers.get('x-frame-options') == 'Missing':
                        security_result['vulnerabilities'].append('Missing X-Frame-Options header (clickjacking risk)')
                    
                    if headers.get('content-security-policy') == 'Missing':
                        security_result['vulnerabilities'].append('Missing Content-Security-Policy header')
            
            self.logger.info(f"[SUCCESS] Security tests completed for {url}")
            return security_result
            
        except Exception as e:
            error_msg = f"Security tests exception: {str(e)}"
            self.logger.error(f"[ERROR] {error_msg}")
            return {'error': error_msg}

    async def generate_comprehensive_report(self):
        """Generate comprehensive HTML report"""
        self.logger.info("[REPORT] Generating comprehensive test report...")
        
        # Save JSON results
        json_report_path = self.base_dir / "comprehensive_test_results.json"
        with open(json_report_path, 'w', encoding='utf-8') as f:
            json.dump(self.test_results, f, indent=2, ensure_ascii=False)
        
        # Generate HTML report
        html_report_path = self.base_dir / "comprehensive_test_report.html"
        html_content = self.generate_html_report()
        
        with open(html_report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.logger.info(f"[SUCCESS] Comprehensive report generated: {html_report_path}")
        self.logger.info(f"[SUCCESS] JSON results saved: {json_report_path}")

    def generate_html_report(self):
        """Generate HTML report content"""
        html = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Comprehensive Test Report - {self.session_id}</title>
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background: #f5f7fa; }}
                .container {{ max-width: 1200px; margin: 0 auto; background: white; border-radius: 10px; box-shadow: 0 0 20px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; padding: 30px; background: #f8f9fc; }}
                .summary-card {{ background: white; padding: 20px; border-radius: 8px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .website-section {{ margin: 30px; padding: 20px; border: 1px solid #e1e8ed; border-radius: 8px; }}
                .website-header {{ font-size: 1.2em; font-weight: bold; color: #1a365d; margin-bottom: 15px; padding-bottom: 10px; border-bottom: 2px solid #e2e8f0; }}
                .test-results {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }}
                .test-card {{ background: #f7fafc; padding: 15px; border-radius: 6px; border-left: 4px solid #4299e1; }}
                .test-title {{ font-weight: bold; color: #2d3748; margin-bottom: 10px; }}
                .success {{ border-left-color: #48bb78; }}
                .error {{ border-left-color: #f56565; }}
                .screenshot {{ max-width: 100%; height: auto; border-radius: 4px; margin: 10px 0; }}
                .metadata {{ font-size: 0.9em; color: #718096; margin-top: 10px; }}
                pre {{ background: #2d3748; color: #e2e8f0; padding: 15px; border-radius: 6px; overflow-x: auto; font-size: 0.9em; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Comprehensive Website Testing Report</h1>
                    <p>Session: {self.session_id}</p>
                    <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div class="summary">
                    <div class="summary-card">
                        <h3>Total Websites</h3>
                        <h2>{len(self.test_results)}</h2>
                    </div>
                    <div class="summary-card">
                        <h3>Total Tests</h3>
                        <h2>{sum(len(result['tests']) for result in self.test_results.values())}</h2>
                    </div>
                    <div class="summary-card">
                        <h3>Success Rate</h3>
                        <h2>{self.calculate_success_rate()}%</h2>
                    </div>
                </div>
        """
        
        # Add detailed results for each website
        for url, results in self.test_results.items():
            html += f"""
                <div class="website-section">
                    <div class="website-header">{url}</div>
                    <div class="test-results">
            """
            
            for test_type, test_result in results['tests'].items():
                success_class = "success" if 'error' not in test_result else "error"
                html += f"""
                    <div class="test-card {success_class}">
                        <div class="test-title">{test_type.upper()} TEST</div>
                        <pre>{json.dumps(test_result, indent=2)}</pre>
                    </div>
                """
            
            html += """
                    </div>
                </div>
            """
        
        html += """
            </div>
        </body>
        </html>
        """
        
        return html

    def calculate_success_rate(self):
        """Calculate overall success rate"""
        total_tests = 0
        successful_tests = 0
        
        for results in self.test_results.values():
            for test_result in results['tests'].values():
                total_tests += 1
                if 'error' not in test_result:
                    successful_tests += 1
        
        if total_tests == 0:
            return 0
        
        return round((successful_tests / total_tests) * 100, 1)

async def main():
    """Main execution function"""
    tester = ComprehensiveLiveTester()
    await tester.run_comprehensive_tests()

if __name__ == "__main__":
    asyncio.run(main())
