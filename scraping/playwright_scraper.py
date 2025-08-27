"""
Playwright-based scraper for more reliable data extraction.
Requires: pip install playwright
Then run: playwright install chromium
"""

import re
import json
import logging
from typing import Dict, Any, Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.warning("Playwright not available. Install with: pip install playwright && playwright install chromium")


class PlaywrightScraper:
    """Scraper using Playwright for JavaScript-rendered content."""
    
    def __init__(self, headless=True, timeout=30000):
        if not PLAYWRIGHT_AVAILABLE:
            raise ImportError("Playwright not available. Install with: pip install playwright && playwright install chromium")
        
        self.headless = headless
        self.timeout = timeout
        self.playwright = None
        self.browser = None
        self.context = None
    
    def __enter__(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(
            headless=self.headless,
            args=['--no-sandbox', '--disable-dev-shm-usage']
        )
        self.context = self.browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080}
        )
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
    
    def extract_username_from_url(self, url: str) -> Optional[str]:
        """Extract username from various URL formats."""
        try:
            parsed = urlparse(url)
            
            # Instagram URLs
            if 'instagram.com' in parsed.netloc:
                path_parts = [p for p in parsed.path.split('/') if p]
                if path_parts and path_parts[0] != 'p':
                    return path_parts[0]
            
            # TikTok URLs
            elif 'tiktok.com' in parsed.netloc:
                path_parts = [p for p in parsed.path.split('/') if p]
                if path_parts and path_parts[0].startswith('@'):
                    return path_parts[0][1:]  # Remove @ symbol
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting username from URL {url}: {e}")
            return None
    
    def detect_platform(self, url: str) -> str:
        """Detect platform from URL."""
        if 'instagram.com' in url:
            return 'instagram'
        elif 'tiktok.com' in url:
            return 'tiktok'
        else:
            return 'unknown'
    
    def scrape_from_url(self, url: str) -> Dict[str, Any]:
        """Scrape creator data from URL using Playwright."""
        platform = self.detect_platform(url)
        username = self.extract_username_from_url(url)
        
        if not username:
            return {
                'error': f'Could not extract username from URL: {url}',
                'platform': platform,
                'url': url
            }
        
        # Route to appropriate scraper
        if platform == 'instagram':
            return self.scrape_instagram_profile(username, url)
        elif platform == 'tiktok':
            return self.scrape_tiktok_profile(username, url)
        else:
            return {
                'error': f'Unsupported platform: {platform}',
                'platform': platform,
                'url': url,
                'username': username
            }
    
    def scrape_instagram_profile(self, username: str, original_url: str = None) -> Dict[str, Any]:
        """Scrape Instagram profile using Playwright."""
        profile_data = {
            'username': username,
            'display_name': '',
            'bio': '',
            'followers_count': 0,
            'following_count': 0,
            'posts_count': 0,
            'is_verified': False,
            'is_private': False,
            'profile_picture': '',
            'platform': 'instagram',
            'profile_url': original_url or f'https://www.instagram.com/{username}/'
        }
        
        try:
            page = self.context.new_page()
            url = f"https://www.instagram.com/{username}/"
            
            # Navigate to profile
            page.goto(url, timeout=self.timeout)
            
            # Wait for page to load
            try:
                page.wait_for_selector('main', timeout=10000)
            except PlaywrightTimeoutError:
                logger.warning(f"Timeout waiting for Instagram profile {username}")
            
            # Check for private account
            if page.locator('text="This Account is Private"').count() > 0:
                profile_data['is_private'] = True
                profile_data['display_name'] = username
                logger.info(f"Private Instagram account: {username}")
                return profile_data
            
            # Try to extract data from page content
            page_content = page.content()
            
            # Method 1: Look for JSON-LD structured data
            json_ld_scripts = page.locator('script[type="application/ld+json"]')
            for i in range(json_ld_scripts.count()):
                try:
                    script_content = json_ld_scripts.nth(i).inner_text()
                    data = json.loads(script_content)
                    if isinstance(data, dict) and 'mainEntity' in data:
                        main_entity = data['mainEntity']
                        if 'interactionStatistic' in main_entity:
                            for stat in main_entity['interactionStatistic']:
                                if stat.get('interactionType', {}).get('@type') == 'FollowAction':
                                    profile_data['followers_count'] = int(stat.get('userInteractionCount', 0))
                                    break
                except (json.JSONDecodeError, KeyError, ValueError):
                    continue
            
            # Method 2: Extract from page text using selectors
            if profile_data['followers_count'] == 0:
                try:
                    # Look for follower count in various selectors
                    follower_selectors = [
                        'a[href*="/followers/"] span',
                        'span:has-text("followers")',
                        'span:has-text("Followers")'
                    ]
                    
                    for selector in follower_selectors:
                        elements = page.locator(selector)
                        for i in range(elements.count()):
                            text = elements.nth(i).inner_text()
                            # Extract number from text like "1,234 followers"
                            match = re.search(r'([\d,]+)', text)
                            if match:
                                try:
                                    count_str = match.group(1).replace(',', '')
                                    profile_data['followers_count'] = int(count_str)
                                    break
                                except ValueError:
                                    continue
                        if profile_data['followers_count'] > 0:
                            break
                except Exception as e:
                    logger.warning(f"Error extracting followers from selectors: {e}")
            
            # Extract posts count
            try:
                post_selectors = [
                    'a[href*="/p/"] span',
                    'span:has-text("posts")',
                    'span:has-text("Posts")'
                ]
                
                for selector in post_selectors:
                    elements = page.locator(selector)
                    for i in range(elements.count()):
                        text = elements.nth(i).inner_text()
                        match = re.search(r'([\d,]+)', text)
                        if match:
                            try:
                                count_str = match.group(1).replace(',', '')
                                profile_data['posts_count'] = int(count_str)
                                break
                            except ValueError:
                                continue
                    if profile_data['posts_count'] > 0:
                        break
            except Exception as e:
                logger.warning(f"Error extracting posts from selectors: {e}")
            
            # Extract display name
            try:
                name_element = page.locator('h2, h1').first
                if name_element.count() > 0:
                    profile_data['display_name'] = name_element.inner_text().strip()
            except Exception as e:
                logger.warning(f"Error extracting display name: {e}")
            
            # Check for verification badge
            try:
                if page.locator('svg[aria-label="Verified"]').count() > 0:
                    profile_data['is_verified'] = True
            except Exception as e:
                logger.warning(f"Error checking verification: {e}")
            
            logger.info(f"Successfully scraped Instagram profile: {username}")
            
        except Exception as e:
            logger.error(f"Error scraping Instagram profile {username}: {str(e)}")
            profile_data['error'] = str(e)
        
        return profile_data
    
    def scrape_tiktok_profile(self, username: str, original_url: str = None) -> Dict[str, Any]:
        """Scrape TikTok profile using Playwright."""
        profile_data = {
            'username': username,
            'display_name': '',
            'bio': '',
            'followers_count': 0,
            'following_count': 0,
            'posts_count': 0,
            'is_verified': False,
            'is_private': False,
            'profile_picture': '',
            'platform': 'tiktok',
            'profile_url': original_url or f'https://www.tiktok.com/@{username}'
        }
        
        try:
            page = self.context.new_page()
            url = f"https://www.tiktok.com/@{username}"
            
            # Navigate to profile
            page.goto(url, timeout=self.timeout)
            
            # Wait for page to load
            try:
                page.wait_for_selector('[data-e2e="user-title"]', timeout=15000)
            except PlaywrightTimeoutError:
                logger.warning(f"Timeout waiting for TikTok profile {username}")
            
            # Extract display name
            try:
                title_element = page.locator('[data-e2e="user-title"]')
                if title_element.count() > 0:
                    profile_data['display_name'] = title_element.inner_text().strip()
            except Exception as e:
                logger.warning(f"Error extracting display name: {e}")
            
            # Extract follower count
            try:
                follower_selectors = [
                    '[data-e2e="followers-count"]',
                    'strong:has-text("Followers")',
                    'span:has-text("Followers")'
                ]
                
                for selector in follower_selectors:
                    elements = page.locator(selector)
                    for i in range(elements.count()):
                        text = elements.nth(i).inner_text()
                        # Handle TikTok's format like "1.2M", "123K", "1,234"
                        if 'M' in text:
                            match = re.search(r'([\d.]+)M', text)
                            if match:
                                profile_data['followers_count'] = int(float(match.group(1)) * 1000000)
                                break
                        elif 'K' in text:
                            match = re.search(r'([\d.]+)K', text)
                            if match:
                                profile_data['followers_count'] = int(float(match.group(1)) * 1000)
                                break
                        else:
                            match = re.search(r'([\d,]+)', text)
                            if match:
                                try:
                                    count_str = match.group(1).replace(',', '')
                                    profile_data['followers_count'] = int(count_str)
                                    break
                                except ValueError:
                                    continue
                    if profile_data['followers_count'] > 0:
                        break
            except Exception as e:
                logger.warning(f"Error extracting followers: {e}")
            
            # Extract video count
            try:
                video_selectors = [
                    '[data-e2e="video-count"]',
                    'strong:has-text("Videos")',
                    'span:has-text("Videos")'
                ]
                
                for selector in video_selectors:
                    elements = page.locator(selector)
                    for i in range(elements.count()):
                        text = elements.nth(i).inner_text()
                        match = re.search(r'([\d,]+)', text)
                        if match:
                            try:
                                count_str = match.group(1).replace(',', '')
                                profile_data['posts_count'] = int(count_str)
                                break
                            except ValueError:
                                continue
                    if profile_data['posts_count'] > 0:
                        break
            except Exception as e:
                logger.warning(f"Error extracting video count: {e}")
            
            # Check for verification
            try:
                if page.locator('[data-e2e="verified-icon"]').count() > 0:
                    profile_data['is_verified'] = True
            except Exception as e:
                logger.warning(f"Error checking verification: {e}")
            
            logger.info(f"Successfully scraped TikTok profile: {username}")
            
        except Exception as e:
            logger.error(f"Error scraping TikTok profile {username}: {str(e)}")
            profile_data['error'] = str(e)
        
        return profile_data

