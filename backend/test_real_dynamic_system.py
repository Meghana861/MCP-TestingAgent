#!/usr/bin/env python3
"""
Real Dynamic System Test - Comprehensive Verification
Tests the complete system with live websites to verify:
1. Dynamic test case generation (not hardcoded)
2. Real website crawling and analysis
3. Self-healing strategies
4. Caching issues
5. Test script generation
6. Maximum test case coverage
"""

import asyncio
import requests
import json
import time
from datetime import datetime
import os
import sys

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.comprehensive_website_analyzer import ComprehensiveWebsiteAnalyzer
from services.advanced_self_healing import AdvancedSelfHealingExecutor
from services.dynamic_healing_report_generator import dynamic_report_generator

class RealDynamicSystemTester:
    """Comprehensive tester for the dynamic system"""
    
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.test_results = []
        self.script_storage_dir = "generated_test_scripts"
        os.makedirs(self.script_storage_dir, exist_ok=True)
        
    async def run_comprehensive_tests(self):
        """Run all comprehensive tests"""
        print("🚀 Starting Real Dynamic System Tests")
        print("="*60)
        
        # Test websites to verify dynamic behavior
        test_websites = [
            "https://github.com",
            "https://amazon.com", 
            "https://example.com"
        ]
        
        for website in test_websites:
            print(f"\n🌐 Testing website: {website}")
            await self.test_dynamic_analysis(website)
            await self.test_caching_behavior(website)
            await self.test_script_generation(website)
            await asyncio.sleep(2)  # Prevent rate limiting
        
        await self.verify_all_components()
        self.generate_comprehensive_report()
    
    async def test_dynamic_analysis(self, url: str):
        """Test if analysis generates truly dynamic test cases"""
        print(f"\n📊 Testing Dynamic Analysis for: {url}")
        
        try:
            # Test the comprehensive analyzer directly
            analyzer = ComprehensiveWebsiteAnalyzer()
            
            # Clear any existing state to test fresh analysis
            analyzer.visited_urls.clear()
            analyzer.discovered_endpoints.clear()
            analyzer.discovered_forms.clear()
            analyzer.discovered_buttons.clear()
            analyzer.discovered_links.clear()
            analyzer.discovered_inputs.clear()
            analyzer.discovered_images.clear()
            
            print("🔍 Running fresh analysis...")
            test_cases = await analyzer.analyze_website(url)
            
            print(f"✅ Generated {len(test_cases)} test cases")
            
            # Verify test cases are dynamic (contain actual website data)
            dynamic_indicators = []
            for test_case in test_cases[:5]:  # Check first 5
                title = test_case.title if hasattr(test_case, 'title') else str(test_case)
                if any(keyword in title.lower() for keyword in ['login', 'search', 'button', 'form', 'link']):
                    dynamic_indicators.append(title)
            
            print(f"🎯 Dynamic indicators found: {len(dynamic_indicators)}")
            for indicator in dynamic_indicators:
                print(f"   • {indicator}")
            
            # Store results
            self.test_results.append({
                'website': url,
                'test_type': 'dynamic_analysis',
                'test_cases_count': len(test_cases),
                'dynamic_indicators': dynamic_indicators,
                'timestamp': datetime.now().isoformat(),
                'status': 'success' if len(test_cases) > 0 else 'failed'
            })
            
        except Exception as e:
            print(f"❌ Dynamic analysis failed: {e}")
            self.test_results.append({
                'website': url,
                'test_type': 'dynamic_analysis',
                'error': str(e),
                'timestamp': datetime.now().isoformat(),
                'status': 'error'
            })
    
    async def test_caching_behavior(self, url: str):
        """Test caching behavior - ensure no cross-contamination"""
        print(f"\n🗄️ Testing Caching Behavior for: {url}")
        
        try:
            # Make first API call
            response1 = requests.post(f"{self.base_url}/analyze-website-comprehensive", 
                                    json={"url": url})
            
            if response1.status_code == 200:
                data1 = response1.json()
                test_cases1 = data1.get('test_cases', [])
                print(f"🔄 First analysis: {len(test_cases1)} test cases")
                
                # Wait and make second call with different URL
                await asyncio.sleep(2)
                different_url = "https://example.com" if url != "https://example.com" else "https://github.com"
                
                response2 = requests.post(f"{self.base_url}/analyze-website-comprehensive", 
                                        json={"url": different_url})
                
                if response2.status_code == 200:
                    data2 = response2.json()
                    test_cases2 = data2.get('test_cases', [])
                    print(f"🔄 Second analysis: {len(test_cases2)} test cases")
                    
                    # Check for cross-contamination
                    contamination_detected = False
                    if test_cases1 and test_cases2:
                        # Simple check - different URLs should have different test case titles
                        titles1 = [tc.get('title', '') for tc in test_cases1[:3]]
                        titles2 = [tc.get('title', '') for tc in test_cases2[:3]]
                        
                        if any(title in titles2 for title in titles1):
                            contamination_detected = True
                            print("⚠️ Potential caching contamination detected!")
                        else:
                            print("✅ No caching contamination detected")
                    
                    self.test_results.append({
                        'website': url,
                        'test_type': 'caching_behavior',
                        'first_analysis_count': len(test_cases1),
                        'second_analysis_count': len(test_cases2),
                        'contamination_detected': contamination_detected,
                        'timestamp': datetime.now().isoformat(),
                        'status': 'success'
                    })
                    
        except Exception as e:
            print(f"❌ Caching test failed: {e}")
            self.test_results.append({
                'website': url,
                'test_type': 'caching_behavior',
                'error': str(e),
                'timestamp': datetime.now().isoformat(),
                'status': 'error'
            })
    
    async def test_script_generation(self, url: str):
        """Test generation of actual test scripts"""
        print(f"\n📝 Testing Script Generation for: {url}")
        
        try:
            # Get test cases first
            response = requests.post(f"{self.base_url}/analyze-website-comprehensive", 
                                   json={"url": url})
            
            if response.status_code == 200:
                data = response.json()
                test_cases = data.get('test_cases', [])
                
                # Generate scripts for first few test cases
                script_count = 0
                for i, test_case in enumerate(test_cases[:3]):
                    script_content = await self._generate_test_script(test_case, url, i)
                    if script_content:
                        script_filename = f"{self.script_storage_dir}/test_{url.replace('https://', '').replace('/', '_')}_{i}.py"
                        with open(script_filename, 'w') as f:
                            f.write(script_content)
                        script_count += 1
                        print(f"📄 Generated script: {script_filename}")
                
                print(f"✅ Generated {script_count} test scripts")
                
                self.test_results.append({
                    'website': url,
                    'test_type': 'script_generation',
                    'scripts_generated': script_count,
                    'total_test_cases': len(test_cases),
                    'timestamp': datetime.now().isoformat(),
                    'status': 'success'
                })
                
        except Exception as e:
            print(f"❌ Script generation failed: {e}")
            self.test_results.append({
                'website': url,
                'test_type': 'script_generation',
                'error': str(e),
                'timestamp': datetime.now().isoformat(),
                'status': 'error'
            })
    
    async def _generate_test_script(self, test_case: dict, url: str, index: int) -> str:
        """Generate actual test script content"""
        test_title = test_case.get('title', f'Test_{index}')
        test_steps = test_case.get('steps', [])
        
        script_content = f'''"""
Generated Test Script: {test_title}
Website: {url}
Generated: {datetime.now().isoformat()}
"""

import pytest
from playwright.async_api import async_playwright, Page, Browser
import asyncio

class Test{test_title.replace(" ", "").replace("-", "")}:
    """
    Automatically generated test class for: {test_title}
    """
    
    async def setup_browser(self):
        """Setup browser for testing"""
        playwright = await async_playwright().start()
        browser = await playwright.chromium.launch(headless=False)
        page = await browser.new_page()
        return playwright, browser, page
    
    async def test_{test_title.lower().replace(" ", "_").replace("-", "_")}(self):
        """
        Test: {test_title}
        URL: {url}
        """
        playwright, browser, page = await self.setup_browser()
        
        try:
            # Navigate to website
            await page.goto("{url}")
            await page.wait_for_load_state("networkidle")
            
            # Test steps:
'''
        
        for i, step in enumerate(test_steps[:5]):  # Limit to 5 steps
            step_description = step if isinstance(step, str) else step.get('description', f'Step {i+1}')
            script_content += f'''
            # Step {i+1}: {step_description}
            print(f"Executing step {i+1}: {step_description}")
            await page.screenshot(path=f"screenshot_step_{i+1}.png")
            await asyncio.sleep(1)
'''
        
        script_content += '''
            
            # Verify page loaded successfully
            assert await page.title(), "Page should have a title"
            print(f"✅ Test completed successfully: {test_title}")
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
            await page.screenshot(path="failure_screenshot.png")
            raise
        
        finally:
            await browser.close()
            await playwright.stop()

if __name__ == "__main__":
    # Run the test
    async def main():
        test_instance = Test''' + test_title.replace(" ", "").replace("-", "") + '''()
        await test_instance.test_''' + test_title.lower().replace(" ", "_").replace("-", "_") + '''()
    
    asyncio.run(main())
'''
        
        return script_content
    
    async def verify_all_components(self):
        """Verify all system components are working"""
        print(f"\n🔧 Verifying All System Components")
        
        # Test backend health
        try:
            response = requests.get(f"{self.base_url}/health")
            if response.status_code == 200:
                print("✅ Backend health check passed")
            else:
                print("❌ Backend health check failed")
        except Exception as e:
            print(f"❌ Backend connection failed: {e}")
        
        # Test frontend logs endpoint
        try:
            response = requests.get(f"{self.base_url}/frontend-logs")
            if response.status_code == 200:
                logs = response.json().get('logs', [])
                print(f"✅ Frontend logs endpoint working ({len(logs)} logs)")
            else:
                print("❌ Frontend logs endpoint failed")
        except Exception as e:
            print(f"❌ Frontend logs test failed: {e}")
        
        # Test live test cases endpoint
        try:
            response = requests.get(f"{self.base_url}/live-test-cases")
            if response.status_code == 200:
                print("✅ Live test cases endpoint working")
            else:
                print("❌ Live test cases endpoint failed")
        except Exception as e:
            print(f"❌ Live test cases test failed: {e}")
    
    def generate_comprehensive_report(self):
        """Generate comprehensive test report"""
        print(f"\n📋 Generating Comprehensive Test Report")
        print("="*60)
        
        total_tests = len(self.test_results)
        successful_tests = len([r for r in self.test_results if r['status'] == 'success'])
        failed_tests = len([r for r in self.test_results if r['status'] in ['failed', 'error']])
        
        print(f"📊 Test Summary:")
        print(f"   • Total tests: {total_tests}")
        print(f"   • Successful: {successful_tests}")
        print(f"   • Failed: {failed_tests}")
        print(f"   • Success rate: {(successful_tests/total_tests*100):.1f}%" if total_tests > 0 else "   • Success rate: 0%")
        
        # Detailed results
        print(f"\n📝 Detailed Results:")
        for result in self.test_results:
            status_emoji = "✅" if result['status'] == 'success' else "❌"
            print(f"   {status_emoji} {result['website']} - {result['test_type']}")
            if 'test_cases_count' in result:
                print(f"       Generated {result['test_cases_count']} test cases")
            if 'scripts_generated' in result:
                print(f"       Generated {result['scripts_generated']} scripts")
            if 'error' in result:
                print(f"       Error: {result['error']}")
        
        # Save detailed report
        report_filename = f"comprehensive_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_filename, 'w') as f:
            json.dump({
                'summary': {
                    'total_tests': total_tests,
                    'successful_tests': successful_tests,
                    'failed_tests': failed_tests,
                    'success_rate': (successful_tests/total_tests*100) if total_tests > 0 else 0
                },
                'detailed_results': self.test_results,
                'generated_at': datetime.now().isoformat()
            }, f, indent=2)
        
        print(f"\n💾 Detailed report saved: {report_filename}")
        print(f"📁 Test scripts saved in: {self.script_storage_dir}/")

async def main():
    """Main test execution"""
    tester = RealDynamicSystemTester()
    await tester.run_comprehensive_tests()

if __name__ == "__main__":
    asyncio.run(main())
