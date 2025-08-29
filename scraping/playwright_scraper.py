"""
Playwright-based scraper for more reliable data extraction.
Requires: pip install playwright
Then run: playwright install chromium
"""

import re
import json
import logging
import os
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
        
        # Use existing Chrome profile with extensions
        if not self.headless:
            # Launch Chrome with existing user profile
            user_data_dir = os.path.expanduser('~') + r'\AppData\Local\Google\Chrome\User Data'
            chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            
            # Check if Chrome is already running with debugging
            try:
                import requests
                response = requests.get("http://localhost:9222/json/version", timeout=2)
                if response.status_code == 200:
                    # Connect to existing Chrome instance
                    self.browser = self.playwright.chromium.connect_over_cdp("http://localhost:9222")
                    self.context = self.browser.contexts[0] if self.browser.contexts else self.browser.new_context()
                    print("✅ Connected to existing Chrome with your profile and extensions!")
                    return self
            except:
                pass
            
            # Launch new Chrome with existing profile using persistent context
            self.context = self.playwright.chromium.launch_persistent_context(
                user_data_dir=user_data_dir,
                headless=False,
                executable_path=chrome_path,
                args=[
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--remote-debugging-port=9222',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor'
                ]
            )
            self.browser = self.context.browser
        else:
            # Headless mode (fallback)
            self.browser = self.playwright.chromium.launch(
                headless=True,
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
        """Scrape TikTok profile using Playwright with comprehensive video extraction."""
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
            'profile_url': original_url or f'https://www.tiktok.com/@{username}',
            # New comprehensive video data fields
            'total_likes': 0,
            'videos': [],
            'engagement_rate': 0.0,
            'avg_views_per_video': 0,
            'avg_likes_per_video': 0,
            'avg_comments_per_video': 0,
            'avg_shares_per_video': 0
        }
        
        try:
            page = self.context.new_page()
            url = f"https://www.tiktok.com/@{username}"
            
            # Navigate to profile
            page.goto(url, timeout=self.timeout)
            
            # Check for captcha/verification page
            page_content = page.content()
            if any(keyword in page_content.lower() for keyword in ['captcha', 'verify', 'robot', 'human verification', 'security check']):
                profile_data['error'] = 'TikTok is showing a captcha/verification page. This is an anti-bot measure.'
                profile_data['captcha_detected'] = True
                logger.warning(f"Captcha detected for TikTok profile: {username}")
                return profile_data
            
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
                    'span:has-text("Followers")',
                    'a[href*="followers"] strong',
                    'a[href*="followers"] span'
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
                    'span:has-text("Videos")',
                    'a[href*="videos"] strong',
                    'a[href*="videos"] span'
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
            
            # If we still don't have follower count, try to extract from page source
            if profile_data['followers_count'] == 0:
                try:
                    page_source = page.content()
                    # Look for follower count in JSON data
                    follower_patterns = [
                        r'"followerCount":\s*(\d+)',
                        r'"followers":\s*(\d+)',
                        r'(\d+(?:,\d+)*)\s*[Ff]ollowers?',
                        r'[Ff]ollowers?\s*(\d+(?:,\d+)*)'
                    ]
                    
                    for pattern in follower_patterns:
                        match = re.search(pattern, page_source, re.IGNORECASE)
                        if match:
                            try:
                                count_str = match.group(1).replace(',', '')
                                profile_data['followers_count'] = int(count_str)
                                logger.info(f"Extracted follower count from page source: {profile_data['followers_count']}")
                                break
                            except ValueError:
                                continue
                except Exception as e:
                    logger.warning(f"Error extracting followers from page source: {e}")
            
            # Extract comprehensive video data using working selectors
            try:
                logger.info(f"Starting comprehensive video extraction for {username}")
                video_data = self._extract_tiktok_video_data(page)
                if video_data:
                    profile_data.update(video_data)
                    logger.info(f"Successfully extracted video data: {len(profile_data.get('videos', []))} videos found")
                else:
                    logger.warning(f"No video data extracted for {username}")
            except Exception as e:
                logger.warning(f"Error during video extraction: {e}")
            
            logger.info(f"Successfully scraped TikTok profile: {username}")
            
        except Exception as e:
            logger.error(f"Error scraping TikTok profile {username}: {str(e)}")
            profile_data['error'] = str(e)
        
        return profile_data

    def _parse_count(self, text: str) -> int:
        """Parse count text (e.g., '1.2M', '123K', '1,234') to integer."""
        try:
            if not text:
                return 0
            
            text = text.strip().lower()
            
            # Handle M (millions)
            if 'm' in text:
                match = re.search(r'([\d.]+)m', text)
                if match:
                    return int(float(match.group(1)) * 1000000)
            
            # Handle K (thousands)
            elif 'k' in text:
                match = re.search(r'([\d.]+)k', text)
                if match:
                    return int(float(match.group(1)) * 1000)
            
            # Handle regular numbers
            else:
                match = re.search(r'([\d,]+)', text)
                if match:
                    count_str = match.group(1).replace(',', '')
                    return int(count_str)
            
            return 0
            
        except Exception:
            return 0

    def _extract_tiktok_video_data(self, page) -> Dict[str, Any]:
        """Extract comprehensive video data from TikTok profile using working selectors."""
        try:
            # Wait for videos to load
            page.wait_for_selector('[data-e2e*="post"]', timeout=10000)
            
            # Get all post elements (videos)
            post_elements = page.locator('[data-e2e*="post"]').all()
            logger.info(f"Found {len(post_elements)} post elements")
            
            videos = []
            total_likes = 0
            total_views = 0
            total_comments = 0
            total_shares = 0
            
            # Extract data from each video
            for i, post_element in enumerate(post_elements[:20]):  # Limit to first 20 videos
                try:
                    video_data = {
                        'index': i + 1,
                        'url': '',
                        'thumbnail': '',
                        'caption': '',
                        'views': 0,
                        'likes': 0,
                        'comments': 0,
                        'shares': 0
                    }
                    
                    # Extract video URL
                    try:
                        video_link = post_element.locator('a[href*="/video/"]').first
                        if video_link.count() > 0:
                            video_data['url'] = video_link.get_attribute('href')
                    except Exception as e:
                        logger.debug(f"Error extracting video URL for video {i+1}: {e}")
                    
                    # Extract thumbnail
                    try:
                        img_element = post_element.locator('img').first
                        if img_element.count() > 0:
                            video_data['thumbnail'] = img_element.get_attribute('src')
                    except Exception as e:
                        logger.debug(f"Error extracting thumbnail for video {i+1}: {e}")
                    
                    # Extract caption/text
                    try:
                        text_content = post_element.inner_text()
                        if text_content:
                            video_data['caption'] = text_content.strip()[:200]  # Limit to 200 chars
                    except Exception as e:
                        logger.debug(f"Error extracting caption for video {i+1}: {e}")
                    
                    # Extract engagement metrics (if available)
                    try:
                        # Look for view count
                        view_selectors = ['[data-e2e*="view"], [data-e2e*="play"], span:has-text("views"), span:has-text("Views")']
                        for selector in view_selectors:
                            view_element = post_element.locator(selector).first
                            if view_element.count() > 0:
                                view_text = view_element.inner_text()
                                video_data['views'] = self._parse_count(view_text)
                                break
                        
                        # Look for like count
                        like_selectors = ['[data-e2e*="like"], [data-e2e*="heart"], span:has-text("likes"), span:has-text("Likes")']
                        for selector in like_selectors:
                            like_element = post_element.locator(selector).first
                            if like_element.count() > 0:
                                like_text = like_element.inner_text()
                                video_data['likes'] = self._parse_count(like_text)
                                break
                        
                        # Look for comment count
                        comment_selectors = ['[data-e2e*="comment"], span:has-text("comments"), span:has-text("Comments")']
                        for selector in comment_selectors:
                            comment_element = post_element.locator(selector).first
                            if comment_element.count() > 0:
                                comment_text = comment_element.inner_text()
                                video_data['comments'] = self._parse_count(comment_text)
                                break
                        
                        # Look for share count
                        share_selectors = ['[data-e2e*="share"], span:has-text("shares"), span:has-text("Shares")']
                        for selector in share_selectors:
                            share_element = post_element.locator(selector).first
                            if share_element.count() > 0:
                                share_text = share_element.inner_text()
                                video_data['shares'] = self._parse_count(share_text)
                                break
                        
                    except Exception as e:
                        logger.debug(f"Error extracting engagement metrics for video {i+1}: {e}")
                    
                    # Add to totals
                    total_likes += video_data['likes']
                    total_views += video_data['views']
                    total_comments += video_data['comments']
                    total_shares += video_data['shares']
                    
                    videos.append(video_data)
                    
                except Exception as e:
                    logger.warning(f"Error processing video {i+1}: {e}")
                    continue
            
            # Calculate averages and engagement rate
            video_count = len(videos)
            if video_count > 0:
                avg_views = total_views // video_count
                avg_likes = total_likes // video_count
                avg_comments = total_comments // video_count
                avg_shares = total_shares // video_count
                
                # Calculate engagement rate (likes + comments + shares) / views * 100
                if total_views > 0:
                    engagement_rate = ((total_likes + total_comments + total_shares) / total_views) * 100
                else:
                    engagement_rate = 0.0
            else:
                avg_views = avg_likes = avg_comments = avg_shares = 0
                engagement_rate = 0.0
            
            return {
                'videos': videos,
                'total_likes': total_likes,
                'engagement_rate': round(engagement_rate, 2),
                'avg_views_per_video': avg_views,
                'avg_likes_per_video': avg_likes,
                'avg_comments_per_video': avg_comments,
                'avg_shares_per_video': avg_shares
            }
            
        except Exception as e:
            logger.error(f"Error in video data extraction: {e}")
            return None

