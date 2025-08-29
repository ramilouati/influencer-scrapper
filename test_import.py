#!/usr/bin/env python3
"""
Test script to check if URLScraper can be imported directly.
"""

import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'influencer_analytics.settings')
django.setup()

def test_import():
    """Test importing URLScraper directly."""
    try:
        from scraping.url_scraper import URLScraper
        print("✅ Successfully imported URLScraper")
        
        # Test creating an instance
        scraper = URLScraper()
        print("✅ Successfully created URLScraper instance")
        
        # Test basic functionality
        url = "https://www.tiktok.com/@lilaaaa5179"
        print(f"Testing with URL: {url}")
        
        profile_data = scraper.scrape_from_url(url)
        print(f"Scraping results: {profile_data}")
        
        if profile_data.get('followers_count', 0) > 0:
            print(f"✅ SUCCESS: Got {profile_data['followers_count']} followers!")
        else:
            print("⚠️ No followers found")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_import()

