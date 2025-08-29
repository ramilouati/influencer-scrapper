"""
Video scraper for extracting video-level data from social media platforms.
"""

import re
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from urllib.parse import urlparse
from fake_useragent import UserAgent
import requests

logger = logging.getLogger(__name__)


class VideoScraper:
    """Scraper for extracting video data from creator profiles."""
    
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
        
        # Add common cookies
        self.session.cookies.update({
            'ig_did': 'fake_ig_did_value',
            'ig_nrcb': '1',
        })
    
    def scrape_creator_videos(self, creator_username: str, platform: str, max_videos: int = 20) -> List[Dict[str, Any]]:
        """Scrape videos from a creator's profile."""
        if platform == 'tiktok':
            return self.scrape_tiktok_videos(creator_username, max_videos)
        elif platform == 'instagram':
            return self.scrape_instagram_videos(creator_username, max_videos)
        else:
            logger.warning(f"Video scraping not implemented for platform: {platform}")
            return []
    
    def scrape_tiktok_videos(self, username: str, max_videos: int = 20) -> List[Dict[str, Any]]:
        """Scrape TikTok videos from a creator's profile."""
        videos = []
        
        try:
            url = f"https://www.tiktok.com/@{username}"
            response = self.session.get(url, timeout=15)
            
            if response.status_code == 200:
                page_source = response.text
                
                # Extract video data from TikTok page
                video_data = self._extract_tiktok_video_data(page_source, username)
                
                # Limit to max_videos
                videos = video_data[:max_videos]
                
                logger.info(f"Successfully scraped {len(videos)} TikTok videos for {username}")
            else:
                logger.error(f"Failed to access TikTok profile {username}: HTTP {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error scraping TikTok videos for {username}: {str(e)}")
        
        return videos
    
    def _extract_tiktok_video_data(self, page_source: str, username: str) -> List[Dict[str, Any]]:
        """Extract video data from TikTok page source."""
        videos = []
        
        try:
            # Method 1: Extract from SIGI_STATE
            match = re.search(r'<script id="SIGI_STATE" type="application/json">(.*?)</script>', page_source, re.DOTALL)
            if match:
                try:
                    json_data = json.loads(match.group(1))
                    
                    # Navigate through TikTok's nested structure
                    if 'ItemModule' in json_data:
                        items = json_data['ItemModule']
                        
                        for item_id, item_data in items.items():
                            if item_data.get('author', {}).get('uniqueId', '').lower() == username.lower():
                                video = self._parse_tiktok_video_item(item_data)
                                if video:
                                    videos.append(video)
                        
                except json.JSONDecodeError:
                    pass
            
            # Method 2: Extract from __UNIVERSAL_DATA_FOR_REHYDRATION__
            if not videos:
                match = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">(.*?)</script>', page_source, re.DOTALL)
                if match:
                    try:
                        json_data = json.loads(match.group(1))
                        
                        if 'defaultScope' in json_data:
                            user_detail = json_data['defaultScope'].get('webapp.user-detail', {})
                            if 'itemList' in user_detail:
                                for item in user_detail['itemList']:
                                    video = self._parse_tiktok_video_item(item)
                                    if video:
                                        videos.append(video)
                        
                    except json.JSONDecodeError:
                        pass
            
            # Method 3: Direct regex extraction (fallback)
            if not videos:
                videos = self._extract_tiktok_videos_regex(page_source, username)
            
        except Exception as e:
            logger.error(f"Error extracting TikTok video data: {str(e)}")
        
        return videos
    
    def _parse_tiktok_video_item(self, item_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse individual TikTok video item data."""
        try:
            video = {
                'platform_video_id': str(item_data.get('id', '')),
                'caption': item_data.get('desc', ''),
                'content_type': 'video',
                'video_url': item_data.get('video', {}).get('playAddr', ''),
                'thumbnail_url': item_data.get('video', {}).get('cover', ''),
                'views': item_data.get('stats', {}).get('playCount', 0),
                'likes': item_data.get('stats', {}).get('diggCount', 0),
                'comments': item_data.get('stats', {}).get('commentCount', 0),
                'shares': item_data.get('stats', {}).get('shareCount', 0),
                'saves': 0,  # TikTok doesn't provide save count
                'duration': item_data.get('video', {}).get('duration', 0),
                'posted_at': datetime.fromtimestamp(item_data.get('createTime', 0)),
                'hashtags': self._extract_hashtags(item_data.get('desc', '')),
                'mentions': self._extract_mentions(item_data.get('desc', '')),
            }
            
            # Only return if we have essential data
            if video['platform_video_id'] and video['views'] > 0:
                return video
                
        except Exception as e:
            logger.error(f"Error parsing TikTok video item: {str(e)}")
        
        return None
    
    def _extract_tiktok_videos_regex(self, page_source: str, username: str) -> List[Dict[str, Any]]:
        """Extract TikTok videos using regex patterns (fallback method)."""
        videos = []
        
        try:
            # Look for video patterns in HTML
            video_patterns = [
                r'"id":"(\d+)".*?"desc":"([^"]*?)".*?"playCount":(\d+).*?"diggCount":(\d+).*?"commentCount":(\d+).*?"shareCount":(\d+)',
                r'"videoId":"(\d+)".*?"description":"([^"]*?)".*?"viewCount":(\d+).*?"likeCount":(\d+).*?"commentCount":(\d+).*?"shareCount":(\d+)'
            ]
            
            for pattern in video_patterns:
                matches = re.findall(pattern, page_source, re.DOTALL)
                for match in matches:
                    try:
                        video = {
                            'platform_video_id': match[0],
                            'caption': match[1].replace('\\n', '\n'),
                            'content_type': 'video',
                            'video_url': '',
                            'thumbnail_url': '',
                            'views': int(match[2]),
                            'likes': int(match[3]),
                            'comments': int(match[4]),
                            'shares': int(match[5]),
                            'saves': 0,
                            'duration': 0,
                            'posted_at': datetime.now(),  # Fallback
                            'hashtags': self._extract_hashtags(match[1]),
                            'mentions': self._extract_mentions(match[1]),
                        }
                        videos.append(video)
                    except (ValueError, IndexError):
                        continue
                        
        except Exception as e:
            logger.error(f"Error extracting TikTok videos with regex: {str(e)}")
        
        return videos
    
    def scrape_instagram_videos(self, username: str, max_videos: int = 20) -> List[Dict[str, Any]]:
        """Scrape Instagram videos from a creator's profile."""
        videos = []
        
        try:
            url = f"https://www.instagram.com/{username}/"
            response = self.session.get(url, timeout=15)
            
            if response.status_code == 200:
                page_source = response.text
                
                # Extract video data from Instagram page
                video_data = self._extract_instagram_video_data(page_source, username)
                
                # Limit to max_videos
                videos = video_data[:max_videos]
                
                logger.info(f"Successfully scraped {len(videos)} Instagram videos for {username}")
            else:
                logger.error(f"Failed to access Instagram profile {username}: HTTP {response.status_code}")
                
        except Exception as e:
            logger.error(f"Error scraping Instagram videos for {username}: {str(e)}")
        
        return videos
    
    def _extract_instagram_video_data(self, page_source: str, username: str) -> List[Dict[str, Any]]:
        """Extract video data from Instagram page source."""
        videos = []
        
        try:
            # Method 1: Extract from window.__additionalDataLoaded
            match = re.search(r'window\.__additionalDataLoaded\([^,]+,\s*({.*?})\);', page_source)
            if match:
                try:
                    json_data = json.loads(match.group(1))
                    
                    if 'graphql' in json_data and 'user' in json_data['graphql']:
                        user = json_data['graphql']['user']
                        
                        if 'edge_owner_to_timeline_media' in user:
                            edges = user['edge_owner_to_timeline_media']['edges']
                            
                            for edge in edges:
                                node = edge['node']
                                video = self._parse_instagram_video_node(node)
                                if video:
                                    videos.append(video)
                        
                except json.JSONDecodeError:
                    pass
            
            # Method 2: Direct regex extraction (fallback)
            if not videos:
                videos = self._extract_instagram_videos_regex(page_source, username)
            
        except Exception as e:
            logger.error(f"Error extracting Instagram video data: {str(e)}")
        
        return videos
    
    def _parse_instagram_video_node(self, node: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse individual Instagram video node data."""
        try:
            # Determine content type
            content_type = 'video'
            if node.get('is_video', False):
                content_type = 'video'
            elif node.get('__typename') == 'GraphStory':
                content_type = 'story'
            elif node.get('__typename') == 'GraphReel':
                content_type = 'reel'
            
            video = {
                'platform_video_id': str(node.get('id', '')),
                'caption': node.get('edge_media_to_caption', {}).get('edges', [{}])[0].get('node', {}).get('text', ''),
                'content_type': content_type,
                'video_url': node.get('video_url', ''),
                'thumbnail_url': node.get('display_url', ''),
                'views': node.get('video_view_count', 0),
                'likes': node.get('edge_media_preview_like', {}).get('count', 0),
                'comments': node.get('edge_media_to_comment', {}).get('count', 0),
                'shares': 0,  # Instagram doesn't provide share count
                'saves': 0,   # Instagram doesn't provide save count
                'duration': 0,  # Instagram doesn't provide duration
                'posted_at': datetime.fromtimestamp(node.get('taken_at_timestamp', 0)),
                'hashtags': self._extract_hashtags(node.get('edge_media_to_caption', {}).get('edges', [{}])[0].get('node', {}).get('text', '')),
                'mentions': self._extract_mentions(node.get('edge_media_to_caption', {}).get('edges', [{}])[0].get('node', {}).get('text', '')),
            }
            
            # Only return if we have essential data
            if video['platform_video_id'] and (video['views'] > 0 or video['likes'] > 0):
                return video
                
        except Exception as e:
            logger.error(f"Error parsing Instagram video node: {str(e)}")
        
        return None
    
    def _extract_instagram_videos_regex(self, page_source: str, username: str) -> List[Dict[str, Any]]:
        """Extract Instagram videos using regex patterns (fallback method)."""
        videos = []
        
        try:
            # Look for video patterns in HTML
            video_patterns = [
                r'"id":"(\d+)".*?"edge_media_to_caption":\{"edges":\[\{"node":\{"text":"([^"]*?)"\}\}\].*?"video_view_count":(\d+).*?"edge_media_preview_like":\{"count":(\d+)\}.*?"edge_media_to_comment":\{"count":(\d+)\}',
            ]
            
            for pattern in video_patterns:
                matches = re.findall(pattern, page_source, re.DOTALL)
                for match in matches:
                    try:
                        video = {
                            'platform_video_id': match[0],
                            'caption': match[1].replace('\\n', '\n'),
                            'content_type': 'video',
                            'video_url': '',
                            'thumbnail_url': '',
                            'views': int(match[2]),
                            'likes': int(match[3]),
                            'comments': int(match[4]),
                            'shares': 0,
                            'saves': 0,
                            'duration': 0,
                            'posted_at': datetime.now(),  # Fallback
                            'hashtags': self._extract_hashtags(match[1]),
                            'mentions': self._extract_mentions(match[1]),
                        }
                        videos.append(video)
                    except (ValueError, IndexError):
                        continue
                        
        except Exception as e:
            logger.error(f"Error extracting Instagram videos with regex: {str(e)}")
        
        return videos
    
    def _extract_hashtags(self, text: str) -> List[str]:
        """Extract hashtags from text."""
        if not text:
            return []
        
        hashtags = re.findall(r'#(\w+)', text)
        return list(set(hashtags))  # Remove duplicates
    
    def _extract_mentions(self, text: str) -> List[str]:
        """Extract mentions from text."""
        if not text:
            return []
        
        mentions = re.findall(r'@(\w+)', text)
        return list(set(mentions))  # Remove duplicates
    
    def close(self):
        """Close session."""
        self.session.close()
