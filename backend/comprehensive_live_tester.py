#!/usr/bin/env python3
"""
Comprehensive Live Website Tester
Runs extensive tests against live websites with screenshots and detailed reporting
"""

import asyncio
import json
import time
import os
from datetime import datetime
from typing import Dict, List, Any
import aiohttp
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import logging

class ComprehensiveLiveTester:
    def __init__(self, base_url: str = "http://localhost:9000"):
        self.base_url = base_url
        self.session_id = f"live_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.results_dir = f"test_results_{self.session_id}"
        self.screenshots_dir = os.path.join(self.results_dir, "screenshots")
        self.reports_dir = os.path.join(self.results_dir, "reports")
        
        # Create directories
        os.makedirs(self.screenshots_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(os.path.join(self.results_dir, 'test_execution.log')),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Test websites
        self.test_websites = [
            "https://example.com",
            "https://github.com",
            "https://amazon.com",
            "https://google.com",
            "https://stackoverflow.com"
        ]
        
        # Test results storage
        self.all_results = []
        self.execution_logs = []

    def setup_driver(self) -> webdriver.Chrome:
        """Setup Chrome driver with optimal settings"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-extensions")
        
        try:
            driver = webdriver.Chrome(options=chrome_options)
            return driver
        except Exception as e:
            self.logger.error(f"Failed to setup Chrome driver: {e}")
            raise

    async def run_comprehensive_tests(self):
        """Run comprehensive tests against all websites"""
        self.logger.info(f"🚀 Starting Comprehensive Live Testing Session: {self.session_id}")
        self.logger.info("="*80)
        
        start_time = time.time()
        
        for i, website in enumerate(self.test_websites, 1):
            self.logger.info(f"\n🌐 Testing Website {i}/{len(self.test_websites)}: {website}")
            self.logger.info("-"*60)
            
            await self.test_single_website(website)
            
            # Add delay between websites to prevent rate limiting
            if i < len(self.test_websites):
                self.logger.info("⏳ Waiting 5 seconds before next website...")
                await asyncio.sleep(5)
        
        execution_time = time.time() - start_time
        self.logger.info(f"\n✅ All tests completed in {execution_time:.2f} seconds")
        
        # Generate comprehensive report
        await self.generate_comprehensive_report(execution_time)

    async def test_single_website(self, url: str):
        """Run all test types for a single website"""
        website_results = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'tests': {}
        }
        
        try:
            # 1. Enhanced Analysis & Test Generation
            analysis_result = await self.run_enhanced_analysis(url)
            website_results['tests']['analysis'] = analysis_result
            
            # 2. Functional Testing
            functional_result = await self.run_functional_tests(url)
            website_results['tests']['functional'] = functional_result
            
            # 3. UI Testing with Screenshots
            ui_result = await self.run_ui_tests_with_screenshots(url)
            website_results['tests']['ui'] = ui_result
            
            # 4. API Testing
            api_result = await self.run_api_tests(url)
            website_results['tests']['api'] = api_result
            
            # 5. Performance Testing
            performance_result = await self.run_performance_tests(url)
            website_results['tests']['performance'] = performance_result
            
            # 6. Security Testing
            security_result = await self.run_security_tests(url)
            website_results['tests']['security'] = security_result
            
            # 7. Self-Healing Tests
            healing_result = await self.run_self_healing_tests(url)
            website_results['tests']['self_healing'] = healing_result
            
        except Exception as e:
            self.logger.error(f"❌ Error testing {url}: {e}")
            website_results['error'] = str(e)
        
        self.all_results.append(website_results)
        
        # Save individual website report
        website_report_path = os.path.join(self.reports_dir, f"{self.sanitize_filename(url)}_report.json")
        with open(website_report_path, 'w') as f:
            json.dump(website_results, f, indent=2, default=str)

    async def run_enhanced_analysis(self, url: str) -> Dict:
        """Run enhanced analysis to generate test cases"""
        self.logger.info(f"📊 Running Enhanced Analysis for: {url}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/analyze-website-comprehensive",
                    json={"url": url},
                    timeout=60
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        test_cases = data.get('testCases', [])
                        
                        # Count by category
                        category_counts = {}
                        for tc in test_cases:
                            category = tc.get('category', 'UNKNOWN')
                            category_counts[category] = category_counts.get(category, 0) + 1
                        
                        result = {
                            'status': 'success',
                            'total_test_cases': len(test_cases),
                            'category_breakdown': category_counts,
                            'script_results': data.get('scriptResults', {}),
                            'test_cases': test_cases[:10]  # Store first 10 for reporting
                        }
                        
                        self.logger.info(f"✅ Analysis successful: {len(test_cases)} test cases generated")
                        self.logger.info(f"📋 Categories: {', '.join([f'{k}: {v}' for k, v in category_counts.items()])}")
                        
                        return result
                    else:
                        error_msg = f"Analysis failed with status {response.status}"
                        self.logger.error(f"❌ {error_msg}")
                        return {'status': 'failed', 'error': error_msg}
                        
        except Exception as e:
            error_msg = f"Analysis error: {e}"
            self.logger.error(f"❌ {error_msg}")
            return {'status': 'error', 'error': error_msg}

    async def run_functional_tests(self, url: str) -> Dict:
        """Run functional tests"""
        self.logger.info(f"🎯 Running Functional Tests for: {url}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/analyze-website-specific",
                    json={"url": url, "testType": "functional"},
                    timeout=45
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        test_cases = data.get('testCases', [])
                        
                        result = {
                            'status': 'success',
                            'test_cases_generated': len(test_cases),
                            'sample_tests': [tc.get('title', 'Untitled') for tc in test_cases[:5]]
                        }
                        
                        self.logger.info(f"✅ Functional tests: {len(test_cases)} test cases")
                        return result
                    else:
                        error_msg = f"Functional tests failed with status {response.status}"
                        self.logger.error(f"❌ {error_msg}")
                        return {'status': 'failed', 'error': error_msg}
                        
        except Exception as e:
            error_msg = f"Functional tests error: {e}"
            self.logger.error(f"❌ {error_msg}")
            return {'status': 'error', 'error': error_msg}

    async def run_ui_tests_with_screenshots(self, url: str) -> Dict:
        """Run UI tests and take screenshots"""
        self.logger.info(f"🎨 Running UI Tests with Screenshots for: {url}")
        
        driver = None
        try:
            driver = self.setup_driver()
            
            # Navigate to the website
            driver.get(url)
            await asyncio.sleep(3)  # Wait for page load
            
            # Take full page screenshot
            screenshot_name = f"{self.sanitize_filename(url)}_fullpage.png"
            screenshot_path = os.path.join(self.screenshots_dir, screenshot_name)
            driver.save_screenshot(screenshot_path)
            
            # Get page info
            page_title = driver.title
            page_url = driver.current_url
            
            # Check for common UI elements
            ui_elements = {}
            elements_to_check = [
                ('header', 'header'),
                ('nav', 'nav'),
                ('main', 'main'),
                ('footer', 'footer'),
                ('forms', 'form'),
                ('buttons', 'button'),
                ('links', 'a'),
                ('images', 'img')
            ]
            
            for element_name, tag in elements_to_check:
                try:
                    elements = driver.find_elements(By.TAG_NAME, tag)
                    ui_elements[element_name] = len(elements)
                except:
                    ui_elements[element_name] = 0
            
            # Test responsiveness by changing window size
            responsive_tests = {}
            sizes = [
                ('mobile', 375, 667),
                ('tablet', 768, 1024),
                ('desktop', 1920, 1080)
            ]
            
            for size_name, width, height in sizes:
                try:
                    driver.set_window_size(width, height)
                    await asyncio.sleep(2)
                    
                    # Take screenshot for this size
                    responsive_screenshot = f"{self.sanitize_filename(url)}_{size_name}.png"
                    responsive_path = os.path.join(self.screenshots_dir, responsive_screenshot)
                    driver.save_screenshot(responsive_path)
                    
                    responsive_tests[size_name] = {
                        'width': width,
                        'height': height,
                        'screenshot': responsive_screenshot,
                        'status': 'success'
                    }
                    
                except Exception as e:
                    responsive_tests[size_name] = {
                        'status': 'failed',
                        'error': str(e)
                    }
            
            result = {
                'status': 'success',
                'page_title': page_title,
                'final_url': page_url,
                'ui_elements': ui_elements,
                'screenshots': {
                    'fullpage': screenshot_name,
                    'responsive': responsive_tests
                }
            }
            
            self.logger.info(f"✅ UI tests completed: {len(ui_elements)} element types found")
            return result
            
        except Exception as e:
            error_msg = f"UI tests error: {e}"
            self.logger.error(f"❌ {error_msg}")
            return {'status': 'error', 'error': error_msg}
        finally:
            if driver:
                driver.quit()

    async def run_api_tests(self, url: str) -> Dict:
        """Run API discovery and testing"""
        self.logger.info(f"🔌 Running API Tests for: {url}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/analyze-website-specific",
                    json={"url": url, "testType": "api"},
                    timeout=45
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        test_cases = data.get('testCases', [])
                        
                        # Extract API endpoints from test cases
                        api_endpoints = set()
                        for tc in test_cases:
                            endpoints = tc.get('endpoints', [])
                            api_endpoints.update(endpoints)
                        
                        result = {
                            'status': 'success',
                            'api_test_cases': len(test_cases),
                            'discovered_endpoints': len(api_endpoints),
                            'sample_endpoints': list(api_endpoints)[:10]
                        }
                        
                        self.logger.info(f"✅ API tests: {len(test_cases)} test cases, {len(api_endpoints)} endpoints")
                        return result
                    else:
                        error_msg = f"API tests failed with status {response.status}"
                        self.logger.error(f"❌ {error_msg}")
                        return {'status': 'failed', 'error': error_msg}
                        
        except Exception as e:
            error_msg = f"API tests error: {e}"
            self.logger.error(f"❌ {error_msg}")
            return {'status': 'error', 'error': error_msg}

    async def run_performance_tests(self, url: str) -> Dict:
        """Run performance tests"""
        self.logger.info(f"⚡ Running Performance Tests for: {url}")
        
        try:
            start_time = time.time()
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=30) as response:
                    load_time = time.time() - start_time
                    content_length = len(await response.read())
                    status_code = response.status
                    headers = dict(response.headers)
                    
            result = {
                'status': 'success',
                'load_time_seconds': round(load_time, 2),
                'content_size_bytes': content_length,
                'status_code': status_code,
                'has_gzip': 'gzip' in headers.get('content-encoding', ''),
                'has_cache_control': 'cache-control' in headers,
                'response_headers_count': len(headers)
            }
            
            self.logger.info(f"✅ Performance: {load_time:.2f}s load time, {content_length} bytes")
            return result
            
        except Exception as e:
            error_msg = f"Performance tests error: {e}"
            self.logger.error(f"❌ {error_msg}")
            return {'status': 'error', 'error': error_msg}

    async def run_security_tests(self, url: str) -> Dict:
        """Run security tests"""
        self.logger.info(f"🛡️ Running Security Tests for: {url}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/analyze-website-specific",
                    json={"url": url, "testType": "security"},
                    timeout=45
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        test_cases = data.get('testCases', [])
                        
                        # Also do a quick header check
                        async with session.get(url) as url_response:
                            headers = dict(url_response.headers)
                            
                        security_headers = {
                            'strict-transport-security': 'strict-transport-security' in headers,
                            'x-frame-options': 'x-frame-options' in headers,
                            'x-content-type-options': 'x-content-type-options' in headers,
                            'content-security-policy': 'content-security-policy' in headers,
                            'x-xss-protection': 'x-xss-protection' in headers
                        }
                        
                        result = {
                            'status': 'success',
                            'security_test_cases': len(test_cases),
                            'security_headers': security_headers,
                            'security_score': sum(security_headers.values()) / len(security_headers) * 100
                        }
                        
                        score = result['security_score']
                        self.logger.info(f"✅ Security: {len(test_cases)} test cases, {score:.1f}% security score")
                        return result
                    else:
                        error_msg = f"Security tests failed with status {response.status}"
                        self.logger.error(f"❌ {error_msg}")
                        return {'status': 'failed', 'error': error_msg}
                        
        except Exception as e:
            error_msg = f"Security tests error: {e}"
            self.logger.error(f"❌ {error_msg}")
            return {'status': 'error', 'error': error_msg}

    async def run_self_healing_tests(self, url: str) -> Dict:
        """Run self-healing tests"""
        self.logger.info(f"🔧 Running Self-Healing Tests for: {url}")
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/execute-live-website-healing",
                    json={"url": url, "testType": "comprehensive"},
                    timeout=120
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        if data.get('success'):
                            live_validation = data.get('liveValidation', {})
                            healing_attempts = data.get('healingAttempts', 0)
                            
                            result = {
                                'status': 'success',
                                'healing_applied': healing_attempts > 0,
                                'healing_attempts': healing_attempts,
                                'final_result': live_validation.get('final_result', 'Unknown'),
                                'test_results': live_validation.get('test_results', [])
                            }
                            
                            self.logger.info(f"✅ Self-healing: {healing_attempts} attempts, result: {result['final_result']}")
                            return result
                        else:
                            error_msg = data.get('message', 'Self-healing failed')
                            self.logger.error(f"❌ {error_msg}")
                            return {'status': 'failed', 'error': error_msg}
                    else:
                        error_msg = f"Self-healing tests failed with status {response.status}"
                        self.logger.error(f"❌ {error_msg}")
                        return {'status': 'failed', 'error': error_msg}
                        
        except Exception as e:
            error_msg = f"Self-healing tests error: {e}"
            self.logger.error(f"❌ {error_msg}")
            return {'status': 'error', 'error': error_msg}

    async def generate_comprehensive_report(self, execution_time: float):
        """Generate comprehensive test report"""
        self.logger.info("📋 Generating Comprehensive Test Report...")
        
        # Calculate summary statistics
        total_websites = len(self.all_results)
        successful_tests = 0
        test_type_stats = {}
        
        for website_result in self.all_results:
            if 'error' not in website_result:
                successful_tests += 1
                
            tests = website_result.get('tests', {})
            for test_type, test_result in tests.items():
                if test_type not in test_type_stats:
                    test_type_stats[test_type] = {'success': 0, 'failed': 0, 'error': 0}
                
                status = test_result.get('status', 'error')
                test_type_stats[test_type][status] = test_type_stats[test_type].get(status, 0) + 1
        
        # Generate summary report
        summary_report = {
            'session_id': self.session_id,
            'execution_time_seconds': round(execution_time, 2),
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_websites_tested': total_websites,
                'successful_websites': successful_tests,
                'success_rate_percent': (successful_tests / total_websites * 100) if total_websites > 0 else 0,
                'test_type_statistics': test_type_stats
            },
            'detailed_results': self.all_results
        }
        
        # Save comprehensive report
        report_path = os.path.join(self.reports_dir, 'comprehensive_test_report.json')
        with open(report_path, 'w') as f:
            json.dump(summary_report, f, indent=2, default=str)
        
        # Generate HTML report
        html_report = self.generate_html_report(summary_report)
        html_path = os.path.join(self.reports_dir, 'comprehensive_test_report.html')
        with open(html_path, 'w') as f:
            f.write(html_report)
        
        # Print summary to console
        self.logger.info("\n" + "="*80)
        self.logger.info("📊 COMPREHENSIVE TEST RESULTS SUMMARY")
        self.logger.info("="*80)
        self.logger.info(f"Session ID: {self.session_id}")
        self.logger.info(f"Execution Time: {execution_time:.2f} seconds")
        self.logger.info(f"Websites Tested: {total_websites}")
        self.logger.info(f"Success Rate: {(successful_tests / total_websites * 100):.1f}%")
        self.logger.info("\nTest Type Results:")
        
        for test_type, stats in test_type_stats.items():
            total = sum(stats.values())
            success_rate = (stats.get('success', 0) / total * 100) if total > 0 else 0
            self.logger.info(f"  {test_type.upper()}: {success_rate:.1f}% success ({stats.get('success', 0)}/{total})")
        
        self.logger.info(f"\n📁 Results saved to: {self.results_dir}")
        self.logger.info(f"📊 HTML Report: {html_path}")
        self.logger.info(f"📸 Screenshots: {self.screenshots_dir}")

    def generate_html_report(self, summary_report: Dict) -> str:
        """Generate HTML report"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Comprehensive Test Report - {summary_report['session_id']}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
                .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-bottom: 30px; }}
                .stat-card {{ background: #fff; border: 1px solid #e9ecef; border-radius: 8px; padding: 15px; text-align: center; }}
                .stat-value {{ font-size: 2em; font-weight: bold; color: #007bff; }}
                .stat-label {{ color: #6c757d; font-size: 0.9em; }}
                .website-result {{ background: #fff; border: 1px solid #e9ecef; border-radius: 8px; margin-bottom: 15px; padding: 15px; }}
                .success {{ border-left: 4px solid #28a745; }}
                .failed {{ border-left: 4px solid #dc3545; }}
                .test-type {{ display: inline-block; margin: 5px; padding: 5px 10px; border-radius: 15px; font-size: 0.8em; }}
                .test-success {{ background: #d4edda; color: #155724; }}
                .test-failed {{ background: #f8d7da; color: #721c24; }}
                .test-error {{ background: #f6f6f6; color: #383d41; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🚀 Comprehensive Live Website Testing Report</h1>
                <p><strong>Session ID:</strong> {summary_report['session_id']}</p>
                <p><strong>Generated:</strong> {summary_report['timestamp']}</p>
                <p><strong>Execution Time:</strong> {summary_report['execution_time_seconds']} seconds</p>
            </div>
            
            <div class="summary">
                <div class="stat-card">
                    <div class="stat-value">{summary_report['summary']['total_websites_tested']}</div>
                    <div class="stat-label">Websites Tested</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{summary_report['summary']['success_rate_percent']:.1f}%</div>
                    <div class="stat-label">Success Rate</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{len(summary_report['summary']['test_type_statistics'])}</div>
                    <div class="stat-label">Test Types</div>
                </div>
            </div>
            
            <h2>🌐 Website Results</h2>
        """
        
        for result in summary_report['detailed_results']:
            success_class = 'success' if 'error' not in result else 'failed'
            html += f"""
            <div class="website-result {success_class}">
                <h3>{result['url']}</h3>
                <p><strong>Tested:</strong> {result['timestamp']}</p>
            """
            
            if 'tests' in result:
                html += "<div>"
                for test_type, test_result in result['tests'].items():
                    status = test_result.get('status', 'error')
                    html += f'<span class="test-type test-{status}">{test_type.upper()}: {status}</span>'
                html += "</div>"
            
            if 'error' in result:
                html += f'<p style="color: red;"><strong>Error:</strong> {result["error"]}</p>'
            
            html += "</div>"
        
        html += """
            </body>
        </html>
        """
        
        return html

    def sanitize_filename(self, url: str) -> str:
        """Sanitize URL for use as filename"""
        return url.replace('https://', '').replace('http://', '').replace('/', '_').replace(':', '_')

async def main():
    """Main execution function"""
    tester = ComprehensiveLiveTester()
    await tester.run_comprehensive_tests()

if __name__ == "__main__":
    asyncio.run(main())
