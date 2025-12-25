"""
Improved Comprehensive Website Analyzer
Fixes caching issues and ensures truly dynamic test case generation
"""

import uuid
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import List, Set, Dict, Any
import asyncio
import re
import hashlib
from datetime import datetime

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not available, falling back to requests+BeautifulSoup")

from models.schemas import TestCase

class ImprovedComprehensiveWebsiteAnalyzer:
    """Improved analyzer with proper caching control and dynamic test generation"""
    
    def __init__(self):
        # Reset state for each new analysis to prevent caching issues
        self.reset_state()
        self.max_pages = 15
        self.analysis_sessions = {}  # Track analysis sessions
        
    def reset_state(self):
        """Reset all state to prevent cross-contamination"""
        self.visited_urls: Set[str] = set()
        self.discovered_endpoints: List[Dict] = []
        self.discovered_forms: List[Dict] = []
        self.discovered_buttons: List[Dict] = []
        self.discovered_links: List[Dict] = []
        self.discovered_inputs: List[Dict] = []
        self.discovered_images: List[Dict] = []
        self.current_session_id = str(uuid.uuid4())
        
    async def analyze_website(self, url: str) -> List[TestCase]:
        """Analyze website with fresh state and dynamic test generation"""
        print(f"[DEBUG] Starting IMPROVED COMPREHENSIVE analysis for: {url}")
        
        # Reset state for fresh analysis
        self.reset_state()
        
        # Validate URL
        if not self._is_valid_url(url):
            print(f"[DEBUG] Invalid URL: {url}")
            raise ValueError("Invalid URL provided")
        
        # Generate session hash for this analysis
        session_hash = hashlib.md5(f"{url}_{datetime.now().isoformat()}".encode()).hexdigest()
        print(f"[DEBUG] Analysis session: {session_hash[:8]}")
        
        # Comprehensive crawling
        print(f"[DEBUG] Starting comprehensive crawl...")
        site_data = await self._improved_comprehensive_crawl(url)
        
        print(f"[DEBUG] Crawl complete - Analysis results:")
        print(f"  • Pages analyzed: {len(site_data.get('pages', []))}")
        print(f"  • Links discovered: {len(self.discovered_links)}")
        print(f"  • Forms discovered: {len(self.discovered_forms)}")
        print(f"  • Buttons discovered: {len(self.discovered_buttons)}")
        print(f"  • Inputs discovered: {len(self.discovered_inputs)}")
        print(f"  • Images discovered: {len(self.discovered_images)}")
        
        # Generate truly dynamic test cases
        print(f"[DEBUG] Generating DYNAMIC test cases...")
        test_cases = self._generate_truly_dynamic_test_suite(site_data, url, session_hash)
        
        # Store session data for tracking
        self.analysis_sessions[session_hash] = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'test_cases_count': len(test_cases),
            'elements_discovered': {
                'links': len(self.discovered_links),
                'forms': len(self.discovered_forms),
                'buttons': len(self.discovered_buttons),
                'inputs': len(self.discovered_inputs),
                'images': len(self.discovered_images)
            }
        }
        
        print(f"[DEBUG] Generated {len(test_cases)} DYNAMIC test cases with unique session data")
        return test_cases
    
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    async def _improved_comprehensive_crawl(self, base_url: str) -> dict:
        """Improved comprehensive crawl with better element discovery"""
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
            'services': [],
            'session_id': self.current_session_id,
            'crawl_timestamp': datetime.now().isoformat()
        }
        
        if PLAYWRIGHT_AVAILABLE:
            try:
                async with async_playwright() as p:
                    browser = await p.chromium.launch(headless=True)
                    context = await browser.new_context(
                        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                    )
                    page = await context.new_page()
                    
                    # Enhanced main page analysis
                    print(f"[DEBUG] Analyzing main page: {base_url}")
                    await page.goto(base_url, wait_until='networkidle')
                    main_page_data = await self._enhanced_page_analysis(page, base_url)
                    site_data['pages'].append(main_page_data)
                    site_data['meta_info'] = main_page_data.get('meta', {})
                    
                    # Discover and analyze internal pages
                    internal_links = await self._discover_internal_links(page, base_url)
                    print(f"[DEBUG] Found {len(internal_links)} internal links to analyze")
                    
                    # Analyze additional pages with rate limiting
                    for i, link_url in enumerate(internal_links[:self.max_pages]):
                        try:
                            print(f"[DEBUG] Analyzing page {i+1}/{min(len(internal_links), self.max_pages)}: {link_url}")
                            await page.goto(link_url, wait_until='networkidle', timeout=10000)
                            page_data = await self._enhanced_page_analysis(page, link_url)
                            site_data['pages'].append(page_data)
                            await asyncio.sleep(0.8)  # Rate limiting
                        except Exception as e:
                            print(f"[DEBUG] Could not analyze {link_url}: {e}")
                            continue
                    
                    await browser.close()
                    
            except Exception as e:
                print(f"[DEBUG] Playwright analysis failed, using fallback: {e}")
                site_data = await self._enhanced_fallback_crawl(base_url)
        else:
            site_data = await self._enhanced_fallback_crawl(base_url)
        
        # Store discovered elements in site_data
        site_data['all_links'] = self.discovered_links
        site_data['all_forms'] = self.discovered_forms
        site_data['all_buttons'] = self.discovered_buttons
        site_data['all_inputs'] = self.discovered_inputs
        site_data['all_images'] = self.discovered_images
        
        return site_data
    
    async def _enhanced_page_analysis(self, page, url: str) -> dict:
        """Enhanced page analysis with more detailed element discovery"""
        page_data = {
            'url': url,
            'title': await page.title(),
            'text': await page.inner_text('body'),
            'meta': {},
            'forms': [],
            'links': [],
            'buttons': [],
            'inputs': [],
            'images': [],
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        # Enhanced form discovery
        forms = await page.query_selector_all('form')
        for form in forms:
            form_data = {
                'action': await form.get_attribute('action') or '',
                'method': await form.get_attribute('method') or 'GET',
                'id': await form.get_attribute('id') or '',
                'class': await form.get_attribute('class') or '',
                'page_url': url,
                'form_fields': []
            }
            
            # Discover form fields
            form_inputs = await form.query_selector_all('input, textarea, select, button')
            for input_elem in form_inputs:
                field_data = {
                    'type': await input_elem.get_attribute('type') or 'text',
                    'name': await input_elem.get_attribute('name') or '',
                    'id': await input_elem.get_attribute('id') or '',
                    'placeholder': await input_elem.get_attribute('placeholder') or '',
                    'required': await input_elem.get_attribute('required') is not None
                }
                form_data['form_fields'].append(field_data)
            
            self.discovered_forms.append(form_data)
            page_data['forms'].append(form_data)
        
        # Enhanced button discovery
        buttons = await page.query_selector_all('button, input[type="button"], input[type="submit"], a[role="button"]')
        for button in buttons:
            button_text = await button.inner_text() or await button.get_attribute('value') or await button.get_attribute('aria-label') or 'Button'
            button_data = {
                'text': button_text.strip(),
                'type': await button.get_attribute('type') or 'button',
                'id': await button.get_attribute('id') or '',
                'class': await button.get_attribute('class') or '',
                'onclick': await button.get_attribute('onclick') or '',
                'page_url': url
            }
            self.discovered_buttons.append(button_data)
            page_data['buttons'].append(button_data)
        
        # Enhanced input discovery
        inputs = await page.query_selector_all('input, textarea, select')
        for input_elem in inputs:
            input_data = {
                'type': await input_elem.get_attribute('type') or 'text',
                'name': await input_elem.get_attribute('name') or '',
                'id': await input_elem.get_attribute('id') or '',
                'placeholder': await input_elem.get_attribute('placeholder') or '',
                'value': await input_elem.get_attribute('value') or '',
                'required': await input_elem.get_attribute('required') is not None,
                'page_url': url
            }
            self.discovered_inputs.append(input_data)
            page_data['inputs'].append(input_data)
        
        # Enhanced link discovery
        links = await page.query_selector_all('a[href]')
        for link in links:
            href = await link.get_attribute('href')
            text = await link.inner_text()
            if href:
                link_data = {
                    'text': text.strip(),
                    'href': href,
                    'full_url': urljoin(url, href),
                    'target': await link.get_attribute('target') or '',
                    'page_url': url
                }
                self.discovered_links.append(link_data)
                page_data['links'].append(link_data)
        
        # Enhanced image discovery
        images = await page.query_selector_all('img')
        for img in images:
            img_data = {
                'src': await img.get_attribute('src') or '',
                'alt': await img.get_attribute('alt') or '',
                'title': await img.get_attribute('title') or '',
                'loading': await img.get_attribute('loading') or '',
                'page_url': url
            }
            self.discovered_images.append(img_data)
            page_data['images'].append(img_data)
        
        return page_data
    
    async def _discover_internal_links(self, page, base_url: str) -> List[str]:
        """Discover internal links for comprehensive analysis"""
        internal_links = []
        links = await page.query_selector_all('a[href]')
        
        for link in links:
            href = await link.get_attribute('href')
            if href:
                full_url = urljoin(base_url, href)
                if self._is_internal_link(full_url, base_url) and full_url not in self.visited_urls:
                    internal_links.append(full_url)
                    self.visited_urls.add(full_url)
        
        return internal_links
    
    def _is_internal_link(self, url: str, base_url: str) -> bool:
        """Check if URL is internal to the website"""
        try:
            base_domain = urlparse(base_url).netloc
            url_domain = urlparse(url).netloc
            return base_domain == url_domain and not url.endswith(('.pdf', '.jpg', '.png', '.gif', '.zip'))
        except:
            return False
    
    async def _enhanced_fallback_crawl(self, base_url: str) -> dict:
        """Enhanced fallback crawling using requests+BeautifulSoup"""
        site_data = {
            'base_url': base_url,
            'pages': [],
            'meta_info': {},
            'session_id': self.current_session_id,
            'crawl_method': 'fallback_requests'
        }
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(base_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Basic page analysis
            page_data = {
                'url': base_url,
                'title': soup.title.string if soup.title else '',
                'text': soup.get_text()[:1000],  # Limit text
                'forms': [],
                'buttons': [],
                'links': [],
                'inputs': [],
                'images': []
            }
            
            # Discover forms
            for form in soup.find_all('form'):
                form_data = {
                    'action': form.get('action', ''),
                    'method': form.get('method', 'GET'),
                    'page_url': base_url
                }
                self.discovered_forms.append(form_data)
                page_data['forms'].append(form_data)
            
            # Discover buttons
            for button in soup.find_all(['button', 'input']):
                if button.name == 'input' and button.get('type') in ['button', 'submit']:
                    button_data = {
                        'text': button.get('value', 'Button'),
                        'type': button.get('type', 'button'),
                        'page_url': base_url
                    }
                    self.discovered_buttons.append(button_data)
                    page_data['buttons'].append(button_data)
                elif button.name == 'button':
                    button_data = {
                        'text': button.get_text().strip(),
                        'type': 'button',
                        'page_url': base_url
                    }
                    self.discovered_buttons.append(button_data)
                    page_data['buttons'].append(button_data)
            
            site_data['pages'].append(page_data)
            
        except Exception as e:
            print(f"[DEBUG] Fallback crawl failed: {e}")
        
        return site_data
    
    def _generate_truly_dynamic_test_suite(self, site_data: dict, base_url: str, session_hash: str) -> List[TestCase]:
        """Generate truly dynamic test suite based on actual website content"""
        test_cases = []
        
        # Get website type for targeted testing
        website_type = self._detect_website_type(site_data)
        website_domain = urlparse(base_url).netloc
        
        print(f"[DEBUG] Detected website type: {website_type} for domain: {website_domain}")
        
        # 1. Core Navigation Tests (Based on Actual Links)
        test_cases.extend(self._generate_dynamic_navigation_tests(site_data, base_url, session_hash))
        
        # 2. Form Interaction Tests (Based on Actual Forms)
        test_cases.extend(self._generate_dynamic_form_tests(site_data, base_url, session_hash))
        
        # 3. Button Interaction Tests (Based on Actual Buttons)
        test_cases.extend(self._generate_dynamic_button_tests(site_data, base_url, session_hash))
        
        # 4. Search and Input Tests (Based on Actual Inputs)
        test_cases.extend(self._generate_dynamic_input_tests(site_data, base_url, session_hash))
        
        # 5. Website-Specific Tests (Based on Content Analysis)
        test_cases.extend(self._generate_website_specific_tests(site_data, base_url, website_type, session_hash))
        
        # 6. Accessibility and UI Tests
        test_cases.extend(self._generate_dynamic_accessibility_tests(site_data, base_url, session_hash))
        
        # 7. Performance and Load Tests
        test_cases.extend(self._generate_dynamic_performance_tests(site_data, base_url, session_hash))
        
        print(f"[DEBUG] Generated {len(test_cases)} truly dynamic test cases for {website_domain}")
        return test_cases
    
    def _detect_website_type(self, site_data: dict) -> str:
        """Detect website type based on URL domain and content analysis"""
        # Get the base URL for domain-based detection
        base_url = site_data.get('base_url', '').lower()
        all_text = ""
        for page in site_data.get('pages', []):
            all_text += page.get('text', '').lower()
        
        # Domain-based detection first (more accurate)
        if 'github.com' in base_url or 'gitlab.com' in base_url or 'bitbucket.org' in base_url:
            return 'developer_platform'
        elif 'amazon.' in base_url or 'flipkart.com' in base_url or 'ebay.com' in base_url or 'shopify.com' in base_url:
            return 'ecommerce'
        elif 'paytm.com' in base_url or 'paypal.com' in base_url or any(bank in base_url for bank in ['hdfc', 'icici', 'sbi', 'axis']):
            return 'fintech'
        elif 'linkedin.com' in base_url or 'facebook.com' in base_url or 'twitter.com' in base_url:
            return 'social_platform'
        
        # Content-based detection as fallback (more specific keywords)
        if any(keyword in all_text for keyword in ['add to cart', 'shopping cart', 'buy now', 'product catalog', 'price:', 'checkout now']):
            return 'ecommerce'
        elif any(keyword in all_text for keyword in ['git repository', 'pull request', 'commit', 'source code', 'open source']):
            return 'developer_platform'
        elif any(keyword in all_text for keyword in ['net banking', 'account balance', 'money transfer', 'payment gateway']):
            return 'fintech'
        elif any(keyword in all_text for keyword in ['user profile', 'dashboard', 'account settings']):
            return 'platform'
        else:
            return 'general'
    
    def _generate_dynamic_navigation_tests(self, site_data: dict, base_url: str, session_hash: str) -> List[TestCase]:
        """Generate navigation tests based on actual discovered links"""
        test_cases = []
        
        for i, link in enumerate(self.discovered_links[:5]):  # Test first 5 links
            test_case = TestCase(
                id=f"nav_{session_hash[:8]}_{i}",
                title=f"Navigate to '{link['text'][:30]}' Link",
                description=f"Test navigation to the '{link['text']}' link discovered on the website",
                url=base_url,
                steps=[
                    f"Navigate to {base_url}",
                    f"Wait for page to load completely",
                    f"Locate link with text '{link['text']}'",
                    f"Click on the '{link['text']}' link",
                    f"Verify navigation to {link['full_url']}",
                    f"Verify page loads successfully"
                ],
                expectedResult=f"Successfully navigate to {link['full_url']} and page loads without errors",
                category="functional",
                test_data={"link_text": link['text'], "target_url": link['full_url']},
                dynamic_metadata={
                    "session_hash": session_hash,
                    "discovered_from": link['page_url'],
                    "element_type": "link",
                    "generation_method": "dynamic_discovery"
                }
            )
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_dynamic_form_tests(self, site_data: dict, base_url: str, session_hash: str) -> List[TestCase]:
        """Generate form tests based on actual discovered forms"""
        test_cases = []
        
        for i, form in enumerate(self.discovered_forms[:3]):  # Test first 3 forms
            form_action = form.get('action', 'current_page')
            test_case = TestCase(
                id=f"form_{session_hash[:8]}_{i}",
                title=f"Test Form Submission - {form_action}",
                description=f"Test form submission for form with action '{form_action}' discovered on the website",
                url=base_url,
                steps=[
                    f"Navigate to {base_url}",
                    f"Wait for page to load completely",
                    f"Locate form with action '{form_action}'",
                    f"Fill form fields with test data",
                    f"Submit the form",
                    f"Verify form submission response"
                ],
                expectedResult=f"Form submits successfully or shows appropriate validation",
                category="functional",
                test_data={"form_action": form_action, "form_method": form.get('method', 'GET')},
                dynamic_metadata={
                    "session_hash": session_hash,
                    "discovered_from": form['page_url'],
                    "element_type": "form",
                    "generation_method": "dynamic_discovery",
                    "form_fields": form.get('form_fields', [])
                }
            )
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_dynamic_button_tests(self, site_data: dict, base_url: str, session_hash: str) -> List[TestCase]:
        """Generate button tests based on actual discovered buttons"""
        test_cases = []
        
        for i, button in enumerate(self.discovered_buttons[:4]):  # Test first 4 buttons
            button_text = button['text'][:30]
            test_case = TestCase(
                id=f"button_{session_hash[:8]}_{i}",
                title=f"Test Button Interaction - '{button_text}'",
                description=f"Test clicking the '{button_text}' button discovered on the website",
                url=base_url,
                steps=[
                    f"Navigate to {base_url}",
                    f"Wait for page to load completely",
                    f"Locate button with text '{button_text}'",
                    f"Verify button is clickable",
                    f"Click the '{button_text}' button",
                    f"Verify button click response or page change"
                ],
                expectedResult=f"Button '{button_text}' responds to click appropriately",
                category="ui",
                test_data={"button_text": button_text, "button_type": button.get('type', 'button')},
                dynamic_metadata={
                    "session_hash": session_hash,
                    "discovered_from": button['page_url'],
                    "element_type": "button",
                    "generation_method": "dynamic_discovery"
                }
            )
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_dynamic_input_tests(self, site_data: dict, base_url: str, session_hash: str) -> List[TestCase]:
        """Generate input tests based on actual discovered inputs"""
        test_cases = []
        
        search_inputs = [inp for inp in self.discovered_inputs if 'search' in inp.get('name', '').lower() or 'search' in inp.get('placeholder', '').lower()]
        
        for i, input_elem in enumerate(search_inputs[:2]):  # Test search inputs
            placeholder = input_elem.get('placeholder', 'search')
            test_case = TestCase(
                id=f"input_{session_hash[:8]}_{i}",
                title=f"Test Search Input - '{placeholder}'",
                description=f"Test search functionality using input with placeholder '{placeholder}'",
                url=base_url,
                steps=[
                    f"Navigate to {base_url}",
                    f"Wait for page to load completely",
                    f"Locate search input with placeholder '{placeholder}'",
                    f"Enter test search term",
                    f"Submit search (Enter key or search button)",
                    f"Verify search results or response"
                ],
                expectedResult=f"Search input responds and shows results or appropriate feedback",
                category="functional",
                test_data={"placeholder": placeholder, "input_type": input_elem.get('type', 'text')},
                dynamic_metadata={
                    "session_hash": session_hash,
                    "discovered_from": input_elem['page_url'],
                    "element_type": "input",
                    "generation_method": "dynamic_discovery"
                }
            )
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_website_specific_tests(self, site_data: dict, base_url: str, website_type: str, session_hash: str) -> List[TestCase]:
        """Generate tests specific to the detected website type"""
        test_cases = []
        
        if website_type == 'ecommerce':
            # E-commerce specific tests
            test_cases.append(TestCase(
                id=f"ecom_{session_hash[:8]}_product_search",
                title="E-commerce Product Search Test",
                description="Test product search functionality on e-commerce site",
                url=base_url,
                steps=[
                    f"Navigate to {base_url}",
                    "Look for product search functionality",
                    "Enter a test product search term",
                    "Verify search results display",
                    "Check product listing format"
                ],
                expectedResult="Product search works and displays relevant results",
                category="functional",
                test_data={"website_type": website_type},
                dynamic_metadata={
                    "session_hash": session_hash,
                    "element_type": "website_specific",
                    "generation_method": "type_based_dynamic"
                }
            ))
        
        elif website_type == 'developer_platform':
            # Developer platform specific tests
            test_cases.append(TestCase(
                id=f"dev_{session_hash[:8]}_repo_search",
                title="Developer Platform Repository Search",
                description="Test repository or code search functionality",
                url=base_url,
                steps=[
                    f"Navigate to {base_url}",
                    "Look for repository or code search",
                    "Enter a test search query",
                    "Verify search functionality works",
                    "Check results format and navigation"
                ],
                expectedResult="Repository/code search works correctly",
                category="functional",
                test_data={"website_type": website_type},
                dynamic_metadata={
                    "session_hash": session_hash,
                    "element_type": "website_specific",
                    "generation_method": "type_based_dynamic"
                }
            ))
        
        return test_cases
    
    def _generate_dynamic_accessibility_tests(self, site_data: dict, base_url: str, session_hash: str) -> List[TestCase]:
        """Generate accessibility tests based on discovered content"""
        test_cases = []
        
        # Check if images have alt text
        images_without_alt = [img for img in self.discovered_images if not img.get('alt')]
        if images_without_alt:
            test_cases.append(TestCase(
                id=f"a11y_{session_hash[:8]}_image_alt",
                title="Image Alt Text Accessibility Check",
                description="Verify images have appropriate alt text for accessibility",
                url=base_url,
                steps=[
                    f"Navigate to {base_url}",
                    "Scan all images on the page",
                    "Check for missing alt attributes",
                    "Verify accessibility compliance"
                ],
                expectedResult="All images have appropriate alt text",
                category="validation",
                test_data={"images_without_alt_count": len(images_without_alt)},
                dynamic_metadata={
                    "session_hash": session_hash,
                    "element_type": "accessibility",
                    "generation_method": "content_analysis_dynamic"
                }
            ))
        
        return test_cases
    
    def _generate_dynamic_performance_tests(self, site_data: dict, base_url: str, session_hash: str) -> List[TestCase]:
        """Generate performance tests for the website"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=f"perf_{session_hash[:8]}_load_time",
            title="Page Load Performance Test",
            description="Test page load performance and timing",
            url=base_url,
            steps=[
                f"Navigate to {base_url}",
                "Measure page load time",
                "Check for performance metrics",
                "Verify page loads within acceptable time",
                "Check for any performance issues"
            ],
            expectedResult="Page loads within 3 seconds and performs well",
            category="performance",
            test_data={"pages_to_test": len(site_data.get('pages', []))},
            dynamic_metadata={
                "session_hash": session_hash,
                "element_type": "performance",
                "generation_method": "dynamic_performance_analysis"
            }
        ))
        
        return test_cases

# Note: No global instance created - use fresh instances to prevent caching contamination
