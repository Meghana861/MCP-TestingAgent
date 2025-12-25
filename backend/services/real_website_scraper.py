import asyncio
import re
from typing import List, Dict, Any
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("Playwright not available")

class RealWebsiteScraper:
    """Real website content scraper that extracts actual features and content"""
    
    def __init__(self):
        self.timeout = 30000
        
    async def scrape_website_content(self, url: str) -> Dict[str, Any]:
        """Scrape and analyze actual website content"""
        print(f"[RealScraper] Starting real content analysis for: {url}")
        
        try:
            if PLAYWRIGHT_AVAILABLE:
                return await self._playwright_scrape(url)
            else:
                return await self._fallback_scrape(url)
                
        except Exception as e:
            print(f"[RealScraper] Scraping failed: {str(e)}")
            return self._create_fallback_analysis(url)
    
    async def _playwright_scrape(self, url: str) -> Dict[str, Any]:
        """Use Playwright for comprehensive content scraping"""
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                print(f"[RealScraper] Loading page: {url}")
                await page.goto(url, wait_until="networkidle", timeout=self.timeout)
                
                # Extract comprehensive content
                content = await self._extract_comprehensive_content(page, url)
                
                await browser.close()
                return content
                
            except Exception as e:
                await browser.close()
                print(f"[RealScraper] Playwright scraping failed: {str(e)}")
                return self._create_fallback_analysis(url)
    
    async def _extract_comprehensive_content(self, page, url: str) -> Dict[str, Any]:
        """Extract all relevant content from the page"""
        
        # Get page content
        html_content = await page.content()
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract basic info
        title = await page.title()
        page_text = soup.get_text()
        
        print(f"[RealScraper] Extracted page title: {title}")
        print(f"[RealScraper] Page content length: {len(page_text)} characters")
        
        # Analyze page content
        analysis = {
            'url': url,
            'title': title,
            'domain': urlparse(url).netloc,
            'content_length': len(page_text),
            'raw_text': page_text[:2000],  # First 2000 chars for analysis
            
            # Website identification
            'website_type': self._identify_website_type(title, page_text, url),
            'business_category': self._identify_business_category(title, page_text, url),
            
            # Features detected
            'features': self._detect_features(soup, page_text),
            'navigation': self._extract_navigation(soup),
            'forms': self._extract_forms(soup),
            'buttons': self._extract_buttons(soup),
            'links': self._extract_key_links(soup, url),
            
            # Content analysis
            'main_sections': self._identify_main_sections(soup, page_text),
            'call_to_actions': self._identify_ctas(soup, page_text),
            'user_flows': self._identify_user_flows(soup, page_text, title),
        }
        
        print(f"[RealScraper] Detected website type: {analysis['website_type']}")
        print(f"[RealScraper] Detected features: {len(analysis['features'])}")
        
        return analysis
    
    def _identify_website_type(self, title: str, content: str, url: str) -> str:
        """Identify the type of website based on content"""
        title_lower = title.lower()
        content_lower = content.lower()
        domain = urlparse(url).netloc.lower()
        
        # Database/Backend (check first - more specific)
        if any(word in title_lower or word in content_lower for word in 
               ['postgres', 'postgresql', 'database', 'sql', 'backend', 'supabase', 'firebase']):
            return 'database_service'
        
        # Developer Platform (check before SaaS - more specific)
        if any(word in title_lower or word in content_lower for word in 
               ['developer', 'api', 'sdk', 'github', 'coding', 'programming']):
            return 'developer_platform'
        
        # SaaS/Platform (check before e-commerce)
        if any(word in title_lower or word in content_lower for word in 
               ['platform', 'dashboard', 'saas', 'software', 'service', 'cloud']):
            return 'saas_platform'
        
        # E-commerce (more specific keywords to avoid false positives)
        if any(word in title_lower or word in content_lower for word in 
               ['shop', 'store', 'buy now', 'add to cart', 'checkout', 'shopping cart', 'ecommerce', 'online store']):
            return 'ecommerce'
        
        # Blog/News
        if any(word in title_lower or word in content_lower for word in 
               ['blog', 'news', 'article', 'post', 'read more', 'latest']):
            return 'blog_news'
        
        # Portfolio/Agency
        if any(word in title_lower or word in content_lower for word in 
               ['portfolio', 'agency', 'design', 'creative', 'work', 'project']):
            return 'portfolio_agency'
        
        # Social/Community
        if any(word in title_lower or word in content_lower for word in 
               ['social', 'community', 'connect', 'share', 'profile', 'follow']):
            return 'social_platform'
        
        return 'general_website'
    
    def _identify_business_category(self, title: str, content: str, url: str) -> str:
        """Identify business category"""
        content_lower = content.lower()
        
        categories = {
            'technology': ['tech', 'software', 'api', 'developer', 'code', 'programming'],
            'finance': ['bank', 'finance', 'payment', 'money', 'investment', 'crypto'],
            'healthcare': ['health', 'medical', 'doctor', 'hospital', 'clinic', 'medicine'],
            'education': ['education', 'learn', 'course', 'university', 'school', 'training'],
            'retail': ['retail', 'shopping', 'store', 'buy', 'sell', 'product'],
            'media': ['media', 'news', 'entertainment', 'video', 'music', 'content'],
        }
        
        for category, keywords in categories.items():
            if any(keyword in content_lower for keyword in keywords):
                return category
        
        return 'general'
    
    def _detect_features(self, soup: BeautifulSoup, content: str) -> List[str]:
        """Detect website features based on content analysis"""
        features = []
        content_lower = content.lower()
        
        # Authentication features
        if any(word in content_lower for word in ['login', 'sign in', 'register', 'sign up', 'account']):
            features.append('authentication')
        
        # Search functionality
        if soup.find('input', {'type': 'search'}) or 'search' in content_lower:
            features.append('search')
        
        # Contact features
        if any(word in content_lower for word in ['contact', 'support', 'help', 'email']):
            features.append('contact_support')
        
        # E-commerce features
        if any(word in content_lower for word in ['cart', 'checkout', 'payment', 'buy now', 'add to cart']):
            features.append('ecommerce')
        
        # Documentation
        if any(word in content_lower for word in ['docs', 'documentation', 'api reference', 'guide']):
            features.append('documentation')
        
        # Pricing
        if any(word in content_lower for word in ['pricing', 'plans', 'subscription', 'free trial']):
            features.append('pricing')
        
        # Dashboard/Admin
        if any(word in content_lower for word in ['dashboard', 'admin', 'panel', 'control']):
            features.append('dashboard')
        
        # Database/Storage
        if any(word in content_lower for word in ['database', 'storage', 'data', 'postgres', 'mysql']):
            features.append('database')
        
        # API features
        if any(word in content_lower for word in ['api', 'webhook', 'integration', 'endpoint']):
            features.append('api')
        
        return features
    
    def _extract_navigation(self, soup: BeautifulSoup) -> List[Dict[str, str]]:
        """Extract navigation items"""
        nav_items = []
        
        # Look for navigation elements
        nav_selectors = ['nav', '[role="navigation"]', '.nav', '.navigation', '.menu']
        
        for selector in nav_selectors:
            nav_elements = soup.select(selector)
            for nav in nav_elements:
                links = nav.find_all('a', href=True)
                for link in links[:10]:  # Limit to first 10
                    text = link.get_text(strip=True)
                    href = link.get('href', '')
                    if text and len(text) < 50:  # Reasonable nav item length
                        nav_items.append({'text': text, 'href': href})
        
        return nav_items[:15]  # Return max 15 nav items
    
    def _extract_forms(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract form information"""
        forms = []
        
        for form in soup.find_all('form')[:5]:  # Max 5 forms
            form_data = {
                'action': form.get('action', ''),
                'method': form.get('method', 'get'),
                'inputs': []
            }
            
            for input_elem in form.find_all(['input', 'select', 'textarea'])[:10]:
                input_data = {
                    'type': input_elem.get('type', 'text'),
                    'name': input_elem.get('name', ''),
                    'placeholder': input_elem.get('placeholder', ''),
                    'required': input_elem.has_attr('required')
                }
                form_data['inputs'].append(input_data)
            
            forms.append(form_data)
        
        return forms
    
    def _extract_buttons(self, soup: BeautifulSoup) -> List[str]:
        """Extract button texts"""
        buttons = []
        
        for button in soup.find_all(['button', 'input[type="submit"]', 'input[type="button"]'])[:15]:
            text = button.get_text(strip=True) or button.get('value', '')
            if text and len(text) < 50:
                buttons.append(text)
        
        return buttons
    
    def _extract_key_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
        """Extract important links"""
        links = []
        
        for link in soup.find_all('a', href=True)[:20]:
            text = link.get_text(strip=True)
            href = link.get('href', '')
            
            if text and len(text) < 100 and href:
                # Convert relative URLs to absolute
                if href.startswith('/'):
                    href = urljoin(base_url, href)
                
                links.append({'text': text, 'href': href})
        
        return links
    
    def _identify_main_sections(self, soup: BeautifulSoup, content: str) -> List[str]:
        """Identify main content sections"""
        sections = []
        
        # Look for headings
        for heading in soup.find_all(['h1', 'h2', 'h3'])[:10]:
            text = heading.get_text(strip=True)
            if text and len(text) < 100:
                sections.append(text)
        
        return sections
    
    def _identify_ctas(self, soup: BeautifulSoup, content: str) -> List[str]:
        """Identify call-to-action elements"""
        ctas = []
        content_lower = content.lower()
        
        # Common CTA patterns
        cta_patterns = [
            'get started', 'sign up', 'try free', 'start trial', 'learn more',
            'contact us', 'buy now', 'shop now', 'download', 'subscribe'
        ]
        
        for pattern in cta_patterns:
            if pattern in content_lower:
                ctas.append(pattern)
        
        return ctas[:10]
    
    def _identify_user_flows(self, soup: BeautifulSoup, content: str, title: str) -> List[str]:
        """Identify potential user flows based on content"""
        flows = []
        content_lower = content.lower()
        
        # Authentication flow
        if any(word in content_lower for word in ['login', 'register', 'sign up']):
            flows.append('user_authentication')
        
        # Onboarding flow
        if any(word in content_lower for word in ['getting started', 'setup', 'onboarding', 'tutorial']):
            flows.append('user_onboarding')
        
        # Purchase flow
        if any(word in content_lower for word in ['buy', 'purchase', 'checkout', 'payment']):
            flows.append('purchase_flow')
        
        # Support flow
        if any(word in content_lower for word in ['support', 'help', 'contact', 'faq']):
            flows.append('support_flow')
        
        return flows
    
    async def _fallback_scrape(self, url: str) -> Dict[str, Any]:
        """Fallback scraping method without Playwright"""
        import requests
        
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            title = soup.title.string if soup.title else 'Unknown Website'
            content = soup.get_text()
            
            return {
                'url': url,
                'title': title,
                'domain': urlparse(url).netloc,
                'content_length': len(content),
                'raw_text': content[:1000],
                'website_type': self._identify_website_type(title, content, url),
                'business_category': self._identify_business_category(title, content, url),
                'features': self._detect_features(soup, content),
                'navigation': self._extract_navigation(soup),
                'forms': self._extract_forms(soup),
                'buttons': self._extract_buttons(soup),
                'links': self._extract_key_links(soup, url),
                'main_sections': self._identify_main_sections(soup, content),
                'call_to_actions': self._identify_ctas(soup, content),
                'user_flows': self._identify_user_flows(soup, content, title),
            }
        except Exception as e:
            print(f"[RealScraper] Fallback scraping failed: {str(e)}")
            return self._create_fallback_analysis(url)
    
    def _create_fallback_analysis(self, url: str) -> Dict[str, Any]:
        """Create basic analysis when scraping fails"""
        domain = urlparse(url).netloc
        
        return {
            'url': url,
            'title': f'Website Analysis: {domain}',
            'domain': domain,
            'content_length': 0,
            'raw_text': '',
            'website_type': 'general_website',
            'business_category': 'general',
            'features': ['basic_functionality'],
            'navigation': [],
            'forms': [],
            'buttons': [],
            'links': [],
            'main_sections': [],
            'call_to_actions': [],
            'user_flows': ['basic_navigation'],
        }
