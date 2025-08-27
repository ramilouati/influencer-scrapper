"""
Django management command to create sample data for testing.
"""

import random
from datetime import datetime, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from analytics.models import Creator, Video, PerformanceSnapshot, CompetitorAnalysis


class Command(BaseCommand):
    help = 'Create sample data for testing the influencer analytics platform'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--creators',
            type=int,
            default=10,
            help='Number of creators to create (default: 10)'
        )
        parser.add_argument(
            '--videos-per-creator',
            type=int,
            default=20,
            help='Number of videos per creator (default: 20)'
        )
    
    def handle(self, *args, **options):
        num_creators = options['creators']
        videos_per_creator = options['videos_per_creator']
        
        self.stdout.write(
            self.style.SUCCESS(f'Creating {num_creators} creators with {videos_per_creator} videos each...')
        )
        
        # Sample data
        platforms = ['instagram', 'tiktok']
        content_types = ['video', 'post', 'reel', 'story']
        
        sample_names = [
            'Alex Johnson', 'Sarah Chen', 'Mike Rodriguez', 'Emma Wilson', 'David Kim',
            'Lisa Thompson', 'James Brown', 'Maria Garcia', 'Chris Taylor', 'Anna Lee',
            'Tom Anderson', 'Sophie Martin', 'Ryan Davis', 'Olivia White', 'Lucas Miller'
        ]
        
        sample_usernames = [
            'alexj', 'sarahc', 'miker', 'emmaw', 'davidk',
            'lisat', 'jamesb', 'mariag', 'christ', 'annal',
            'toma', 'sophiem', 'ryand', 'oliviaw', 'lucasm'
        ]
        
        sample_bios = [
            'Content creator | Travel enthusiast | Coffee lover ☕',
            'Fitness coach | Healthy lifestyle advocate 💪',
            'Food blogger | Recipe developer | Food photographer 📸',
            'Fashion influencer | Style tips | Sustainable fashion 👗',
            'Tech reviewer | Gadget enthusiast | Innovation lover 📱',
            'Beauty guru | Makeup artist | Skincare expert 💄',
            'Gaming streamer | Esports player | Tech geek 🎮',
            'Lifestyle blogger | Mom of 2 | Family adventures 👨‍👩‍👧‍👦',
            'Music producer | DJ | Sound engineer 🎵',
            'Art director | Creative designer | Visual storyteller 🎨'
        ]
        
        created_creators = 0
        created_videos = 0
        
        for i in range(num_creators):
            # Create creator
            platform = random.choice(platforms)
            username = sample_usernames[i % len(sample_usernames)] + str(i + 1)
            display_name = sample_names[i % len(sample_names)]
            
            creator = Creator.objects.create(
                username=username,
                display_name=display_name,
                platform=platform,
                bio=random.choice(sample_bios),
                followers_count=random.randint(1000, 1000000),
                following_count=random.randint(100, 5000),
                is_verified=random.choice([True, False]),
                is_private=random.choice([True, False]),
                is_competitor=random.choice([True, False]),
                is_active=True,
                profile_url=f"https://{platform}.com/{username}",
                profile_picture=f"https://via.placeholder.com/150?text={username[0].upper()}"
            )
            
            created_creators += 1
            
            # Create videos for this creator
            for j in range(videos_per_creator):
                # Random date within last 90 days
                days_ago = random.randint(1, 90)
                posted_at = timezone.now() - timedelta(days=days_ago)
                
                views = random.randint(100, 1000000)
                likes = random.randint(10, views // 10)
                comments = random.randint(0, likes // 5)
                shares = random.randint(0, likes // 10)
                
                video = Video.objects.create(
                    creator=creator,
                    platform_video_id=f"{platform}_{username}_{j}",
                    caption=f"Check out this amazing content! #{platform} #{username} #viral",
                    content_type=random.choice(content_types),
                    video_url=f"https://{platform}.com/{username}/video/{j}",
                    views=views,
                    likes=likes,
                    comments=comments,
                    shares=shares,
                    saves=random.randint(0, likes // 20),
                    posted_at=posted_at,
                    hashtags=[f"#{platform}", f"#{username}", "#viral", "#content"],
                    mentions=[f"@{username}"],
                    is_viral=views > 100000,
                    viral_threshold=100000
                )
                
                created_videos += 1
            
            # Create performance snapshot
            PerformanceSnapshot.objects.create(
                creator=creator,
                snapshot_date=timezone.now().date(),
                followers_count=creator.followers_count,
                following_count=creator.following_count,
                total_videos=creator.videos.count(),
                total_views=sum(v.views for v in creator.videos.all()),
                average_views=creator.average_views,
                average_engagement_rate=creator.average_engagement_rate,
                followers_growth=random.randint(-1000, 5000),
                views_growth=random.randint(-10000, 50000),
                views_per_follower=creator.views_per_follower,
                videos_per_week=random.uniform(1, 7)
            )
            
            # Create competitor analysis if marked as competitor
            if creator.is_competitor:
                CompetitorAnalysis.objects.create(
                    creator=creator,
                    analyzed_at=timezone.now(),
                    followers_rank=random.randint(1, 100),
                    views_rank=random.randint(1, 100),
                    engagement_rank=random.randint(1, 100),
                    followers_growth_rate=random.uniform(-5, 15),
                    content_frequency=random.uniform(1, 7),
                    top_performing_content_type=random.choice(content_types),
                    best_posting_times=['morning', 'evening'],
                    strengths=['High engagement', 'Consistent posting', 'Quality content'],
                    weaknesses=['Limited reach', 'Niche audience'],
                    opportunities=['Brand partnerships', 'Cross-platform growth'],
                    threats=['Algorithm changes', 'Competition'],
                    notes=f"Strong performer in {platform} space with consistent growth."
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nSample data created successfully!\n'
                f'Created {created_creators} creators\n'
                f'Created {created_videos} videos\n'
                f'Created {PerformanceSnapshot.objects.count()} performance snapshots\n'
                f'Created {CompetitorAnalysis.objects.count()} competitor analyses'
            )
        )

