import uuid
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Set
import asyncio

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not available, falling back to requests+BeautifulSoup")

from models.schemas import TestCase

class WebsiteAnalyzer:
    """Service for analyzing websites and generating comprehensive test cases"""
    
    def __init__(self):
        self.visited_urls: Set[str] = set()
        self.max_pages = 10  # Limit to prevent excessive crawling
    
    async def analyze_website(self, url: str) -> List[TestCase]:
        """Analyze website and generate comprehensive test cases with debug logs"""
        print(f"[DEBUG] Starting website analysis for: {url}")
        # Validate URL
        if not self._is_valid_url(url):
            print(f"[DEBUG] Invalid URL: {url}")
            raise ValueError("Invalid URL provided")
        print(f"[DEBUG] Crawling website: {url}")
        site_data = await self._crawl_website(url)
        print(f"[DEBUG] Website crawl complete. Pages found: {len(site_data.get('pages', []))}")
        test_cases = self._generate_comprehensive_test_cases(site_data, url)
        print(f"[DEBUG] Generated {len(test_cases)} test cases from website analysis.")
        return test_cases
    
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    async def _crawl_website(self, base_url: str) -> dict:
        """Crawl website to gather structure and elements"""
        site_data = {
            'base_url': base_url,
            'pages': [],
            'forms': [],
            'links': [],
            'images': [],
            'interactive_elements': [],
            'navigation': [],
            'meta_info': {}
        }
        
        if PLAYWRIGHT_AVAILABLE:
            try:
                async with async_playwright() as p:
                    browser = await p.chromium.launch(headless=True)
                    page = await browser.new_page()
                    
                    # Navigate to main page
                    await page.goto(base_url, wait_until='networkidle')
                    
                    # Analyze main page
                    main_page_data = await self._analyze_page(page, base_url)
                    site_data['pages'].append(main_page_data)
                    site_data['meta_info'] = main_page_data['meta']
                    
                    # Find and analyze additional pages (limited)
                    links = await page.query_selector_all('a[href]')
                    internal_links = []
                    
                    for link in links[:self.max_pages]:
                        href = await link.get_attribute('href')
                        if href:
                            full_url = urljoin(base_url, href)
                            if self._is_internal_link(full_url, base_url) and full_url not in self.visited_urls:
                                internal_links.append(full_url)
                                self.visited_urls.add(full_url)
                    
                    # Analyze internal pages
                    for link_url in internal_links[:5]:  # Limit to 5 additional pages
                        try:
                            await page.goto(link_url, wait_until='networkidle')
                            page_data = await self._analyze_page(page, link_url)
                            site_data['pages'].append(page_data)
                            await asyncio.sleep(1)  # Be respectful
                        except:
                            continue
                    
                    await browser.close()
                    
            except Exception as e:
                print(f"Playwright failed, falling back to simple crawl: {e}")
                site_data = await self._simple_crawl(base_url)
        else:
            # Fallback to simple requests-based analysis
            site_data = await self._simple_crawl(base_url)
        
        return site_data
    
    async def _analyze_page(self, page, url: str) -> dict:
        """Analyze a single page using Playwright"""
        page_data = {
            'url': url,
            'title': await page.title(),
            'forms': [],
            'links': [],
            'buttons': [],
            'inputs': [],
            'images': [],
            'meta': {}
        }
        
        # Analyze forms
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
                    'required': await input_elem.get_attribute('required') is not None
                }
                form_data['inputs'].append(input_data)
            
            page_data['forms'].append(form_data)
        
        # Analyze links
        links = await page.query_selector_all('a[href]')
        for link in links:
            href = await link.get_attribute('href')
            text = await link.text_content()
            if href:
                page_data['links'].append({
                    'href': href,
                    'text': text or '',
                    'external': not self._is_internal_link(urljoin(url, href), url)
                })
        
        # Analyze interactive elements
        buttons = await page.query_selector_all('button, input[type="button"], input[type="submit"]')
        for button in buttons:
            text = await button.text_content()
            button_type = await button.get_attribute('type')
            page_data['buttons'].append({
                'text': text or '',
                'type': button_type or 'button'
            })
        
        return page_data
    
    async def _simple_crawl(self, url: str) -> dict:
        """Fallback simple crawling using requests"""
        site_data = {
            'base_url': url,
            'pages': [],
            'forms': [],
            'links': [],
            'images': [],
            'interactive_elements': [],
            'navigation': [],
            'meta_info': {}
        }
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            page_data = {
                'url': url,
                'title': soup.title.string if soup.title else 'Unknown',
                'forms': [],
                'links': [],
                'buttons': [],
                'inputs': []
            }
            
            # Analyze forms
            for form in soup.find_all('form'):
                form_data = {
                    'action': form.get('action', ''),
                    'method': form.get('method', 'GET'),
                    'inputs': []
                }
                
                for input_elem in form.find_all(['input', 'select', 'textarea']):
                    form_data['inputs'].append({
                        'type': input_elem.get('type', 'text'),
                        'name': input_elem.get('name', ''),
                        'required': input_elem.has_attr('required')
                    })
                
                page_data['forms'].append(form_data)
            
            # Analyze links
            for link in soup.find_all('a', href=True):
                page_data['links'].append({
                    'href': link['href'],
                    'text': link.get_text().strip(),
                    'external': not self._is_internal_link(urljoin(url, link['href']), url)
                })
            
            site_data['pages'].append(page_data)
            
        except Exception as e:
            # Create minimal site data for testing
            site_data['pages'].append({
                'url': url,
                'title': 'Website Analysis',
                'forms': [{'action': '', 'method': 'GET', 'inputs': []}],
                'links': [{'href': url, 'text': 'Home', 'external': False}],
                'buttons': [],
                'inputs': []
            })
        
        return site_data
    
    def _is_internal_link(self, link_url: str, base_url: str) -> bool:
        """Check if link is internal to the website"""
        try:
            link_domain = urlparse(link_url).netloc
            base_domain = urlparse(base_url).netloc
            return link_domain == base_domain or link_domain == ''
        except:
            return False
    
    def _generate_comprehensive_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate meaningful, high-level test cases based on website analysis"""
        print(f"[DEBUG] Generating meaningful test cases focused on user journeys and core functionality...")
        
        test_cases = []
        
        # Detect website type for targeted test generation
        website_type = self._detect_website_type(site_data)
        print(f"[DEBUG] Detected website type: {website_type}")
        
        # Generate high-level meaningful test cases based on website type
        if website_type == 'fintech':
            test_cases.extend(self._generate_fintech_test_cases(site_data, base_url))
        elif website_type == 'ecommerce':
            test_cases.extend(self._generate_ecommerce_test_cases(site_data, base_url))
        else:
            test_cases.extend(self._generate_generic_meaningful_test_cases(site_data, base_url))
        
        # Add essential edge and UI test cases (focused, not auto-generated)
        test_cases.extend(self._generate_essential_edge_cases(site_data))
        test_cases.extend(self._generate_essential_ui_cases(site_data))
        
        print(f"[DEBUG] Generated {len(test_cases)} meaningful test cases")
        return test_cases
    
    def _detect_website_type(self, site_data: dict) -> str:
        """Detect website type based on content analysis"""
        all_text = ""
        for page in site_data.get('pages', []):
            all_text += page.get('text', '').lower()
        
        # Financial/Fintech keywords
        fintech_keywords = ['payment', 'wallet', 'transfer', 'bill', 'recharge', 'transaction', 'balance', 'bank', 'loan', 'credit', 'debit', 'paytm', 'pay']
        fintech_score = sum(1 for keyword in fintech_keywords if keyword in all_text)
        
        # E-commerce keywords
        ecommerce_keywords = ['cart', 'checkout', 'product', 'buy', 'shop', 'order', 'price', 'purchase', 'delivery', 'shipping']
        ecommerce_score = sum(1 for keyword in ecommerce_keywords if keyword in all_text)
        
        if fintech_score >= 3:
            return 'fintech'
        elif ecommerce_score >= 3:
            return 'ecommerce'
        else:
            return 'generic'
    
    def _generate_fintech_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate meaningful fintech-specific test cases"""
        test_cases = []
        
        # High Priority - Core Payment Journey
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Complete Payment Journey",
            description="End-to-end payment flow from login to transaction completion",
            steps=[
                "Navigate to the homepage",
                "Login with valid credentials",
                "Navigate to payment/wallet section",
                "Add money to wallet or select payment method",
                "Complete a bill payment or money transfer",
                "Verify transaction success and updated balance"
            ],
            expectedResult="User should be able to complete payment journey successfully",
            category='functional',
            priority='High'
        ))
        
        # High Priority - Bill Payment Services
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Bill Payment Services Integration",
            description="Test various bill payment services like electricity, gas, mobile recharge",
            steps=[
                "Navigate to bill payment section",
                "Test electricity bill payment with valid details",
                "Test mobile recharge functionality",
                "Test gas cylinder booking if available",
                "Verify all payments are processed correctly"
            ],
            expectedResult="All bill payment services should work correctly",
            category='functional',
            priority='High'
        ))
        
        # Medium Priority - Account Management
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="User Account Management",
            description="Test user profile and account management features",
            steps=[
                "Login to user account",
                "Access profile/account settings",
                "Update personal information",
                "Change password or security settings",
                "View transaction history"
            ],
            expectedResult="User should be able to manage account settings successfully",
            category='ui',
            priority='Medium'
        ))
        
        # Medium Priority - Transaction History
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Transaction History and Statements",
            description="Verify transaction tracking and statement features",
            steps=[
                "Login to account",
                "Navigate to transaction history",
                "Filter transactions by date and type",
                "Download or view statements",
                "Verify transaction details accuracy"
            ],
            expectedResult="Transaction history should be accurate and accessible",
            category='functional',
            priority='Medium'
        ))
        
        # Basic Priority - Authentication
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="User Authentication",
            description="Test login and authentication functionality",
            steps=[
                "Navigate to login page",
                "Enter valid credentials",
                "Complete any additional authentication steps",
                "Verify successful login and dashboard access"
            ],
            expectedResult="Users should be able to login successfully",
            category='functional',
            priority='Basic'
        ))
        
        # Basic Priority - Navigation
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Core Navigation and Menu",
            description="Test main navigation and menu functionality",
            steps=[
                "Load homepage",
                "Test main navigation menu items",
                "Navigate between key sections",
                "Test breadcrumb navigation if available",
                "Verify all major sections are accessible"
            ],
            expectedResult="Navigation should be intuitive and functional",
            category='ui',
            priority='Basic'
        ))
        
        return test_cases
    
    def _generate_ecommerce_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate meaningful ecommerce-specific test cases"""
        test_cases = []
        
        # High Priority - Purchase Journey
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Complete Purchase Journey",
            description="End-to-end shopping experience from product search to order completion",
            steps=[
                "Search for a product",
                "View product details and reviews",
                "Add product to cart",
                "Proceed through checkout process",
                "Complete payment and verify order confirmation"
            ],
            expectedResult="User should be able to complete purchase successfully",
            category='functional',
            priority='High'
        ))
        
        # Medium Priority - Product Catalog
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Product Catalog and Search",
            description="Test product browsing and search functionality",
            steps=[
                "Browse product categories",
                "Use search functionality",
                "Apply filters and sorting",
                "View product details",
                "Compare products if available"
            ],
            expectedResult="Product catalog should be easy to browse and search",
            category='functional',
            priority='Medium'
        ))
        
        # Medium Priority - Shopping Cart
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Shopping Cart Management",
            description="Test cart operations and management",
            steps=[
                "Add multiple items to cart",
                "Modify quantities in cart",
                "Remove items from cart",
                "Save cart for later if available",
                "Apply discount codes if available"
            ],
            expectedResult="Shopping cart should work smoothly with all operations",
            category='functional',
            priority='Medium'
        ))
        
        # Basic Priority - Account Creation
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="User Account Registration",
            description="Test user registration and account creation",
            steps=[
                "Navigate to registration page",
                "Fill out registration form",
                "Verify email confirmation process",
                "Complete profile setup",
                "Login with new account"
            ],
            expectedResult="New users should be able to create accounts successfully",
            category='functional',
            priority='Basic'
        ))
        
        return test_cases
    
    def _generate_generic_meaningful_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate meaningful test cases for generic websites"""
        test_cases = []
        
        # High Priority - Core Functionality
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Core Website Functionality",
            description="Test main features and user workflows",
            steps=[
                "Navigate to homepage",
                "Test main navigation and menu",
                "Access key sections and features",
                "Test any forms or interactive elements",
                "Verify content loads correctly"
            ],
            expectedResult="Core website functionality should work without issues",
            category='functional',
            priority='High'
        ))
        
        # Medium Priority - User Experience
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="User Experience and Interaction",
            description="Test overall user experience and interactions",
            steps=[
                "Test page loading and performance",
                "Verify responsive design on different screen sizes",
                "Test any search or filter functionality",
                "Test contact forms or user input",
                "Verify error handling and feedback"
            ],
            expectedResult="User experience should be smooth and intuitive",
            category='ui',
            priority='Medium'
        ))
        
        # Basic Priority - Basic Navigation
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Basic Navigation and Accessibility",
            description="Test basic navigation and page accessibility",
            steps=[
                "Load homepage and verify content",
                "Test main navigation links",
                "Verify page titles and meta information",
                "Test keyboard navigation",
                "Verify images and media load correctly"
            ],
            expectedResult="Basic navigation should be functional and accessible",
            category='ui',
            priority='Basic'
        ))
        
        return test_cases
    
    def _generate_essential_edge_cases(self, site_data: dict) -> List[TestCase]:
        """Generate essential edge cases without auto-generated noise"""
        test_cases = []
        
        # Medium Priority - Error Handling
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Error Handling and Validation",
            description="Test how the website handles errors and invalid inputs",
            steps=[
                "Submit forms with empty required fields",
                "Enter invalid data in input fields",
                "Test navigation to non-existent pages",
                "Test behavior with disabled JavaScript",
                "Verify appropriate error messages are shown"
            ],
            expectedResult="Website should handle errors gracefully with clear messaging",
            category='edge',
            priority='Medium'
        ))
        
        # Basic Priority - Browser Compatibility
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Basic Browser Compatibility",
            description="Test website functionality across different browsers",
            steps=[
                "Test core functionality in Chrome",
                "Test core functionality in Firefox",
                "Test core functionality in Safari/Edge",
                "Verify layout consistency",
                "Test JavaScript functionality"
            ],
            expectedResult="Website should work consistently across major browsers",
            category='edge',
            priority='Basic'
        ))
        
        return test_cases
    
    def _generate_essential_ui_cases(self, site_data: dict) -> List[TestCase]:
        """Generate essential UI test cases without auto-generated noise"""
        test_cases = []
        
        # Medium Priority - Responsive Design
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Responsive Design and Mobile Experience",
            description="Test website responsiveness and mobile experience",
            steps=[
                "Test layout on mobile devices (320px-768px)",
                "Test layout on tablets (768px-1024px)",
                "Test layout on desktop (1024px+)",
                "Verify touch interactions on mobile",
                "Test orientation changes"
            ],
            expectedResult="Website should be fully responsive and mobile-friendly",
            category='ui',
            priority='Medium'
        ))
        
        # Basic Priority - Visual Elements
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Visual Elements and Layout",
            description="Test visual presentation and layout consistency",
            steps=[
                "Verify page layout and design consistency",
                "Test image loading and display",
                "Verify color scheme and typography",
                "Test interactive element styles",
                "Verify accessibility features"
            ],
            expectedResult="Visual elements should be consistent and accessible",
            category='ui',
            priority='Basic'
        ))
        
        return test_cases
            for i, img in enumerate(page.get('images', [])[:10]):
                test_cases.append(TestCase(
                    id=str(uuid.uuid4()),
                    title=f"Image Load Test {i+1}",
                    description="Verify image loads correctly",
                    steps=[
                        f"Navigate to {page['url']}",
                        f"Check image {i+1} is visible and loads without error"
                    ],
                    expectedResult="Image should load and display correctly",
                    category='ui'
                ))
        # Add more edge and negative test cases
        for i in range(20):
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"Negative Test Case {i+1}",
                description="Verify system handles invalid/edge input gracefully",
                steps=[
                    "Enter invalid data in form fields",
                    "Submit the form",
                    "Verify error messages are shown and no crash occurs"
                ],
                expectedResult="System should show validation errors and remain stable",
                category='edge'
            ))
        # Ensure at least 100 test cases
        while len(test_cases) < 100:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"Auto-Generated Test Case {len(test_cases)+1}",
                description="Automatically generated test case for coverage",
                steps=[
                    "Navigate to random page",
                    "Perform random action",
                    "Verify expected behavior"
                ],
                expectedResult="Expected behavior should occur",
                category='functional'
            ))
        print(f"[DEBUG] Total test cases generated: {len(test_cases)}")
        return test_cases
    
    def _generate_functional_tests(self, site_data: dict) -> List[TestCase]:
        """Generate functional test cases"""
        test_cases = []
        
        # Basic page load test
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Page Load Functionality",
            description="Verify that the main page loads successfully",
            steps=[
                f"Navigate to {site_data['base_url']}",
                "Wait for page to fully load",
                "Verify page content is displayed"
            ],
            expectedResult="Page should load without errors and display expected content",
            category='functional'
        ))
        
        # Link functionality tests
        for page in site_data['pages']:
            for link in page.get('links', [])[:3]:  # Limit to first 3 links
                if not link.get('external', False):
                    test_cases.append(TestCase(
                        id=str(uuid.uuid4()),
                        title=f"Link Navigation: {link.get('text', 'Unknown')[:30]}",
                        description=f"Verify navigation to {link.get('href', '')}",
                        steps=[
                            f"Navigate to {page['url']}",
                            f"Click on link '{link.get('text', '')}'",
                            "Verify successful navigation"
                        ],
                        expectedResult="Should navigate to the target page successfully",
                        category='functional'
                    ))
        
        return test_cases
    
    def _generate_ui_tests(self, site_data: dict) -> List[TestCase]:
        """Generate UI test cases"""
        test_cases = []
        
        # Responsive design test
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Responsive Design Test",
            description="Verify website displays correctly on different screen sizes",
            steps=[
                f"Navigate to {site_data['base_url']}",
                "Resize browser to mobile viewport (375x667)",
                "Verify layout adapts correctly",
                "Resize to tablet viewport (768x1024)",
                "Verify layout adapts correctly",
                "Resize to desktop viewport (1920x1080)",
                "Verify layout displays properly"
            ],
            expectedResult="Website should display correctly across all viewport sizes",
            category='ui'
        ))
        
        # Visual elements test
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Visual Elements Display",
            description="Verify all visual elements are displayed correctly",
            steps=[
                f"Navigate to {site_data['base_url']}",
                "Check that all images load properly",
                "Verify text is readable and properly formatted",
                "Check color scheme and styling"
            ],
            expectedResult="All visual elements should display correctly without visual bugs",
            category='ui'
        ))
        
        return test_cases
    
    def _generate_edge_tests(self, site_data: dict) -> List[TestCase]:
        """Generate edge test cases"""
        test_cases = []
        
        # Network failure test
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Network Failure Handling",
            description="Verify behavior during network issues",
            steps=[
                "Disconnect internet connection",
                f"Attempt to navigate to {site_data['base_url']}",
                "Observe error handling",
                "Reconnect internet",
                "Retry navigation"
            ],
            expectedResult="Should display appropriate error message and recover gracefully",
            category='edge'
        ))
        
        # Browser compatibility test
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Cross-Browser Compatibility",
            description="Verify website works across different browsers",
            steps=[
                f"Open {site_data['base_url']} in Chrome",
                "Test basic functionality",
                f"Open {site_data['base_url']} in Firefox",
                "Test basic functionality",
                f"Open {site_data['base_url']} in Safari",
                "Test basic functionality"
            ],
            expectedResult="Website should function correctly in all major browsers",
            category='edge'
        ))
        
        return test_cases
    
    def _generate_navigation_tests(self, site_data: dict) -> List[TestCase]:
        """Generate navigation test cases"""
        test_cases = []
        
        if len(site_data['pages']) > 1:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title="Site Navigation Flow",
                description="Verify user can navigate through the website",
                steps=[
                    f"Start at {site_data['base_url']}",
                    "Navigate through available pages",
                    "Use browser back button",
                    "Verify navigation history works"
                ],
                expectedResult="User should be able to navigate seamlessly through the site",
                category='functional'
            ))
        
        return test_cases
    
    def _generate_form_tests(self, site_data: dict) -> List[TestCase]:
        """Generate form test cases"""
        test_cases = []
        
        for page in site_data['pages']:
            for i, form in enumerate(page.get('forms', [])):
                if form.get('inputs'):
                    # Valid form submission test
                    test_cases.append(TestCase(
                        id=str(uuid.uuid4()),
                        title=f"Form Submission Test {i+1}",
                        description="Verify form can be submitted with valid data",
                        steps=[
                            f"Navigate to {page['url']}",
                            "Fill form with valid data",
                            "Submit the form",
                            "Verify successful submission"
                        ],
                        expectedResult="Form should submit successfully with valid data",
                        category='functional'
                    ))
                    
                    # Invalid form submission test
                    test_cases.append(TestCase(
                        id=str(uuid.uuid4()),
                        title=f"Form Validation Test {i+1}",
                        description="Verify form validation with invalid data",
                        steps=[
                            f"Navigate to {page['url']}",
                            "Fill form with invalid data",
                            "Attempt to submit the form",
                            "Verify validation error messages"
                        ],
                        expectedResult="Form should display appropriate validation errors",
                        category='edge'
                    ))
        
        return test_cases
