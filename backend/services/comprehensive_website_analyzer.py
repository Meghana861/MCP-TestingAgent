import uuid
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Set, Dict, Any
import asyncio
import re

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not available, falling back to requests+BeautifulSoup")

from models.schemas import TestCase

class ComprehensiveWebsiteAnalyzer:
    """Service for comprehensive website analysis with maximum test case generation"""
    
    def __init__(self):
        self.visited_urls: Set[str] = set()
        self.max_pages = 20  # Increased for comprehensive analysis
        self.discovered_endpoints: List[Dict] = []
        self.discovered_forms: List[Dict] = []
        self.discovered_buttons: List[Dict] = []
        self.discovered_links: List[Dict] = []
        self.discovered_inputs: List[Dict] = []
        self.discovered_images: List[Dict] = []
    
    async def analyze_website(self, url: str) -> List[TestCase]:
        """Comprehensive website analysis generating maximum test cases"""
        print(f"[DEBUG] Starting COMPREHENSIVE website analysis for: {url}")
        
        # Validate URL
        if not self._is_valid_url(url):
            print(f"[DEBUG] Invalid URL: {url}")
            raise ValueError("Invalid URL provided")
        
        print(f"[DEBUG] Comprehensive crawling: {url}")
        site_data = await self._comprehensive_crawl(url)
        print(f"[DEBUG] Comprehensive crawl complete.")
        print(f"[DEBUG] - Pages analyzed: {len(site_data.get('pages', []))}")
        print(f"[DEBUG] - Links discovered: {len(self.discovered_links)}")
        print(f"[DEBUG] - Forms discovered: {len(self.discovered_forms)}")
        print(f"[DEBUG] - Buttons discovered: {len(self.discovered_buttons)}")
        print(f"[DEBUG] - Inputs discovered: {len(self.discovered_inputs)}")
        print(f"[DEBUG] - Images discovered: {len(self.discovered_images)}")
        
        print(f"[DEBUG] Generating MAXIMUM comprehensive test cases...")
        test_cases = self._generate_comprehensive_test_suite(site_data, url)
        print(f"[DEBUG] Generated {len(test_cases)} comprehensive test cases with full coverage.")
        return test_cases
    
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    async def _comprehensive_crawl(self, base_url: str) -> dict:
        """Comprehensive crawl to discover all possible elements and endpoints"""
        site_data = {
            'base_url': base_url,
            'pages': [],
            'all_links': [],
            'all_forms': [],
            'all_buttons': [],
            'all_inputs': [],
            'all_images': [],
            'meta_info': {},
            'endpoints': [],
            'services': []
        }
        
        if PLAYWRIGHT_AVAILABLE:
            try:
                async with async_playwright() as p:
                    browser = await p.chromium.launch(headless=True)
                    page = await browser.new_page()
                    
                    # Analyze main page comprehensively
                    await page.goto(base_url, wait_until='networkidle')
                    main_page_data = await self._analyze_page_comprehensive(page, base_url)
                    site_data['pages'].append(main_page_data)
                    site_data['meta_info'] = main_page_data.get('meta', {})
                    
                    # Discover all internal links for comprehensive testing
                    links = await page.query_selector_all('a[href]')
                    internal_links = []
                    
                    for link in links:
                        href = await link.get_attribute('href')
                        text = await link.inner_text()
                        if href:
                            full_url = urljoin(base_url, href)
                            if self._is_internal_link(full_url, base_url):
                                link_data = {
                                    'text': text.strip(),
                                    'url': full_url,
                                    'href': href
                                }
                                self.discovered_links.append(link_data)
                                if full_url not in self.visited_urls:
                                    internal_links.append(full_url)
                                    self.visited_urls.add(full_url)
                    
                    # Analyze additional pages for comprehensive coverage
                    for link_url in internal_links[:self.max_pages]:
                        try:
                            await page.goto(link_url, wait_until='networkidle')
                            page_data = await self._analyze_page_comprehensive(page, link_url)
                            site_data['pages'].append(page_data)
                            await asyncio.sleep(0.5)  # Be respectful
                        except Exception as e:
                            print(f"[DEBUG] Could not analyze {link_url}: {e}")
                            continue
                    
                    await browser.close()
                    
            except Exception as e:
                print(f"[DEBUG] Playwright failed, using fallback: {e}")
                site_data = await self._fallback_crawl(base_url)
        else:
            site_data = await self._fallback_crawl(base_url)
        
        # Store discovered elements in site_data
        site_data['all_links'] = self.discovered_links
        site_data['all_forms'] = self.discovered_forms
        site_data['all_buttons'] = self.discovered_buttons
        site_data['all_inputs'] = self.discovered_inputs
        site_data['all_images'] = self.discovered_images
        
        return site_data
    
    async def _analyze_page_comprehensive(self, page, url: str) -> dict:
        """Comprehensive analysis of individual page"""
        page_data = {
            'url': url,
            'title': await page.title(),
            'text': await page.inner_text('body'),
            'meta': {},
            'forms': [],
            'links': [],
            'buttons': [],
            'inputs': [],
            'images': []
        }
        
        # Discover forms
        forms = await page.query_selector_all('form')
        for form in forms:
            form_data = {
                'action': await form.get_attribute('action'),
                'method': await form.get_attribute('method') or 'GET',
                'page_url': url
            }
            self.discovered_forms.append(form_data)
            page_data['forms'].append(form_data)
        
        # Discover buttons
        buttons = await page.query_selector_all('button, input[type="button"], input[type="submit"]')
        for button in buttons:
            button_text = await button.inner_text() or await button.get_attribute('value') or 'Button'
            button_data = {
                'text': button_text.strip(),
                'type': await button.get_attribute('type'),
                'page_url': url
            }
            self.discovered_buttons.append(button_data)
            page_data['buttons'].append(button_data)
        
        # Discover inputs
        inputs = await page.query_selector_all('input, textarea, select')
        for input_elem in inputs:
            input_data = {
                'type': await input_elem.get_attribute('type') or 'text',
                'name': await input_elem.get_attribute('name'),
                'placeholder': await input_elem.get_attribute('placeholder'),
                'page_url': url
            }
            self.discovered_inputs.append(input_data)
            page_data['inputs'].append(input_data)
        
        # Discover images
        images = await page.query_selector_all('img')
        for img in images:
            img_data = {
                'src': await img.get_attribute('src'),
                'alt': await img.get_attribute('alt'),
                'page_url': url
            }
            self.discovered_images.append(img_data)
            page_data['images'].append(img_data)
        
        return page_data
    
    async def _fallback_crawl(self, base_url: str) -> dict:
        """Fallback crawling using requests+BeautifulSoup"""
        site_data = {
            'base_url': base_url,
            'pages': [],
            'meta_info': {}
        }
        
        try:
            response = requests.get(base_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Basic page analysis
            page_data = {
                'url': base_url,
                'title': soup.title.string if soup.title else '',
                'text': soup.get_text(),
                'meta': {}
            }
            site_data['pages'].append(page_data)
            
            # Discover links using BeautifulSoup
            for link in soup.find_all('a', href=True):
                link_data = {
                    'text': link.get_text().strip(),
                    'url': urljoin(base_url, link['href']),
                    'href': link['href']
                }
                self.discovered_links.append(link_data)
            
            # Discover forms
            for form in soup.find_all('form'):
                form_data = {
                    'action': form.get('action'),
                    'method': form.get('method', 'GET'),
                    'page_url': base_url
                }
                self.discovered_forms.append(form_data)
            
            # Discover buttons
            for button in soup.find_all(['button', 'input']):
                if button.name == 'input' and button.get('type') not in ['button', 'submit']:
                    continue
                button_data = {
                    'text': button.get_text() or button.get('value', 'Button'),
                    'type': button.get('type'),
                    'page_url': base_url
                }
                self.discovered_buttons.append(button_data)
            
        except Exception as e:
            print(f"[DEBUG] Fallback crawl failed: {e}")
        
        return site_data
    
    def _is_internal_link(self, url: str, base_url: str) -> bool:
        """Check if URL is internal to the website"""
        try:
            base_domain = urlparse(base_url).netloc
            url_domain = urlparse(url).netloc
            return url_domain == base_domain or url_domain == ''
        except:
            return False
    
    def _generate_comprehensive_test_suite(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate comprehensive test suite with maximum coverage"""
        test_cases = []
        
        # Detect website type for targeted testing
        website_type = self._detect_website_type(site_data)
        print(f"[DEBUG] Detected website type: {website_type}")
        
        # 1. HIGH PRIORITY - Core Functionality Tests
        test_cases.extend(self._generate_core_functionality_tests(site_data, base_url, website_type))
        
        # 2. HIGH PRIORITY - Specific Service/Endpoint Tests
        test_cases.extend(self._generate_service_specific_tests(site_data, base_url, website_type))
        
        # 3. MEDIUM PRIORITY - UI and Navigation Tests  
        test_cases.extend(self._generate_comprehensive_ui_tests(site_data, base_url))
        
        # 4. MEDIUM PRIORITY - Form and Input Tests
        test_cases.extend(self._generate_comprehensive_form_tests(site_data, base_url))
        
        # 5. MEDIUM PRIORITY - Link and Navigation Tests
        test_cases.extend(self._generate_comprehensive_link_tests(site_data, base_url))
        
        # 6. BASIC PRIORITY - Button and Interaction Tests
        test_cases.extend(self._generate_comprehensive_button_tests(site_data, base_url))
        
        # 7. BASIC PRIORITY - Image and Media Tests
        test_cases.extend(self._generate_comprehensive_media_tests(site_data, base_url))
        
        # 8. EDGE PRIORITY - Error Handling and Edge Cases
        test_cases.extend(self._generate_comprehensive_edge_tests(site_data, base_url))
        
        # 9. EDGE PRIORITY - Performance and Compatibility Tests
        test_cases.extend(self._generate_performance_tests(site_data, base_url))
        
        # 10. EDGE PRIORITY - Security and Validation Tests
        test_cases.extend(self._generate_security_tests(site_data, base_url))
        
        print(f"[DEBUG] Total comprehensive test cases generated: {len(test_cases)}")
        return test_cases
    
    def _detect_website_type(self, site_data: dict) -> str:
        """Detect website type based on comprehensive content analysis"""
        all_text = ""
        all_links = []
        
        for page in site_data.get('pages', []):
            all_text += page.get('text', '').lower()
        
        for link in site_data.get('all_links', []):
            all_links.append(link.get('text', '').lower())
            all_text += f" {link.get('text', '').lower()}"
        
        # Enhanced detection with more keywords
        fintech_keywords = [
            'payment', 'wallet', 'transfer', 'bill', 'recharge', 'transaction', 'balance', 
            'bank', 'loan', 'credit', 'debit', 'paytm', 'pay', 'money', 'upi', 'netbanking',
            'electricity', 'gas', 'mobile', 'dth', 'insurance', 'mutual fund', 'investment',
            'fastag', 'postpaid', 'prepaid', 'broadband', 'landline', 'water bill'
        ]
        
        ecommerce_keywords = [
            'cart', 'checkout', 'product', 'buy', 'shop', 'order', 'price', 'purchase', 
            'delivery', 'shipping', 'add to cart', 'wishlist', 'category', 'brand',
            'offer', 'discount', 'sale', 'deal', 'electronics', 'fashion', 'home',
            'grocery', 'books', 'mobiles', 'laptops', 'appliances'
        ]
        
        travel_keywords = [
            'flight', 'hotel', 'train', 'bus', 'booking', 'travel', 'ticket', 'trip',
            'holiday', 'vacation', 'check-in', 'departure', 'arrival', 'itinerary'
        ]
        
        fintech_score = sum(1 for keyword in fintech_keywords if keyword in all_text)
        ecommerce_score = sum(1 for keyword in ecommerce_keywords if keyword in all_text)
        travel_score = sum(1 for keyword in travel_keywords if keyword in all_text)
        
        print(f"[DEBUG] Website type scores - Fintech: {fintech_score}, Ecommerce: {ecommerce_score}, Travel: {travel_score}")
        
        if fintech_score >= 5:
            return 'fintech'
        elif ecommerce_score >= 5:
            return 'ecommerce'
        elif travel_score >= 3:
            return 'travel'
        else:
            return 'generic'
    
    def _generate_core_functionality_tests(self, site_data: dict, base_url: str, website_type: str) -> List[TestCase]:
        """Generate HIGH PRIORITY core functionality tests based on actual website content"""
        test_cases = []
        
        # Extract actual page content for specific test generation
        page_titles = []
        actual_links = []
        actual_buttons = []
        actual_forms = []
        
        for page in site_data.get('pages', []):
            if page.get('title'):
                page_titles.append(page['title'])
            actual_links.extend([link.get('text', '') for link in page.get('links', [])])
            actual_buttons.extend([btn.get('text', '') for btn in page.get('buttons', [])])
            actual_forms.extend(page.get('forms', []))
        
        # Get unique, meaningful content
        unique_links = list(set([link for link in actual_links if link and len(link) > 2]))[:10]
        unique_buttons = list(set([btn for btn in actual_buttons if btn and len(btn) > 2]))[:10]
        page_title = page_titles[0] if page_titles else urlparse(base_url).netloc
        
        # Core Website Loading and Basic Functionality with real content
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title=f"[High] Core Website Loading and Accessibility - {page_title}",
            description=f"Test core loading and accessibility of {website_type} website: {page_title}",
            steps=[
                f"Navigate to {base_url}",
                f"Verify page loads with title: '{page_title}'",
                "Check page loads completely within 10 seconds",
                "Verify main navigation is visible and accessible",
                f"Confirm presence of key navigation elements: {', '.join(unique_links[:5])}" if unique_links else "Verify navigation structure",
                "Test basic keyboard navigation (Tab, Enter)",
                "Verify no critical console errors"
            ],
            expectedResult=f"Website should load quickly showing '{page_title}' with all navigation elements accessible",
            category='functional'
        ))
        
        # Test actual content sections found
        if unique_links:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[High] Navigation Content Verification - {len(unique_links)} Real Links",
                description=f"Verify actual navigation links found on {page_title}",
                steps=[
                    f"Navigate to {base_url}",
                    f"Locate and verify link: '{unique_links[0]}'" if len(unique_links) > 0 else "Check navigation",
                    f"Locate and verify link: '{unique_links[1]}'" if len(unique_links) > 1 else "Check additional navigation",
                    f"Locate and verify link: '{unique_links[2]}'" if len(unique_links) > 2 else "Check more navigation",
                    "Test clicking each navigation link",
                    "Verify links lead to valid pages"
                ],
                expectedResult=f"All {len(unique_links)} discovered navigation links should be functional and accessible",
                category='functional'
            ))
        
        # Test actual buttons found
        if unique_buttons:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[High] Interactive Elements - {len(unique_buttons)} Real Buttons",
                description=f"Test actual interactive buttons discovered on {page_title}",
                steps=[
                    f"Navigate to {base_url}",
                    f"Locate button: '{unique_buttons[0]}'" if len(unique_buttons) > 0 else "Find primary button",
                    f"Locate button: '{unique_buttons[1]}'" if len(unique_buttons) > 1 else "Find secondary button",
                    f"Test click functionality of: '{unique_buttons[0]}'" if len(unique_buttons) > 0 else "Test button clicks",
                    "Verify button responses and interactions",
                    "Check for appropriate feedback/navigation"
                ],
                expectedResult=f"All {len(unique_buttons)} discovered buttons should respond correctly to user interactions",
                category='functional'
            ))
        
        # Test actual forms found
        if actual_forms:
            for i, form in enumerate(actual_forms[:3]):  # Test up to 3 forms
                form_name = form.get('action', f'Form {i+1}')
                test_cases.append(TestCase(
                    id=str(uuid.uuid4()),
                    title=f"[High] Real Form Testing - {form_name}",
                    description=f"Test actual form discovered: {form_name}",
                    steps=[
                        f"Navigate to {base_url}",
                        f"Locate form with action: '{form.get('action', 'unknown')}'",
                        f"Verify form method: {form.get('method', 'GET')}",
                        "Test form field accessibility",
                        "Test form validation if present",
                        "Test form submission behavior"
                    ],
                    expectedResult=f"Form '{form_name}' should be functional with proper validation and submission",
                    category='functional'
                ))
        
        return test_cases
        
        # Homepage Core Features
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="[High] Homepage Core Features and Content",
            description="Test essential homepage features and content display",
            steps=[
                f"Load homepage {base_url}",
                "Verify header and footer are displayed",
                "Check main navigation menu items",
                "Verify key content sections are visible",
                "Test search functionality if present",
                "Verify contact information is accessible"
            ],
            expectedResult="Homepage should display all core features correctly",
            category='functional'
        ))
        
        return test_cases
    
    def _generate_service_specific_tests(self, site_data: dict, base_url: str, website_type: str) -> List[TestCase]:
        """Generate HIGH PRIORITY service-specific tests based on website type"""
        test_cases = []
        
        if website_type == 'fintech':
            test_cases.extend(self._generate_fintech_service_tests(site_data, base_url))
        elif website_type == 'ecommerce':
            test_cases.extend(self._generate_ecommerce_service_tests(site_data, base_url))
        elif website_type == 'travel':
            test_cases.extend(self._generate_travel_service_tests(site_data, base_url))
        else:
            test_cases.extend(self._generate_generic_service_tests(site_data, base_url))
        
        return test_cases
    
    def _generate_fintech_service_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate comprehensive fintech service tests including specific endpoints"""
        test_cases = []
        
        # Specific Bill Payment Services (like electricity, gas, etc.)
        bill_services = [
            {'name': 'Electricity Bill', 'endpoint': 'electricity-bill-payment', 'description': 'electricity bill payment functionality'},
            {'name': 'Gas Cylinder', 'endpoint': 'gas-cylinder-booking', 'description': 'gas cylinder booking service'},
            {'name': 'Mobile Recharge', 'endpoint': 'mobile-recharge', 'description': 'mobile recharge functionality'},
            {'name': 'DTH Recharge', 'endpoint': 'dth-recharge', 'description': 'DTH recharge service'},
            {'name': 'Water Bill', 'endpoint': 'water-bill-payment', 'description': 'water bill payment'},
            {'name': 'Internet/Broadband Bill', 'endpoint': 'broadband-bill-payment', 'description': 'internet bill payment'},
            {'name': 'Insurance Premium', 'endpoint': 'insurance-payment', 'description': 'insurance premium payment'},
            {'name': 'Loan EMI', 'endpoint': 'loan-emi-payment', 'description': 'loan EMI payment'},
            {'name': 'Credit Card Bill', 'endpoint': 'credit-card-payment', 'description': 'credit card bill payment'},
            {'name': 'FASTag Recharge', 'endpoint': 'fastag-recharge', 'description': 'FASTag recharge service'}
        ]
        
        for service in bill_services:
            # Check if this service exists in discovered links
            service_found = any(service['name'].lower() in link.get('text', '').lower() 
                              for link in site_data.get('all_links', []))
            
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[High] {service['name']} Payment Service",
                description=f"Test {service['description']} with complete workflow",
                steps=[
                    f"Navigate to {base_url}",
                    f"Look for and click on '{service['name']}' link or navigate to /{service['endpoint']}",
                    "Verify service page loads correctly",
                    "Test form fields and validation",
                    "Enter sample valid data for testing",
                    "Verify payment flow initiation",
                    "Check confirmation and receipt generation"
                ],
                expectedResult=f"{service['name']} service should work correctly with proper validation and confirmation",
                category='functional'
            ))
        
        # Money Transfer Services
        transfer_services = [
            {'name': 'Bank Transfer', 'description': 'bank to bank money transfer'},
            {'name': 'UPI Transfer', 'description': 'UPI money transfer'},
            {'name': 'Wallet Transfer', 'description': 'wallet to wallet transfer'},
            {'name': 'Mobile Transfer', 'description': 'mobile number based transfer'}
        ]
        
        for service in transfer_services:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[High] {service['name']} Service",
                description=f"Test {service['description']} functionality",
                steps=[
                    f"Navigate to money transfer section",
                    f"Select {service['name']} option",
                    "Enter recipient details",
                    "Enter transfer amount",
                    "Verify transfer preview and charges",
                    "Complete authentication steps",
                    "Verify transaction success confirmation"
                ],
                expectedResult=f"{service['name']} should process correctly with proper security",
                category='functional'
            ))
        
        # Financial Service Features
        financial_features = [
            {'name': 'Wallet Balance Check', 'description': 'wallet balance inquiry'},
            {'name': 'Transaction History', 'description': 'transaction history and statements'},
            {'name': 'Add Money to Wallet', 'description': 'wallet recharge functionality'},
            {'name': 'Account Settings', 'description': 'account management and settings'},
            {'name': 'KYC Verification', 'description': 'Know Your Customer verification'},
            {'name': 'Card Management', 'description': 'debit/credit card management'}
        ]
        
        for feature in financial_features:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[Medium] {feature['name']} Feature",
                description=f"Test {feature['description']}",
                steps=[
                    "Login to user account",
                    f"Navigate to {feature['name']} section",
                    "Verify feature functionality",
                    "Test all available options",
                    "Verify data accuracy and security"
                ],
                expectedResult=f"{feature['name']} should work correctly with proper data display",
                category='functional'
            ))
        
        return test_cases
    
    def _generate_ecommerce_service_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate comprehensive ecommerce service tests"""
        test_cases = []
        
        # Product Categories
        categories = [
            'Electronics', 'Fashion', 'Home & Kitchen', 'Books', 'Mobiles', 
            'Laptops', 'Appliances', 'Sports', 'Beauty', 'Grocery'
        ]
        
        for category in categories:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[High] {category} Category Navigation and Browsing",
                description=f"Test {category} category product browsing and filtering",
                steps=[
                    f"Navigate to {category} category",
                    "Verify category page loads with products",
                    "Test product filtering options",
                    "Test sorting functionality",
                    "Verify product images and details",
                    "Test pagination if available"
                ],
                expectedResult=f"{category} category should display products correctly with working filters",
                category='functional'
            ))
        
        # Shopping Flow Tests
        shopping_features = [
            {'name': 'Product Search', 'description': 'product search functionality'},
            {'name': 'Add to Cart', 'description': 'add products to shopping cart'},
            {'name': 'Cart Management', 'description': 'shopping cart operations'},
            {'name': 'Checkout Process', 'description': 'checkout and payment flow'},
            {'name': 'Order Tracking', 'description': 'order status and tracking'},
            {'name': 'Wishlist', 'description': 'wishlist functionality'}
        ]
        
        for feature in shopping_features:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[High] {feature['name']} Functionality",
                description=f"Test {feature['description']}",
                steps=[
                    f"Navigate to relevant section for {feature['name']}",
                    "Test core functionality",
                    "Verify user feedback and notifications",
                    "Test edge cases and validation",
                    "Verify data persistence"
                ],
                expectedResult=f"{feature['name']} should work smoothly with proper validation",
                category='functional'
            ))
        
        return test_cases
    
    def _generate_travel_service_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate comprehensive travel service tests"""
        test_cases = []
        
        travel_services = [
            {'name': 'Flight Booking', 'description': 'flight search and booking'},
            {'name': 'Hotel Booking', 'description': 'hotel search and reservation'},
            {'name': 'Train Booking', 'description': 'train ticket booking'},
            {'name': 'Bus Booking', 'description': 'bus ticket booking'},
            {'name': 'Holiday Packages', 'description': 'holiday package booking'}
        ]
        
        for service in travel_services:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[High] {service['name']} Service",
                description=f"Test {service['description']} functionality",
                steps=[
                    f"Navigate to {service['name']} section",
                    "Enter search criteria (dates, destinations)",
                    "Verify search results display",
                    "Test filtering and sorting options",
                    "Test booking flow initiation",
                    "Verify pricing and availability"
                ],
                expectedResult=f"{service['name']} should provide accurate search results and smooth booking",
                category='functional'
            ))
        
        return test_cases
    
    def _generate_generic_service_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate comprehensive generic service tests"""
        test_cases = []
        
        # Common website features
        common_features = [
            {'name': 'Contact Form', 'description': 'contact form submission'},
            {'name': 'Newsletter Subscription', 'description': 'newsletter signup'},
            {'name': 'User Registration', 'description': 'new user account creation'},
            {'name': 'User Login', 'description': 'user authentication'},
            {'name': 'Search Functionality', 'description': 'site-wide search'},
            {'name': 'Content Management', 'description': 'content display and navigation'}
        ]
        
        for feature in common_features:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[High] {feature['name']} Feature",
                description=f"Test {feature['description']}",
                steps=[
                    f"Navigate to {feature['name']} section",
                    "Test feature functionality",
                    "Verify form validation if applicable",
                    "Test success and error scenarios",
                    "Verify user feedback and confirmations"
                ],
                expectedResult=f"{feature['name']} should work correctly with proper validation",
                category='functional'
            ))
        
        return test_cases
    
    def _generate_comprehensive_ui_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate MEDIUM PRIORITY comprehensive UI tests"""
        test_cases = []
        
        # Responsive Design Tests
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="[Medium] Responsive Design and Mobile Compatibility",
            description="Test website responsiveness across different screen sizes",
            steps=[
                "Load website on desktop resolution (1920x1080)",
                "Test navigation and layout on tablet resolution (768x1024)",
                "Test mobile responsiveness (375x667)",
                "Verify touch interactions work on mobile",
                "Check menu collapses appropriately on smaller screens",
                "Verify content remains readable on all screen sizes"
            ],
            expectedResult="Website should be fully responsive and mobile-friendly",
            category='ui'
        ))
        
        # Navigation and Menu Tests
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="[Medium] Navigation Menu and Site Structure",
            description="Test complete navigation structure and menu functionality",
            steps=[
                "Test main navigation menu items",
                "Verify dropdown menus work correctly",
                "Test breadcrumb navigation if present",
                "Verify footer links functionality",
                "Test site map accessibility",
                "Check navigation consistency across pages"
            ],
            expectedResult="Navigation should be intuitive and fully functional",
            category='ui'
        ))
        
        return test_cases
    
    def _generate_comprehensive_form_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate MEDIUM PRIORITY comprehensive form tests"""
        test_cases = []
        
        discovered_forms = site_data.get('all_forms', [])
        
        if not discovered_forms:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title="[Medium] General Form Functionality Search",
                description="Search for and test any forms on the website",
                steps=[
                    "Scan website for contact forms, registration forms, or input forms",
                    "Test form field validation",
                    "Test required field enforcement",
                    "Test form submission process",
                    "Verify success/error messages"
                ],
                expectedResult="Any forms found should work correctly with proper validation",
                category='functional'
            ))
        
        return test_cases
    
    def _generate_comprehensive_link_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate MEDIUM PRIORITY comprehensive link tests"""
        test_cases = []
        
        discovered_links = site_data.get('all_links', [])
        
        # Test critical service links
        for link in discovered_links[:20]:  # Test top 20 links
            link_text = link.get('text', 'Unknown Link')
            link_url = link.get('url', '#')
            
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[Medium] Link Test: {link_text}",
                description=f"Test link '{link_text}' navigation and functionality",
                steps=[
                    f"Navigate to {base_url}",
                    f"Click on link '{link_text}'",
                    f"Verify navigation to: {link_url}",
                    "Check page loads correctly",
                    "Verify page content is relevant"
                ],
                expectedResult=f"Link '{link_text}' should navigate correctly",
                category='functional'
            ))
        
        return test_cases
    
    def _generate_comprehensive_button_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate BASIC PRIORITY comprehensive button tests"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="[Basic] Button Functionality Testing",
            description="Test all buttons and interactive elements",
            steps=[
                "Identify all buttons on the website",
                "Test button click responsiveness",
                "Verify button functionality",
                "Check accessibility"
            ],
            expectedResult="All buttons should be functional and accessible",
            category='ui'
        ))
        
        return test_cases
    
    def _generate_comprehensive_media_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate BASIC PRIORITY comprehensive media tests"""
        test_cases = []
        
        discovered_images = site_data.get('all_images', [])
        
        if discovered_images:
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"[Basic] Image Loading Test ({len(discovered_images)} images)",
                description=f"Test loading of all {len(discovered_images)} images",
                steps=[
                    "Verify all images load successfully",
                    "Check image alt text for accessibility",
                    "Test image responsiveness"
                ],
                expectedResult="All images should load correctly",
                category='ui'
            ))
        
        return test_cases
    
    def _generate_comprehensive_edge_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate EDGE PRIORITY comprehensive edge case tests"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="[Edge] Error Handling and Edge Cases",
            description="Test website behavior with invalid inputs and error conditions",
            steps=[
                "Test form submission with empty fields",
                "Test invalid input handling",
                "Test 404 error handling",
                "Verify error messages"
            ],
            expectedResult="Website should handle errors gracefully",
            category='edge'
        ))
        
        return test_cases
    
    def _generate_performance_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate EDGE PRIORITY performance tests"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="[Edge] Performance and Speed Testing",
            description="Test website performance and loading speed",
            steps=[
                "Measure page load time",
                "Test performance metrics",
                "Verify loading optimization"
            ],
            expectedResult="Website should load quickly and perform well",
            category='edge'
        ))
        
        return test_cases
    
    def _generate_security_tests(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate EDGE PRIORITY security tests"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="[Edge] Security and Data Protection",
            description="Test basic security measures",
            steps=[
                "Verify HTTPS implementation",
                "Test basic security features",
                "Check data protection measures"
            ],
            expectedResult="Website should implement basic security best practices",
            category='edge'
        ))
        
        return test_cases
