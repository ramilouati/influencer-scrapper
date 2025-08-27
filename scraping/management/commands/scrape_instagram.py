"""
Django management command to scrape Instagram profiles and posts.
"""

import logging
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from scraping.instagram_scraper import InstagramScraper
from scraping.data_processor import DataProcessor

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Scrape Instagram profiles and posts'
    
    def add_arguments(self, parser):
        parser.add_argument(
            'usernames',
            nargs='+',
            type=str,
            help='Instagram usernames to scrape'
        )
        parser.add_argument(
            '--posts-limit',
            type=int,
            default=20,
            help='Maximum number of posts to scrape per profile (default: 20)'
        )
        parser.add_argument(
            '--headless',
            action='store_true',
            help='Run browser in headless mode'
        )
        parser.add_argument(
            '--username',
            type=str,
            help='Instagram username for login (optional)'
        )
        parser.add_argument(
            '--password',
            type=str,
            help='Instagram password for login (optional)'
        )
        parser.add_argument(
            '--create-snapshots',
            action='store_true',
            help='Create performance snapshots after scraping'
        )
    
    def handle(self, *args, **options):
        usernames = options['usernames']
        posts_limit = options['posts_limit']
        headless = options['headless']
        instagram_username = options.get('username')
        instagram_password = options.get('password')
        create_snapshots = options['create_snapshots']
        
        self.stdout.write(
            self.style.SUCCESS(f'Starting Instagram scraping for {len(usernames)} profiles...')
        )
        
        # Initialize scraper
        scraper = InstagramScraper(
            username=instagram_username,
            password=instagram_password,
            headless=headless
        )
        
        # Initialize data processor
        processor = DataProcessor()
        
        try:
            # Login if credentials provided
            if instagram_username and instagram_password:
                self.stdout.write('Logging in to Instagram...')
                if not scraper.login():
                    raise CommandError('Failed to login to Instagram')
                self.stdout.write(self.style.SUCCESS('Successfully logged in'))
            
            # Scrape each profile
            for username in usernames:
                self.stdout.write(f'Scraping profile: {username}')
                
                try:
                    # Scrape profile data
                    profile_data = scraper.scrape_profile(username)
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
                    
                    # Scrape posts if not private
                    if not profile_data.get('is_private', False):
                        self.stdout.write(f'Scraping posts for: {username}')
                        
                        posts_data = scraper.scrape_posts(username, posts_limit)
                        if posts_data:
                            videos = processor.process_posts_data(posts_data, creator)
                            self.stdout.write(
                                self.style.SUCCESS(
                                    f'Successfully processed {len(videos)} posts for {username}'
                                )
                            )
                        else:
                            self.stdout.write(
                                self.style.WARNING(f'No posts found for: {username}')
                            )
                    else:
                        self.stdout.write(
                            self.style.WARNING(f'Profile is private, skipping posts: {username}')
                        )
                    
                    # Create performance snapshot if requested
                    if create_snapshots:
                        snapshot = processor.create_performance_snapshot(creator)
                        if snapshot:
                            self.stdout.write(
                                self.style.SUCCESS(f'Created performance snapshot for: {username}')
                            )
                
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Error scraping {username}: {str(e)}')
                    )
                    logger.error(f'Error scraping {username}: {str(e)}')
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
            scraper.close()

