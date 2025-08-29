"""
Management command to scrape videos for existing creators.
"""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from analytics.models import Creator, Video
from scraping.video_scraper import VideoScraper
from scraping.data_processor import DataProcessor
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Scrape videos for existing creators'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            help='Specific username to scrape videos for'
        )
        parser.add_argument(
            '--platform',
            type=str,
            choices=['tiktok', 'instagram', 'youtube'],
            help='Platform to scrape videos from'
        )
        parser.add_argument(
            '--max-videos',
            type=int,
            default=20,
            help='Maximum number of videos to scrape per creator (default: 20)'
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Scrape videos for all creators'
        )
        parser.add_argument(
            '--force-update',
            action='store_true',
            help='Force update existing videos with new data'
        )
    
    def handle(self, *args, **options):
        username = options.get('username')
        platform = options.get('platform')
        max_videos = options.get('max_videos')
        all_creators = options.get('all')
        force_update = options.get('force_update')
        
        self.stdout.write(
            self.style.SUCCESS('🎬 Starting video scraping process...')
        )
        
        # Get creators to process
        creators = self._get_creators_to_process(username, platform, all_creators)
        
        if not creators:
            self.stdout.write(
                self.style.WARNING('No creators found to process.')
            )
            return
        
        self.stdout.write(
            self.style.SUCCESS(f'Found {creators.count()} creators to process.')
        )
        
        # Initialize scrapers
        video_scraper = VideoScraper()
        data_processor = DataProcessor()
        
        total_videos_scraped = 0
        total_videos_created = 0
        total_videos_updated = 0
        
        try:
            for creator in creators:
                self.stdout.write(
                    f'\n🔍 Processing {creator.username} ({creator.platform})...'
                )
                
                try:
                    # Scrape videos
                    videos_data = video_scraper.scrape_creator_videos(
                        creator.username,
                        creator.platform,
                        max_videos
                    )
                    
                    if not videos_data:
                        self.stdout.write(
                            self.style.WARNING(f'  No videos found for {creator.username}')
                        )
                        continue
                    
                    self.stdout.write(
                        f'  📹 Found {len(videos_data)} videos'
                    )
                    
                    # Process videos
                    for video_data in videos_data:
                        video_data['creator'] = creator
                        
                        # Check if video already exists
                        existing_video = Video.objects.filter(
                            platform_video_id=video_data['platform_video_id'],
                            creator=creator
                        ).first()
                        
                        if existing_video and not force_update:
                            self.stdout.write(
                                f'    ⏭️  Skipping existing video: {video_data["platform_video_id"]}'
                            )
                            continue
                        
                        # Process video
                        video = data_processor.process_video_data(video_data, creator)
                        
                        if video:
                            if existing_video:
                                total_videos_updated += 1
                                self.stdout.write(
                                    f'    ✅ Updated video: {video.platform_video_id} '
                                    f'({video.views:,} views, {video.likes:,} likes)'
                                )
                            else:
                                total_videos_created += 1
                                self.stdout.write(
                                    f'    🆕 Created video: {video.platform_video_id} '
                                    f'({video.views:,} views, {video.likes:,} likes)'
                                )
                        
                        total_videos_scraped += 1
                    
                    # Update creator's posts count
                    creator.posts_count = creator.videos.count()
                    creator.save()
                    
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'  ✅ Completed {creator.username}: '
                            f'{total_videos_created} new, {total_videos_updated} updated'
                        )
                    )
                    
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'  ❌ Error processing {creator.username}: {str(e)}')
                    )
                    logger.error(f"Error processing creator {creator.username}: {str(e)}")
                    continue
        
        finally:
            video_scraper.close()
        
        # Summary
        self.stdout.write(
            self.style.SUCCESS(
                f'\n🎉 Video scraping completed!\n'
                f'📊 Summary:\n'
                f'  • Creators processed: {creators.count()}\n'
                f'  • Total videos scraped: {total_videos_scraped}\n'
                f'  • New videos created: {total_videos_created}\n'
                f'  • Videos updated: {total_videos_updated}'
            )
        )
    
    def _get_creators_to_process(self, username, platform, all_creators):
        """Get creators to process based on command options."""
        if username:
            # Specific username
            creators = Creator.objects.filter(username=username)
            if not creators.exists():
                raise CommandError(f'Creator with username "{username}" not found.')
        elif all_creators:
            # All creators
            creators = Creator.objects.all()
        else:
            # Default: active creators with no videos
            creators = Creator.objects.filter(
                is_active=True
            ).exclude(
                videos__isnull=False
            )
        
        if platform:
            creators = creators.filter(platform=platform)
        
        return creators.order_by('username')
