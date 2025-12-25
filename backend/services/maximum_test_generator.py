"""
Maximum Test Case Generator for Real Website Content Analysis
Generates comprehensive test cases based ONLY on actual website content through real web scraping.
No hardcoded/generic test cases - all tests are generated from discovered website elements and structure.
"""

import asyncio
import logging
from typing import List, Dict, Any, Set
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime

from models.schemas import TestCase
from services.comprehensive_website_analyzer import ComprehensiveWebsiteAnalyzer
from playwright.async_api import async_playwright

logger = logging.getLogger(__name__)

class MaximumTestCaseGenerator:
    """
    Generates maximum test coverage based ONLY on real website content analysis.
    Uses comprehensive web scraping to discover actual elements and generate relevant test cases.
    """
    
    def __init__(self):
        self.comprehensive_analyzer = ComprehensiveWebsiteAnalyzer()
        
    async def analyze_website(self, url: str) -> List[TestCase]:
        """
        Analyze website and generate MAXIMUM test cases based on actual website content.
        This method uses real web scraping to discover elements and generate only relevant test cases.
        """
        try:
            logger.info(f"Starting MAXIMUM content analysis for: {url}")
            
            # First, get comprehensive analysis from real website content
            comprehensive_test_cases = await self.comprehensive_analyzer.analyze_website(url)
            
            # Enhanced crawling with Playwright for deeper content discovery
            enhanced_content = await self._enhanced_crawl_website(url)
            
            # Generate additional test cases based on enhanced content discovery
            additional_test_cases = await self._generate_enhanced_test_cases(url, enhanced_content)
            
            # Combine all real content-based test cases
            all_test_cases = comprehensive_test_cases + additional_test_cases
            
            # Remove duplicates while preserving order
            unique_test_cases = self._remove_duplicate_test_cases(all_test_cases)
            
            logger.info(f"Generated {len(unique_test_cases)} REAL test cases from actual website content")
            
            return unique_test_cases
            
        except Exception as e:
            logger.error(f"Error in MAXIMUM website analysis: {str(e)}")
            # Fallback to comprehensive analyzer only
            return await self.comprehensive_analyzer.analyze_website(url)
    
    async def _enhanced_crawl_website(self, url: str) -> Dict[str, Any]:
        """
        Enhanced website crawling using Playwright for deeper content discovery.
        Returns actual discovered content for test case generation.
        """
        content = {
            'forms': [],
            'buttons': [],
            'links': [],
            'inputs': [],
            'apis': [],
            'images': [],
            'videos': [],
            'downloads': [],
            'navigation': [],
            'interactive_elements': [],
            'dynamic_content': [],
            'security_features': [],
            'accessibility_features': []
        }
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                # Navigate to page
                await page.goto(url, wait_until='networkidle')
                
                # Discover forms with actual field details
                forms = await page.query_selector_all('form')
                for form in forms:
                    form_data = {
                        'action': await form.get_attribute('action') or '',
                        'method': await form.get_attribute('method') or 'GET',
                        'inputs': []
                    }
                    
                    inputs = await form.query_selector_all('input, select, textarea')
                    for input_elem in inputs:
                        input_data = {
                            'type': await input_elem.get_attribute('type') or 'text',
                            'name': await input_elem.get_attribute('name') or '',
                            'id': await input_elem.get_attribute('id') or '',
                            'placeholder': await input_elem.get_attribute('placeholder') or '',
                            'required': await input_elem.get_attribute('required') is not None
                        }
                        form_data['inputs'].append(input_data)
                    
                    content['forms'].append(form_data)
                
                # Discover actual buttons with their purposes
                buttons = await page.query_selector_all('button, input[type="button"], input[type="submit"]')
                for button in buttons:
                    button_text = await button.inner_text() or await button.get_attribute('value') or ''
                    button_type = await button.get_attribute('type') or 'button'
                    content['buttons'].append({
                        'text': button_text.strip(),
                        'type': button_type,
                        'onclick': await button.get_attribute('onclick') or ''
                    })
                
                # Discover actual links and navigation
                links = await page.query_selector_all('a[href]')
                for link in links:
                    href = await link.get_attribute('href')
                    text = await link.inner_text()
                    if href and text:
                        content['links'].append({
                            'href': urljoin(url, href),
                            'text': text.strip(),
                            'is_external': not href.startswith('/') and not urlparse(url).netloc in href
                        })
                
                # Discover API endpoints from script tags and network requests
                scripts = await page.query_selector_all('script')
                for script in scripts:
                    script_content = await script.inner_text()
                    if script_content:
                        # Look for API endpoints in JavaScript
                        api_patterns = [
                            r'["\']\/api\/[^"\']*["\']',
                            r'["\']https?:\/\/[^"\']*\/api\/[^"\']*["\']',
                            r'fetch\(["\']([^"\']*)["\']',
                            r'axios\.[a-z]+\(["\']([^"\']*)["\']'
                        ]
                        
                        for pattern in api_patterns:
                            matches = re.findall(pattern, script_content)
                            for match in matches:
                                endpoint = match.strip('"\'')
                                if endpoint and endpoint not in [api['endpoint'] for api in content['apis']]:
                                    content['apis'].append({
                                        'endpoint': endpoint,
                                        'method': 'GET',  # Default, could be enhanced
                                        'discovered_in': 'script'
                                    })
                
                # Discover media elements
                images = await page.query_selector_all('img[src]')
                for img in images:
                    src = await img.get_attribute('src')
                    alt = await img.get_attribute('alt') or ''
                    if src:
                        content['images'].append({
                            'src': urljoin(url, src),
                            'alt': alt
                        })
                
                videos = await page.query_selector_all('video[src], video source[src]')
                for video in videos:
                    src = await video.get_attribute('src')
                    if src:
                        content['videos'].append({
                            'src': urljoin(url, src),
                            'controls': await video.get_attribute('controls') is not None
                        })
                
                # Discover download links
                download_links = await page.query_selector_all('a[download], a[href$=".pdf"], a[href$=".doc"], a[href$=".xlsx"]')
                for link in download_links:
                    href = await link.get_attribute('href')
                    text = await link.inner_text()
                    if href:
                        content['downloads'].append({
                            'href': urljoin(url, href),
                            'text': text.strip(),
                            'type': href.split('.')[-1] if '.' in href else 'unknown'
                        })
                
                # Discover interactive elements
                interactive = await page.query_selector_all('[onclick], [onchange], [onsubmit], .dropdown, .modal, .tab')
                for elem in interactive:
                    tag_name = await elem.evaluate('el => el.tagName')
                    class_name = await elem.get_attribute('class') or ''
                    content['interactive_elements'].append({
                        'tag': tag_name.lower(),
                        'class': class_name,
                        'has_onclick': await elem.get_attribute('onclick') is not None
                    })
                
                await browser.close()
                
        except Exception as e:
            logger.error(f"Error in enhanced crawling: {str(e)}")
        
        return content
    
    async def _generate_enhanced_test_cases(self, url: str, content: Dict[str, Any]) -> List[TestCase]:
        """
        Generate additional test cases based on enhanced content discovery.
        Only generates test cases for actually discovered elements.
        """
        test_cases = []
        base_url = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
        
        # Generate form-specific test cases for discovered forms
        for i, form in enumerate(content['forms']):
            if form['inputs']:  # Only if form has actual inputs
                
                # Valid form submission test
                test_cases.append(TestCase(
                    id=f"form_valid_{i+1}",
                    title=f"[High] Valid Form Submission - Form {i+1}",
                    description=f"Test valid data submission for form with {len(form['inputs'])} fields",
                    category="functional",
                    priority="High",
                    steps=[
                        f"Navigate to {url}",
                        f"Locate form with action: {form['action'] or 'current page'}",
                        f"Fill all {len(form['inputs'])} required fields with valid data",
                        "Submit the form",
                        "Verify successful submission or appropriate response"
                    ],
                    expectedResult="Form submits successfully with valid data",
                    actualResult="",
                    status="pending"
                ))
                
                # Required field validation test for each discovered required field
                required_fields = [inp for inp in form['inputs'] if inp['required']]
                if required_fields:
                    test_cases.append(TestCase(
                        id=f"form_required_{i+1}",
                        title=f"[Medium] Required Field Validation - Form {i+1}",
                        description=f"Test validation for {len(required_fields)} required fields",
                        category="functional",
                        priority="Medium",
                        steps=[
                            f"Navigate to {url}",
                            f"Locate form with {len(required_fields)} required fields",
                            "Leave required fields empty",
                            "Attempt to submit form",
                            "Verify validation messages appear"
                        ],
                        expectedResult="Validation errors shown for required fields",
                        actualResult="",
                        status="pending"
                    ))
        
        # Generate button interaction tests for discovered buttons
        for i, button in enumerate(content['buttons']):
            if button['text']:  # Only for buttons with actual text
                test_cases.append(TestCase(
                    id=f"button_click_{i+1}",
                    title=f"[Medium] Button Interaction - {button['text'][:30]}",
                    description=f"Test clicking {button['type']} button: {button['text']}",
                    category="functional",
                    priority="Medium",
                    steps=[
                        f"Navigate to {url}",
                        f"Locate button with text: {button['text']}",
                        "Click the button",
                        "Verify expected action occurs"
                    ],
                    expectedResult=f"Button '{button['text']}' functions as expected",
                    actualResult="",
                    status="pending"
                ))
        
        # Generate navigation tests for discovered links
        internal_links = [link for link in content['links'] if not link['is_external']]
        if internal_links:
            test_cases.append(TestCase(
                id="navigation_internal",
                title=f"[High] Internal Navigation - {len(internal_links)} Links",
                description=f"Test all {len(internal_links)} internal navigation links",
                category="navigation",
                priority="High",
                steps=[
                    f"Navigate to {url}",
                    f"Identify all {len(internal_links)} internal links",
                    "Click each internal link",
                    "Verify each link navigates to correct page",
                    "Verify no broken internal links"
                ],
                expectedResult="All internal links navigate successfully",
                actualResult="",
                status="pending"
            ))
        
        external_links = [link for link in content['links'] if link['is_external']]
        if external_links:
            test_cases.append(TestCase(
                id="navigation_external",
                title=f"[Medium] External Link Validation - {len(external_links)} Links",
                description=f"Test all {len(external_links)} external links",
                category="navigation",
                priority="Medium",
                steps=[
                    f"Navigate to {url}",
                    f"Identify all {len(external_links)} external links",
                    "Verify external links open in new tab/window",
                    "Verify external links are accessible",
                    "Check for appropriate target attributes"
                ],
                expectedResult="External links behave correctly",
                actualResult="",
                status="pending"
            ))
        
        # Generate API tests for discovered endpoints
        for i, api in enumerate(content['apis']):
            test_cases.append(TestCase(
                id=f"api_endpoint_{i+1}",
                title=f"[High] API Endpoint Test - {api['endpoint'][:50]}",
                description=f"Test discovered API endpoint: {api['endpoint']}",
                category="api",
                priority="High",
                steps=[
                    f"Send {api['method']} request to {api['endpoint']}",
                    "Verify response status code",
                    "Verify response format and structure",
                    "Check for proper error handling"
                ],
                expectedResult="API endpoint responds correctly",
                actualResult="",
                status="pending"
            ))
        
        # Generate media tests for discovered media elements
        if content['images']:
            test_cases.append(TestCase(
                id="media_images",
                title=f"[Medium] Image Loading - {len(content['images'])} Images",
                description=f"Test loading of all {len(content['images'])} discovered images",
                category="media",
                priority="Medium",
                steps=[
                    f"Navigate to {url}",
                    f"Verify all {len(content['images'])} images load correctly",
                    "Check for proper alt text on images",
                    "Verify image accessibility attributes"
                ],
                expectedResult="All images load with proper accessibility",
                actualResult="",
                status="pending"
            ))
        
        if content['videos']:
            test_cases.append(TestCase(
                id="media_videos",
                title=f"[Medium] Video Functionality - {len(content['videos'])} Videos",
                description=f"Test functionality of all {len(content['videos'])} discovered videos",
                category="media",
                priority="Medium",
                steps=[
                    f"Navigate to {url}",
                    f"Locate all {len(content['videos'])} video elements",
                    "Test video playback controls",
                    "Verify video accessibility features"
                ],
                expectedResult="Video elements function correctly",
                actualResult="",
                status="pending"
            ))
        
        # Generate download tests for discovered download links
        if content['downloads']:
            test_cases.append(TestCase(
                id="downloads_functionality",
                title=f"[Medium] Download Functionality - {len(content['downloads'])} Files",
                description=f"Test download functionality for {len(content['downloads'])} discovered download links",
                category="download",
                priority="Medium",
                steps=[
                    f"Navigate to {url}",
                    f"Locate all {len(content['downloads'])} download links",
                    "Test download initiation",
                    "Verify file types and accessibility"
                ],
                expectedResult="Download links function correctly",
                actualResult="",
                status="pending"
            ))
        
        # Generate security tests based on discovered elements
        if content['forms']:
            test_cases.append(TestCase(
                id="security_form_validation",
                title=f"[High] Form Security Validation - {len(content['forms'])} Forms",
                description=f"Test security validation for all {len(content['forms'])} discovered forms",
                category="security",
                priority="High",
                steps=[
                    f"Navigate to {url}",
                    f"Test all {len(content['forms'])} forms for XSS protection",
                    "Test forms for SQL injection protection",
                    "Verify CSRF protection mechanisms",
                    "Test input sanitization"
                ],
                expectedResult="Forms properly protected against security threats",
                actualResult="",
                status="pending"
            ))
        
        # Generate accessibility tests based on discovered content
        interactive_count = len(content['interactive_elements'])
        if interactive_count > 0:
            test_cases.append(TestCase(
                id="accessibility_interactive",
                title=f"[Medium] Interactive Element Accessibility - {interactive_count} Elements",
                description=f"Test accessibility of all {interactive_count} discovered interactive elements",
                category="accessibility",
                priority="Medium",
                steps=[
                    f"Navigate to {url}",
                    f"Test keyboard navigation for {interactive_count} interactive elements",
                    "Verify screen reader compatibility",
                    "Check ARIA attributes and labels",
                    "Test focus management"
                ],
                expectedResult="Interactive elements are fully accessible",
                actualResult="",
                status="pending"
            ))
        
        # Generate performance tests based on discovered content
        total_elements = len(content['images']) + len(content['videos']) + len(content['links'])
        if total_elements > 0:
            test_cases.append(TestCase(
                id="performance_content_loading",
                title=f"[Medium] Content Loading Performance - {total_elements} Elements",
                description=f"Test loading performance of {total_elements} discovered elements",
                category="performance",
                priority="Medium",
                steps=[
                    f"Navigate to {url}",
                    f"Measure loading time for {total_elements} content elements",
                    "Verify page load performance metrics",
                    "Check for lazy loading implementation",
                    "Test content delivery optimization"
                ],
                expectedResult="Content loads within acceptable performance thresholds",
                actualResult="",
                status="pending"
            ))
        
        return test_cases
    
    def _remove_duplicate_test_cases(self, test_cases: List[TestCase]) -> List[TestCase]:
        """
        Remove duplicate test cases while preserving order.
        """
        seen_titles = set()
        unique_test_cases = []
        
        for test_case in test_cases:
            if test_case.title not in seen_titles:
                seen_titles.add(test_case.title)
                unique_test_cases.append(test_case)
        
        return unique_test_cases
