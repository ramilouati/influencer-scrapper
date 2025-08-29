"""
Data processor for saving scraped data to the database.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from django.utils import timezone
from analytics.models import Creator, Video, PerformanceSnapshot

logger = logging.getLogger(__name__)


class DataProcessor:
    """Process and save scraped data to the database."""
    
    def __init__(self):
        self.created_creators = 0
        self.updated_creators = 0
        self.created_videos = 0
        self.updated_videos = 0
    
    def process_creator_data(self, profile_data: Dict[str, Any]) -> Optional[Creator]:
        """Process and save creator profile data."""
        try:
            # Check for errors first
            if 'error' in profile_data:
                logger.warning(f"Skipping creator creation due to error: {profile_data['error']}")
                return None
            
            # Check for captcha detection
            if profile_data.get('captcha_detected', False):
                logger.warning(f"Skipping creator creation due to captcha detection for: {profile_data.get('username', 'unknown')}")
                return None
            
            username = profile_data.get('username', '').strip()
            platform = profile_data.get('platform', '').lower()
            
            if not username or not platform:
                logger.error("Missing required fields: username or platform")
                return None
            
            # Get or create creator
            creator, created = Creator.objects.get_or_create(
                username=username,
                platform=platform,
                defaults={
                    'display_name': profile_data.get('display_name', ''),
                    'bio': profile_data.get('bio', ''),
                    'followers_count': profile_data.get('followers_count', 0),
                    'following_count': profile_data.get('following_count', 0),
                    'posts_count': profile_data.get('posts_count', 0),
                    'is_verified': profile_data.get('is_verified', False),
                    'is_private': profile_data.get('is_private', False),
                    'profile_picture': profile_data.get('profile_picture', ''),
                    'profile_url': profile_data.get('profile_url', ''),
                    'is_active': True
                }
            )
            
            if created:
                self.created_creators += 1
                logger.info(f"Created new creator: {username} ({platform})")
            else:
                # Update existing creator
                creator.display_name = profile_data.get('display_name', creator.display_name)
                creator.bio = profile_data.get('bio', creator.bio)
                creator.followers_count = profile_data.get('followers_count', creator.followers_count)
                creator.following_count = profile_data.get('following_count', creator.following_count)
                creator.posts_count = profile_data.get('posts_count', creator.posts_count)
                creator.is_verified = profile_data.get('is_verified', creator.is_verified)
                creator.is_private = profile_data.get('is_private', creator.is_private)
                creator.profile_picture = profile_data.get('profile_picture', creator.profile_picture)
                creator.profile_url = profile_data.get('profile_url', creator.profile_url)
                creator.last_updated = timezone.now()
                creator.save()
                
                self.updated_creators += 1
                logger.info(f"Updated creator: {username} ({platform})")
            
            return creator
        
        except Exception as e:
            logger.error(f"Error processing creator data: {str(e)}")
            return None
    
    def process_video_data(self, video_data: Dict[str, Any], creator: Creator) -> Optional[Video]:
        """Process and save video data."""
        try:
            platform_video_id = video_data.get('platform_video_id', '').strip()
            
            if not platform_video_id:
                logger.error("Missing platform_video_id")
                return None
            
            # Get or create video
            video, created = Video.objects.get_or_create(
                platform_video_id=platform_video_id,
                creator=creator,
                defaults={
                    'caption': video_data.get('caption', ''),
                    'content_type': self._map_content_type(video_data.get('content_type', 'video')),
                    'video_url': video_data.get('video_url', ''),
                    'thumbnail_url': video_data.get('thumbnail_url', ''),
                    'views': video_data.get('views', 0),
                    'likes': video_data.get('likes', 0),
                    'comments': video_data.get('comments', 0),
                    'shares': video_data.get('shares', 0),
                    'saves': video_data.get('saves', 0),
                    'duration': video_data.get('duration', 0),
                    'posted_at': video_data.get('posted_at', timezone.now()),
                    'hashtags': video_data.get('hashtags', []),
                    'mentions': video_data.get('mentions', []),
                    'is_viral': self._is_viral(video_data.get('views', 0)),
                    'viral_threshold': 10000  # Default threshold
                }
            )
            
            if created:
                self.created_videos += 1
                logger.info(f"Created new video: {platform_video_id} for {creator.username}")
            else:
                # Update existing video with new data
                video.caption = video_data.get('caption', video.caption)
                video.content_type = self._map_content_type(video_data.get('content_type', video.content_type))
                video.video_url = video_data.get('video_url', video.video_url)
                video.thumbnail_url = video_data.get('thumbnail_url', video.thumbnail_url)
                video.views = video_data.get('views', video.views)
                video.likes = video_data.get('likes', video.likes)
                video.comments = video_data.get('comments', video.comments)
                video.shares = video_data.get('shares', video.shares)
                video.saves = video_data.get('saves', video.saves)
                video.duration = video_data.get('duration', video.duration)
                video.posted_at = video_data.get('posted_at', video.posted_at)
                video.hashtags = video_data.get('hashtags', video.hashtags)
                video.mentions = video_data.get('mentions', video.mentions)
                video.last_updated = timezone.now()
                video.save()
                
                self.updated_videos += 1
                logger.info(f"Updated video: {platform_video_id} for {creator.username}")
            
            return video
        
        except Exception as e:
            logger.error(f"Error processing video data: {str(e)}")
            return None
    
    def process_posts_data(self, posts_data: List[Dict[str, Any]], creator: Creator) -> List[Video]:
        """Process and save multiple posts/videos."""
        videos = []
        
        for post_data in posts_data:
            video = self.process_video_data(post_data, creator)
            if video:
                videos.append(video)
        
        return videos
    
    def process_creator_with_videos(self, profile_data: Dict[str, Any], max_videos: int = 20) -> Optional[Creator]:
        """Process creator data and scrape their videos."""
        try:
            # First process the creator
            creator = self.process_creator_data(profile_data)
            if not creator:
                return None
            
            # Now scrape and process videos
            from scraping.video_scraper import VideoScraper
            
            video_scraper = VideoScraper()
            try:
                # Scrape videos from the creator's profile
                videos_data = video_scraper.scrape_creator_videos(
                    creator.username, 
                    creator.platform, 
                    max_videos
                )
                
                logger.info(f"Scraped {len(videos_data)} videos for {creator.username}")
                
                # Process each video
                for video_data in videos_data:
                    # Add creator reference to video data
                    video_data['creator'] = creator
                    self.process_video_data(video_data, creator)
                
                logger.info(f"Successfully processed {len(videos_data)} videos for {creator.username}")
                
            finally:
                video_scraper.close()
            
            return creator
        
        except Exception as e:
            logger.error(f"Error processing creator with videos: {str(e)}")
            return None
    
    def create_performance_snapshot(self, creator: Creator) -> Optional[PerformanceSnapshot]:
        """Create a performance snapshot for a creator."""
        try:
            # Get current metrics
            total_videos = creator.videos.count()
            total_views = sum(video.views for video in creator.videos.all())
            average_views = total_views / total_videos if total_videos > 0 else 0
            
            # Calculate average engagement rate
            videos_with_engagement = creator.videos.filter(views__gt=0)
            if videos_with_engagement.exists():
                total_engagement_rate = sum(
                    (video.likes + video.comments + video.shares) / video.views * 100 
                    for video in videos_with_engagement
                )
                average_engagement_rate = total_engagement_rate / videos_with_engagement.count()
            else:
                average_engagement_rate = 0
            
            # Get previous snapshot for growth calculation
            previous_snapshot = PerformanceSnapshot.objects.filter(
                creator=creator
            ).order_by('-snapshot_date').first()
            
            followers_growth = 0
            views_growth = 0
            
            if previous_snapshot:
                followers_growth = creator.followers_count - previous_snapshot.followers_count
                views_growth = total_views - previous_snapshot.total_views
            
            # Calculate videos per week (last 30 days)
            thirty_days_ago = timezone.now() - timezone.timedelta(days=30)
            recent_videos = creator.videos.filter(posted_at__gte=thirty_days_ago).count()
            videos_per_week = recent_videos / 4.3  # 30 days / 7 days
            
            # Create snapshot
            snapshot = PerformanceSnapshot.objects.create(
                creator=creator,
                snapshot_date=timezone.now().date(),
                followers_count=creator.followers_count,
                following_count=creator.following_count,
                total_videos=total_videos,
                total_views=total_views,
                average_views=average_views,
                average_engagement_rate=average_engagement_rate,
                followers_growth=followers_growth,
                views_growth=views_growth,
                views_per_follower=total_views / creator.followers_count if creator.followers_count > 0 else 0,
                videos_per_week=videos_per_week
            )
            
            logger.info(f"Created performance snapshot for {creator.username}")
            return snapshot
        
        except Exception as e:
            logger.error(f"Error creating performance snapshot: {str(e)}")
            return None
    
    def _map_content_type(self, media_type: str) -> str:
        """Map media type to content type."""
        mapping = {
            'video': 'video',
            'image': 'post',
            'reel': 'reel',
            'story': 'story'
        }
        return mapping.get(media_type.lower(), 'video')
    
    def _is_viral(self, views_count: int, threshold: int = 10000) -> bool:
        """Determine if content is viral based on views."""
        return views_count >= threshold
    
    def get_stats(self) -> Dict[str, int]:
        """Get processing statistics."""
        return {
            'created_creators': self.created_creators,
            'updated_creators': self.updated_creators,
            'created_videos': self.created_videos,
            'updated_videos': self.updated_videos
        }
    
    def reset_stats(self):
        """Reset processing statistics."""
        self.created_creators = 0
        self.updated_creators = 0
        self.created_videos = 0
        self.updated_videos = 0

