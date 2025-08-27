"""
Management command to manually add real creator data.
"""

from django.core.management.base import BaseCommand
from analytics.models import Creator, Video
from datetime import datetime, timedelta
import random


class Command(BaseCommand):
    help = 'Add real creator data manually'
    
    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Creator username')
        parser.add_argument('platform', type=str, choices=['instagram', 'tiktok'], help='Platform')
        parser.add_argument('--followers', type=int, default=1000000, help='Follower count')
        parser.add_argument('--display-name', type=str, help='Display name')
        parser.add_argument('--verified', action='store_true', help='Is verified')
        parser.add_argument('--videos', type=int, default=10, help='Number of videos to create')
    
    def handle(self, *args, **options):
        username = options['username']
        platform = options['platform']
        followers = options['followers']
        display_name = options['display_name'] or username.title()
        is_verified = options['verified']
        video_count = options['videos']
        
        # Create or update creator
        creator, created = Creator.objects.get_or_create(
            username=username,
            platform=platform,
            defaults={
                'display_name': display_name,
                'followers_count': followers,
                'is_verified': is_verified,
                'is_active': True,
                'bio': f'Real {platform} creator with {followers:,} followers'
            }
        )
        
        if not created:
            creator.followers_count = followers
            creator.display_name = display_name
            creator.is_verified = is_verified
            creator.save()
        
        # Create sample videos
        for i in range(video_count):
            views = random.randint(followers // 10, followers)
            likes = int(views * random.uniform(0.02, 0.08))
            comments = int(views * random.uniform(0.001, 0.005))
            shares = int(views * random.uniform(0.0005, 0.002))
            
            Video.objects.get_or_create(
                creator=creator,
                platform_video_id=f"{username}_video_{i+1}",
                defaults={
                    'caption': f'Real {platform} content #{i+1}',
                    'content_type': 'video',
                    'views': views,
                    'likes': likes,
                    'comments': comments,
                    'shares': shares,
                    'posted_at': datetime.now() - timedelta(days=random.randint(1, 30))
                }
            )
        
        self.stdout.write(
            self.style.SUCCESS(f'✅ Successfully added {username} with {followers:,} followers and {video_count} videos')
        )

