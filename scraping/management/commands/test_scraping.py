"""
Test command to scrape real data using simple requests.
"""

import logging
from django.core.management.base import BaseCommand
from scraping.simple_scraper import SimpleScraper
from scraping.data_processor import DataProcessor

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Test scraping real data from Instagram and TikTok'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--instagram',
            nargs='+',
            type=str,
            help='Instagram usernames to scrape'
        )
        parser.add_argument(
            '--tiktok',
            nargs='+',
            type=str,
            help='TikTok usernames to scrape'
        )
    
    def handle(self, *args, **options):
        instagram_usernames = options.get('instagram', [])
        tiktok_usernames = options.get('tiktok', [])
        
        if not instagram_usernames and not tiktok_usernames:
            self.stdout.write(
                self.style.ERROR('Please provide at least one username with --instagram or --tiktok')
            )
            return
        
        self.stdout.write(
            self.style.SUCCESS('Starting real data scraping...')
        )
        
        scraper = SimpleScraper()
        processor = DataProcessor()
        
        try:
            # Scrape Instagram profiles
            if instagram_usernames:
                self.stdout.write(
                    self.style.NOTICE(f'Scraping {len(instagram_usernames)} Instagram profiles...')
                )
                
                for username in instagram_usernames:
                    self.stdout.write(f'Scraping Instagram: {username}')
                    
                    profile_data = scraper.scrape_instagram_profile(username)
                    if profile_data.get('username'):
                        creator = processor.process_creator_data(profile_data)
                        if creator:
                            self.stdout.write(
                                self.style.SUCCESS(f'✅ Successfully scraped: {username}')
                            )
                            self.stdout.write(f'   Followers: {profile_data.get("followers_count", 0):,}')
                            self.stdout.write(f'   Posts: {profile_data.get("posts_count", 0):,}')
                        else:
                            self.stdout.write(
                                self.style.WARNING(f'⚠️ Failed to save: {username}')
                            )
                    else:
                        self.stdout.write(
                            self.style.ERROR(f'❌ Failed to scrape: {username}')
                        )
            
            # Scrape TikTok profiles
            if tiktok_usernames:
                self.stdout.write(
                    self.style.NOTICE(f'Scraping {len(tiktok_usernames)} TikTok profiles...')
                )
                
                for username in tiktok_usernames:
                    self.stdout.write(f'Scraping TikTok: {username}')
                    
                    profile_data = scraper.scrape_tiktok_profile(username)
                    if profile_data.get('username'):
                        creator = processor.process_creator_data(profile_data)
                        if creator:
                            self.stdout.write(
                                self.style.SUCCESS(f'✅ Successfully scraped: {username}')
                            )
                            self.stdout.write(f'   Followers: {profile_data.get("followers_count", 0):,}')
                            self.stdout.write(f'   Videos: {profile_data.get("posts_count", 0):,}')
                        else:
                            self.stdout.write(
                                self.style.WARNING(f'⚠️ Failed to save: {username}')
                            )
                    else:
                        self.stdout.write(
                            self.style.ERROR(f'❌ Failed to scrape: {username}')
                        )
            
            # Display statistics
            stats = processor.get_stats()
            self.stdout.write(
                self.style.SUCCESS('\n🎉 Scraping completed!')
            )
            self.stdout.write(f'Created creators: {stats["created_creators"]}')
            self.stdout.write(f'Updated creators: {stats["updated_creators"]}')
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Scraping failed: {str(e)}')
            )
        
        finally:
            scraper.close()

