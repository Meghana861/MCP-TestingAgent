"""
Enhanced Comprehensive Website Analyzer with API Discovery and Maximum Test Case Generation
Supports all test categories including API, visual, performance, security, and accessibility testing
"""

import uuid
import json
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs
from typing import List, Set, Dict, Any, Optional
import asyncio
import time
from datetime import datetime

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not available, falling back to requests+BeautifulSoup")

# Import our enhanced schemas
from schemas import (
    TestCase, TestCategory, TestPriority, DiscoveredEndpoint, 
    WebsiteAnalysisResult, PerformanceMetrics
)

class EnhancedComprehensiveAnalyzer:
    """Enhanced analyzer with API discovery and maximum test case generation"""
    
    def __init__(self):
        self.visited_urls: Set[str] = set()
        self.max_pages = 25  # Increased for maximum coverage
        self.max_depth = 3
        
        # Discovery collections
        self.discovered_endpoints: List[DiscoveredEndpoint] = []
        self.discovered_forms: List[Dict] = []
        self.discovered_buttons: List[Dict] = []
        self.discovered_links: List[Dict] = []
        self.discovered_inputs: List[Dict] = []
        self.discovered_images: List[Dict] = []
        self.discovered_apis: List[Dict] = []
        self.network_requests: List[Dict] = []
        
        # Analysis metadata
        self.technologies: Set[str] = set()
        self.frameworks: Set[str] = set()
        self.security_headers: Dict[str, str] = {}
        self.performance_issues: List[str] = []
        
    async def analyze_website(self, url: str) -> WebsiteAnalysisResult:
        """Comprehensive website analysis with maximum test case generation"""
        start_time = time.time()
        
        print(f"🔍 Starting ENHANCED comprehensive analysis for: {url}")
        print("="*80)
        
        # Validate URL
        if not self._is_valid_url(url):
            raise ValueError(f"Invalid URL: {url}")
        
        # Multi-stage analysis
        await self._comprehensive_crawl(url)
        await self._discover_api_endpoints(url)
        await self._analyze_technologies(url)
        await self._security_analysis(url)
        
        # Generate maximum test cases
        test_cases = await self._generate_maximum_test_cases(url)
        
        analysis_time = time.time() - start_time
        
        print(f"✅ Analysis complete in {analysis_time:.2f}s")
        print(f"📊 Generated {len(test_cases)} comprehensive test cases")
        print(f"🔗 Discovered {len(self.discovered_endpoints)} API endpoints")
        print(f"📝 Found {len(self.discovered_forms)} forms")
        print(f"🔘 Found {len(self.discovered_buttons)} interactive buttons")
        print(f"🖼️ Found {len(self.discovered_images)} images")
        
        return WebsiteAnalysisResult(
            url=url,
            testCases=test_cases,
            discoveredEndpoints=self.discovered_endpoints,
            discoveredForms=self.discovered_forms,
            analysisTime=analysis_time,
            confidence=0.95,
            coverageScore=self._calculate_coverage_score(),
            technologies=list(self.technologies),
            frameworks=list(self.frameworks),
            securityHeaders=self.security_headers,
            performanceIssues=self.performance_issues
        )
    
    async def _comprehensive_crawl(self, base_url: str) -> Dict[str, Any]:
        """Comprehensive crawling with deep element discovery"""
        print(f"🕷️ Starting comprehensive crawl of {base_url}")
        
        if PLAYWRIGHT_AVAILABLE:
            return await self._playwright_crawl(base_url)
        else:
            return await self._requests_crawl(base_url)
    
    async def _playwright_crawl(self, base_url: str) -> Dict[str, Any]:
        """Advanced crawling with Playwright for dynamic content"""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()
            
            # Enable request interception to capture API calls
            page.on("request", self._capture_network_request)
            page.on("response", self._capture_network_response)
            
            try:
                print(f"🌐 Loading {base_url} with Playwright...")
                await page.goto(base_url, wait_until="networkidle")
                
                # Wait for dynamic content
                await page.wait_for_timeout(3000)
                
                # Get page content and metadata
                content = await page.content()
                title = await page.title()
                
                # Discover all interactive elements
                await self._discover_elements(page)
                
                # Crawl linked pages
                await self._crawl_linked_pages(page, base_url)
                
                # Performance analysis
                await self._analyze_page_performance(page)
                
                return {
                    "title": title,
                    "content": content,
                    "url": base_url,
                    "pages_analyzed": len(self.visited_urls)
                }
                
            except Exception as e:
                print(f"❌ Playwright crawl error: {e}")
                return {"error": str(e)}
            finally:
                await browser.close()
    
    async def _requests_crawl(self, base_url: str) -> Dict[str, Any]:
        """Fallback crawling with requests + BeautifulSoup"""
        print(f"📡 Using requests crawl for {base_url}")
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(base_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            self._discover_elements_soup(soup, base_url)
            
            return {
                "title": soup.title.string if soup.title else "Unknown",
                "content": str(soup),
                "url": base_url
            }
            
        except Exception as e:
            print(f"❌ Requests crawl error: {e}")
            return {"error": str(e)}
    
    async def _discover_elements(self, page) -> None:
        """Discover all interactive elements using Playwright"""
        try:
            # Discover forms
            forms = await page.query_selector_all('form')
            for form in forms:
                form_data = await self._analyze_form(form)
                if form_data:
                    self.discovered_forms.append(form_data)
            
            # Discover buttons
            buttons = await page.query_selector_all('button, input[type="button"], input[type="submit"], [role="button"]')
            for button in buttons:
                button_data = await self._analyze_button(button)
                if button_data:
                    self.discovered_buttons.append(button_data)
            
            # Discover links
            links = await page.query_selector_all('a[href]')
            for link in links:
                link_data = await self._analyze_link(link)
                if link_data:
                    self.discovered_links.append(link_data)
            
            # Discover inputs
            inputs = await page.query_selector_all('input, textarea, select')
            for input_elem in inputs:
                input_data = await self._analyze_input(input_elem)
                if input_data:
                    self.discovered_inputs.append(input_data)
            
            # Discover images
            images = await page.query_selector_all('img')
            for img in images:
                img_data = await self._analyze_image(img)
                if img_data:
                    self.discovered_images.append(img_data)
                    
        except Exception as e:
            print(f"❌ Element discovery error: {e}")
    
    def _discover_elements_soup(self, soup: BeautifulSoup, base_url: str) -> None:
        """Discover elements using BeautifulSoup (fallback)"""
        try:
            # Forms
            for form in soup.find_all('form'):
                form_data = self._analyze_form_soup(form, base_url)
                if form_data:
                    self.discovered_forms.append(form_data)
            
            # Buttons
            for button in soup.find_all(['button', 'input']):
                if button.name == 'input' and button.get('type') not in ['button', 'submit']:
                    continue
                button_data = self._analyze_button_soup(button)
                if button_data:
                    self.discovered_buttons.append(button_data)
            
            # Links
            for link in soup.find_all('a', href=True):
                link_data = self._analyze_link_soup(link, base_url)
                if link_data:
                    self.discovered_links.append(link_data)
            
            # Images
            for img in soup.find_all('img'):
                img_data = self._analyze_image_soup(img, base_url)
                if img_data:
                    self.discovered_images.append(img_data)
                    
        except Exception as e:
            print(f"❌ Soup element discovery error: {e}")
    
    async def _discover_api_endpoints(self, base_url: str) -> None:
        """Discover API endpoints through multiple methods"""
        print(f"🔍 Discovering API endpoints for {base_url}")
        
        # Method 1: Analyze network requests captured during crawl
        self._extract_apis_from_network_requests()
        
        # Method 2: Analyze JavaScript and HTML for API patterns
        await self._extract_apis_from_static_analysis(base_url)
        
        # Method 3: Common API endpoint discovery
        await self._discover_common_api_endpoints(base_url)
        
        # Method 4: OpenAPI/Swagger discovery
        await self._discover_openapi_specs(base_url)
        
        print(f"🎯 Discovered {len(self.discovered_endpoints)} API endpoints")
    
    def _extract_apis_from_network_requests(self) -> None:
        """Extract API endpoints from captured network requests"""
        for request in self.network_requests:
            url = request.get('url', '')
            method = request.get('method', 'GET')
            
            # Check if it looks like an API endpoint
            if self._is_api_endpoint(url):
                confidence = 0.9  # High confidence from actual network traffic
                
                endpoint = DiscoveredEndpoint(
                    url=url,
                    method=method,
                    source="network_traffic",
                    confidence=confidence,
                    headers=request.get('headers', {}),
                    description=f"API endpoint discovered from network traffic"
                )
                
                if endpoint not in self.discovered_endpoints:
                    self.discovered_endpoints.append(endpoint)
    
    async def _extract_apis_from_static_analysis(self, base_url: str) -> None:
        """Extract API endpoints from JavaScript and HTML analysis"""
        try:
            response = requests.get(base_url, timeout=10)
            content = response.text
            
            # Common API patterns in JavaScript
            api_patterns = [
                r'fetch\(["\']([^"\']+)["\']',
                r'axios\.[get|post|put|delete]+\(["\']([^"\']+)["\']',
                r'jQuery\.ajax\(["\']([^"\']+)["\']',
                r'["\']/(api|v1|v2|rest)/[^"\']*["\']',
                r'["\']https?://[^"\']*/(api|v1|v2)[^"\']*["\']'
            ]
            
            for pattern in api_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        url = match[0]
                    else:
                        url = match
                    
                    if self._is_api_endpoint(url):
                        full_url = urljoin(base_url, url)
                        
                        endpoint = DiscoveredEndpoint(
                            url=full_url,
                            method="GET",  # Default, will be tested with multiple methods
                            source="static_analysis",
                            confidence=0.7,
                            description="API endpoint discovered from static analysis"
                        )
                        
                        if endpoint not in self.discovered_endpoints:
                            self.discovered_endpoints.append(endpoint)
                            
        except Exception as e:
            print(f"❌ Static API analysis error: {e}")
    
    async def _discover_common_api_endpoints(self, base_url: str) -> None:
        """Discover common API endpoints by testing standard paths"""
        parsed_url = urlparse(base_url)
        base = f"{parsed_url.scheme}://{parsed_url.netloc}"
        
        common_endpoints = [
            "/api", "/api/v1", "/api/v2", "/rest", "/graphql",
            "/api/users", "/api/products", "/api/auth", "/api/data",
            "/v1/users", "/v1/auth", "/v1/search", "/v1/status",
            "/health", "/status", "/ping", "/version", "/info"
        ]
        
        for endpoint in common_endpoints:
            full_url = base + endpoint
            
            try:
                response = requests.head(full_url, timeout=5)
                if response.status_code < 500:  # Endpoint exists
                    discovered_endpoint = DiscoveredEndpoint(
                        url=full_url,
                        method="GET",
                        source="common_endpoints",
                        confidence=0.8,
                        description=f"Common API endpoint (status: {response.status_code})"
                    )
                    
                    if discovered_endpoint not in self.discovered_endpoints:
                        self.discovered_endpoints.append(discovered_endpoint)
                        
            except:
                continue  # Endpoint doesn't exist or not accessible
    
    async def _discover_openapi_specs(self, base_url: str) -> None:
        """Discover OpenAPI/Swagger specifications"""
        parsed_url = urlparse(base_url)
        base = f"{parsed_url.scheme}://{parsed_url.netloc}"
        
        swagger_paths = [
            "/swagger.json", "/swagger.yaml", "/openapi.json", "/openapi.yaml",
            "/api-docs", "/swagger/v1/swagger.json", "/v1/swagger.json",
            "/docs/swagger.json", "/api/swagger.json"
        ]
        
        for path in swagger_paths:
            try:
                full_url = base + path
                response = requests.get(full_url, timeout=5)
                
                if response.status_code == 200:
                    # Try to parse as JSON
                    try:
                        swagger_data = response.json()
                        self._parse_swagger_spec(swagger_data, base)
                    except:
                        continue
                        
            except:
                continue
    
    def _parse_swagger_spec(self, swagger_data: Dict, base_url: str) -> None:
        """Parse Swagger/OpenAPI specification to extract endpoints"""
        try:
            paths = swagger_data.get('paths', {})
            
            for path, methods in paths.items():
                for method, details in methods.items():
                    if method.upper() in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']:
                        full_url = base_url + path
                        
                        endpoint = DiscoveredEndpoint(
                            url=full_url,
                            method=method.upper(),
                            source="openapi_spec",
                            confidence=0.95,
                            description=details.get('summary', 'API endpoint from OpenAPI spec'),
                            parameters=list(details.get('parameters', {}).keys()) if 'parameters' in details else None
                        )
                        
                        if endpoint not in self.discovered_endpoints:
                            self.discovered_endpoints.append(endpoint)
                            
        except Exception as e:
            print(f"❌ Swagger parsing error: {e}")
    
    async def _generate_maximum_test_cases(self, base_url: str) -> List[TestCase]:
        """Generate maximum comprehensive test cases across all categories"""
        print(f"🧪 Generating maximum test cases for {base_url}")
        
        test_cases = []
        
        # Functional tests
        test_cases.extend(self._generate_functional_tests(base_url))
        
        # UI tests
        test_cases.extend(self._generate_ui_tests(base_url))
        
        # API tests
        test_cases.extend(self._generate_api_tests())
        
        # Performance tests
        test_cases.extend(self._generate_performance_tests(base_url))
        
        # Security tests
        test_cases.extend(self._generate_security_tests(base_url))
        
        # Visual regression tests
        test_cases.extend(self._generate_visual_tests(base_url))
        
        # Accessibility tests
        test_cases.extend(self._generate_accessibility_tests(base_url))
        
        # Edge case tests
        test_cases.extend(self._generate_edge_case_tests(base_url))
        
        # Data validation tests
        test_cases.extend(self._generate_data_validation_tests())
        
        print(f"✅ Generated {len(test_cases)} total test cases")
        return test_cases
    
    def _generate_api_tests(self) -> List[TestCase]:
        """Generate comprehensive API test cases"""
        test_cases = []
        
        for endpoint in self.discovered_endpoints:
            # Basic API functionality test
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"API {endpoint.method} {endpoint.url} - Functionality Test",
                description=f"Test {endpoint.method} request to {endpoint.url}",
                steps=[
                    f"Send {endpoint.method} request to {endpoint.url}",
                    "Validate response status code",
                    "Validate response structure",
                    "Check response time"
                ],
                expectedResult="API responds with expected status and valid data structure",
                category=TestCategory.API,
                priority=TestPriority.HIGH,
                apiEndpoint=endpoint.url,
                httpMethod=endpoint.method,
                expectedResponseCode=200,
                requestHeaders=endpoint.headers,
                apiTimeout=30.0,
                aiGenerated=True,
                aiConfidence=0.9,
                generationSource="api_discovery"
            ))
            
            # API Error handling test
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"API {endpoint.url} - Error Handling Test",
                description=f"Test error handling for {endpoint.url}",
                steps=[
                    f"Send invalid request to {endpoint.url}",
                    "Validate error response format",
                    "Check appropriate error status codes"
                ],
                expectedResult="API returns appropriate error responses",
                category=TestCategory.API,
                priority=TestPriority.MEDIUM,
                apiEndpoint=endpoint.url,
                httpMethod=endpoint.method,
                expectedResponseCode=400,
                aiGenerated=True,
                generationSource="api_discovery"
            ))
            
            # API Performance test
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"API {endpoint.url} - Performance Test",
                description=f"Test response time for {endpoint.url}",
                steps=[
                    f"Send {endpoint.method} request to {endpoint.url}",
                    "Measure response time",
                    "Validate performance thresholds"
                ],
                expectedResult="API responds within acceptable time limits",
                category=TestCategory.PERFORMANCE,
                priority=TestPriority.MEDIUM,
                apiEndpoint=endpoint.url,
                httpMethod=endpoint.method,
                performanceThresholds=PerformanceMetrics(apiResponseTime=2000),
                aiGenerated=True,
                generationSource="api_discovery"
            ))
        
        return test_cases
    
    def _generate_functional_tests(self, base_url: str) -> List[TestCase]:
        """Generate functional test cases"""
        test_cases = []
        
        # Page load test
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Page Load Functionality Test",
            description="Verify that the main page loads successfully",
            steps=[
                f"Navigate to {base_url}",
                "Wait for page to load completely",
                "Verify page title is present",
                "Check for critical elements"
            ],
            expectedResult="Page loads successfully with all critical elements",
            category=TestCategory.FUNCTIONAL,
            priority=TestPriority.CRITICAL,
            url=base_url,
            aiGenerated=True,
            generationSource="page_analysis"
        ))
        
        # Form tests
        for form in self.discovered_forms:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"Form Submission Test - {form.get('id', 'Form')}",
                description=f"Test form submission functionality",
                steps=[
                    f"Navigate to {base_url}",
                    f"Locate form with selector: {form.get('selector', 'form')}",
                    "Fill in required fields",
                    "Submit form",
                    "Verify submission success"
                ],
                expectedResult="Form submits successfully",
                category=TestCategory.FUNCTIONAL,
                priority=TestPriority.HIGH,
                url=base_url,
                selector=form.get('selector'),
                action="submit",
                aiGenerated=True,
                generationSource="form_analysis"
            ))
        
        # Button interaction tests
        for button in self.discovered_buttons[:10]:  # Limit to avoid too many tests
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"Button Click Test - {button.get('text', 'Button')}",
                description=f"Test button click functionality",
                steps=[
                    f"Navigate to {base_url}",
                    f"Locate button: {button.get('text', 'Button')}",
                    "Click the button",
                    "Verify expected action occurs"
                ],
                expectedResult="Button click triggers expected behavior",
                category=TestCategory.FUNCTIONAL,
                priority=TestPriority.MEDIUM,
                url=base_url,
                selector=button.get('selector'),
                action="click",
                aiGenerated=True,
                generationSource="button_analysis"
            ))
        
        return test_cases
    
    def _generate_ui_tests(self, base_url: str) -> List[TestCase]:
        """Generate UI-specific test cases"""
        test_cases = []
        
        # Responsive design test
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Responsive Design Test",
            description="Test website responsiveness on different screen sizes",
            steps=[
                f"Navigate to {base_url}",
                "Test on desktop viewport (1920x1080)",
                "Test on tablet viewport (768x1024)",
                "Test on mobile viewport (375x667)",
                "Verify layout adapts correctly"
            ],
            expectedResult="Website displays correctly on all device sizes",
            category=TestCategory.UI,
            priority=TestPriority.HIGH,
            url=base_url,
            aiGenerated=True,
            generationSource="ui_analysis"
        ))
        
        # Navigation test
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Navigation Functionality Test",
            description="Test website navigation elements",
            steps=[
                f"Navigate to {base_url}",
                "Verify navigation menu is visible",
                "Test all navigation links",
                "Verify breadcrumbs if present",
                "Test back/forward browser buttons"
            ],
            expectedResult="All navigation elements work correctly",
            category=TestCategory.UI,
            priority=TestPriority.HIGH,
            url=base_url,
            aiGenerated=True,
            generationSource="navigation_analysis"
        ))
        
        return test_cases
    
    def _generate_performance_tests(self, base_url: str) -> List[TestCase]:
        """Generate performance test cases"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Page Load Performance Test",
            description="Measure and validate page load performance metrics",
            steps=[
                f"Navigate to {base_url}",
                "Measure Time to First Byte (TTFB)",
                "Measure First Contentful Paint (FCP)",
                "Measure Largest Contentful Paint (LCP)",
                "Validate against performance thresholds"
            ],
            expectedResult="Page meets performance benchmarks",
            category=TestCategory.PERFORMANCE,
            priority=TestPriority.HIGH,
            url=base_url,
            performanceThresholds=PerformanceMetrics(
                pageLoadTimeMs=3000,
                ttfbMs=800,
                lcpMs=2500,
                firstContentfulPaintMs=1500
            ),
            aiGenerated=True,
            generationSource="performance_analysis"
        ))
        
        return test_cases
    
    def _generate_security_tests(self, base_url: str) -> List[TestCase]:
        """Generate security test cases"""
        test_cases = []
        
        # HTTPS test
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="HTTPS Security Test",
            description="Verify HTTPS implementation and security headers",
            steps=[
                f"Navigate to {base_url}",
                "Verify HTTPS is used",
                "Check security headers (HSTS, CSP, etc.)",
                "Verify SSL certificate validity"
            ],
            expectedResult="Website implements proper HTTPS security",
            category=TestCategory.SECURITY,
            priority=TestPriority.HIGH,
            url=base_url,
            securityChecks=["https", "security_headers", "ssl_certificate"],
            aiGenerated=True,
            generationSource="security_analysis"
        ))
        
        # XSS protection test
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="XSS Protection Test",
            description="Test for Cross-Site Scripting vulnerabilities",
            steps=[
                f"Navigate to {base_url}",
                "Identify input fields",
                "Test XSS payloads in inputs",
                "Verify proper input sanitization"
            ],
            expectedResult="Website properly protects against XSS attacks",
            category=TestCategory.SECURITY,
            priority=TestPriority.CRITICAL,
            url=base_url,
            securityChecks=["xss_protection"],
            aiGenerated=True,
            generationSource="security_analysis"
        ))
        
        return test_cases
    
    def _generate_visual_tests(self, base_url: str) -> List[TestCase]:
        """Generate visual regression test cases"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Visual Regression Test - Homepage",
            description="Compare homepage visual appearance against baseline",
            steps=[
                f"Navigate to {base_url}",
                "Capture full page screenshot",
                "Compare against baseline image",
                "Identify visual differences"
            ],
            expectedResult="No unexpected visual changes detected",
            category=TestCategory.VISUAL,
            priority=TestPriority.MEDIUM,
            url=base_url,
            visualThreshold=0.1,
            aiGenerated=True,
            generationSource="visual_analysis"
        ))
        
        return test_cases
    
    def _generate_accessibility_tests(self, base_url: str) -> List[TestCase]:
        """Generate accessibility test cases"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="WCAG Accessibility Compliance Test",
            description="Test website accessibility compliance",
            steps=[
                f"Navigate to {base_url}",
                "Run automated accessibility scan",
                "Check for WCAG violations",
                "Test keyboard navigation",
                "Verify screen reader compatibility"
            ],
            expectedResult="Website meets WCAG AA accessibility standards",
            category=TestCategory.ACCESSIBILITY,
            priority=TestPriority.HIGH,
            url=base_url,
            wcagLevel="AA",
            accessibilityRules=["color_contrast", "keyboard_navigation", "alt_text", "aria_labels"],
            aiGenerated=True,
            generationSource="accessibility_analysis"
        ))
        
        return test_cases
    
    def _generate_edge_case_tests(self, base_url: str) -> List[TestCase]:
        """Generate edge case test scenarios"""
        test_cases = []
        
        # Network failure simulation
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Network Failure Handling Test",
            description="Test website behavior during network issues",
            steps=[
                f"Navigate to {base_url}",
                "Simulate slow network connection",
                "Test offline functionality",
                "Verify error handling"
            ],
            expectedResult="Website handles network issues gracefully",
            category=TestCategory.EDGE,
            priority=TestPriority.MEDIUM,
            url=base_url,
            aiGenerated=True,
            generationSource="edge_case_analysis"
        ))
        
        return test_cases
    
    def _generate_data_validation_tests(self) -> List[TestCase]:
        """Generate data validation test cases"""
        test_cases = []
        
        for form in self.discovered_forms:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"Data Validation Test - {form.get('id', 'Form')}",
                description="Test form data validation",
                steps=[
                    "Input invalid data into form fields",
                    "Attempt to submit form",
                    "Verify validation errors are shown",
                    "Test with valid data",
                    "Verify successful submission"
                ],
                expectedResult="Form properly validates input data",
                category=TestCategory.DATA_VALIDATION,
                priority=TestPriority.MEDIUM,
                selector=form.get('selector'),
                action="validate",
                aiGenerated=True,
                generationSource="form_validation_analysis"
            ))
        
        return test_cases
    
    # Helper methods for element analysis
    async def _analyze_form(self, form) -> Optional[Dict]:
        """Analyze form element with Playwright"""
        try:
            form_id = await form.get_attribute('id')
            form_action = await form.get_attribute('action') 
            form_method = await form.get_attribute('method')
            
            inputs = await form.query_selector_all('input, textarea, select')
            input_data = []
            
            for input_elem in inputs:
                input_type = await input_elem.get_attribute('type')
                input_name = await input_elem.get_attribute('name')
                input_data.append({
                    'type': input_type,
                    'name': input_name,
                    'required': await input_elem.get_attribute('required') is not None
                })
            
            return {
                'id': form_id,
                'action': form_action,
                'method': form_method or 'GET',
                'inputs': input_data,
                'selector': f'form#{form_id}' if form_id else 'form'
            }
        except:
            return None
    
    async def _analyze_button(self, button) -> Optional[Dict]:
        """Analyze button element with Playwright"""
        try:
            text = await button.inner_text()
            button_type = await button.get_attribute('type')
            button_id = await button.get_attribute('id')
            button_class = await button.get_attribute('class')
            
            return {
                'text': text.strip(),
                'type': button_type,
                'id': button_id,
                'class': button_class,
                'selector': f'#{button_id}' if button_id else f'button:has-text("{text.strip()}")'
            }
        except:
            return None
    
    def _analyze_form_soup(self, form, base_url: str) -> Optional[Dict]:
        """Analyze form element with BeautifulSoup"""
        try:
            form_id = form.get('id')
            form_action = form.get('action')
            form_method = form.get('method', 'GET')
            
            if form_action:
                form_action = urljoin(base_url, form_action)
            
            inputs = form.find_all(['input', 'textarea', 'select'])
            input_data = []
            
            for input_elem in inputs:
                input_data.append({
                    'type': input_elem.get('type'),
                    'name': input_elem.get('name'),
                    'required': input_elem.has_attr('required')
                })
            
            return {
                'id': form_id,
                'action': form_action,
                'method': form_method,
                'inputs': input_data,
                'selector': f'form#{form_id}' if form_id else 'form'
            }
        except:
            return None
    
    def _analyze_button_soup(self, button) -> Optional[Dict]:
        """Analyze button element with BeautifulSoup"""
        try:
            text = button.get_text(strip=True)
            button_type = button.get('type')
            button_id = button.get('id')
            button_class = button.get('class')
            
            return {
                'text': text,
                'type': button_type,
                'id': button_id,
                'class': button_class,
                'selector': f'#{button_id}' if button_id else f'button'
            }
        except:
            return None
    
    def _capture_network_request(self, request):
        """Capture network requests for API discovery"""
        try:
            self.network_requests.append({
                'url': request.url,
                'method': request.method,
                'headers': dict(request.headers),
                'timestamp': datetime.now().isoformat()
            })
        except:
            pass
    
    def _capture_network_response(self, response):
        """Capture network responses"""
        try:
            # Update request data with response info
            for req in self.network_requests:
                if req['url'] == response.url:
                    req['status_code'] = response.status
                    req['response_headers'] = dict(response.headers)
                    break
        except:
            pass
    
    def _is_api_endpoint(self, url: str) -> bool:
        """Determine if URL looks like an API endpoint"""
        api_indicators = [
            '/api/', '/rest/', '/v1/', '/v2/', '/v3/',
            'json', 'xml', 'graphql',
            '/users', '/products', '/auth', '/data'
        ]
        
        url_lower = url.lower()
        return any(indicator in url_lower for indicator in api_indicators)
    
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def _calculate_coverage_score(self) -> float:
        """Calculate test coverage score based on discovered elements"""
        total_elements = (
            len(self.discovered_forms) +
            len(self.discovered_buttons) +
            len(self.discovered_links) +
            len(self.discovered_endpoints) +
            len(self.discovered_images)
        )
        
        # Base score on element discovery
        if total_elements == 0:
            return 0.0
        elif total_elements < 5:
            return 30.0
        elif total_elements < 10:
            return 60.0
        elif total_elements < 20:
            return 80.0
        else:
            return 95.0
    
    async def _analyze_technologies(self, url: str) -> None:
        """Analyze website technologies and frameworks"""
        try:
            response = requests.get(url, timeout=10)
            content = response.text.lower()
            
            # Framework detection
            frameworks = {
                'react': ['react', 'jsx'],
                'angular': ['angular', 'ng-'],
                'vue': ['vue.js', 'vue'],
                'jquery': ['jquery', '$'],
                'bootstrap': ['bootstrap'],
                'tailwind': ['tailwind']
            }
            
            for framework, indicators in frameworks.items():
                if any(indicator in content for indicator in indicators):
                    self.frameworks.add(framework)
                    
        except:
            pass
    
    async def _security_analysis(self, url: str) -> None:
        """Analyze security headers and practices"""
        try:
            response = requests.get(url, timeout=10)
            
            security_headers = [
                'strict-transport-security',
                'content-security-policy',
                'x-frame-options',
                'x-content-type-options',
                'x-xss-protection'
            ]
            
            for header in security_headers:
                if header in response.headers:
                    self.security_headers[header] = response.headers[header]
                    
        except:
            pass
    
    async def _analyze_page_performance(self, page) -> None:
        """Analyze page performance metrics"""
        try:
            # Get performance metrics
            metrics = await page.evaluate("""
                () => {
                    const navigation = performance.getEntriesByType('navigation')[0];
                    return {
                        loadTime: navigation.loadEventEnd - navigation.fetchStart,
                        domContentLoaded: navigation.domContentLoadedEventEnd - navigation.fetchStart,
                        ttfb: navigation.responseStart - navigation.fetchStart
                    };
                }
            """)
            
            if metrics['loadTime'] > 3000:
                self.performance_issues.append("Slow page load time")
            if metrics['ttfb'] > 800:
                self.performance_issues.append("Slow Time to First Byte")
                
        except:
            pass
    
    async def _crawl_linked_pages(self, page, base_url: str) -> None:
        """Crawl linked pages for comprehensive analysis"""
        if len(self.visited_urls) >= self.max_pages:
            return
            
        try:
            links = await page.query_selector_all('a[href]')
            
            for link in links[:5]:  # Limit to prevent excessive crawling
                if len(self.visited_urls) >= self.max_pages:
                    break
                    
                href = await link.get_attribute('href')
                if href:
                    full_url = urljoin(base_url, href)
                    
                    # Only crawl same-domain links
                    if urlparse(full_url).netloc == urlparse(base_url).netloc:
                        if full_url not in self.visited_urls:
                            self.visited_urls.add(full_url)
                            
                            try:
                                await page.goto(full_url, wait_until="networkidle", timeout=10000)
                                await self._discover_elements(page)
                            except:
                                continue
                                
        except:
            pass
    
    # Additional helper methods for soup-based analysis
    async def _analyze_link(self, link) -> Optional[Dict]:
        """Analyze link element with Playwright"""
        try:
            href = await link.get_attribute('href')
            text = await link.inner_text()
            
            return {
                'href': href,
                'text': text.strip(),
                'selector': f'a[href="{href}"]'
            }
        except:
            return None
    
    def _analyze_link_soup(self, link, base_url: str) -> Optional[Dict]:
        """Analyze link element with BeautifulSoup"""
        try:
            href = link.get('href')
            text = link.get_text(strip=True)
            
            if href:
                href = urljoin(base_url, href)
            
            return {
                'href': href,
                'text': text,
                'selector': f'a[href="{href}"]'
            }
        except:
            return None
    
    async def _analyze_input(self, input_elem) -> Optional[Dict]:
        """Analyze input element with Playwright"""
        try:
            input_type = await input_elem.get_attribute('type')
            input_name = await input_elem.get_attribute('name')
            input_id = await input_elem.get_attribute('id')
            
            return {
                'type': input_type,
                'name': input_name,
                'id': input_id,
                'selector': f'#{input_id}' if input_id else f'input[name="{input_name}"]'
            }
        except:
            return None
    
    async def _analyze_image(self, img) -> Optional[Dict]:
        """Analyze image element with Playwright"""
        try:
            src = await img.get_attribute('src')
            alt = await img.get_attribute('alt')
            
            return {
                'src': src,
                'alt': alt,
                'selector': f'img[src="{src}"]'
            }
        except:
            return None
    
    def _analyze_image_soup(self, img, base_url: str) -> Optional[Dict]:
        """Analyze image element with BeautifulSoup"""
        try:
            src = img.get('src')
            alt = img.get('alt')
            
            if src:
                src = urljoin(base_url, src)
            
            return {
                'src': src,
                'alt': alt,
                'selector': f'img[src="{src}"]'
            }
        except:
            return None
