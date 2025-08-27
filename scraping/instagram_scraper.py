"""
Instagram scraper for collecting influencer data.
"""

import re
import json
import logging
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin, urlparse
from datetime import datetime
from .base_scraper import BaseScraper
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException

logger = logging.getLogger(__name__)


class InstagramScraper(BaseScraper):
    """Instagram scraper implementation."""
    
    BASE_URL = "https://www.instagram.com"
    LOGIN_URL = f"{BASE_URL}/accounts/login/"
    
    def __init__(self, username: str = None, password: str = None, **kwargs):
        super().__init__(**kwargs)
        self.username = username
        self.password = password
        self.is_logged_in = False
    
    def login(self) -> bool:
        """Login to Instagram (optional, for private profiles)."""
        if not self.username or not self.password:
            logger.info("No credentials provided, proceeding without login")
            return True
        
        try:
            driver = self.get_driver()
            driver.get(self.LOGIN_URL)
            self.random_delay(2, 4)
            
            # Find username field
            username_field = self.safe_find_element(By.NAME, "username")
            if not username_field:
                logger.error("Could not find username field")
                return False
            
            # Find password field
            password_field = self.safe_find_element(By.NAME, "password")
            if not password_field:
                logger.error("Could not find password field")
                return False
            
            # Enter credentials
            username_field.clear()
            username_field.send_keys(self.username)
            self.random_delay(0.5, 1)
            
            password_field.clear()
            password_field.send_keys(self.password)
            self.random_delay(0.5, 1)
            
            # Click login button
            login_button = self.safe_find_element(By.XPATH, "//button[@type='submit']")
            if login_button:
                login_button.click()
                self.random_delay(3, 5)
                
                # Check if login was successful
                if "challenge" in driver.current_url or "two_factor" in driver.current_url:
                    logger.warning("Two-factor authentication required")
                    return False
                
                self.is_logged_in = True
                logger.info("Successfully logged in to Instagram")
                return True
            
        except Exception as e:
            logger.error(f"Login failed: {str(e)}")
        
        return False
    
    def scrape_profile(self, username: str) -> Dict[str, Any]:
        """Scrape Instagram profile information."""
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
            'external_url': '',
            'platform': 'instagram'
        }
        
        try:
            driver = self.get_driver()
            profile_url = f"{self.BASE_URL}/{username}/"
            driver.get(profile_url)
            self.random_delay(2, 4)
            
            # Check if profile exists
            if "Page Not Found" in driver.page_source or "Sorry, this page isn't available" in driver.page_source:
                logger.error(f"Profile not found: {username}")
                return profile_data
            
            # Check if profile is private
            if "This Account is Private" in driver.page_source:
                profile_data['is_private'] = True
                logger.warning(f"Profile is private: {username}")
                return profile_data
            
            # Extract profile information from page source
            page_source = driver.page_source
            
            # Try to extract JSON data from script tags
            json_data = self._extract_json_data(page_source)
            if json_data:
                profile_data.update(self._parse_profile_from_json(json_data))
            else:
                # Fallback to HTML parsing
                profile_data.update(self._parse_profile_from_html(driver))
            
            logger.info(f"Successfully scraped profile: {username}")
            
        except Exception as e:
            logger.error(f"Error scraping profile {username}: {str(e)}")
        
        return profile_data
    
    def scrape_posts(self, username: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Scrape posts from Instagram profile."""
        posts = []
        
        try:
            driver = self.get_driver()
            profile_url = f"{self.BASE_URL}/{username}/"
            driver.get(profile_url)
            self.random_delay(2, 4)
            
            # Check if profile is private
            if "This Account is Private" in driver.page_source:
                logger.warning(f"Cannot scrape posts from private profile: {username}")
                return posts
            
            # Try to extract posts from JSON data first
            page_source = driver.page_source
            json_data = self._extract_json_data(page_source)
            
            if json_data:
                posts = self._parse_posts_from_json(json_data, limit)
            else:
                # Fallback to HTML parsing
                posts = self._parse_posts_from_html(driver, limit)
            
            logger.info(f"Successfully scraped {len(posts)} posts from {username}")
            
        except Exception as e:
            logger.error(f"Error scraping posts from {username}: {str(e)}")
        
        return posts
    
    def scrape_post_details(self, post_url: str) -> Dict[str, Any]:
        """Scrape detailed information from a specific Instagram post."""
        post_data = {
            'url': post_url,
            'caption': '',
            'likes_count': 0,
            'comments_count': 0,
            'views_count': 0,
            'posted_at': None,
            'hashtags': [],
            'mentions': [],
            'media_type': 'image',
            'media_urls': [],
            'is_video': False
        }
        
        try:
            driver = self.get_driver()
            driver.get(post_url)
            self.random_delay(2, 4)
            
            # Check if post exists
            if "Page Not Found" in driver.page_source:
                logger.error(f"Post not found: {post_url}")
                return post_data
            
            # Extract post data from page source
            page_source = driver.page_source
            json_data = self._extract_json_data(page_source)
            
            if json_data:
                post_data.update(self._parse_post_from_json(json_data))
            else:
                post_data.update(self._parse_post_from_html(driver))
            
            logger.info(f"Successfully scraped post details: {post_url}")
            
        except Exception as e:
            logger.error(f"Error scraping post {post_url}: {str(e)}")
        
        return post_data
    
    def _extract_json_data(self, page_source: str) -> Optional[Dict]:
        """Extract JSON data from Instagram page source."""
        try:
            # Look for the main JSON data in script tags
            pattern = r'window\._sharedData\s*=\s*({.*?});'
            match = re.search(pattern, page_source)
            
            if match:
                json_str = match.group(1)
                return json.loads(json_str)
            
            # Alternative pattern for newer Instagram versions
            pattern = r'<script type="application/ld\+json">(.*?)</script>'
            matches = re.findall(pattern, page_source, re.DOTALL)
            
            for match in matches:
                try:
                    data = json.loads(match)
                    if isinstance(data, dict) and 'mainEntity' in data:
                        return data
                except json.JSONDecodeError:
                    continue
            
        except Exception as e:
            logger.error(f"Error extracting JSON data: {str(e)}")
        
        return None
    
    def _parse_profile_from_json(self, json_data: Dict) -> Dict[str, Any]:
        """Parse profile information from JSON data."""
        profile_data = {}
        
        try:
            # Navigate through the JSON structure to find profile data
            if 'entry_data' in json_data:
                profile_page = json_data['entry_data'].get('ProfilePage', [])
                if profile_page:
                    user_info = profile_page[0].get('graphql', {}).get('user', {})
                    
                    profile_data.update({
                        'display_name': user_info.get('full_name', ''),
                        'bio': user_info.get('biography', ''),
                        'followers_count': user_info.get('edge_followed_by', {}).get('count', 0),
                        'following_count': user_info.get('edge_follow', {}).get('count', 0),
                        'posts_count': user_info.get('edge_owner_to_timeline_media', {}).get('count', 0),
                        'is_verified': user_info.get('is_verified', False),
                        'is_private': user_info.get('is_private', False),
                        'profile_picture': user_info.get('profile_pic_url_hd', ''),
                        'external_url': user_info.get('external_url', '')
                    })
        
        except Exception as e:
            logger.error(f"Error parsing profile from JSON: {str(e)}")
        
        return profile_data
    
    def _parse_profile_from_html(self, driver) -> Dict[str, Any]:
        """Parse profile information from HTML (fallback method)."""
        profile_data = {}
        
        try:
            # Try to find profile elements
            display_name_elem = self.safe_find_element(By.XPATH, "//h2")
            if display_name_elem:
                profile_data['display_name'] = self.extract_text_safely(display_name_elem)
            
            bio_elem = self.safe_find_element(By.XPATH, "//div[contains(@class, '-vDIg')]")
            if bio_elem:
                profile_data['bio'] = self.extract_text_safely(bio_elem)
            
            # Extract follower/following counts
            stats_elements = self.safe_find_elements(By.XPATH, "//a[contains(@href, '/followers/') or contains(@href, '/following/')]//span")
            if len(stats_elements) >= 2:
                profile_data['followers_count'] = self.parse_number(self.extract_text_safely(stats_elements[0]))
                profile_data['following_count'] = self.parse_number(self.extract_text_safely(stats_elements[1]))
            
            # Check if verified
            verified_elem = self.safe_find_element(By.XPATH, "//span[contains(@class, 'coreSpriteVerifiedBadge')]")
            profile_data['is_verified'] = verified_elem is not None
            
            # Check if private
            private_elem = self.safe_find_element(By.XPATH, "//h2[contains(text(), 'This Account is Private')]")
            profile_data['is_private'] = private_elem is not None
        
        except Exception as e:
            logger.error(f"Error parsing profile from HTML: {str(e)}")
        
        return profile_data
    
    def _parse_posts_from_json(self, json_data: Dict, limit: int) -> List[Dict[str, Any]]:
        """Parse posts from JSON data."""
        posts = []
        
        try:
            if 'entry_data' in json_data:
                profile_page = json_data['entry_data'].get('ProfilePage', [])
                if profile_page:
                    user_info = profile_page[0].get('graphql', {}).get('user', {})
                    timeline_media = user_info.get('edge_owner_to_timeline_media', {})
                    edges = timeline_media.get('edges', [])
                    
                    for edge in edges[:limit]:
                        node = edge.get('node', {})
                        post_data = self._parse_post_node(node)
                        if post_data:
                            posts.append(post_data)
        
        except Exception as e:
            logger.error(f"Error parsing posts from JSON: {str(e)}")
        
        return posts
    
    def _parse_posts_from_html(self, driver, limit: int) -> List[Dict[str, Any]]:
        """Parse posts from HTML (fallback method)."""
        posts = []
        
        try:
            # Find post elements
            post_elements = self.safe_find_elements(By.XPATH, "//article//a[contains(@href, '/p/')]")
            
            for i, post_elem in enumerate(post_elements[:limit]):
                try:
                    post_url = self.extract_attribute_safely(post_elem, 'href')
                    if post_url:
                        full_url = urljoin(self.BASE_URL, post_url)
                        posts.append({
                            'url': full_url,
                            'platform_video_id': post_url.split('/')[-2] if '/' in post_url else '',
                            'platform': 'instagram'
                        })
                except Exception as e:
                    logger.error(f"Error parsing post {i}: {str(e)}")
        
        except Exception as e:
            logger.error(f"Error parsing posts from HTML: {str(e)}")
        
        return posts
    
    def _parse_post_node(self, node: Dict) -> Optional[Dict[str, Any]]:
        """Parse individual post node from JSON."""
        try:
            post_data = {
                'platform_video_id': node.get('shortcode', ''),
                'url': f"{self.BASE_URL}/p/{node.get('shortcode', '')}/",
                'caption': '',
                'likes_count': 0,
                'comments_count': 0,
                'views_count': 0,
                'posted_at': None,
                'hashtags': [],
                'mentions': [],
                'media_type': 'image',
                'is_video': node.get('is_video', False),
                'platform': 'instagram'
            }
            
            # Extract caption
            edge_media_to_caption = node.get('edge_media_to_caption', {})
            edges = edge_media_to_caption.get('edges', [])
            if edges:
                caption = edges[0].get('node', {}).get('text', '')
                post_data['caption'] = caption
                post_data['hashtags'] = self._extract_hashtags(caption)
                post_data['mentions'] = self._extract_mentions(caption)
            
            # Extract engagement metrics
            post_data['likes_count'] = node.get('edge_liked_by', {}).get('count', 0)
            post_data['comments_count'] = node.get('edge_media_to_comment', {}).get('count', 0)
            
            if post_data['is_video']:
                post_data['views_count'] = node.get('video_view_count', 0)
                post_data['media_type'] = 'video'
            
            # Extract timestamp
            timestamp = node.get('taken_at_timestamp')
            if timestamp:
                post_data['posted_at'] = datetime.fromtimestamp(timestamp)
            
            return post_data
        
        except Exception as e:
            logger.error(f"Error parsing post node: {str(e)}")
            return None
    
    def _parse_post_from_json(self, json_data: Dict) -> Dict[str, Any]:
        """Parse post details from JSON data."""
        post_data = {}
        
        try:
            # Navigate through JSON structure to find post data
            if 'entry_data' in json_data:
                post_page = json_data['entry_data'].get('PostPage', [])
                if post_page:
                    media = post_page[0].get('graphql', {}).get('shortcode_media', {})
                    post_data.update(self._parse_post_node(media))
        
        except Exception as e:
            logger.error(f"Error parsing post from JSON: {str(e)}")
        
        return post_data
    
    def _parse_post_from_html(self, driver) -> Dict[str, Any]:
        """Parse post details from HTML (fallback method)."""
        post_data = {}
        
        try:
            # Extract caption
            caption_elem = self.safe_find_element(By.XPATH, "//div[contains(@class, 'C4VMK')]//span")
            if caption_elem:
                caption = self.extract_text_safely(caption_elem)
                post_data['caption'] = caption
                post_data['hashtags'] = self._extract_hashtags(caption)
                post_data['mentions'] = self._extract_mentions(caption)
            
            # Extract likes count
            likes_elem = self.safe_find_element(By.XPATH, "//section//span[contains(@class, 'vcOH2')]")
            if likes_elem:
                post_data['likes_count'] = self.parse_number(self.extract_text_safely(likes_elem))
        
        except Exception as e:
            logger.error(f"Error parsing post from HTML: {str(e)}")
        
        return post_data
    
    def _extract_hashtags(self, text: str) -> List[str]:
        """Extract hashtags from text."""
        if not text:
            return []
        return re.findall(r'#\w+', text)
    
    def _extract_mentions(self, text: str) -> List[str]:
        """Extract mentions from text."""
        if not text:
            return []
        return re.findall(r'@\w+', text)

