"""
Universal Real Website Analyzer
Works for ANY website - intelligently scrapes and generates maximum test cases
with dynamic self-healing analysis based on actual website content
"""

import uuid
import asyncio
import re
import hashlib
from datetime import datetime
from typing import List, Set, Dict, Any, Optional
from urllib.parse import urljoin, urlparse, parse_qs
import time
import json

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True  # Re-enable Playwright
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not available, falling back to requests+BeautifulSoup")

import requests
from bs4 import BeautifulSoup

from models.schemas import TestCase

class UniversalRealWebsiteAnalyzer:
    """Advanced analyzer that works for ANY website with intelligent content discovery"""
    
    def __init__(self):
        self.reset_state()
        self.max_pages_to_crawl = 30  # More comprehensive analysis
        
        # Universal discovery containers
        self.discovered_products = []
        self.discovered_articles = []
        self.discovered_media = []
        self.discovered_interactive_elements = []
        self.discovered_forms_detailed = []
        self.discovered_navigation_menus = []
        self.discovered_user_features = []
        self.discovered_search_features = []
        self.discovered_social_features = []
        self.discovered_commerce_features = []
        self.discovered_content_sections = []
        
        # Website intelligence
        self.website_type = "unknown"
        self.discovered_website_type = "unknown"  # Alias for compatibility
        self.website_features = []
        self.content_language = "en"
        self.responsive_design = False
        self.javascript_heavy = False
        
    def reset_state(self):
        """Reset all state for fresh analysis"""
        self.visited_urls: Set[str] = set()
        self.discovered_links: List[Dict] = []
        self.discovered_forms: List[Dict] = []
        self.discovered_buttons: List[Dict] = []
        self.discovered_inputs: List[Dict] = []
        self.discovered_images: List[Dict] = []
        self.discovered_videos: List[Dict] = []
        self.discovered_iframes: List[Dict] = []
        self.discovered_tables: List[Dict] = []
        self.discovered_lists: List[Dict] = []
        
        # Clear universal containers
        self.discovered_products = []
        self.discovered_articles = []
        self.discovered_media = []
        self.discovered_interactive_elements = []
        self.discovered_forms_detailed = []
        self.discovered_navigation_menus = []
        self.discovered_user_features = []
        self.discovered_search_features = []
        self.discovered_social_features = []
        self.discovered_commerce_features = []
        self.discovered_content_sections = []
        
        self.current_session_id = str(uuid.uuid4())
        self.site_intelligence = {}
        
    async def analyze_any_website(self, url: str) -> List[TestCase]:
        """Universal website analysis with intelligent content discovery"""
        from main import log_for_frontend
        log_for_frontend(f"🌐 Starting UNIVERSAL REAL WEBSITE analysis for: {url}")
        
        self.reset_state()
        session_hash = hashlib.md5(f"{url}_{datetime.now().isoformat()}".encode()).hexdigest()
        log_for_frontend(f"🔍 Analysis session: {session_hash[:8]}")
        
        if PLAYWRIGHT_AVAILABLE:
            try:
                test_cases = await self._analyze_with_playwright(url, session_hash)
            except Exception as e:
                log_for_frontend(f"❌ Playwright initialization failed: {e}", level="error")
                log_for_frontend("🔄 Falling back to requests-based analysis...", level="warning")
                test_cases = await self._analyze_with_requests(url, session_hash)
        else:
            test_cases = await self._analyze_with_requests(url, session_hash)
            
        log_for_frontend(f"✅ Universal analysis complete: {len(test_cases)} dynamic test cases generated")
        return test_cases
    
    async def _analyze_with_playwright(self, url: str, session_hash: str) -> List[TestCase]:
        """Real browser-based analysis using Playwright for ANY website"""
        log_for_frontend("🌐 Using Playwright for real browser analysis...")
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    viewport={'width': 1920, 'height': 1080}
                )
                page = await context.new_page()
                
                try:
                    # Navigate to website
                    log_for_frontend(f"📄 Loading website: {url}")
                    await page.goto(url, wait_until='networkidle', timeout=30000)
                    await page.wait_for_timeout(3000)  # Let dynamic content load
                    
                    # Intelligent website analysis
                    await self._perform_intelligent_analysis(page, url)
                    
                    # Deep content discovery
                    await self._discover_all_content_types(page)
                    
                    # Interactive elements discovery
                    await self._discover_interactive_elements(page)
                    
                    # Explore multiple pages for comprehensive coverage
                    await self._explore_website_sections(page, url)
                    
                    # Generate intelligent test cases based on discoveries
                    test_cases = self._generate_universal_test_cases(url, session_hash)
                    
                except Exception as e:
                    log_for_frontend(f"❌ Playwright page analysis error: {e}", level="error")
                    # Fallback to basic analysis
                    test_cases = await self._analyze_with_requests(url, session_hash)
                finally:
                    await browser.close()
                    
        except Exception as e:
            log_for_frontend(f"❌ Playwright browser initialization error: {e}", level="error")
            # Fallback to requests-based analysis
            test_cases = await self._analyze_with_requests(url, session_hash)
                
        return test_cases
    
    async def _perform_intelligent_analysis(self, page, url):
        """Perform intelligent analysis to understand website type and features"""
        log_for_frontend("🧠 Performing intelligent website analysis...")
        
        # Get page metadata
        title = await page.title()
        description = await page.get_attribute('meta[name="description"]', 'content') or ""
        keywords = await page.get_attribute('meta[name="keywords"]', 'content') or ""
        
        # Analyze page content for website type detection
        page_text = await page.inner_text('body')
        self.website_type = self._detect_universal_website_type(url, title, description, page_text)
        self.discovered_website_type = self.website_type  # Update alias
        
        # Detect website features
        self.website_features = await self._detect_website_features(page)
        
        # Check for responsive design
        self.responsive_design = await self._check_responsive_design(page)
        
        # Check for JavaScript usage
        self.javascript_heavy = await self._check_javascript_usage(page)
        
        log_for_frontend(f"   🎯 Detected website type: {self.website_type}")
        log_for_frontend(f"   ⚙️ Detected features: {', '.join(self.website_features[:5])}")
        log_for_frontend(f"   📱 Responsive design: {self.responsive_design}")
        log_for_frontend(f"   ⚡ JavaScript heavy: {self.javascript_heavy}")
    
    def _detect_universal_website_type(self, url: str, title: str, description: str, content: str) -> str:
        """Intelligently detect website type based on multiple factors"""
        url_lower = url.lower()
        content_lower = content.lower()
        title_lower = title.lower()
        desc_lower = description.lower()
        
        # E-commerce detection
        ecommerce_indicators = ['shop', 'buy', 'cart', 'product', 'price', 'checkout', 'store', 'marketplace', 'order']
        if any(indicator in url_lower for indicator in ['shop', 'store', 'cart', 'buy']) or \
           sum(content_lower.count(indicator) for indicator in ecommerce_indicators) > 10:
            return 'ecommerce'
        
        # News/Blog detection
        news_indicators = ['news', 'article', 'blog', 'post', 'story', 'journalist', 'reporter']
        if any(indicator in url_lower for indicator in news_indicators) or \
           sum(content_lower.count(indicator) for indicator in news_indicators) > 5:
            return 'news_blog'
        
        # Social media detection
        social_indicators = ['social', 'connect', 'friend', 'follow', 'share', 'community', 'profile']
        if any(indicator in url_lower for indicator in ['social', 'community']) or \
           sum(content_lower.count(indicator) for indicator in social_indicators) > 8:
            return 'social_media'
        
        # Educational detection
        edu_indicators = ['education', 'learn', 'course', 'student', 'teacher', 'university', 'school']
        if '.edu' in url_lower or any(indicator in url_lower for indicator in ['edu', 'university']) or \
           sum(content_lower.count(indicator) for indicator in edu_indicators) > 5:
            return 'educational'
        
        # Developer/Tech detection
        tech_indicators = ['code', 'developer', 'api', 'documentation', 'github', 'programming', 'software']
        if any(indicator in url_lower for indicator in ['dev', 'api', 'docs', 'github']) or \
           sum(content_lower.count(indicator) for indicator in tech_indicators) > 5:
            return 'developer_tech'
        
        # Business/Corporate detection
        business_indicators = ['business', 'company', 'corporate', 'enterprise', 'services', 'solutions']
        if any(indicator in content_lower for indicator in business_indicators) and \
           sum(content_lower.count(indicator) for indicator in business_indicators) > 3:
            return 'business_corporate'
        
        # Entertainment detection
        entertainment_indicators = ['entertainment', 'movie', 'music', 'video', 'game', 'fun', 'play']
        if sum(content_lower.count(indicator) for indicator in entertainment_indicators) > 5:
            return 'entertainment'
        
        # Healthcare detection
        health_indicators = ['health', 'medical', 'doctor', 'hospital', 'medicine', 'treatment']
        if sum(content_lower.count(indicator) for indicator in health_indicators) > 3:
            return 'healthcare'
        
        # Government detection
        if '.gov' in url_lower or 'government' in content_lower:
            return 'government'
        
        return 'general_website'
    
    async def _detect_website_features(self, page) -> List[str]:
        """Detect specific features available on the website"""
        features = []
        
        # Search functionality
        search_selectors = ['input[type="search"]', '[placeholder*="search" i]', '.search', '#search']
        for selector in search_selectors:
            if await page.query_selector(selector):
                features.append('search_functionality')
                break
        
        # User authentication
        auth_selectors = ['[href*="login" i]', '[href*="signin" i]', 'input[type="password"]']
        for selector in auth_selectors:
            if await page.query_selector(selector):
                features.append('user_authentication')
                break
        
        # Shopping cart
        cart_selectors = ['[href*="cart" i]', '.cart', '#cart', '[class*="basket" i]']
        for selector in cart_selectors:
            if await page.query_selector(selector):
                features.append('shopping_cart')
                break
        
        # Contact forms
        if await page.query_selector('form'):
            features.append('contact_forms')
        
        # Social sharing
        social_selectors = ['[href*="facebook"]', '[href*="twitter"]', '[href*="linkedin"]', '.social']
        for selector in social_selectors:
            if await page.query_selector(selector):
                features.append('social_sharing')
                break
        
        # Newsletter signup
        newsletter_selectors = ['input[type="email"]', '[placeholder*="email" i]', '[class*="newsletter" i]']
        for selector in newsletter_selectors:
            if await page.query_selector(selector):
                features.append('newsletter_signup')
                break
        
        # Media content
        if await page.query_selector('video, audio, iframe[src*="youtube"], iframe[src*="vimeo"]'):
            features.append('media_content')
        
        # Interactive maps
        if await page.query_selector('iframe[src*="maps"], .map, #map'):
            features.append('interactive_maps')
        
        # Chat/Support
        chat_selectors = ['.chat', '#chat', '[class*="support" i]', '[class*="help" i]']
        for selector in chat_selectors:
            if await page.query_selector(selector):
                features.append('chat_support')
                break
        
        # Payment integration
        payment_selectors = ['[class*="payment" i]', '[class*="paypal" i]', '[class*="stripe" i]']
        for selector in payment_selectors:
            if await page.query_selector(selector):
                features.append('payment_integration')
                break
        
        return features
    
    async def _check_responsive_design(self, page) -> bool:
        """Check if website has responsive design"""
        try:
            viewport_meta = await page.query_selector('meta[name="viewport"]')
            return viewport_meta is not None
        except:
            return False
    
    async def _check_javascript_usage(self, page) -> bool:
        """Check if website is JavaScript-heavy"""
        try:
            scripts = await page.query_selector_all('script')
            return len(scripts) > 5
        except:
            return False
    
    async def _discover_all_content_types(self, page):
        """Discover all types of content on the website with MAXIMUM coverage"""
        log_for_frontend("🔍 Discovering ALL content types with maximum coverage...")
        
        # 1. COMPREHENSIVE Navigation Discovery
        nav_selectors = [
            'nav', '.nav', '.navigation', '.menu', '.navbar', '.nav-bar',
            'header ul', 'header ol', '.header-menu', '.main-menu',
            '.primary-nav', '.secondary-nav', '.top-nav', '.side-nav',
            '[role="navigation"]', '.breadcrumb', '.breadcrumbs'
        ]
        
        for selector in nav_selectors:
            nav_elements = await page.query_selector_all(selector)
            for nav in nav_elements[:10]:  # Increased limit
                nav_links = await nav.query_selector_all('a, button, [role="button"]')
                nav_data = {
                    'type': 'navigation_menu',
                    'selector': selector,
                    'links': []
                }
                for link in nav_links[:15]:  # More links per nav
                    text = await link.inner_text() if link else ""
                    href = await link.get_attribute('href') if link else ""
                    onclick = await link.get_attribute('onclick') if link else ""
                    if text.strip():
                        nav_data['links'].append({
                            'text': text.strip(), 
                            'href': href or 'javascript:void(0)',
                            'onclick': onclick,
                            'type': 'navigation_link'
                        })
                if nav_data['links']:
                    self.discovered_navigation_menus.append(nav_data)
        
        # 2. COMPREHENSIVE Content Sections Discovery
        content_selectors = [
            'article', '.article', '.post', '.content', 'main', '.main', 
            'section', '.section', '.page', '.page-content', '.content-area',
            '.blog-post', '.news-item', '.story', '.product-description',
            '.feature', '.service', '.testimonial', '.review', '.comment',
            '.card', '.tile', '.panel', '.widget', '.module', '.component',
            'div[class*="content"]', 'div[id*="content"]', '.container'
        ]
        
        for selector in content_selectors:
            elements = await page.query_selector_all(selector)
            for element in elements[:15]:  # Increased limit
                text = await element.inner_text() if element else ""
                headings = await element.query_selector_all('h1, h2, h3, h4, h5, h6')
                links = await element.query_selector_all('a')
                
                if len(text.strip()) > 30:  # Lower threshold for more content
                    heading_texts = []
                    for h in headings[:5]:
                        h_text = await h.inner_text() if h else ""
                        if h_text.strip():
                            heading_texts.append(h_text.strip())
                    
                    self.discovered_content_sections.append({
                        'type': 'content_section',
                        'selector': selector,
                        'text_length': len(text),
                        'text_preview': text[:150],  # Longer preview
                        'headings': heading_texts,
                        'link_count': len(links),
                        'has_images': len(await element.query_selector_all('img')) > 0
                    })
        
        # 3. MAXIMUM Products/Items Discovery
        product_selectors = [
            '[class*="product" i]', '[class*="item" i]', '[class*="card" i]',
            '[data-product]', '[data-item]', '.product-card', '.item-card',
            '.product-tile', '.item-tile', '.product-box', '.item-box',
            '.listing', '.listing-item', '.catalog-item', '.shop-item',
            '.merchandise', '.goods', '.service-item', '.portfolio-item',
            'article[class*="product"]', 'div[class*="product"]',
            '.grid-item', '.collection-item', '.featured-item',
            '[data-testid*="product"]', '[data-cy*="product"]'
        ]
        
        for selector in product_selectors:
            elements = await page.query_selector_all(selector)
            for element in elements[:25]:  # Significantly increased limit
                title_selectors = [
                    'h1', 'h2', 'h3', 'h4', '.title', '.name', '.product-name',
                    '.item-name', '.product-title', '.item-title', '[class*="title"]',
                    '.headline', '.header'
                ]
                
                price_selectors = [
                    '.price', '[class*="price" i]', '.cost', '.amount',
                    '.currency', '.money', '.fee', '.rate', '[data-price]',
                    '.pricing', '.product-price', '.item-price'
                ]
                
                title = ""
                for title_sel in title_selectors:
                    title_elem = await element.query_selector(title_sel)
                    if title_elem:
                        title = await title_elem.inner_text()
                        if title.strip():
                            break
                
                price = ""
                for price_sel in price_selectors:
                    price_elem = await element.query_selector(price_sel)
                    if price_elem:
                        price = await price_elem.inner_text()
                        if price.strip():
                            break
                
                # Get additional product details
                image_elem = await element.query_selector('img')
                image_src = await image_elem.get_attribute('src') if image_elem else ""
                
                buttons = await element.query_selector_all('button, [role="button"], .btn, input[type="submit"]')
                button_texts = []
                for btn in buttons[:3]:
                    btn_text = await btn.inner_text() if btn else ""
                    if btn_text.strip():
                        button_texts.append(btn_text.strip())
                
                if title.strip() or price.strip() or image_src:
                    self.discovered_products.append({
                        'title': title.strip() or "Product Item",
                        'price': price.strip(),
                        'image_src': image_src,
                        'buttons': button_texts,
                        'selector': selector,
                        'type': 'product_item',
                        'element_text': (await element.inner_text())[:100] if element else ""
                    })
        
        # 4. COMPREHENSIVE Media Discovery
        media_selectors = [
            'video', 'audio', 'img[src]', 'iframe', 'embed', 'object',
            'picture', 'source', '.video', '.audio', '.media',
            '[class*="video"]', '[class*="audio"]', '[class*="media"]',
            '.gallery', '.carousel', '.slider', '.hero-image',
            '.banner', '.background-image'
        ]
        
        for selector in media_selectors:
            media_elements = await page.query_selector_all(selector)
            for media in media_elements[:30]:  # Increased limit
                tag_name = await media.evaluate('element => element.tagName.toLowerCase()')
                src = await media.get_attribute('src') or ""
                alt = await media.get_attribute('alt') or ""
                title = await media.get_attribute('title') or ""
                data_src = await media.get_attribute('data-src') or ""  # Lazy loading
                
                if src or data_src:
                    self.discovered_media.append({
                        'type': tag_name,
                        'src': src or data_src,
                        'alt': alt,
                        'title': title,
                        'media_type': 'media_element',
                        'selector': selector,
                        'has_controls': await media.get_attribute('controls') is not None
                    })
        
        # 5. Additional Link Discovery (for maximum coverage)
        all_links = await page.query_selector_all('a[href]')
        for link in all_links[:50]:  # More links
            href = await link.get_attribute('href')
            text = await link.inner_text()
            if href and text.strip():
                self.discovered_links.append({
                    'href': href,
                    'text': text.strip(),
                    'type': 'general_link'
                })
        
        log_for_frontend(f"   📋 Content sections: {len(self.discovered_content_sections)}")
        log_for_frontend(f"   🧭 Navigation menus: {len(self.discovered_navigation_menus)}")
        log_for_frontend(f"   📦 Products/items: {len(self.discovered_products)}")
        log_for_frontend(f"   🎥 Media elements: {len(self.discovered_media)}")
        log_for_frontend(f"   🔗 All links: {len(self.discovered_links)}")
        
        # Store totals for alias properties
        self.discovered_navigation = self.discovered_navigation_menus
        self.discovered_interactive_elements = []  # Will be populated by _discover_interactive_elements
        self.discovered_products_items = self.discovered_products
        self.discovered_external_links = [link for link in self.discovered_links if 'http' in link.get('href', '')]
    
    async def _discover_interactive_elements(self, page):
        """Discover ALL interactive elements on the website with MAXIMUM coverage"""
        log_for_frontend("🎮 Discovering ALL interactive elements with maximum coverage...")
        
        # 1. COMPREHENSIVE button discovery
        button_selectors = [
            'button', 'input[type="button"]', 'input[type="submit"]', 'input[type="reset"]',
            '.btn', '.button', '[role="button"]', 'a[class*="btn" i]',
            '.cta', '.call-to-action', '.action-button', '.primary-button',
            '.secondary-button', '.link-button', '.icon-button', '.toggle-button',
            '.menu-button', '.close-button', '.submit-button', '.cancel-button',
            '.confirm-button', '.delete-button', '.edit-button', '.save-button',
            '[class*="button"]', '[id*="button"]', '[data-button]',
            '.clickable', '[onclick]', 'span[role="button"]', 'div[role="button"]'
        ]
        
        for selector in button_selectors:
            buttons = await page.query_selector_all(selector)
            for button in buttons[:50]:  # Significantly increased limit
                try:
                    text = await button.inner_text() if button else ""
                    value = await button.get_attribute('value') if button else ""
                    title = await button.get_attribute('title') if button else ""
                    aria_label = await button.get_attribute('aria-label') if button else ""
                    data_action = await button.get_attribute('data-action') if button else ""
                    onclick = await button.get_attribute('onclick') if button else ""
                    href = await button.get_attribute('href') if button else ""
                    
                    button_text = text.strip() or value.strip() or title.strip() or aria_label.strip() or "Button"
                    
                    if button_text and button_text != "Button":
                        self.discovered_buttons.append({
                            'text': button_text,
                            'selector': selector,
                            'type': 'interactive_button',
                            'has_onclick': bool(onclick),
                            'has_href': bool(href),
                            'data_action': data_action,
                            'aria_label': aria_label
                        })
                except:
                    continue
        
        # 2. COMPREHENSIVE form discovery
        forms = await page.query_selector_all('form, .form, [class*="form"], .contact-form, .search-form, .login-form, .signup-form')
        for form in forms[:20]:  # Increased limit
            try:
                form_inputs = await form.query_selector_all('input, textarea, select, button')
                input_details = []
                
                for input_elem in form_inputs[:15]:  # More inputs per form
                    input_type = await input_elem.get_attribute('type') or 'text'
                    input_name = await input_elem.get_attribute('name') or ""
                    input_id = await input_elem.get_attribute('id') or ""
                    placeholder = await input_elem.get_attribute('placeholder') or ""
                    label_text = ""
                    
                    # Try to find associated label
                    if input_id:
                        label = await form.query_selector(f'label[for="{input_id}"]')
                        if label:
                            label_text = await label.inner_text()
                    
                    input_details.append({
                        'type': input_type,
                        'name': input_name,
                        'id': input_id,
                        'placeholder': placeholder,
                        'label': label_text.strip(),
                        'tag_name': await input_elem.evaluate('element => element.tagName.toLowerCase()')
                    })
                
                if input_details:
                    self.discovered_forms_detailed.append({
                        'inputs': input_details,
                        'action': await form.get_attribute('action') or "",
                        'method': await form.get_attribute('method') or "GET",
                        'type': 'form_element',
                        'input_count': len(input_details)
                    })
            except:
                continue
        
        # 3. COMPREHENSIVE input discovery (standalone inputs)
        input_selectors = [
            'input', 'textarea', 'select', 'option',
            '[contenteditable="true"]', '.input', '.form-control',
            '.text-input', '.email-input', '.password-input',
            '.search-input', '.number-input', '.date-input'
        ]
        
        for selector in input_selectors:
            inputs = await page.query_selector_all(selector)
            for input_elem in inputs[:40]:  # More inputs
                try:
                    input_type = await input_elem.get_attribute('type') or 'text'
                    input_name = await input_elem.get_attribute('name') or ""
                    input_id = await input_elem.get_attribute('id') or ""
                    placeholder = await input_elem.get_attribute('placeholder') or ""
                    
                    self.discovered_inputs.append({
                        'type': input_type,
                        'name': input_name,
                        'id': input_id,
                        'placeholder': placeholder,
                        'selector': selector,
                        'element_type': 'input_element'
                    })
                except:
                    continue
        
        # 4. COMPREHENSIVE clickable elements discovery
        clickable_selectors = [
            '[onclick]', '[onmousedown]', '[onmouseup]', '[role="tab"]',
            '.tab', '.tabs', '.accordion', '.toggle', '.dropdown',
            '.menu-item', '.nav-item', '.carousel-control', '.slider-control',
            '.pagination a', '.pager a', '.breadcrumb a',
            '[data-toggle]', '[data-action]', '[data-click]'
        ]
        
        for selector in clickable_selectors:
            elements = await page.query_selector_all(selector)
            for element in elements[:30]:  # More clickable elements
                try:
                    text = await element.inner_text() if element else ""
                    title = await element.get_attribute('title') if element else ""
                    data_action = await element.get_attribute('data-action') if element else ""
                    
                    element_text = text.strip() or title.strip() or "Clickable Element"
                    
                    self.discovered_interactive_elements.append({
                        'text': element_text,
                        'selector': selector,
                        'type': 'clickable_element',
                        'data_action': data_action
                    })
                except:
                    continue
        
        # 5. Search functionality discovery
        search_selectors = [
            'input[type="search"]', '.search', '.search-input', '.search-box',
            '[placeholder*="search" i]', '[name*="search" i]', '[id*="search" i]',
            '.searchbox', '.search-field', '#search', '.search-form input'
        ]
        
        for selector in search_selectors:
            search_elements = await page.query_selector_all(selector)
            for search_elem in search_elements[:10]:
                try:
                    placeholder = await search_elem.get_attribute('placeholder') or ""
                    name = await search_elem.get_attribute('name') or ""
                    
                    self.discovered_search_features.append({
                        'selector': selector,
                        'placeholder': placeholder,
                        'name': name,
                        'type': 'search_element'
                    })
                except:
                    continue
        
        log_for_frontend(f"   🔘 Buttons: {len(self.discovered_buttons)}")
        log_for_frontend(f"   📝 Forms: {len(self.discovered_forms_detailed)}")
        log_for_frontend(f"   📋 Inputs: {len(self.discovered_inputs)}")
        log_for_frontend(f"   🎯 Interactive elements: {len(self.discovered_interactive_elements)}")
        log_for_frontend(f"   🔍 Search features: {len(self.discovered_search_features)}")
        
        # Update alias property
        self.discovered_forms = self.discovered_forms_detailed
    
    def _classify_form_type(self, inputs: List[Dict]) -> str:
        """Classify form type based on inputs"""
        input_names = [inp['name'].lower() for inp in inputs]
        input_types = [inp['type'].lower() for inp in inputs]
        
        if any('password' in name or inp_type == 'password' for name, inp_type in zip(input_names, input_types)):
            return 'login_registration'
        elif any('email' in name or inp_type == 'email' for name, inp_type in zip(input_names, input_types)):
            if any('subscribe' in name or 'newsletter' in name for name in input_names):
                return 'newsletter_signup'
            else:
                return 'contact_form'
        elif any('search' in name for name in input_names):
            return 'search_form'
        elif any('comment' in name or 'message' in name for name in input_names):
            return 'comment_form'
        else:
            return 'general_form'
    
    def _classify_link_type(self, text: str, href: str) -> str:
        """Classify link type based on text and URL"""
        text_lower = text.lower()
        href_lower = href.lower()
        
        if any(word in text_lower for word in ['home', 'homepage']):
            return 'navigation_home'
        elif any(word in text_lower for word in ['about', 'about us']):
            return 'navigation_about'
        elif any(word in text_lower for word in ['contact', 'contact us']):
            return 'navigation_contact'
        elif any(word in text_lower for word in ['product', 'shop', 'store']):
            return 'navigation_product'
        elif any(word in text_lower for word in ['login', 'sign in']):
            return 'user_authentication'
        elif any(word in text_lower for word in ['register', 'sign up']):
            return 'user_registration'
        elif 'mailto:' in href_lower:
            return 'email_link'
        elif any(domain in href_lower for domain in ['facebook', 'twitter', 'linkedin', 'instagram']):
            return 'social_media'
        elif href_lower.startswith('#'):
            return 'anchor_link'
        else:
            return 'general_link'
    
    def _is_internal_link(self, href: str, current_url: str) -> bool:
        """Check if link is internal to the website"""
        if href.startswith('#') or href.startswith('/'):
            return True
        
        try:
            current_domain = urlparse(current_url).netloc
            link_domain = urlparse(href).netloc
            return current_domain == link_domain or link_domain == ''
        except:
            return False
    
    async def _explore_website_sections(self, page, base_url):
        """Explore different sections of the website for comprehensive coverage"""
        log_for_frontend("🗺️ Exploring website sections...")
        
        # Get internal links to explore
        internal_links = [link for link in self.discovered_links if link.get('internal', False)][:10]
        
        for link_data in internal_links:
            try:
                href = link_data['href']
                if href.startswith('/'):
                    section_url = urljoin(base_url, href)
                elif href.startswith('#'):
                    continue  # Skip anchor links for now
                else:
                    section_url = href
                
                log_for_frontend(f"   📄 Exploring: {section_url}")
                await page.goto(section_url, wait_until='networkidle', timeout=15000)
                await page.wait_for_timeout(2000)
                
                # Extract additional elements from this section
                await self._extract_additional_elements(page, link_data['text'])
                
            except Exception as e:
                log_for_frontend(f"   ⚠️ Section {href} failed: {e}", level="warning")
                continue
    
    async def _extract_additional_elements(self, page, section_name):
        """Extract additional elements from current page section"""
        
        # Additional forms from this section
        forms = await page.query_selector_all('form')
        for form in forms[:3]:
            action = await form.get_attribute('action')
            method = await form.get_attribute('method') or 'get'
            
            if action and not any(f['action'] == action for f in self.discovered_forms_detailed):
                inputs = await form.query_selector_all('input, select, textarea')
                form_inputs = []
                for inp in inputs[:10]:
                    inp_type = await inp.get_attribute('type') or 'text'
                    inp_name = await inp.get_attribute('name') or ''
                    if inp_name:
                        form_inputs.append({
                            'type': inp_type,
                            'name': inp_name,
                            'section': section_name
                        })
                
                self.discovered_forms_detailed.append({
                    'action': action,
                    'method': method.lower(),
                    'inputs': form_inputs,
                    'section': section_name,
                    'form_type': self._classify_form_type(form_inputs)
                })
        
        # Additional interactive elements
        interactive_elements = await page.query_selector_all('button, [role="button"], .interactive')
        for element in interactive_elements[:10]:
            text = await element.inner_text() if element else ""
            if text.strip() and not any(btn['text'] == text.strip() for btn in self.discovered_buttons):
                self.discovered_buttons.append({
                    'text': text.strip(),
                    'section': section_name,
                    'type': 'section_button'
                })
    
    def _generate_universal_test_cases(self, url: str, session_hash: str) -> List[TestCase]:
        """Generate comprehensive test cases for ANY website based on discovered content"""
        log_for_frontend("🧪 Generating universal test cases...")
        
        test_cases = []
        test_id_counter = 1
        
        # 1. Website type-specific test cases
        type_specific_cases = self._generate_website_type_specific_tests(url, session_hash, test_id_counter)
        test_cases.extend(type_specific_cases)
        test_id_counter += len(type_specific_cases)
        
        # 2. Navigation and structure tests
        navigation_cases = self._generate_navigation_tests(url, session_hash, test_id_counter)
        test_cases.extend(navigation_cases)
        test_id_counter += len(navigation_cases)
        
        # 3. Form functionality tests
        form_cases = self._generate_form_tests(url, session_hash, test_id_counter)
        test_cases.extend(form_cases)
        test_id_counter += len(form_cases)
        
        # 4. Interactive element tests
        interactive_cases = self._generate_interactive_tests(url, session_hash, test_id_counter)
        test_cases.extend(interactive_cases)
        test_id_counter += len(interactive_cases)
        
        # 5. Content and media tests
        content_cases = self._generate_content_tests(url, session_hash, test_id_counter)
        test_cases.extend(content_cases)
        test_id_counter += len(content_cases)
        
        # 6. Feature-specific tests
        feature_cases = self._generate_feature_specific_tests(url, session_hash, test_id_counter)
        test_cases.extend(feature_cases)
        test_id_counter += len(feature_cases)
        
        # 7. Performance and accessibility tests
        performance_cases = self._generate_performance_tests(url, session_hash, test_id_counter)
        test_cases.extend(performance_cases)
        test_id_counter += len(performance_cases)
        
        # 8. Cross-browser and responsive tests
        compatibility_cases = self._generate_compatibility_tests(url, session_hash, test_id_counter)
        test_cases.extend(compatibility_cases)
        test_id_counter += len(compatibility_cases)
        
        # 9. ENHANCED: Additional generic tests for maximum coverage
        generic_cases = self._generate_generic_fallback_tests(url, session_hash, test_id_counter)
        test_cases.extend(generic_cases)
        test_id_counter += len(generic_cases)
        
        # 10. ENHANCED: Link discovery tests
        link_cases = self._generate_link_tests(url, session_hash, test_id_counter)
        test_cases.extend(link_cases)
        test_id_counter += len(link_cases)
        
        # 11. ENHANCED: SEO and meta tests
        seo_cases = self._generate_seo_tests(url, session_hash, test_id_counter)
        test_cases.extend(seo_cases)
        test_id_counter += len(seo_cases)
        
        log_for_frontend(f"✅ Generated {len(test_cases)} comprehensive test cases")
        log_for_frontend(f"   🎯 Website type: {self.website_type}")
        log_for_frontend(f"   ⚙️ Features detected: {len(self.website_features)}")
        log_for_frontend(f"   📋 Forms: {len(self.discovered_forms_detailed)}")
        log_for_frontend(f"   🔘 Interactive elements: {len(self.discovered_buttons)}")
        log_for_frontend(f"   🔗 Navigation links: {len(self.discovered_links)}")
        log_for_frontend(f"   📦 Content items: {len(self.discovered_products)}")
        log_for_frontend(f"   🎥 Media elements: {len(self.discovered_media)}")
        log_for_frontend(f"   📃 Content sections: {len(self.discovered_content_sections)}")
        log_for_frontend(f"   🔍 Navigation menus: {len(self.discovered_navigation_menus)}")
        
        return test_cases
    
    def _generate_website_type_specific_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate tests specific to the detected website type"""
        test_cases = []
        counter = start_counter
        
        if self.website_type == 'ecommerce':
            # E-commerce specific tests
            for i, product in enumerate(self.discovered_products[:5]):
                test_case = TestCase(
                    id=f"ecommerce_product_{session_hash[:8]}_{counter}",
                    title=f"E-commerce Product Test: {product['title'][:50]}",
                    description=f"Test product interaction for '{product['title']}'",
                                        steps=[
                        f"Navigate to {url}",
                        f"Locate product: {product['title']}",
                        f"Verify product information display",
                        f"Test product interaction features",
                        f"Verify price display: {product['price']}"
                    ],
                    expectedResult=f"Product '{product['title']}' should be accessible with correct information",
                    priority="High",
                    category="functional"
                )
                test_cases.append(test_case)
                counter += 1
        
        elif self.website_type == 'news_blog':
            # News/Blog specific tests
            for i, content in enumerate(self.discovered_content_sections[:3]):
                test_case = TestCase(
                    id=f"news_content_{session_hash[:8]}_{counter}",
                    title=f"News/Blog Content Test: Article {i+1}",
                    description=f"Test news article or blog post readability and navigation",
                                        steps=[
                        f"Navigate to {url}",
                        f"Locate content section with {content['text_length']} characters",
                        f"Verify content readability",
                        f"Test content navigation",
                        f"Verify content structure"
                    ],
                    expectedResult="Content should be readable and properly structured",
                    priority="High",
                    category="functional"
                )
                test_cases.append(test_case)
                counter += 1
        
        elif self.website_type == 'social_media':
            # Social media specific tests
            if 'user_authentication' in self.website_features:
                test_case = TestCase(
                    id=f"social_auth_{session_hash[:8]}_{counter}",
                    title="Social Media Authentication Test",
                    description="Test user authentication and profile features",
                                        steps=[
                        f"Navigate to {url}",
                        "Locate login/authentication features",
                        "Test login form accessibility",
                        "Verify registration options",
                        "Test social authentication methods"
                    ],
                    expectedResult="Authentication features should be functional and accessible",
                    priority="High",
                    category="security"
                )
                test_cases.append(test_case)
                counter += 1
        
        # Add more website type-specific tests for other types...
        
        return test_cases
    
    def _generate_navigation_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate navigation tests based on discovered navigation elements"""
        test_cases = []
        counter = start_counter
        
        # Enhanced navigation menu tests
        for i, nav_menu in enumerate(self.discovered_navigation_menus[:3]):
            for j, link in enumerate(nav_menu['links'][:5]):
                test_case = TestCase(
                    id=f"navigation_{session_hash[:8]}_{counter}",
                    title=f"Navigation Test: {link['text']}",
                    description=f"Test navigation to '{link['text']}' section",
                                        steps=[
                        f"Navigate to {url}",
                        f"Locate navigation menu",
                        f"Click on '{link['text']}' link",
                        f"Verify navigation to: {link['href']}",
                        f"Verify page loads correctly",
                        f"Verify navigation consistency"
                    ],
                    expectedResult=f"Navigation to '{link['text']}' should work correctly",
                    priority="Medium",
                    category="functional"
                )
                test_cases.append(test_case)
                counter += 1
        
        # ENHANCED: If no navigation menus found, create generic navigation tests
        if not self.discovered_navigation_menus and self.discovered_links:
            # Create tests for main links found
            main_links = [link for link in self.discovered_links if link['text'] and len(link['text']) > 2][:5]
            for link in main_links:
                test_case = TestCase(
                    id=f"link_nav_{session_hash[:8]}_{counter}",
                    title=f"Link Navigation Test: {link['text'][:30]}",
                    description=f"Test navigation functionality for discovered link",
                    steps=[
                        f"Navigate to {url}",
                        f"Locate link: '{link['text']}'",
                        f"Click on link",
                        f"Verify navigation to: {link['href']}",
                        f"Verify page responds correctly",
                        f"Test back navigation"
                    ],
                    expectedResult=f"Link navigation should work correctly",
                    priority="Medium", 
                    category="functional"
                )
                test_cases.append(test_case)
                counter += 1
        
        # ENHANCED: Always add a general navigation test
        if not test_cases:  # Fallback if no specific navigation found
            test_case = TestCase(
                id=f"general_nav_{session_hash[:8]}_{counter}",
                title="General Website Navigation Test",
                description="Test general website navigation and structure",
                steps=[
                    f"Navigate to {url}",
                    "Explore main website areas",
                    "Test any clickable navigation elements",
                    "Verify page transitions work",
                    "Test browser back/forward functionality",
                    "Verify consistent navigation behavior"
                ],
                expectedResult="Website navigation should be functional and consistent",
                priority="Medium",
                category="functional"
            )
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_form_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate form tests based on discovered forms"""
        test_cases = []
        counter = start_counter
        
        # Test discovered forms
        for form in self.discovered_forms_detailed[:5]:
            test_case = TestCase(
                id=f"form_{session_hash[:8]}_{counter}",
                title=f"Form Test: {form['form_type'].title()} ({form['input_count']} fields)",
                description=f"Test {form['form_type']} form functionality with {form['input_count']} input fields",
                                steps=[
                    f"Navigate to {url}",
                    f"Locate {form['form_type']} form",
                    f"Verify form has {form['input_count']} input fields",
                    f"Test form field accessibility",
                    f"Fill form with test data",
                    f"Test form validation",
                    f"Test form submission to: {form['action']}"
                ],
                expectedResult=f"{form['form_type'].title()} form should be functional with proper validation",
                priority="High" if form['form_type'] in ['login_registration', 'contact_form'] else "medium",
                category=f"validation"
            )
            test_cases.append(test_case)
            counter += 1
        
        # ENHANCED: If no detailed forms found but basic forms exist, test them
        if not self.discovered_forms_detailed and self.discovered_forms:
            for form in self.discovered_forms[:3]:
                test_case = TestCase(
                    id=f"basic_form_{session_hash[:8]}_{counter}",
                    title=f"Basic Form Test",
                    description=f"Test basic form functionality",
                    steps=[
                        f"Navigate to {url}",
                        "Locate form element",
                        "Test form field interactions",
                        "Attempt form validation",
                        "Test form submission",
                        "Verify form response"
                    ],
                    expectedResult="Form should be functional and responsive",
                    priority="Medium",
                    category="validation"
                )
                test_cases.append(test_case)
                counter += 1
        
        # ENHANCED: If no forms found but inputs exist, test them
        if not test_cases and self.discovered_inputs:
            test_case = TestCase(
                id=f"input_test_{session_hash[:8]}_{counter}",
                title=f"Input Elements Test ({len(self.discovered_inputs)} inputs)",
                description="Test individual input elements functionality",
                steps=[
                    f"Navigate to {url}",
                    f"Test {len(self.discovered_inputs)} discovered input elements",
                    "Verify input field accessibility",
                    "Test input field interactions",
                    "Test input validation if present",
                    "Verify input responsiveness"
                ],
                expectedResult="All input elements should be functional and accessible",
                priority="Medium",
                category="validation"
            )
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_interactive_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate tests for interactive elements"""
        test_cases = []
        counter = start_counter
        
        # Button tests for important buttons
        important_buttons = [btn for btn in self.discovered_buttons 
                           if any(keyword in btn['text'].lower() 
                                for keyword in ['submit', 'search', 'buy', 'add', 'contact', 'login'])][:10]
        
        for button in important_buttons:
            test_case = TestCase(
                id=f"button_{session_hash[:8]}_{counter}",
                title=f"Button Test: {button['text']}",
                description=f"Test button functionality for '{button['text']}'",
                                steps=[
                    f"Navigate to {url}",
                    f"Locate button: {button['text']}",
                    f"Verify button is clickable",
                    f"Click button: {button['text']}",
                    f"Verify expected action occurs",
                    f"Test button responsiveness"
                ],
                expectedResult=f"Button '{button['text']}' should function correctly",
                priority="Medium",
                category="functional"
            )
            test_cases.append(test_case)
            counter += 1
        
        # ENHANCED: Test all buttons if no important ones found
        if not important_buttons and self.discovered_buttons:
            general_buttons = self.discovered_buttons[:5]
            for button in general_buttons:
                test_case = TestCase(
                    id=f"gen_button_{session_hash[:8]}_{counter}",
                    title=f"General Button Test: {button['text'][:30]}",
                    description=f"Test general button functionality",
                    steps=[
                        f"Navigate to {url}",
                        f"Locate button: {button['text']}",
                        f"Test button interaction",
                        f"Verify button click response",
                        f"Test button accessibility",
                        f"Verify button visual feedback"
                    ],
                    expectedResult="Button should be functional and responsive",
                    priority="Medium",
                    category="functional"
                )
                test_cases.append(test_case)
                counter += 1
        
        # ENHANCED: Test other interactive elements
        if self.discovered_interactive_elements:
            test_case = TestCase(
                id=f"interactive_{session_hash[:8]}_{counter}",
                title=f"Interactive Elements Test ({len(self.discovered_interactive_elements)} elements)",
                description="Test various interactive elements on the website",
                steps=[
                    f"Navigate to {url}",
                    f"Test {len(self.discovered_interactive_elements)} interactive elements",
                    "Verify element responsiveness",
                    "Test hover and focus states",
                    "Test keyboard accessibility",
                    "Verify interactive feedback"
                ],
                expectedResult="All interactive elements should be functional and accessible",
                priority="Medium",
                category="functional"
            )
            test_cases.append(test_case)
            counter += 1
        
        # ENHANCED: Fallback test if no interactive elements found
        if not test_cases:
            test_case = TestCase(
                id=f"fallback_interactive_{session_hash[:8]}_{counter}",
                title="General Interactivity Test",
                description="Test general website interactivity and user interface",
                steps=[
                    f"Navigate to {url}",
                    "Identify any clickable elements",
                    "Test mouse hover interactions",
                    "Test keyboard navigation",
                    "Verify focus indicators",
                    "Test basic user interactions"
                ],
                expectedResult="Website should provide good user interaction experience",
                priority="Medium",
                category="ui"
            )
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_content_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate tests for content and media elements"""
        test_cases = []
        counter = start_counter
        
        # Media tests
        if self.discovered_media:
            test_case = TestCase(
                id=f"media_{session_hash[:8]}_{counter}",
                title=f"Media Content Test ({len(self.discovered_media)} elements)",
                description=f"Test media elements including images, videos, and embedded content",
                                steps=[
                    f"Navigate to {url}",
                    f"Verify {len(self.discovered_media)} media elements load correctly",
                    f"Test image accessibility and alt text",
                    f"Test video/audio playback if present",
                    f"Verify media responsiveness",
                    f"Test media loading performance"
                ],
                expectedResult="All media elements should load correctly and be accessible",
                priority="Medium",
                category="functional"
            )
            test_cases.append(test_case)
            counter += 1
        
        # ENHANCED: Test content sections
        if self.discovered_content_sections:
            test_case = TestCase(
                id=f"content_{session_hash[:8]}_{counter}",
                title=f"Content Structure Test ({len(self.discovered_content_sections)} sections)",
                description="Test website content structure and readability",
                steps=[
                    f"Navigate to {url}",
                    f"Verify {len(self.discovered_content_sections)} content sections",
                    "Test content readability and structure",
                    "Verify heading hierarchy",
                    "Test content accessibility",
                    "Verify content layout and formatting"
                ],
                expectedResult="Content should be well-structured and accessible",
                priority="Medium",
                category="functional"
            )
            test_cases.append(test_case)
            counter += 1
        
        # ENHANCED: Test images specifically if found
        if self.discovered_images:
            test_case = TestCase(
                id=f"images_{session_hash[:8]}_{counter}",
                title=f"Image Loading Test ({len(self.discovered_images)} images)",
                description="Test image loading and accessibility",
                steps=[
                    f"Navigate to {url}",
                    f"Verify {len(self.discovered_images)} images load correctly",
                    "Test image alt text for accessibility",
                    "Verify image sizes and optimization",
                    "Test image responsiveness",
                    "Check for broken image links"
                ],
                expectedResult="All images should load correctly with proper accessibility",
                priority="Medium",
                category="ui"
            )
            test_cases.append(test_case)
            counter += 1
        
        # ENHANCED: Test products if discovered
        if self.discovered_products:
            test_case = TestCase(
                id=f"products_{session_hash[:8]}_{counter}",
                title=f"Product/Item Display Test ({len(self.discovered_products)} items)",
                description="Test product or item display functionality",
                steps=[
                    f"Navigate to {url}",
                    f"Verify {len(self.discovered_products)} products/items display correctly",
                    "Test product information visibility",
                    "Verify product images and descriptions",
                    "Test product interaction elements",
                    "Verify product layout and formatting"
                ],
                expectedResult="All products/items should display correctly with proper information",
                priority="High",
                category="functional"
            )
            test_cases.append(test_case)
            counter += 1
        
        return test_cases
        
        return test_cases
    
    def _generate_feature_specific_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate tests for specific features detected"""
        test_cases = []
        counter = start_counter
        
        for feature in self.website_features:
            if feature == 'search_functionality':
                test_case = TestCase(
                    id=f"search_{session_hash[:8]}_{counter}",
                    title="Search Functionality Test",
                    description="Test website search functionality",
                                        steps=[
                        f"Navigate to {url}",
                        "Locate search input field",
                        "Enter test search query",
                        "Execute search",
                        "Verify search results display",
                        "Test search result relevance"
                    ],
                    expectedResult="Search functionality should work correctly and return relevant results",
                    priority="High",
                    category="functional"
                )
                test_cases.append(test_case)
                counter += 1
            
            elif feature == 'social_sharing':
                test_case = TestCase(
                    id=f"social_{session_hash[:8]}_{counter}",
                    title="Social Sharing Test",
                    description="Test social media sharing functionality",
                                        steps=[
                        f"Navigate to {url}",
                        "Locate social sharing buttons",
                        "Test social media links",
                        "Verify sharing functionality",
                        "Test social platform integration"
                    ],
                    expectedResult="Social sharing features should be functional",
                    priority="Basic",
                    category="functional"
                )
                test_cases.append(test_case)
                counter += 1
        
        return test_cases
    
    def _generate_performance_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate performance and accessibility tests"""
        test_cases = []
        counter = start_counter
        
        # Performance test
        test_case = TestCase(
            id=f"performance_{session_hash[:8]}_{counter}",
            title="Website Performance Test",
            description="Test website loading performance and responsiveness",
                        steps=[
                f"Navigate to {url}",
                "Measure page load time",
                "Test page responsiveness",
                "Verify resource loading efficiency",
                "Test scrolling performance",
                "Measure time to interactive"
            ],
            expectedResult="Website should load within acceptable time limits with good performance",
            priority="Medium",
            category="performance"
        )
        test_cases.append(test_case)
        counter += 1
        
        # Accessibility test
        test_case = TestCase(
            id=f"accessibility_{session_hash[:8]}_{counter}",
            title="Website Accessibility Test",
            description="Test website accessibility features and compliance",
                        steps=[
                f"Navigate to {url}",
                "Test keyboard navigation",
                "Verify alt text for images",
                "Test screen reader compatibility",
                "Verify color contrast",
                "Test accessibility standards compliance"
            ],
            expectedResult="Website should be accessible and comply with accessibility standards",
            priority="Medium",
            category="ui"
        )
        test_cases.append(test_case)
        
        return test_cases
    
    def _generate_compatibility_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate cross-browser and responsive design tests"""
        test_cases = []
        counter = start_counter
        
        if self.responsive_design:
            test_case = TestCase(
                id=f"responsive_{session_hash[:8]}_{counter}",
                title="Responsive Design Test",
                description="Test website responsiveness across different screen sizes",
                                steps=[
                    f"Navigate to {url}",
                    "Test desktop view (1920x1080)",
                    "Test tablet view (768x1024)",
                    "Test mobile view (375x667)",
                    "Verify layout adaptability",
                    "Test touch interactions on mobile"
                ],
                expectedResult="Website should be responsive and work well on all device sizes",
                priority="High",
                category="ui"
            )
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_generic_fallback_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate generic fallback tests to ensure maximum test case generation"""
        test_cases = []
        counter = start_counter
        
        # Generic UI/UX tests that work for any website
        generic_tests = [
            {
                "title": "Page Load and Rendering Test",
                "description": "Test basic page functionality and rendering",
                "steps": [
                    f"Navigate to {url}",
                    "Verify page loads completely",
                    "Check page title and favicon",
                    "Verify page content is visible",
                    "Test page scrolling functionality",
                    "Verify basic page structure"
                ],
                "category": "functional"
            },
            {
                "title": "Header and Footer Test",
                "description": "Test website header and footer elements",
                "steps": [
                    f"Navigate to {url}",
                    "Locate and verify header elements",
                    "Test header navigation if present",
                    "Locate and verify footer elements",
                    "Test footer links if present",
                    "Verify header/footer consistency"
                ],
                "category": "ui"
            },
            {
                "title": "Text Content and Typography Test",
                "description": "Test text readability and typography",
                "steps": [
                    f"Navigate to {url}",
                    "Verify text content is readable",
                    "Check font sizes and typography",
                    "Test text selection functionality",
                    "Verify text contrast and visibility",
                    "Test text rendering across elements"
                ],
                "category": "ui"
            },
            {
                "title": "Image and Visual Elements Test",
                "description": "Test visual elements and image loading",
                "steps": [
                    f"Navigate to {url}",
                    "Verify images load correctly",
                    "Test image alt text accessibility",
                    "Check visual element alignment",
                    "Test image responsiveness",
                    "Verify visual hierarchy"
                ],
                "category": "ui"
            },
            {
                "title": "Browser Compatibility Test",
                "description": "Test basic browser functionality",
                "steps": [
                    f"Navigate to {url}",
                    "Test back/forward browser buttons",
                    "Test page refresh functionality",
                    "Verify URL structure and routing",
                    "Test bookmark functionality",
                    "Verify browser console for errors"
                ],
                "category": "functional"
            }
        ]
        
        for test_data in generic_tests:
            test_case = TestCase(
                id=f"generic_{session_hash[:8]}_{counter}",
                title=test_data["title"],
                description=test_data["description"],
                steps=test_data["steps"],
                expectedResult=f"{test_data['title']} should pass without issues",
                priority="Medium",
                category=test_data["category"]
            )
            test_cases.append(test_case)
            counter += 1
        
        return test_cases
    
    def _generate_link_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate tests for discovered links"""
        test_cases = []
        counter = start_counter
        
        # Test top 5 most important links
        important_links = [link for link in self.discovered_links 
                          if link['href'] and not link['href'].startswith('javascript:')][:5]
        
        if important_links:
            test_case = TestCase(
                id=f"links_{session_hash[:8]}_{counter}",
                title=f"Link Navigation Test ({len(important_links)} links)",
                description=f"Test navigation and functionality of discovered links",
                steps=[
                    f"Navigate to {url}",
                    "Verify all important links are clickable",
                    f"Test navigation to {len(important_links)} discovered links",
                    "Verify link destinations load correctly",
                    "Test link hover states and interactions",
                    "Verify no broken links exist"
                ],
                expectedResult="All important links should be functional and lead to valid destinations",
                priority="Medium",
                category="functional"
            )
            test_cases.append(test_case)
            counter += 1
        
        # If we have many links, create a broken link test
        if len(self.discovered_links) > 10:
            test_case = TestCase(
                id=f"broken_links_{session_hash[:8]}_{counter}",
                title=f"Broken Link Detection Test ({len(self.discovered_links)} total links)",
                description="Test for broken or invalid links on the website",
                steps=[
                    f"Navigate to {url}",
                    f"Scan all {len(self.discovered_links)} discovered links",
                    "Test each link for validity",
                    "Identify any 404 or error responses",
                    "Verify external links open correctly",
                    "Test link redirects and final destinations"
                ],
                expectedResult="No broken links should be found on the website",
                priority="Medium",
                category="functional"
            )
            test_cases.append(test_case)
            counter += 1
        
        return test_cases
    
    def _generate_seo_tests(self, url: str, session_hash: str, start_counter: int) -> List[TestCase]:
        """Generate SEO and meta tag tests"""
        test_cases = []
        counter = start_counter
        
        # SEO fundamentals test
        test_case = TestCase(
            id=f"seo_{session_hash[:8]}_{counter}",
            title="SEO and Meta Tags Test",
            description="Test website SEO fundamentals and meta tags",
            steps=[
                f"Navigate to {url}",
                "Verify page has proper title tag",
                "Check for meta description tag",
                "Verify heading structure (H1, H2, etc.)",
                "Test meta keywords if present",
                "Verify canonical URL structure"
            ],
            expectedResult="Website should have proper SEO meta tags and structure",
            priority="Medium",
            category="functional"
        )
        test_cases.append(test_case)
        counter += 1
        
        # Social media meta tags test
        test_case = TestCase(
            id=f"social_meta_{session_hash[:8]}_{counter}",
            title="Social Media Meta Tags Test",
            description="Test Open Graph and Twitter meta tags",
            steps=[
                f"Navigate to {url}",
                "Check for Open Graph meta tags",
                "Verify Twitter Card meta tags",
                "Test social sharing preview",
                "Verify og:image and twitter:image",
                "Test social media integration"
            ],
            expectedResult="Website should have proper social media meta tags",
            priority="Basic",
            category="functional"
        )
        test_cases.append(test_case)
        
        return test_cases
    
    async def _analyze_with_requests(self, url: str, session_hash: str) -> List[TestCase]:
        """Fallback analysis using requests and BeautifulSoup"""
        print("🔄 Using requests/BeautifulSoup fallback analysis...")
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract basic elements
            self._extract_basic_elements_soup(soup, url)
            
            # Detect website type from content
            page_text = soup.get_text()
            title = soup.title.string if soup.title else ""
            description = ""
            
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc:
                description = meta_desc.get('content', '')
            
            self.website_type = self._detect_universal_website_type(url, title, description, page_text)
            self.discovered_website_type = self.website_type  # Update alias
            
            # Generate test cases
            test_cases = self._generate_universal_test_cases(url, session_hash)
            
            return test_cases
            
        except Exception as e:
            print(f"❌ Fallback analysis error: {e}")
            return self._generate_minimal_test_cases(url, session_hash)
    
    def _extract_basic_elements_soup(self, soup, base_url):
        """Extract basic elements using BeautifulSoup"""
        
        # Extract links
        for link in soup.find_all('a', href=True)[:30]:
            text = link.get_text().strip()
            href = link['href']
            if text and href:
                self.discovered_links.append({
                    'text': text,
                    'href': urljoin(base_url, href),
                    'type': self._classify_link_type(text, href),
                    'internal': self._is_internal_link(href, base_url)
                })
        
        # Extract forms
        for form in soup.find_all('form')[:5]:
            action = form.get('action', '')
            method = form.get('method', 'get')
            
            inputs = form.find_all(['input', 'select', 'textarea'])
            form_inputs = []
            for inp in inputs:
                inp_type = inp.get('type', 'text')
                inp_name = inp.get('name', '')
                if inp_name:
                    form_inputs.append({
                        'type': inp_type,
                        'name': inp_name
                    })
            
            self.discovered_forms_detailed.append({
                'action': action,
                'method': method.lower(),
                'inputs': form_inputs,
                'input_count': len(form_inputs),  # Add missing field
                'form_type': self._classify_form_type(form_inputs)
            })
        
        # Extract buttons
        for button in soup.find_all(['button', 'input'], type=['button', 'submit'])[:15]:
            text = button.get_text().strip() or button.get('value', '')
            if text:
                self.discovered_buttons.append({
                    'text': text,
                    'type': button.get('type', 'button')
                })
    
    def _generate_minimal_test_cases(self, url: str, session_hash: str) -> List[TestCase]:
        """Generate minimal test cases as fallback"""
        return [
            TestCase(
                id=f"basic_{session_hash[:8]}_1",
                title="Basic Website Load Test",
                description="Test basic website loading and accessibility",
                                steps=[
                    f"Navigate to {url}",
                    "Verify page loads successfully",
                    "Check for basic website elements",
                    "Verify page is responsive"
                ],
                expectedResult="Website should load correctly with basic functionality",
                priority="High",
                category="functional"
            )
        ]

# Factory function for API use
def create_universal_analyzer():
    """Create a fresh universal website analyzer instance"""
    return UniversalRealWebsiteAnalyzer()
