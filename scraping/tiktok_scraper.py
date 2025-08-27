"""
TikTok scraper for collecting influencer data.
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


class TikTokScraper(BaseScraper):
    """TikTok scraper implementation."""
    
    BASE_URL = "https://www.tiktok.com"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    def scrape_profile(self, username: str) -> Dict[str, Any]:
        """Scrape TikTok profile information."""
        profile_data = {
            'username': username,
            'display_name': '',
            'bio': '',
            'followers_count': 0,
            'following_count': 0,
            'posts_count': 0,
            'likes_count': 0,
            'is_verified': False,
            'is_private': False,
            'profile_picture': '',
            'platform': 'tiktok'
        }
        
        try:
            driver = self.get_driver()
            profile_url = f"{self.BASE_URL}/@{username}"
            driver.get(profile_url)
            self.random_delay(3, 5)
            
            # Check if profile exists
            if "User not found" in driver.page_source or "Couldn't find this account" in driver.page_source:
                logger.error(f"Profile not found: {username}")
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
        """Scrape videos from TikTok profile."""
        posts = []
        
        try:
            driver = self.get_driver()
            profile_url = f"{self.BASE_URL}/@{username}"
            driver.get(profile_url)
            self.random_delay(3, 5)
            
            # Scroll to load more videos
            self.scroll_to_bottom(pause_time=2.0, max_scrolls=5)
            
            # Try to extract videos from JSON data first
            page_source = driver.page_source
            json_data = self._extract_json_data(page_source)
            
            if json_data:
                posts = self._parse_posts_from_json(json_data, limit)
            else:
                # Fallback to HTML parsing
                posts = self._parse_posts_from_html(driver, limit)
            
            logger.info(f"Successfully scraped {len(posts)} videos from {username}")
            
        except Exception as e:
            logger.error(f"Error scraping videos from {username}: {str(e)}")
        
        return posts
    
    def scrape_post_details(self, post_url: str) -> Dict[str, Any]:
        """Scrape detailed information from a specific TikTok video."""
        post_data = {
            'url': post_url,
            'caption': '',
            'likes_count': 0,
            'comments_count': 0,
            'shares_count': 0,
            'views_count': 0,
            'posted_at': None,
            'hashtags': [],
            'mentions': [],
            'media_type': 'video',
            'is_video': True,
            'platform': 'tiktok'
        }
        
        try:
            driver = self.get_driver()
            driver.get(post_url)
            self.random_delay(3, 5)
            
            # Check if video exists
            if "Video unavailable" in driver.page_source or "This video is not available" in driver.page_source:
                logger.error(f"Video not found: {post_url}")
                return post_data
            
            # Extract video data from page source
            page_source = driver.page_source
            json_data = self._extract_json_data(page_source)
            
            if json_data:
                post_data.update(self._parse_post_from_json(json_data))
            else:
                post_data.update(self._parse_post_from_html(driver))
            
            logger.info(f"Successfully scraped video details: {post_url}")
            
        except Exception as e:
            logger.error(f"Error scraping video {post_url}: {str(e)}")
        
        return post_data
    
    def _extract_json_data(self, page_source: str) -> Optional[Dict]:
        """Extract JSON data from TikTok page source."""
        try:
            # Look for the main JSON data in script tags
            pattern = r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">(.*?)</script>'
            match = re.search(pattern, page_source, re.DOTALL)
            
            if match:
                json_str = match.group(1)
                return json.loads(json_str)
            
            # Alternative pattern for different TikTok versions
            pattern = r'window\.__INITIAL_STATE__\s*=\s*({.*?});'
            match = re.search(pattern, page_source)
            
            if match:
                json_str = match.group(1)
                return json.loads(json_str)
            
            # Look for other JSON data patterns
            pattern = r'<script type="application/json" id="SIGI_STATE">(.*?)</script>'
            match = re.search(pattern, page_source, re.DOTALL)
            
            if match:
                json_str = match.group(1)
                return json.loads(json_str)
        
        except Exception as e:
            logger.error(f"Error extracting JSON data: {str(e)}")
        
        return None
    
    def _parse_profile_from_json(self, json_data: Dict) -> Dict[str, Any]:
        """Parse profile information from JSON data."""
        profile_data = {}
        
        try:
            # Navigate through the JSON structure to find user data
            if 'defaultScope' in json_data:
                user_info = json_data['defaultScope'].get('webapp.user-detail', {}).get('userInfo', {}).get('user', {})
                
                profile_data.update({
                    'display_name': user_info.get('nickname', ''),
                    'bio': user_info.get('signature', ''),
                    'followers_count': user_info.get('followerCount', 0),
                    'following_count': user_info.get('followingCount', 0),
                    'posts_count': user_info.get('videoCount', 0),
                    'likes_count': user_info.get('heartCount', 0),
                    'is_verified': user_info.get('verified', False),
                    'is_private': user_info.get('privateAccount', False),
                    'profile_picture': user_info.get('avatarLarger', '')
                })
            
            # Alternative JSON structure
            elif 'UserModule' in json_data:
                users = json_data['UserModule'].get('users', {})
                for user_id, user_info in users.items():
                    profile_data.update({
                        'display_name': user_info.get('nickname', ''),
                        'bio': user_info.get('signature', ''),
                        'followers_count': user_info.get('followerCount', 0),
                        'following_count': user_info.get('followingCount', 0),
                        'posts_count': user_info.get('videoCount', 0),
                        'likes_count': user_info.get('heartCount', 0),
                        'is_verified': user_info.get('verified', False),
                        'is_private': user_info.get('privateAccount', False),
                        'profile_picture': user_info.get('avatarLarger', '')
                    })
                    break
        
        except Exception as e:
            logger.error(f"Error parsing profile from JSON: {str(e)}")
        
        return profile_data
    
    def _parse_profile_from_html(self, driver) -> Dict[str, Any]:
        """Parse profile information from HTML (fallback method)."""
        profile_data = {}
        
        try:
            # Try to find profile elements
            display_name_elem = self.safe_find_element(By.XPATH, "//h1[contains(@class, 'share-title')]")
            if display_name_elem:
                profile_data['display_name'] = self.extract_text_safely(display_name_elem)
            
            bio_elem = self.safe_find_element(By.XPATH, "//h2[contains(@class, 'share-sub-title')]")
            if bio_elem:
                profile_data['bio'] = self.extract_text_safely(bio_elem)
            
            # Extract follower/following counts
            stats_elements = self.safe_find_elements(By.XPATH, "//strong[contains(@class, 'number')]")
            if len(stats_elements) >= 3:
                profile_data['followers_count'] = self.parse_number(self.extract_text_safely(stats_elements[0]))
                profile_data['following_count'] = self.parse_number(self.extract_text_safely(stats_elements[1]))
                profile_data['posts_count'] = self.parse_number(self.extract_text_safely(stats_elements[2]))
            
            # Check if verified
            verified_elem = self.safe_find_element(By.XPATH, "//span[contains(@class, 'verify-icon')]")
            profile_data['is_verified'] = verified_elem is not None
        
        except Exception as e:
            logger.error(f"Error parsing profile from HTML: {str(e)}")
        
        return profile_data
    
    def _parse_posts_from_json(self, json_data: Dict, limit: int) -> List[Dict[str, Any]]:
        """Parse videos from JSON data."""
        posts = []
        
        try:
            # Navigate through JSON structure to find video data
            if 'ItemModule' in json_data:
                items = json_data['ItemModule']
                for item_id, item_data in list(items.items())[:limit]:
                    post_data = self._parse_video_node(item_data)
                    if post_data:
                        posts.append(post_data)
            
            # Alternative structure
            elif 'defaultScope' in json_data:
                video_list = json_data['defaultScope'].get('webapp.user-detail', {}).get('itemList', [])
                for item_data in video_list[:limit]:
                    post_data = self._parse_video_node(item_data)
                    if post_data:
                        posts.append(post_data)
        
        except Exception as e:
            logger.error(f"Error parsing videos from JSON: {str(e)}")
        
        return posts
    
    def _parse_posts_from_html(self, driver, limit: int) -> List[Dict[str, Any]]:
        """Parse videos from HTML (fallback method)."""
        posts = []
        
        try:
            # Find video elements
            video_elements = self.safe_find_elements(By.XPATH, "//div[contains(@class, 'video-feed-item')]//a")
            
            for i, video_elem in enumerate(video_elements[:limit]):
                try:
                    video_url = self.extract_attribute_safely(video_elem, 'href')
                    if video_url:
                        full_url = urljoin(self.BASE_URL, video_url)
                        posts.append({
                            'url': full_url,
                            'platform_video_id': video_url.split('/')[-1] if '/' in video_url else '',
                            'platform': 'tiktok'
                        })
                except Exception as e:
                    logger.error(f"Error parsing video {i}: {str(e)}")
        
        except Exception as e:
            logger.error(f"Error parsing videos from HTML: {str(e)}")
        
        return posts
    
    def _parse_video_node(self, node: Dict) -> Optional[Dict[str, Any]]:
        """Parse individual video node from JSON."""
        try:
            post_data = {
                'platform_video_id': node.get('id', ''),
                'url': f"{self.BASE_URL}/@{node.get('author', '')}/video/{node.get('id', '')}",
                'caption': '',
                'likes_count': 0,
                'comments_count': 0,
                'shares_count': 0,
                'views_count': 0,
                'posted_at': None,
                'hashtags': [],
                'mentions': [],
                'media_type': 'video',
                'is_video': True,
                'platform': 'tiktok'
            }
            
            # Extract caption
            desc = node.get('desc', '')
            post_data['caption'] = desc
            post_data['hashtags'] = self._extract_hashtags(desc)
            post_data['mentions'] = self._extract_mentions(desc)
            
            # Extract engagement metrics
            stats = node.get('stats', {})
            post_data['likes_count'] = stats.get('diggCount', 0)
            post_data['comments_count'] = stats.get('commentCount', 0)
            post_data['shares_count'] = stats.get('shareCount', 0)
            post_data['views_count'] = stats.get('playCount', 0)
            
            # Extract timestamp
            timestamp = node.get('createTime')
            if timestamp:
                post_data['posted_at'] = datetime.fromtimestamp(timestamp)
            
            return post_data
        
        except Exception as e:
            logger.error(f"Error parsing video node: {str(e)}")
            return None
    
    def _parse_post_from_json(self, json_data: Dict) -> Dict[str, Any]:
        """Parse video details from JSON data."""
        post_data = {}
        
        try:
            # Navigate through JSON structure to find video data
            if 'ItemModule' in json_data:
                items = json_data['ItemModule']
                for item_id, item_data in items.items():
                    post_data.update(self._parse_video_node(item_data))
                    break
        
        except Exception as e:
            logger.error(f"Error parsing video from JSON: {str(e)}")
        
        return post_data
    
    def _parse_post_from_html(self, driver) -> Dict[str, Any]:
        """Parse video details from HTML (fallback method)."""
        post_data = {}
        
        try:
            # Extract caption
            caption_elem = self.safe_find_element(By.XPATH, "//h1[contains(@class, 'video-meta-caption')]")
            if caption_elem:
                caption = self.extract_text_safely(caption_elem)
                post_data['caption'] = caption
                post_data['hashtags'] = self._extract_hashtags(caption)
                post_data['mentions'] = self._extract_mentions(caption)
            
            # Extract engagement metrics
            likes_elem = self.safe_find_element(By.XPATH, "//strong[contains(@class, 'video-count')]")
            if likes_elem:
                post_data['likes_count'] = self.parse_number(self.extract_text_safely(likes_elem))
        
        except Exception as e:
            logger.error(f"Error parsing video from HTML: {str(e)}")
        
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

