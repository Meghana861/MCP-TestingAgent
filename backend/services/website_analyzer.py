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
    """Service for analyzing websites and generating meaningful, focused test cases"""
    
    def __init__(self):
        self.visited_urls: Set[str] = set()
        self.max_pages = 5  # Reduced limit for focused analysis
    
    async def analyze_website(self, url: str) -> List[TestCase]:
        """Analyze website and generate meaningful test cases focused on user journeys"""
        print(f"[DEBUG] Starting focused website analysis for: {url}")
        
        # Validate URL
        if not self._is_valid_url(url):
            print(f"[DEBUG] Invalid URL: {url}")
            raise ValueError("Invalid URL provided")
        
        print(f"[DEBUG] Crawling website: {url}")
        site_data = await self._crawl_website(url)
        print(f"[DEBUG] Website crawl complete. Pages found: {len(site_data.get('pages', []))}")
        
        test_cases = self._generate_meaningful_test_cases(site_data, url)
        print(f"[DEBUG] Generated {len(test_cases)} meaningful test cases from website analysis.")
        return test_cases
    
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    async def _crawl_website(self, base_url: str) -> dict:
        """Crawl website to gather structure and key elements for meaningful analysis"""
        site_data = {
            'base_url': base_url,
            'pages': [],
            'forms': [],
            'links': [],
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
                    
                    # Find key internal pages (limited and focused)
                    links = await page.query_selector_all('a[href]')
                    internal_links = []
                    
                    for link in links[:10]:  # Check first 10 links only
                        href = await link.get_attribute('href')
                        if href:
                            full_url = urljoin(base_url, href)
                            if self._is_internal_link(full_url, base_url) and full_url not in self.visited_urls:
                                internal_links.append(full_url)
                                self.visited_urls.add(full_url)
                    
                    # Analyze only the most important internal pages
                    for link_url in internal_links[:3]:  # Only 3 additional pages
                        try:
                            await page.goto(link_url, wait_until='networkidle')
                            page_data = await self._analyze_page(page, link_url)
                            site_data['pages'].append(page_data)
                            await asyncio.sleep(1)
                        except:
                            continue
                    
                    await browser.close()
                    
            except Exception as e:
                print(f"Playwright failed, falling back to simple crawl: {e}")
                site_data = await self._simple_crawl(base_url)
        else:
            site_data = await self._simple_crawl(base_url)
        
        return site_data
    
    async def _analyze_page(self, page, url: str) -> dict:
        """Analyze a single page for key elements"""
        try:
            # Get page content and metadata
            title = await page.title()
            content = await page.content()
            
            # Parse with BeautifulSoup for detailed analysis
            soup = BeautifulSoup(content, 'html.parser')
            
            # Extract key information for meaningful test generation
            page_data = {
                'url': url,
                'title': title,
                'text': soup.get_text()[:1000],  # First 1000 chars for analysis
                'has_forms': len(soup.find_all('form')) > 0,
                'has_login': self._has_login_elements(soup),
                'has_search': self._has_search_elements(soup),
                'has_navigation': len(soup.find_all(['nav', 'menu'])) > 0,
                'key_links': self._extract_key_links(soup, url),
                'meta': {
                    'title': title,
                    'description': self._get_meta_description(soup)
                }
            }
            
            return page_data
            
        except Exception as e:
            print(f"Error analyzing page {url}: {e}")
            return {'url': url, 'title': '', 'text': '', 'meta': {}}
    
    def _has_login_elements(self, soup) -> bool:
        """Check if page has login-related elements"""
        login_indicators = ['login', 'sign in', 'signin', 'log in', 'password', 'username']
        text = soup.get_text().lower()
        return any(indicator in text for indicator in login_indicators)
    
    def _has_search_elements(self, soup) -> bool:
        """Check if page has search functionality"""
        search_inputs = soup.find_all('input', {'type': 'search'}) or soup.find_all('input', {'placeholder': lambda x: x and 'search' in x.lower()})
        return len(search_inputs) > 0
    
    def _extract_key_links(self, soup, base_url: str) -> List[dict]:
        """Extract only the most important links"""
        key_links = []
        important_keywords = ['login', 'signup', 'register', 'payment', 'checkout', 'cart', 'account', 'profile', 'dashboard']
        
        links = soup.find_all('a', href=True)
        for link in links[:20]:  # Limit to first 20 links
            href = link.get('href')
            text = link.get_text().strip().lower()
            
            # Only include links that seem important
            if any(keyword in text or keyword in href.lower() for keyword in important_keywords):
                full_url = urljoin(base_url, href)
                if self._is_internal_link(full_url, base_url):
                    key_links.append({
                        'href': full_url,
                        'text': link.get_text().strip()[:50]
                    })
        
        return key_links[:5]  # Only top 5 key links
    
    def _get_meta_description(self, soup) -> str:
        """Get meta description"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        return meta_desc.get('content', '') if meta_desc else ''
    
    async def _simple_crawl(self, base_url: str) -> dict:
        """Simple crawl using requests as fallback"""
        try:
            response = requests.get(base_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            return {
                'base_url': base_url,
                'pages': [{
                    'url': base_url,
                    'title': soup.title.string if soup.title else '',
                    'text': soup.get_text()[:1000],
                    'has_forms': len(soup.find_all('form')) > 0,
                    'has_login': self._has_login_elements(soup),
                    'has_search': self._has_search_elements(soup),
                    'meta': {
                        'title': soup.title.string if soup.title else '',
                        'description': self._get_meta_description(soup)
                    }
                }],
                'meta_info': {
                    'title': soup.title.string if soup.title else ''
                }
            }
        except Exception as e:
            print(f"Simple crawl failed: {e}")
            return {'base_url': base_url, 'pages': [], 'meta_info': {}}
    
    def _generate_meaningful_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate comprehensive test cases based on dynamic website analysis"""
        print(f"[DEBUG] Generating meaningful test cases focused on user journeys...")
        
        test_cases = []
        
        # Detect website type for targeted test generation
        website_type = self._detect_website_type(site_data)
        print(f"[DEBUG] Detected website type: {website_type}")
        
        # Generate website-specific test cases based on detected type
        if website_type == 'database_service':
            test_cases.extend(self._generate_database_service_test_cases(site_data, base_url))
        elif website_type == 'cloud_platform':
            test_cases.extend(self._generate_cloud_platform_test_cases(site_data, base_url))
        elif website_type == 'developer_platform':
            test_cases.extend(self._generate_developer_platform_test_cases(site_data, base_url))
        elif website_type == 'saas_platform':
            test_cases.extend(self._generate_saas_platform_test_cases(site_data, base_url))
        elif website_type == 'fintech':
            test_cases.extend(self._generate_fintech_test_cases(site_data, base_url))
        elif website_type == 'ecommerce':
            test_cases.extend(self._generate_ecommerce_test_cases(site_data, base_url))
        elif website_type == 'blog_content':
            test_cases.extend(self._generate_blog_content_test_cases(site_data, base_url))
        elif website_type == 'portfolio':
            test_cases.extend(self._generate_portfolio_test_cases(site_data, base_url))
        elif website_type == 'educational':
            test_cases.extend(self._generate_educational_test_cases(site_data, base_url))
        elif website_type == 'social_media':
            test_cases.extend(self._generate_social_media_test_cases(site_data, base_url))
        elif website_type == 'news_media':
            test_cases.extend(self._generate_news_media_test_cases(site_data, base_url))
        else:
            test_cases.extend(self._generate_generic_meaningful_test_cases(site_data, base_url))
        
        # Add essential cross-cutting test cases
        test_cases.extend(self._generate_essential_cross_cutting_cases(site_data, base_url))
        
        print(f"[DEBUG] Generated {len(test_cases)} meaningful test cases")
        return test_cases
    
    def _detect_website_type(self, site_data: dict) -> str:
        """Enhanced website type detection based on comprehensive content analysis"""
        all_text = ""
        all_links = []
        forms_detected = 0
        login_pages = 0
        
        for page in site_data.get('pages', []):
            page_text = page.get('text', '').lower()
            all_text += page_text
            all_links.extend(page.get('key_links', []))
            if page.get('has_forms', False):
                forms_detected += 1
            if page.get('has_login', False):
                login_pages += 1
        
        # Enhanced keyword detection with scoring
        website_types = {
            'database_service': {
                'keywords': ['database', 'api', 'backend', 'supabase', 'firebase', 'postgres', 'mongodb', 'real-time', 'authentication', 'storage', 'serverless', 'rest api', 'graphql'],
                'score': 0
            },
            'cloud_platform': {
                'keywords': ['cloud', 'aws', 'azure', 'vercel', 'netlify', 'hosting', 'deployment', 'serverless', 'infrastructure', 'cdn', 'docker', 'kubernetes'],
                'score': 0
            },
            'developer_platform': {
                'keywords': ['github', 'gitlab', 'repository', 'code', 'commit', 'pull request', 'open source', 'documentation', 'api reference', 'sdk', 'developer'],
                'score': 0
            },
            'saas_platform': {
                'keywords': ['dashboard', 'analytics', 'subscription', 'plans', 'pricing', 'enterprise', 'team', 'collaboration', 'workspace', 'admin'],
                'score': 0
            },
            'fintech': {
                'keywords': ['payment', 'wallet', 'transfer', 'bill', 'recharge', 'transaction', 'balance', 'bank', 'loan', 'credit', 'debit', 'pay', 'money'],
                'score': 0
            },
            'ecommerce': {
                'keywords': ['cart', 'checkout', 'product', 'buy', 'shop', 'order', 'price', 'purchase', 'delivery', 'shipping', 'store', 'catalog'],
                'score': 0
            },
            'blog_content': {
                'keywords': ['blog', 'article', 'post', 'author', 'read more', 'comments', 'tags', 'categories', 'published', 'subscribe'],
                'score': 0
            },
            'portfolio': {
                'keywords': ['portfolio', 'projects', 'about me', 'contact', 'skills', 'experience', 'resume', 'cv', 'work', 'showcase'],
                'score': 0
            },
            'educational': {
                'keywords': ['course', 'learn', 'tutorial', 'lesson', 'education', 'student', 'teacher', 'university', 'school', 'certification'],
                'score': 0
            },
            'social_media': {
                'keywords': ['profile', 'follow', 'followers', 'like', 'share', 'post', 'feed', 'timeline', 'friends', 'social'],
                'score': 0
            },
            'news_media': {
                'keywords': ['news', 'breaking', 'latest', 'headlines', 'journalist', 'report', 'today', 'breaking news', 'updates'],
                'score': 0
            }
        }
        
        # Calculate scores for each website type
        for website_type, data in website_types.items():
            for keyword in data['keywords']:
                if keyword in all_text:
                    data['score'] += 1
        
        # Bonus scoring based on structural elements
        if forms_detected >= 2:
            website_types['saas_platform']['score'] += 2
            website_types['ecommerce']['score'] += 1
        
        if login_pages >= 1:
            website_types['saas_platform']['score'] += 1
            website_types['developer_platform']['score'] += 1
            website_types['social_media']['score'] += 1
        
        # Find the highest scoring type
        max_score = 0
        detected_type = 'generic'
        
        for website_type, data in website_types.items():
            if data['score'] > max_score:
                max_score = data['score']
                detected_type = website_type
        
        # Require minimum score to avoid false positives
        if max_score < 2:
            detected_type = 'generic'
            
        return detected_type
    
    # ============================================================================
    # DYNAMIC TEST CASE GENERATION METHODS FOR ALL WEBSITE TYPES
    # ============================================================================
    
    def _generate_database_service_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate test cases for database/backend service platforms based on actual website content"""
        test_cases = []
        
        # Extract actual content from scraped data
        main_page = site_data.get('pages', [{}])[0]
        page_text = main_page.get('text', '').lower()
        page_title = main_page.get('title', 'Unknown Page')
        all_text = ' '.join([page.get('text', '') for page in site_data.get('pages', [])])
        key_links = main_page.get('key_links', [])
        
        print(f"[DEBUG] Analyzing {base_url} - Found page title: '{page_title}'")
        print(f"[DEBUG] Content length: {len(page_text)} chars")
        print(f"[DEBUG] Key links found: {len(key_links)}")
        
        # Analyze actual website features found
        found_features = []
        actual_steps = [f"Navigate to {base_url}"]
        
        # Check for actual content and features
        if 'documentation' in page_text or 'docs' in page_text:
            found_features.append("documentation")
            actual_steps.append("Test documentation section accessibility")
            
        if 'dashboard' in page_text or 'console' in page_text:
            found_features.append("dashboard/console")
            actual_steps.append("Verify dashboard or console access")
            
        if 'api' in page_text and ('rest' in page_text or 'graphql' in page_text or 'endpoint' in page_text):
            found_features.append("API services")
            actual_steps.append("Test API documentation and examples")
            
        if 'sign up' in page_text or 'get started' in page_text or 'create account' in page_text:
            found_features.append("account creation")
            actual_steps.append("Test account registration process")
            
        if 'login' in page_text or 'sign in' in page_text:
            found_features.append("authentication")
            actual_steps.append("Verify login and authentication functionality")
            
        if 'database' in page_text or 'storage' in page_text or 'realtime' in page_text:
            found_features.append("database/storage")
            actual_steps.append("Check database and storage features")
            
        if 'pricing' in page_text or 'plans' in page_text:
            found_features.append("pricing")
            actual_steps.append("Review pricing plans and options")
            
        # Analyze navigation links for additional features
        for link in key_links:
            link_text = link.get('text', '').lower()
            if 'tutorial' in link_text or 'guide' in link_text:
                if "tutorials" not in found_features:
                    found_features.append("tutorials")
                    actual_steps.append("Access tutorials and guides")
            elif 'example' in link_text or 'demo' in link_text:
                if "examples" not in found_features:
                    found_features.append("examples")
                    actual_steps.append("Test example projects and demos")
        
        # Add performance and functionality checks
        actual_steps.append("Verify page load performance and responsiveness")
        actual_steps.append("Check for broken links and console errors")
        
        # Create content description based on actual findings
        features_desc = ', '.join(found_features) if found_features else 'basic navigation and content'
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title=f"Real Website Analysis: {page_title}",
            description=f"Testing actual features found on {base_url}: {features_desc}",
            steps=actual_steps,
            expectedResult=f"Website should function properly with identified features: {features_desc}",
            category='functional',
            priority='High'
        ))
        
        # Add specific functional test based on what was actually found
        if found_features:
            detailed_steps = [f"Navigate to {base_url}"]
            for feature in found_features[:3]:  # Test top 3 features in detail
                if feature == "documentation":
                    detailed_steps.append("Access documentation and verify content is helpful")
                elif feature == "dashboard/console":
                    detailed_steps.append("Test dashboard navigation and key sections")
                elif feature == "API services":
                    detailed_steps.append("Review API documentation for completeness")
                elif feature == "authentication":
                    detailed_steps.append("Test login form validation and user experience")
                elif feature == "account creation":
                    detailed_steps.append("Test signup flow and form validation")
                    
            detailed_steps.append("Verify overall user experience and functionality")
            
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"Detailed Feature Testing: {', '.join(found_features[:3])}",
                description=f"In-depth testing of specific features discovered on {base_url}",
                steps=detailed_steps,
                expectedResult=f"Specific features should work as expected: {', '.join(found_features[:3])}",
                category='functional',
                priority='Medium'
            ))
        
        return test_cases
    
    def _generate_cloud_platform_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate test cases for cloud platforms like Vercel, Netlify"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Cloud Platform Service Access",
            description=f"Test cloud platform core services at {base_url}",
            steps=[
                "Navigate to the cloud platform homepage",
                "Verify service offerings are clearly displayed",
                "Test console/dashboard accessibility",
                "Check pricing and plan information",
                "Verify documentation and deployment guides"
            ],
            expectedResult="Cloud platform should provide clear service access and documentation",
            category='functional',
            priority='High'
        ))
        
        return test_cases
    
    def _generate_developer_platform_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate test cases for developer platforms like GitHub"""
        test_cases = []
        
        # Extract actual content from scraped data
        main_page = site_data.get('pages', [{}])[0]
        page_text = main_page.get('text', '').lower()
        
        # Create content-aware test steps
        steps = ["Navigate to the developer platform homepage"]
        
        # Add steps based on actual content found
        if 'repository' in page_text or 'repo' in page_text:
            steps.append(f"Test repository browsing and search (found: repository features)")
        if 'sign in' in page_text or 'login' in page_text or 'sign up' in page_text:
            steps.append(f"Verify user authentication and signup (found: auth system)")
        if 'code' in page_text or 'browse' in page_text:
            steps.append(f"Check code viewing and navigation features (found: code browsing)")
        if 'create' in page_text or 'new' in page_text:
            steps.append(f"Test project/repository creation flow (found: creation features)")
        if 'profile' in page_text or 'user' in page_text:
            steps.append(f"Verify user profile and settings (found: user management)")
            
        # Add actual content-based step if specific features not found
        if len(steps) == 1:
            actual_features = [word for word in ['git', 'commit', 'pull', 'issue', 'merge'] if word in page_text]
            if actual_features:
                steps.append(f"Test detected developer features: {', '.join(actual_features)}")
            else:
                steps.append(f"Verify platform functionality based on content analysis")
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title=f"Developer Platform Core Features - {main_page.get('title', 'Homepage')}",
            description=f"Test developer platform functionality at {base_url} based on actual content analysis",
            steps=steps,
            expectedResult=f"Developer platform should provide identified features: {', '.join([s.split('(found:')[0].strip() for s in steps if '(found:' in s])}",
            category='functional',
            priority='High'
        ))
        
        return test_cases
    
    def _generate_saas_platform_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate test cases for SaaS platforms with dashboards"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="SaaS Platform Dashboard and Features",
            description=f"Test SaaS platform core functionality at {base_url}",
            steps=[
                "Navigate to the SaaS platform homepage",
                "Test user registration and onboarding",
                "Verify dashboard access and navigation",
                "Check subscription/pricing information",
                "Test key platform features and workflows"
            ],
            expectedResult="SaaS platform should provide intuitive user experience and clear feature access",
            category='functional',
            priority='High'
        ))
        
        return test_cases
    
    def _generate_blog_content_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate test cases for blogs and content websites"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Blog Content and Navigation",
            description=f"Test blog functionality and content accessibility at {base_url}",
            steps=[
                "Navigate to the blog homepage",
                "Verify article listings and categories",
                "Test individual article reading experience",
                "Check search and filtering functionality",
                "Verify author profiles and about pages"
            ],
            expectedResult="Blog should provide easy content discovery and reading experience",
            category='functional',
            priority='Medium'
        ))
        
        return test_cases
    
    def _generate_portfolio_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate test cases for portfolio websites"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Portfolio Showcase and Contact",
            description=f"Test portfolio presentation and contact functionality at {base_url}",
            steps=[
                "Navigate to the portfolio homepage",
                "Verify project/work showcase sections",
                "Test about/bio section accessibility",
                "Check contact form or contact information",
                "Verify skills and experience presentation"
            ],
            expectedResult="Portfolio should effectively showcase work and provide contact methods",
            category='ui',
            priority='Medium'
        ))
        
        return test_cases
    
    def _generate_educational_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate test cases for educational platforms"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Educational Content and Learning Path",
            description=f"Test educational platform learning features at {base_url}",
            steps=[
                "Navigate to the educational platform homepage",
                "Verify course/lesson listings and categories",
                "Test course enrollment or access process",
                "Check learning materials and content quality",
                "Verify progress tracking if available"
            ],
            expectedResult="Educational platform should provide structured learning experience",
            category='functional',
            priority='High'
        ))
        
        return test_cases
    
    def _generate_social_media_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate test cases for social media platforms"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Social Media Core Features",
            description=f"Test social media functionality at {base_url}",
            steps=[
                "Navigate to the social platform homepage",
                "Test user registration and profile creation",
                "Verify content feed and posting features",
                "Check user interaction features (like, share, follow)",
                "Test search and discovery functionality"
            ],
            expectedResult="Social media platform should enable user interaction and content sharing",
            category='functional',
            priority='High'
        ))
        
        return test_cases
    
    def _generate_news_media_test_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate test cases for news and media websites"""
        test_cases = []
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="News Content and Navigation",
            description=f"Test news website content delivery at {base_url}",
            steps=[
                "Navigate to the news website homepage",
                "Verify latest news and headlines display",
                "Test article reading and multimedia content",
                "Check news categories and search functionality",
                "Verify subscription or newsletter features if available"
            ],
            expectedResult="News website should provide timely content with good navigation",
            category='functional',
            priority='Medium'
        ))
        
        return test_cases
    
    def _generate_essential_cross_cutting_cases(self, site_data: dict, base_url: str) -> List[TestCase]:
        """Generate essential test cases that apply to any website"""
        test_cases = []
        
        # Performance test case
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title="Website Performance and Loading",
            description=f"Test website performance and responsiveness at {base_url}",
            steps=[
                "Navigate to the homepage",
                "Measure page load time and performance",
                "Test website responsiveness on different screen sizes",
                "Verify all images and resources load correctly",
                "Check for broken links or error pages"
            ],
            expectedResult="Website should load quickly and be responsive across devices",
            category='functional',
            priority='High'
        ))
        
        # Security and accessibility test
        if any(page.get('has_forms', False) for page in site_data.get('pages', [])):
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title="Form Security and Validation",
                description=f"Test form security and validation at {base_url}",
                steps=[
                    "Navigate to pages with forms",
                    "Test form validation with invalid inputs",
                    "Verify HTTPS encryption for sensitive data",
                    "Check for proper error handling",
                    "Test form submission and confirmation"
                ],
                expectedResult="Forms should have proper validation and security measures",
                category='functional',
                priority='High'
            ))
        
        return test_cases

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
        """Generate meaningful test cases for generic websites based on actual scraped content"""
        test_cases = []
        
        # Extract actual content from scraped data
        main_page = site_data.get('pages', [{}])[0]
        page_text = main_page.get('text', '').lower()
        page_title = main_page.get('title', 'Website')
        all_pages_text = ' '.join([page.get('text', '') for page in site_data.get('pages', [])])
        key_links = main_page.get('key_links', [])
        
        print(f"[DEBUG] Real content analysis for {base_url}")
        print(f"[DEBUG] Page title: '{page_title}'")
        print(f"[DEBUG] Content sample: {page_text[:300]}...")
        print(f"[DEBUG] Key links found: {[link.get('text', '') for link in key_links]}")
        
        # Analyze what's actually on the site
        has_forms = main_page.get('has_forms', False)
        has_login = main_page.get('has_login', False)
        has_search = main_page.get('has_search', False)
        
        # Extract real features from actual content
        detected_features = []
        feature_evidence = {}
        
        # Search for actual content patterns
        content_patterns = {
            'contact': ['contact', 'get in touch', 'reach out', 'email us'],
            'about': ['about us', 'about', 'our story', 'who we are'],
            'products': ['products', 'services', 'solutions', 'offerings'],
            'blog': ['blog', 'news', 'articles', 'posts', 'updates'],
            'portfolio': ['portfolio', 'work', 'projects', 'gallery', 'showcase'],
            'careers': ['careers', 'jobs', 'hiring', 'join us', 'work with us'],
            'support': ['support', 'help', 'faq', 'documentation', 'guides'],
            'pricing': ['pricing', 'plans', 'cost', 'packages', 'subscription']
        }
        
        for feature, keywords in content_patterns.items():
            for keyword in keywords:
                if keyword in page_text:
                    if feature not in detected_features:
                        detected_features.append(feature)
                        feature_evidence[feature] = keyword
                    break
        
        # Analyze navigation links for additional real features
        for link in key_links:
            link_text = link.get('text', '').lower()
            link_href = link.get('href', '').lower()
            
            for feature, keywords in content_patterns.items():
                if any(keyword in link_text or keyword in link_href for keyword in keywords):
                    if feature not in detected_features:
                        detected_features.append(feature)
                        feature_evidence[feature] = f"navigation link: {link_text}"
        
        # Create test steps based on actual discovered content
        primary_steps = [f"Navigate to {base_url} ({page_title})"]
        
        # Add steps for actual detected features
        if detected_features:
            primary_steps.append(f"Test navigation to discovered sections: {', '.join(detected_features)}")
            for feature in detected_features[:3]:  # Focus on top 3 features
                evidence = feature_evidence.get(feature, '')
                if feature == 'contact':
                    primary_steps.append(f"Test contact functionality (found: {evidence})")
                elif feature == 'about':
                    primary_steps.append(f"Verify about/company information (found: {evidence})")
                elif feature == 'products':
                    primary_steps.append(f"Test product/service pages (found: {evidence})")
                elif feature == 'blog':
                    primary_steps.append(f"Check blog/news content (found: {evidence})")
                elif feature == 'portfolio':
                    primary_steps.append(f"Test portfolio/work showcase (found: {evidence})")
                elif feature == 'support':
                    primary_steps.append(f"Test support/help resources (found: {evidence})")
                elif feature == 'pricing':
                    primary_steps.append(f"Review pricing information (found: {evidence})")
        else:
            primary_steps.append("Test main navigation and content sections")
            
        # Add interactive feature tests based on what was found
        if has_forms:
            primary_steps.append("Test forms and input validation")
        if has_search:
            primary_steps.append("Test search functionality")
        if has_login:
            primary_steps.append("Test authentication features")
            
        primary_steps.append("Verify page performance and responsiveness")
        primary_steps.append("Check for errors and broken functionality")
        
        # Create expected result based on actual findings
        expected_features = detected_features if detected_features else ['basic navigation', 'content loading']
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title=f"Real Website Testing: {page_title}",
            description=f"Testing actual features discovered on {base_url}: {', '.join(detected_features) if detected_features else 'basic functionality'}",
            steps=primary_steps,
            expectedResult=f"Website should work properly with discovered features: {', '.join(expected_features)}",
            category='functional',
            priority='High'
        ))
        
        # Create detailed user journey test based on actual content
        if detected_features:
            journey_steps = [f"Start user journey on {base_url}"]
            
            # Create realistic user journey based on detected features
            if 'about' in detected_features:
                journey_steps.append("Read about company/organization information")
            if 'products' in detected_features:
                journey_steps.append("Browse products or services offered")
            if 'pricing' in detected_features:
                journey_steps.append("Review pricing and plan options")
            if 'contact' in detected_features:
                journey_steps.append("Test contact methods and forms")
            if 'blog' in detected_features:
                journey_steps.append("Read latest blog posts or news")
                
            journey_steps.append("Complete typical user workflow successfully")
            
            test_cases.append(TestCase(
                id=str(uuid.uuid4()),
                title=f"User Journey: {', '.join(detected_features[:3])}",
                description=f"Test realistic user journey through discovered features on {base_url}",
                steps=journey_steps,
                expectedResult=f"User should successfully navigate through: {', '.join(detected_features)}",
                category='functional',
                priority='Medium'
            ))
        
        # Performance and technical test based on actual site
        tech_steps = [
            f"Load {base_url} and measure performance",
            f"Test responsive design for {page_title}",
            "Verify images and media load correctly"
        ]
        
        if has_forms:
            tech_steps.append("Test form validation and error handling")
        if key_links:
            tech_steps.append(f"Test {len(key_links)} key navigation links")
        
        tech_steps.append("Check browser console for errors")
        tech_steps.append("Verify accessibility and usability")
        
        test_cases.append(TestCase(
            id=str(uuid.uuid4()),
            title=f"Technical Validation: {page_title}",
            description=f"Technical testing of performance and functionality for {base_url}",
            steps=tech_steps,
            expectedResult="Technical aspects should meet web standards and performance expectations",
            category='functional',
            priority='Medium'
        ))
        
        return test_cases
    
    def _generate_essential_edge_cases(self, site_data: dict) -> List[TestCase]:
        """Generate only essential edge cases"""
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
                "Verify layout consistency",
                "Test JavaScript functionality"
            ],
            expectedResult="Website should work consistently across major browsers",
            category='edge',
            priority='Basic'
        ))
        
        return test_cases
    
    def _generate_essential_ui_cases(self, site_data: dict) -> List[TestCase]:
        """Generate only essential UI test cases"""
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
    
    def _is_internal_link(self, url: str, base_url: str) -> bool:
        """Check if URL is internal to the site"""
        try:
            base_domain = urlparse(base_url).netloc
            link_domain = urlparse(url).netloc
            return link_domain == base_domain or link_domain == ''
        except:
            return False
