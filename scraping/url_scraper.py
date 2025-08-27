"""
URL-based scraper that can extract data from creator URLs.
"""

import re
import requests
import json
import logging
from typing import Dict, Any, Optional
from urllib.parse import urlparse
from fake_useragent import UserAgent

logger = logging.getLogger(__name__)


class URLScraper:
    """Scraper that works with creator URLs."""
    
    def __init__(self):
        self.session = requests.Session()
        self.ua = UserAgent()
        self.setup_session()
    
    def setup_session(self):
        """Setup requests session with headers and cookies."""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        })
        
        # Add common cookies that help bypass basic detection
        # Note: For real scraping, you'd need to get these from a logged-in browser
        self.session.cookies.update({
            'ig_did': 'fake_ig_did_value',
            'ig_nrcb': '1',
        })
    
    def extract_username_from_url(self, url: str) -> Optional[str]:
        """Extract username from various URL formats."""
        try:
            parsed = urlparse(url)
            
            # Instagram URLs
            if 'instagram.com' in parsed.netloc:
                # Handle formats like: /username/, /username, /p/post_id/
                path_parts = [p for p in parsed.path.split('/') if p]
                if path_parts and path_parts[0] != 'p':
                    return path_parts[0]
            
            # TikTok URLs
            elif 'tiktok.com' in parsed.netloc:
                # Handle formats like: /@username, /@username/video/123
                path_parts = [p for p in parsed.path.split('/') if p]
                if path_parts and path_parts[0].startswith('@'):
                    return path_parts[0][1:]  # Remove @ symbol
            
            # YouTube URLs (bonus)
            elif 'youtube.com' in parsed.netloc or 'youtu.be' in parsed.netloc:
                if 'youtu.be' in parsed.netloc:
                    return parsed.path[1:]  # Remove leading /
                elif 'channel' in parsed.path:
                    return f"channel_{parsed.path.split('/')[-1]}"
                elif 'user' in parsed.path:
                    return parsed.path.split('/')[-1]
            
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
        elif 'youtube.com' in url or 'youtu.be' in url:
            return 'youtube'
        else:
            return 'unknown'
    
    def scrape_from_url(self, url: str) -> Dict[str, Any]:
        """Scrape creator data from URL."""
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
        elif platform == 'youtube':
            return self.scrape_youtube_profile(username, url)
        else:
            return {
                'error': f'Unsupported platform: {platform}',
                'platform': platform,
                'url': url,
                'username': username
            }
    
    def scrape_instagram_profile(self, username: str, original_url: str = None) -> Dict[str, Any]:
        """Scrape Instagram profile."""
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
            url = f"https://www.instagram.com/{username}/"
            response = self.session.get(url, timeout=15)
            
            if response.status_code == 200:
                page_source = response.text
                
                # Check for private account
                if 'This Account is Private' in page_source:
                    profile_data['is_private'] = True
                    profile_data['display_name'] = username
                    logger.info(f"Private Instagram account: {username}")
                    return profile_data
                
                # Try multiple JSON extraction methods (updated for 2024)
                json_data = None
                user_info = None
                
                # Method 1: window.__additionalDataLoaded (current method)
                match = re.search(r'window\.__additionalDataLoaded\([^,]+,\s*({.*?})\);', page_source)
                if match:
                    try:
                        json_data = json.loads(match.group(1))
                        if 'graphql' in json_data and 'user' in json_data['graphql']:
                            user_info = json_data['graphql']['user']
                    except json.JSONDecodeError:
                        pass
                
                # Method 2: Look for JSON-LD structured data
                if not user_info:
                    matches = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page_source, re.DOTALL)
                    for match in matches:
                        try:
                            data = json.loads(match)
                            if isinstance(data, dict) and 'mainEntity' in data:
                                main_entity = data['mainEntity']
                                if 'interactionStatistic' in main_entity:
                                    # Extract follower count from structured data
                                    for stat in main_entity['interactionStatistic']:
                                        if stat.get('interactionType', {}).get('@type') == 'FollowAction':
                                            profile_data['followers_count'] = int(stat.get('userInteractionCount', 0))
                                            break
                        except (json.JSONDecodeError, KeyError, ValueError):
                            continue
                
                # Method 3: Direct regex extraction from HTML (fallback)
                if not user_info and profile_data['followers_count'] == 0:
                    # Look for follower count in various formats
                    patterns = [
                        r'"edge_followed_by":\{"count":(\d+)\}',
                        r'"follower_count":(\d+)',
                        r'"followers":(\d+)',
                        r'(\d+(?:,\d+)*)\s+followers',
                        r'(\d+(?:,\d+)*)\s+Followers'
                    ]
                    
                    for pattern in patterns:
                        match = re.search(pattern, page_source, re.IGNORECASE)
                        if match:
                            try:
                                count_str = match.group(1).replace(',', '')
                                profile_data['followers_count'] = int(count_str)
                                break
                            except ValueError:
                                continue
                
                # Method 4: Look for posts count
                if profile_data['posts_count'] == 0:
                    post_patterns = [
                        r'"edge_owner_to_timeline_media":\{"count":(\d+)\}',
                        r'"media_count":(\d+)',
                        r'"posts":(\d+)',
                        r'(\d+)\s+posts',
                        r'(\d+)\s+Posts'
                    ]
                    
                    for pattern in post_patterns:
                        match = re.search(pattern, page_source, re.IGNORECASE)
                        if match:
                            try:
                                profile_data['posts_count'] = int(match.group(1))
                                break
                            except ValueError:
                                continue
                
                if json_data:
                    # Parse Instagram data structure
                    user_info = None
                    
                    if 'entry_data' in json_data:
                        profile_page = json_data['entry_data'].get('ProfilePage', [])
                        if profile_page:
                            user_info = profile_page[0].get('graphql', {}).get('user', {})
                    
                    if user_info:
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
                
                # Fallback: Try to extract basic info from HTML
                if profile_data['followers_count'] == 0:
                    # Look for follower count in meta tags
                    meta_match = re.search(r'"edge_followed_by":\{"count":(\d+)\}', page_source)
                    if meta_match:
                        profile_data['followers_count'] = int(meta_match.group(1))
                
                logger.info(f"Successfully scraped Instagram profile: {username}")
                
            else:
                logger.error(f"Failed to access Instagram profile {username}: HTTP {response.status_code}")
                profile_data['error'] = f'HTTP {response.status_code}'
                
        except Exception as e:
            logger.error(f"Error scraping Instagram profile {username}: {str(e)}")
            profile_data['error'] = str(e)
        
        return profile_data
    
    def scrape_tiktok_profile(self, username: str, original_url: str = None) -> Dict[str, Any]:
        """Scrape TikTok profile."""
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
            url = f"https://www.tiktok.com/@{username}"
            response = self.session.get(url, timeout=15)
            
            if response.status_code == 200:
                page_source = response.text
                
                # Try multiple JSON extraction methods for TikTok (updated for 2024)
                json_data = None
                user_info = None
                
                # Method 1: SIGI_STATE (most reliable for TikTok)
                match = re.search(r'<script id="SIGI_STATE" type="application/json">(.*?)</script>', page_source, re.DOTALL)
                if match:
                    try:
                        json_data = json.loads(match.group(1))
                        # Navigate through TikTok's nested structure
                        if 'UserModule' in json_data and 'users' in json_data['UserModule']:
                            users = json_data['UserModule']['users']
                            # Find user by username
                            for user_id, user_data in users.items():
                                if user_data.get('uniqueId', '').lower() == username.lower():
                                    user_info = user_data
                                    break
                    except json.JSONDecodeError:
                        pass
                
                # Method 2: __UNIVERSAL_DATA_FOR_REHYDRATION__ (fallback)
                if not user_info:
                    match = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">(.*?)</script>', page_source, re.DOTALL)
                    if match:
                        try:
                            json_data = json.loads(match.group(1))
                            if 'defaultScope' in json_data:
                                user_info = json_data['defaultScope'].get('webapp.user-detail', {}).get('userInfo', {}).get('user', {})
                        except json.JSONDecodeError:
                            pass
                
                # Method 3: Direct regex extraction (fallback)
                if not user_info and profile_data['followers_count'] == 0:
                    # Look for follower count in various TikTok formats
                    patterns = [
                        r'"followerCount":(\d+)',
                        r'"followers":(\d+)',
                        r'(\d+(?:,\d+)*)\s+followers',
                        r'(\d+(?:,\d+)*)\s+Followers'
                    ]
                    
                    for pattern in patterns:
                        match = re.search(pattern, page_source, re.IGNORECASE)
                        if match:
                            try:
                                count_str = match.group(1).replace(',', '')
                                profile_data['followers_count'] = int(count_str)
                                break
                            except ValueError:
                                continue
                
                # Method 4: Look for video count
                if profile_data['posts_count'] == 0:
                    video_patterns = [
                        r'"videoCount":(\d+)',
                        r'"videos":(\d+)',
                        r'(\d+)\s+videos',
                        r'(\d+)\s+Videos'
                    ]
                    
                    for pattern in video_patterns:
                        match = re.search(pattern, page_source, re.IGNORECASE)
                        if match:
                            try:
                                profile_data['posts_count'] = int(match.group(1))
                                break
                            except ValueError:
                                continue
                
                if user_info:
                    profile_data.update({
                        'display_name': user_info.get('nickname', ''),
                        'bio': user_info.get('signature', ''),
                        'followers_count': user_info.get('followerCount', profile_data['followers_count']),
                        'following_count': user_info.get('followingCount', 0),
                        'posts_count': user_info.get('videoCount', profile_data['posts_count']),
                        'is_verified': user_info.get('verified', False),
                        'is_private': user_info.get('privateAccount', False),
                        'profile_picture': user_info.get('avatarLarger', '')
                    })
                
                logger.info(f"Successfully scraped TikTok profile: {username}")
                
            else:
                logger.error(f"Failed to access TikTok profile {username}: HTTP {response.status_code}")
                profile_data['error'] = f'HTTP {response.status_code}'
                
        except Exception as e:
            logger.error(f"Error scraping TikTok profile {username}: {str(e)}")
            profile_data['error'] = str(e)
        
        return profile_data
    
    def scrape_youtube_profile(self, username: str, original_url: str = None) -> Dict[str, Any]:
        """Scrape YouTube profile (basic implementation)."""
        profile_data = {
            'username': username,
            'display_name': username,
            'bio': '',
            'followers_count': 0,
            'following_count': 0,
            'posts_count': 0,
            'is_verified': False,
            'is_private': False,
            'profile_picture': '',
            'platform': 'youtube',
            'profile_url': original_url or f'https://www.youtube.com/@{username}'
        }
        
        # YouTube scraping is more complex and requires API or different approach
        # For now, just return basic structure
        logger.info(f"YouTube scraping not fully implemented for: {username}")
        
        return profile_data
    
    def close(self):
        """Close session."""
        self.session.close()
