"""
Simple scraper using requests for basic data collection.
This is a fallback when Selenium has issues.
"""

import requests
import json
import re
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from fake_useragent import UserAgent

logger = logging.getLogger(__name__)


class SimpleScraper:
    """Simple scraper using requests library."""
    
    def __init__(self):
        self.session = requests.Session()
        self.ua = UserAgent()
        self.setup_session()
    
    def setup_session(self):
        """Setup requests session with headers."""
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def scrape_instagram_profile(self, username: str) -> Dict[str, Any]:
        """Scrape Instagram profile using requests."""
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
            'platform': 'instagram'
        }
        
        try:
            url = f"https://www.instagram.com/{username}/"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                # Try to extract data from page source
                page_source = response.text
                
                # Look for JSON data in script tags
                json_match = re.search(r'window\._sharedData\s*=\s*({.*?});', page_source)
                if json_match:
                    try:
                        data = json.loads(json_match.group(1))
                        if 'entry_data' in data:
                            profile_page = data['entry_data'].get('ProfilePage', [])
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
                                    'profile_picture': user_info.get('profile_pic_url_hd', '')
                                })
                    except json.JSONDecodeError:
                        logger.warning(f"Could not parse JSON data for {username}")
                
                logger.info(f"Successfully scraped profile: {username}")
            else:
                logger.error(f"Failed to access profile {username}: HTTP {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error scraping Instagram profile {username}: {str(e)}")
        
        return profile_data
    
    def scrape_tiktok_profile(self, username: str) -> Dict[str, Any]:
        """Scrape TikTok profile using requests."""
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
            'platform': 'tiktok'
        }
        
        try:
            url = f"https://www.tiktok.com/@{username}"
            response = self.session.get(url, timeout=10)
            
            if response.status_code == 200:
                page_source = response.text
                
                # Look for JSON data in script tags
                json_match = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">(.*?)</script>', page_source, re.DOTALL)
                if json_match:
                    try:
                        data = json.loads(json_match.group(1))
                        # Parse TikTok data structure
                        if 'defaultScope' in data:
                            user_info = data['defaultScope'].get('webapp.user-detail', {}).get('userInfo', {}).get('user', {})
                            
                            profile_data.update({
                                'display_name': user_info.get('nickname', ''),
                                'bio': user_info.get('signature', ''),
                                'followers_count': user_info.get('followerCount', 0),
                                'following_count': user_info.get('followingCount', 0),
                                'posts_count': user_info.get('videoCount', 0),
                                'is_verified': user_info.get('verified', False),
                                'is_private': user_info.get('privateAccount', False),
                                'profile_picture': user_info.get('avatarLarger', '')
                            })
                    except json.JSONDecodeError:
                        logger.warning(f"Could not parse JSON data for {username}")
                
                logger.info(f"Successfully scraped profile: {username}")
            else:
                logger.error(f"Failed to access profile {username}: HTTP {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error scraping TikTok profile {username}: {str(e)}")
        
        return profile_data
    
    def close(self):
        """Close session."""
        self.session.close()

