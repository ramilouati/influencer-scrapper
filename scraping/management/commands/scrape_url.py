"""
Management command to scrape creator data from URLs.
"""

import logging
from django.core.management.base import BaseCommand
from scraping.url_scraper import URLScraper
from scraping.data_processor import DataProcessor

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Scrape creator data from URLs (Instagram, TikTok, YouTube)'
    
    def add_arguments(self, parser):
        parser.add_argument(
            'urls',
            nargs='+',
            type=str,
            help='Creator URLs to scrape (e.g., https://www.instagram.com/nasa/)'
        )
        parser.add_argument(
            '--create-snapshots',
            action='store_true',
            help='Create performance snapshots after scraping'
        )
    
    def handle(self, *args, **options):
        urls = options['urls']
        create_snapshots = options['create_snapshots']
        
        self.stdout.write(
            self.style.SUCCESS(f'Starting URL scraping for {len(urls)} URLs...')
        )
        
        scraper = URLScraper()
        processor = DataProcessor()
        
        successful_scrapes = 0
        failed_scrapes = 0
        
        try:
            for url in urls:
                self.stdout.write(f'\nScraping URL: {url}')
                
                try:
                    # Scrape data from URL
                    profile_data = scraper.scrape_from_url(url)
                    
                    if 'error' in profile_data:
                        self.stdout.write(
                            self.style.ERROR(f'Error: {profile_data["error"]}')
                        )
                        # Check if this is a captcha error
                        if profile_data.get('captcha_detected'):
                            self.stdout.write(f'   Captcha Detected: Yes')
                        failed_scrapes += 1
                        continue
                    
                    # Display scraped data
                    self.stdout.write(f'   Platform: {profile_data.get("platform", "unknown")}')
                    self.stdout.write(f'   Username: {profile_data.get("username", "N/A")}')
                    self.stdout.write(f'   Display Name: {profile_data.get("display_name", "N/A")}')
                    self.stdout.write(f'   Followers: {profile_data.get("followers_count", 0):,}')
                    self.stdout.write(f'   Posts/Videos: {profile_data.get("posts_count", 0):,}')
                    self.stdout.write(f'   Verified: {"Yes" if profile_data.get("is_verified") else "No"}')
                    self.stdout.write(f'   Private: {"Yes" if profile_data.get("is_private") else "No"}')
                    
                    # Save to database
                    creator = processor.process_creator_data(profile_data)
                    if creator:
                        self.stdout.write(
                            self.style.SUCCESS(f'Successfully saved: {creator.username}')
                        )
                        
                        # Create performance snapshot if requested
                        if create_snapshots:
                            snapshot = processor.create_performance_snapshot(creator)
                            if snapshot:
                                self.stdout.write(f'   Created performance snapshot')
                        
                        successful_scrapes += 1
                    else:
                        self.stdout.write(
                            self.style.WARNING(f'Failed to save data for: {profile_data.get("username")}')
                        )
                        failed_scrapes += 1
                
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Error scraping {url}: {str(e)}')
                    )
                    failed_scrapes += 1
                    logger.error(f'Error scraping {url}: {str(e)}')
            
            # Display final statistics
            self.stdout.write(
                self.style.SUCCESS(f'\nScraping completed!')
            )
            self.stdout.write(f'Successful: {successful_scrapes}')
            self.stdout.write(f'Failed: {failed_scrapes}')
            
            # Display processor statistics
            stats = processor.get_stats()
            self.stdout.write(f'Created creators: {stats["created_creators"]}')
            self.stdout.write(f'Updated creators: {stats["updated_creators"]}')
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Scraping failed: {str(e)}')
            )
        
        finally:
            scraper.close()

