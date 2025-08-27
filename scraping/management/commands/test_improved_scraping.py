"""
Test command for improved scraping methods.
"""

import logging
from django.core.management.base import BaseCommand
from scraping.url_scraper import URLScraper
from scraping.data_processor import DataProcessor

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Test improved scraping with real URLs'
    
    def add_arguments(self, parser):
        parser.add_argument(
            'urls',
            nargs='+',
            type=str,
            help='Creator URLs to test scraping'
        )
        parser.add_argument(
            '--method',
            choices=['requests', 'playwright'],
            default='requests',
            help='Scraping method to use'
        )
    
    def handle(self, *args, **options):
        urls = options['urls']
        method = options['method']
        
        self.stdout.write(
            self.style.SUCCESS(f'Testing {method} scraping for {len(urls)} URLs...')
        )
        
        if method == 'playwright':
            try:
                from scraping.playwright_scraper import PlaywrightScraper
                with PlaywrightScraper(headless=True) as scraper:
                    self._test_scraping(scraper, urls)
            except ImportError:
                self.stdout.write(
                    self.style.ERROR('Playwright not available. Install with: pip install playwright && playwright install chromium')
                )
                return
        else:
            scraper = URLScraper()
            try:
                self._test_scraping(scraper, urls)
            finally:
                scraper.close()
    
    def _test_scraping(self, scraper, urls):
        """Test scraping with the provided scraper."""
        processor = DataProcessor()
        
        for url in urls:
            self.stdout.write(f'\n🔍 Testing URL: {url}')
            
            try:
                # Scrape data from URL
                profile_data = scraper.scrape_from_url(url)
                
                if 'error' in profile_data:
                    self.stdout.write(
                        self.style.ERROR(f'❌ Error: {profile_data["error"]}')
                    )
                    continue
                
                # Display scraped data
                self.stdout.write(f'   Platform: {profile_data.get("platform", "unknown")}')
                self.stdout.write(f'   Username: {profile_data.get("username", "N/A")}')
                self.stdout.write(f'   Display Name: {profile_data.get("display_name", "N/A")}')
                self.stdout.write(f'   Followers: {profile_data.get("followers_count", 0):,}')
                self.stdout.write(f'   Posts/Videos: {profile_data.get("posts_count", 0):,}')
                self.stdout.write(f'   Verified: {"✅" if profile_data.get("is_verified") else "❌"}')
                self.stdout.write(f'   Private: {"🔒" if profile_data.get("is_private") else "🌐"}')
                
                # Check if we got real data
                if profile_data.get('followers_count', 0) > 0:
                    self.stdout.write(
                        self.style.SUCCESS(f'✅ SUCCESS: Got real data!')
                    )
                    
                    # Save to database
                    creator = processor.process_creator_data(profile_data)
                    if creator:
                        self.stdout.write(f'   💾 Saved to database: {creator.username}')
                else:
                    self.stdout.write(
                        self.style.WARNING(f'⚠️ Still getting 0 followers - anti-bot protection active')
                    )
                
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'❌ Error scraping {url}: {str(e)}')
                )
                logger.error(f'Error scraping {url}: {str(e)}')
        
        # Display processor statistics
        stats = processor.get_stats()
        self.stdout.write(f'\n📊 Final Stats:')
        self.stdout.write(f'Created creators: {stats["created_creators"]}')
        self.stdout.write(f'Updated creators: {stats["updated_creators"]}')

