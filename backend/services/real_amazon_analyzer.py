"""
Real Amazon Website Analyzer
Performs deep scraping of Amazon website to generate meaningful, dynamic test cases
based on actual discovered elements, products, and functionality
"""

import uuid
import asyncio
import re
import hashlib
from datetime import datetime
from typing import List, Set, Dict, Any
from urllib.parse import urljoin, urlparse
import time

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not available, falling back to requests+BeautifulSoup")

import requests
from bs4 import BeautifulSoup

from models.schemas import TestCase

class RealAmazonAnalyzer:
    """Advanced Amazon website analyzer with real-time scraping and intelligent test generation"""
    
    def __init__(self):
        self.reset_state()
        self.max_pages_to_crawl = 25  # More pages for comprehensive analysis
        self.discovered_products = []
        self.discovered_categories = []
        self.discovered_features = []
        self.discovered_cart_elements = []
        self.discovered_search_elements = []
        self.discovered_user_account_elements = []
        
    def reset_state(self):
        """Reset all state for fresh analysis"""
        self.visited_urls: Set[str] = set()
        self.discovered_links: List[Dict] = []
        self.discovered_forms: List[Dict] = []
        self.discovered_buttons: List[Dict] = []
        self.discovered_inputs: List[Dict] = []
        self.discovered_images: List[Dict] = []
        self.discovered_products: List[Dict] = []
        self.discovered_categories: List[Dict] = []
        self.discovered_features: List[Dict] = []
        self.discovered_cart_elements: List[Dict] = []
        self.discovered_search_elements: List[Dict] = []
        self.discovered_user_account_elements: List[Dict] = []
        self.current_session_id = str(uuid.uuid4())
        self.site_structure = {}
        
    async def analyze_amazon_website(self, url: str) -> List[TestCase]:
        """Comprehensive Amazon analysis with real-time scraping"""
        print(f"🛒 Starting REAL AMAZON analysis for: {url}")
        
        self.reset_state()
        session_hash = hashlib.md5(f"{url}_{datetime.now().isoformat()}".encode()).hexdigest()
        print(f"🔍 Analysis session: {session_hash[:8]}")
        
        if PLAYWRIGHT_AVAILABLE:
            test_cases = await self._analyze_with_playwright(url, session_hash)
        else:
            test_cases = await self._analyze_with_requests(url, session_hash)
            
        print(f"✅ Amazon analysis complete: {len(test_cases)} dynamic test cases generated")
        return test_cases
    
    async def _analyze_with_playwright(self, url: str, session_hash: str) -> List[TestCase]:
        """Real browser-based analysis using Playwright"""
        print("🌐 Using Playwright for real browser analysis...")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            )
            page = await context.new_page()
            
            try:
                # Navigate to Amazon
                print(f"📄 Loading Amazon homepage: {url}")
                await page.goto(url, wait_until='networkidle', timeout=30000)
                await page.wait_for_timeout(3000)  # Let dynamic content load
                
                # Extract comprehensive site data
                await self._extract_amazon_homepage_elements(page)
                await self._extract_product_elements(page)
                await self._extract_navigation_elements(page)
                await self._extract_search_elements(page)
                await self._extract_user_account_elements(page)
                
                # Navigate to key Amazon sections
                await self._explore_amazon_sections(page, url)
                
                # Generate dynamic test cases based on discoveries
                test_cases = self._generate_amazon_test_cases(url, session_hash)
                
            except Exception as e:
                print(f"❌ Playwright analysis error: {e}")
                # Fallback to basic analysis
                test_cases = await self._analyze_with_requests(url, session_hash)
            finally:
                await browser.close()
                
        return test_cases
    
    async def _extract_amazon_homepage_elements(self, page):
        """Extract homepage-specific Amazon elements"""
        print("🏠 Extracting homepage elements...")
        
        # Extract main navigation
        nav_elements = await page.query_selector_all('nav a, .nav-a, [data-nav-role="link"]')
        for element in nav_elements[:20]:  # Limit to avoid too many
            text = await element.inner_text() if element else ""
            href = await element.get_attribute('href') if element else ""
            if text.strip() and href:
                self.discovered_links.append({
                    'text': text.strip(),
                    'url': href,
                    'type': 'navigation',
                    'section': 'main_nav'
                })
        
        # Extract product recommendations
        product_elements = await page.query_selector_all('[data-asin], .s-result-item, .product-item')
        for element in product_elements[:10]:  # Sample products
            try:
                title_elem = await element.query_selector('.s-title, .product-title, h2 a')
                price_elem = await element.query_selector('.a-price, .price, .s-price')
                
                title = await title_elem.inner_text() if title_elem else "Product"
                price = await price_elem.inner_text() if price_elem else "Price not available"
                asin = await element.get_attribute('data-asin') if element else ""
                
                self.discovered_products.append({
                    'title': title.strip(),
                    'price': price.strip(),
                    'asin': asin,
                    'type': 'featured_product'
                })
            except:
                continue
        
        print(f"   📦 Found {len(self.discovered_products)} products")
        print(f"   🔗 Found {len(self.discovered_links)} navigation links")
    
    async def _extract_search_elements(self, page):
        """Extract search-related elements"""
        print("🔍 Extracting search elements...")
        
        # Search box
        search_box = await page.query_selector('#twotabsearchtextbox, [name="field-keywords"], .search-box input')
        if search_box:
            placeholder = await search_box.get_attribute('placeholder')
            self.discovered_search_elements.append({
                'type': 'search_input',
                'placeholder': placeholder or 'Search Amazon',
                'selector': '#twotabsearchtextbox'
            })
        
        # Search suggestions/categories
        search_categories = await page.query_selector_all('.nav-search-dropdown option, .search-category option')
        for cat in search_categories[:10]:
            text = await cat.inner_text() if cat else ""
            value = await cat.get_attribute('value') if cat else ""
            if text.strip():
                self.discovered_categories.append({
                    'name': text.strip(),
                    'value': value,
                    'type': 'search_category'
                })
        
        print(f"   🔍 Found {len(self.discovered_search_elements)} search elements")
        print(f"   📂 Found {len(self.discovered_categories)} categories")
    
    async def _extract_user_account_elements(self, page):
        """Extract user account related elements"""
        print("👤 Extracting user account elements...")
        
        # Account links
        account_elements = await page.query_selector_all('#nav-link-accountList, .nav-account, [data-nav-role="signin"]')
        for element in account_elements:
            text = await element.inner_text() if element else ""
            href = await element.get_attribute('href') if element else ""
            if text.strip():
                self.discovered_user_account_elements.append({
                    'text': text.strip(),
                    'url': href,
                    'type': 'account_action'
                })
        
        # Cart elements
        cart_elements = await page.query_selector_all('#nav-cart, .nav-cart, [data-nav-role="cart"]')
        for element in cart_elements:
            text = await element.inner_text() if element else ""
            count_elem = await element.query_selector('.nav-cart-count, .cart-count')
            count = await count_elem.inner_text() if count_elem else "0"
            
            self.discovered_cart_elements.append({
                'text': text.strip(),
                'count': count,
                'type': 'cart_element'
            })
        
        print(f"   👤 Found {len(self.discovered_user_account_elements)} account elements")
        print(f"   🛒 Found {len(self.discovered_cart_elements)} cart elements")
    
    async def _explore_amazon_sections(self, page, base_url):
        """Explore key Amazon sections for more comprehensive analysis"""
        print("🗺️ Exploring Amazon sections...")
        
        sections_to_explore = [
            '/gp/bestsellers',
            '/gp/new-releases', 
            '/Amazon-Fashion/b/ref=nav_cs_fashion',
            '/electronics/b/ref=nav_cs_electronics'
        ]
        
        for section in sections_to_explore[:3]:  # Limit to avoid timeouts
            try:
                section_url = urljoin(base_url, section)
                print(f"   📄 Exploring: {section}")
                
                await page.goto(section_url, wait_until='networkidle', timeout=15000)
                await page.wait_for_timeout(2000)
                
                # Extract section-specific elements
                await self._extract_section_specific_elements(page, section)
                
            except Exception as e:
                print(f"   ⚠️ Section {section} failed: {e}")
                continue
    
    async def _extract_section_specific_elements(self, page, section_name):
        """Extract elements specific to each Amazon section"""
        
        # Extract forms from current page
        forms = await page.query_selector_all('form')
        for form in forms[:5]:  # Limit forms
            action = await form.get_attribute('action')
            method = await form.get_attribute('method') or 'get'
            form_id = await form.get_attribute('id') or f"form_{len(self.discovered_forms)}"
            
            if action:
                self.discovered_forms.append({
                    'action': action,
                    'method': method.lower(),
                    'id': form_id,
                    'section': section_name,
                    'inputs': []
                })
                
                # Extract form inputs
                inputs = await form.query_selector_all('input, select, textarea')
                form_inputs = []
                for inp in inputs[:10]:  # Limit inputs per form
                    inp_type = await inp.get_attribute('type') or 'text'
                    inp_name = await inp.get_attribute('name') or ''
                    inp_placeholder = await inp.get_attribute('placeholder') or ''
                    
                    if inp_name:
                        form_inputs.append({
                            'type': inp_type,
                            'name': inp_name,
                            'placeholder': inp_placeholder
                        })
                
                self.discovered_forms[-1]['inputs'] = form_inputs
        
        # Extract buttons
        buttons = await page.query_selector_all('button, .btn, [role="button"], input[type="submit"]')
        for button in buttons[:15]:  # Limit buttons
            text = await button.inner_text() if button else ""
            btn_type = await button.get_attribute('type') or 'button'
            btn_class = await button.get_attribute('class') or ''
            
            if text.strip():
                self.discovered_buttons.append({
                    'text': text.strip(),
                    'type': btn_type,
                    'class': btn_class,
                    'section': section_name
                })
    
    def _generate_amazon_test_cases(self, url: str, session_hash: str) -> List[TestCase]:
        """Generate comprehensive Amazon-specific test cases based on discovered elements"""
        print("🧪 Generating Amazon-specific test cases...")
        
        test_cases = []
        test_id_counter = 1
        
        # 1. Product-based test cases
        for product in self.discovered_products[:5]:
            test_case = TestCase(
                id=f"amazon_product_{session_hash[:8]}_{test_id_counter}",
                title=f"Product Interaction: {product['title'][:50]}",
                description=f"Test interaction with product '{product['title']}' including view details, price check, and add to cart functionality",
                url=url,
                steps=[
                    f"Navigate to {url}",
                    f"Locate product: {product['title']}",
                    f"Verify product price display: {product['price']}",
                    f"Click on product to view details",
                    f"Verify product detail page loads",
                    f"Test 'Add to Cart' functionality if available",
                    f"Verify cart update"
                ],
                expected_result=f"Product '{product['title']}' should be viewable with correct price {product['price']} and add to cart should work",
                priority="high",
                category="product_interaction"
            )
            test_cases.append(test_case)
            test_id_counter += 1
        
        # 2. Search functionality test cases
        for category in self.discovered_categories[:3]:
            test_case = TestCase(
                id=f"amazon_search_{session_hash[:8]}_{test_id_counter}",
                title=f"Search Functionality: {category['name']} Category",
                description=f"Test search functionality for {category['name']} category with real search queries",
                url=url,
                steps=[
                    f"Navigate to {url}",
                    f"Locate search box",
                    f"Select category: {category['name']}",
                    f"Enter relevant search query for {category['name']}",
                    f"Click search button",
                    f"Verify search results load",
                    f"Verify results are relevant to {category['name']}",
                    f"Test search filters if available"
                ],
                expected_result=f"Search for {category['name']} should return relevant results with proper filtering options",
                priority="high",
                category="search_functionality"
            )
            test_cases.append(test_case)
            test_id_counter += 1
        
        # 3. Real form testing (discovered forms)
        for form in self.discovered_forms[:3]:
            input_details = ", ".join([f"{inp['name']} ({inp['type']})" for inp in form['inputs'][:3]])
            test_case = TestCase(
                id=f"amazon_form_{session_hash[:8]}_{test_id_counter}",
                title=f"Real Form Testing: {form['action']}",
                description=f"Test actual discovered form with action '{form['action']}' and inputs: {input_details}",
                url=url,
                steps=[
                    f"Navigate to {url}",
                    f"Locate form with action: '{form['action']}'",
                    f"Verify form method: {form['method']}",
                    f"Test form inputs: {input_details}",
                    f"Fill form with valid test data",
                    f"Test form validation",
                    f"Test form submission behavior"
                ],
                expected_result=f"Form '{form['action']}' should be functional with proper validation and submission",
                priority="high",
                category="form_testing"
            )
            test_cases.append(test_case)
            test_id_counter += 1
        
        # 4. Navigation and user flow test cases
        for nav_link in self.discovered_links[:5]:
            if nav_link.get('type') == 'navigation':
                test_case = TestCase(
                    id=f"amazon_nav_{session_hash[:8]}_{test_id_counter}",
                    title=f"Navigation Test: {nav_link['text']}",
                    description=f"Test navigation to '{nav_link['text']}' section and verify functionality",
                    url=url,
                    steps=[
                        f"Navigate to {url}",
                        f"Locate navigation link: {nav_link['text']}",
                        f"Click on '{nav_link['text']}'",
                        f"Verify page navigation to: {nav_link['url']}",
                        f"Verify page content loads correctly",
                        f"Test key functionality on destination page"
                    ],
                    expected_result=f"Navigation to '{nav_link['text']}' should work correctly with functional destination page",
                    priority="medium",
                    category="navigation"
                )
                test_cases.append(test_case)
                test_id_counter += 1
        
        # 5. User account functionality
        for account_elem in self.discovered_user_account_elements[:2]:
            test_case = TestCase(
                id=f"amazon_account_{session_hash[:8]}_{test_id_counter}",
                title=f"Account Feature: {account_elem['text']}",
                description=f"Test user account functionality: {account_elem['text']}",
                url=url,
                steps=[
                    f"Navigate to {url}",
                    f"Locate account element: {account_elem['text']}",
                    f"Click on '{account_elem['text']}'",
                    f"Verify account page/modal opens",
                    f"Test account-related functionality",
                    f"Verify proper authentication flow"
                ],
                expected_result=f"Account feature '{account_elem['text']}' should function correctly with proper authentication",
                priority="high",
                category="user_account"
            )
            test_cases.append(test_case)
            test_id_counter += 1
        
        # 6. Cart functionality
        for cart_elem in self.discovered_cart_elements:
            test_case = TestCase(
                id=f"amazon_cart_{session_hash[:8]}_{test_id_counter}",
                title=f"Shopping Cart Functionality",
                description=f"Test shopping cart operations including view, add, remove items",
                url=url,
                steps=[
                    f"Navigate to {url}",
                    f"Locate cart element: {cart_elem['text']}",
                    f"Click on cart to view contents",
                    f"Verify cart page loads with current count: {cart_elem['count']}",
                    f"Test cart operations (if items present)",
                    f"Test cart quantity updates",
                    f"Test proceed to checkout flow"
                ],
                expected_result=f"Cart functionality should work correctly showing count {cart_elem['count']} and allowing proper cart operations",
                priority="high",
                category="shopping_cart"
            )
            test_cases.append(test_case)
            test_id_counter += 1
        
        # 7. Performance and loading test cases
        test_case = TestCase(
            id=f"amazon_performance_{session_hash[:8]}_{test_id_counter}",
            title="Amazon Performance and Loading Test",
            description="Test Amazon website performance, loading times, and responsiveness",
            url=url,
            steps=[
                f"Navigate to {url}",
                f"Measure page load time",
                f"Test page responsiveness",
                f"Verify all images load correctly ({len(self.discovered_images)} images found)",
                f"Test scrolling performance",
                f"Test search performance",
                f"Verify mobile responsiveness"
            ],
            expected_result="Amazon should load within acceptable time limits with all elements functioning properly",
            priority="medium",
            category="performance"
        )
        test_cases.append(test_case)
        test_id_counter += 1
        
        # 8. Button functionality test cases
        interactive_buttons = [btn for btn in self.discovered_buttons if any(keyword in btn['text'].lower() 
                              for keyword in ['add', 'buy', 'cart', 'search', 'filter', 'sort'])][:5]
        
        for button in interactive_buttons:
            test_case = TestCase(
                id=f"amazon_button_{session_hash[:8]}_{test_id_counter}",
                title=f"Button Functionality: {button['text']}",
                description=f"Test interactive button '{button['text']}' functionality and behavior",
                url=url,
                steps=[
                    f"Navigate to {url}",
                    f"Locate button: {button['text']}",
                    f"Verify button is clickable",
                    f"Click button: {button['text']}",
                    f"Verify expected action occurs",
                    f"Test button state changes if applicable"
                ],
                expected_result=f"Button '{button['text']}' should function correctly and trigger appropriate actions",
                priority="medium",
                category="interactive_elements"
            )
            test_cases.append(test_case)
            test_id_counter += 1
        
        print(f"✅ Generated {len(test_cases)} comprehensive Amazon test cases")
        print(f"   📦 Products: {len(self.discovered_products)}")
        print(f"   🔍 Search categories: {len(self.discovered_categories)}")
        print(f"   📋 Forms: {len(self.discovered_forms)}")
        print(f"   🔘 Interactive buttons: {len(interactive_buttons)}")
        print(f"   🔗 Navigation links: {len(self.discovered_links)}")
        
        return test_cases
    
    async def _analyze_with_requests(self, url: str, session_hash: str) -> List[TestCase]:
        """Fallback analysis using requests and BeautifulSoup"""
        print("🔄 Using requests/BeautifulSoup fallback analysis...")
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract basic elements
            self._extract_basic_elements_soup(soup, url)
            
            # Generate test cases
            test_cases = self._generate_amazon_test_cases(url, session_hash)
            
            return test_cases
            
        except Exception as e:
            print(f"❌ Fallback analysis error: {e}")
            return self._generate_minimal_test_cases(url, session_hash)
    
    def _extract_basic_elements_soup(self, soup, base_url):
        """Extract basic elements using BeautifulSoup"""
        
        # Extract links
        for link in soup.find_all('a', href=True)[:20]:
            text = link.get_text().strip()
            href = link['href']
            if text and href:
                self.discovered_links.append({
                    'text': text,
                    'url': urljoin(base_url, href),
                    'type': 'navigation'
                })
        
        # Extract forms
        for form in soup.find_all('form')[:5]:
            action = form.get('action', '')
            method = form.get('method', 'get')
            
            self.discovered_forms.append({
                'action': action,
                'method': method.lower(),
                'id': form.get('id', f"form_{len(self.discovered_forms)}"),
                'inputs': []
            })
        
        # Extract buttons
        for button in soup.find_all(['button', 'input'], type=['button', 'submit'])[:10]:
            text = button.get_text().strip() or button.get('value', '')
            if text:
                self.discovered_buttons.append({
                    'text': text,
                    'type': button.get('type', 'button'),
                    'class': button.get('class', [])
                })
    
    def _generate_minimal_test_cases(self, url: str, session_hash: str) -> List[TestCase]:
        """Generate minimal test cases as fallback"""
        return [
            TestCase(
                id=f"amazon_basic_{session_hash[:8]}_1",
                title="Basic Amazon Page Load Test",
                description="Test basic Amazon page loading and accessibility",
                url=url,
                steps=[
                    f"Navigate to {url}",
                    "Verify page loads successfully",
                    "Check for basic Amazon elements",
                    "Verify page is responsive"
                ],
                expected_result="Amazon page should load correctly with basic functionality",
                priority="high",
                category="basic_functionality"
            )
        ]

# Create fresh instance function for API use
def create_amazon_analyzer():
    """Create a fresh Amazon analyzer instance"""
    return RealAmazonAnalyzer()
