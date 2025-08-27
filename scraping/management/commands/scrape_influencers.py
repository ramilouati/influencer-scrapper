"""
Django management command to scrape influencers from multiple platforms.
"""

import logging
import json
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from scraping.instagram_scraper import InstagramScraper
from scraping.tiktok_scraper import TikTokScraper
from scraping.data_processor import DataProcessor

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Scrape influencers from Instagram and TikTok'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--config-file',
            type=str,
            help='JSON configuration file with usernames and settings'
        )
        parser.add_argument(
            '--platform',
            type=str,
            choices=['instagram', 'tiktok', 'both'],
            default='both',
            help='Platform to scrape (default: both)'
        )
        parser.add_argument(
            '--usernames',
            nargs='+',
            type=str,
            help='Usernames to scrape (format: platform:username)'
        )
        parser.add_argument(
            '--posts-limit',
            type=int,
            default=20,
            help='Maximum number of posts/videos to scrape per profile (default: 20)'
        )
        parser.add_argument(
            '--headless',
            action='store_true',
            help='Run browser in headless mode'
        )
        parser.add_argument(
            '--instagram-username',
            type=str,
            help='Instagram username for login (optional)'
        )
        parser.add_argument(
            '--instagram-password',
            type=str,
            help='Instagram password for login (optional)'
        )
        parser.add_argument(
            '--create-snapshots',
            action='store_true',
            help='Create performance snapshots after scraping'
        )
        parser.add_argument(
            '--delay',
            type=float,
            default=2.0,
            help='Delay between requests in seconds (default: 2.0)'
        )
    
    def handle(self, *args, **options):
        config_file = options.get('config_file')
        platform = options['platform']
        usernames = options.get('usernames', [])
        posts_limit = options['posts_limit']
        headless = options['headless']
        instagram_username = options.get('instagram_username')
        instagram_password = options.get('instagram_password')
        create_snapshots = options['create_snapshots']
        delay = options['delay']
        
        # Load configuration from file if provided
        if config_file:
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                usernames = config.get('usernames', [])
                posts_limit = config.get('posts_limit', posts_limit)
                platform = config.get('platform', platform)
                instagram_username = config.get('instagram_username', instagram_username)
                instagram_password = config.get('instagram_password', instagram_password)
            except Exception as e:
                raise CommandError(f'Error loading config file: {str(e)}')
        
        if not usernames:
            raise CommandError('No usernames provided. Use --usernames or --config-file')
        
        self.stdout.write(
            self.style.SUCCESS(f'Starting scraping for {len(usernames)} profiles...')
        )
        
        # Initialize scrapers
        scrapers = {}
        if platform in ['instagram', 'both']:
            scrapers['instagram'] = InstagramScraper(
                username=instagram_username,
                password=instagram_password,
                headless=headless
            )
        
        if platform in ['tiktok', 'both']:
            scrapers['tiktok'] = TikTokScraper(headless=headless)
        
        # Initialize data processor
        processor = DataProcessor()
        
        try:
            # Login to Instagram if credentials provided
            if 'instagram' in scrapers and instagram_username and instagram_password:
                self.stdout.write('Logging in to Instagram...')
                if not scrapers['instagram'].login():
                    self.stdout.write(
                        self.style.WARNING('Failed to login to Instagram, continuing without login')
                    )
                else:
                    self.stdout.write(self.style.SUCCESS('Successfully logged in to Instagram'))
            
            # Process each username
            for username_entry in usernames:
                try:
                    # Parse username entry
                    if ':' in username_entry:
                        platform_name, username = username_entry.split(':', 1)
                    else:
                        platform_name = platform if platform != 'both' else 'instagram'
                        username = username_entry
                    
                    # Skip if platform not in scrapers
                    if platform_name not in scrapers:
                        self.stdout.write(
                            self.style.WARNING(f'Skipping {username}: {platform_name} scraper not available')
                        )
                        continue
                    
                    self.stdout.write(f'Scraping {platform_name} profile: {username}')
                    
                    # Scrape profile data
                    profile_data = scrapers[platform_name].scrape_profile(username)
                    if not profile_data.get('username'):
                        self.stdout.write(
                            self.style.WARNING(f'Failed to scrape profile: {username}')
                        )
                        continue
                    
                    # Process and save creator data
                    creator = processor.process_creator_data(profile_data)
                    if not creator:
                        self.stdout.write(
                            self.style.WARNING(f'Failed to save creator: {username}')
                        )
                        continue
                    
                    self.stdout.write(
                        self.style.SUCCESS(f'Successfully processed profile: {username}')
                    )
                    
                    # Scrape posts/videos
                    if not profile_data.get('is_private', False):
                        self.stdout.write(f'Scraping content for: {username}')
                        
                        posts_data = scrapers[platform_name].scrape_posts(username, posts_limit)
                        if posts_data:
                            videos = processor.process_posts_data(posts_data, creator)
                            self.stdout.write(
                                self.style.SUCCESS(
                                    f'Successfully processed {len(videos)} items for {username}'
                                )
                            )
                        else:
                            self.stdout.write(
                                self.style.WARNING(f'No content found for: {username}')
                            )
                    else:
                        self.stdout.write(
                            self.style.WARNING(f'Profile is private, skipping content: {username}')
                        )
                    
                    # Create performance snapshot if requested
                    if create_snapshots:
                        snapshot = processor.create_performance_snapshot(creator)
                        if snapshot:
                            self.stdout.write(
                                self.style.SUCCESS(f'Created performance snapshot for: {username}')
                            )
                    
                    # Add delay between profiles
                    if delay > 0:
                        import time
                        time.sleep(delay)
                
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Error scraping {username_entry}: {str(e)}')
                    )
                    logger.error(f'Error scraping {username_entry}: {str(e)}')
                    continue
            
            # Display statistics
            stats = processor.get_stats()
            self.stdout.write(
                self.style.SUCCESS('\nScraping completed!')
            )
            self.stdout.write(f'Created creators: {stats["created_creators"]}')
            self.stdout.write(f'Updated creators: {stats["updated_creators"]}')
            self.stdout.write(f'Created videos: {stats["created_videos"]}')
            self.stdout.write(f'Updated videos: {stats["updated_videos"]}')
        
        except Exception as e:
            raise CommandError(f'Scraping failed: {str(e)}')
        
        finally:
            # Close all scrapers
            for scraper in scrapers.values():
                scraper.close()

