#!/usr/bin/env python3
"""
Test script to test the ScrapFly techniques we implemented.
This will test the enhanced scraper with the new JSON extraction methods.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.url_scraper import URLScraper

def test_scrapfly_techniques():
    """Test the enhanced scraper with ScrapFly techniques."""
    
    # Test URLs from your list
    test_urls = [
        "https://www.tiktok.com/@maxfinn00",
        "https://www.tiktok.com/@claim.app",
        "https://www.tiktok.com/@tryclaim"
    ]
    
    print(f"🧪 Testing Enhanced Scraper with ScrapFly Techniques")
    print(f"Testing {len(test_urls)} profiles...")
    print(f"{'='*60}")
    
    for i, url in enumerate(test_urls, 1):
        print(f"\n[{i}/{len(test_urls)}] Testing: {url}")
        print("-" * 50)
        
        try:
            scraper = URLScraper()
            
            # Test URL parsing
            platform = scraper.detect_platform(url)
            username = scraper.extract_username_from_url(url)
            
            print(f"✅ Platform: {platform}")
            print(f"✅ Username: {username}")
            
            # Test scraping with ScrapFly techniques
            print("🚀 Starting enhanced scraping with ScrapFly techniques...")
            profile_data = scraper.scrape_from_url(url)
            
            print(f"\n📊 RESULTS:")
            print(f"  Username: {profile_data.get('username', 'N/A')}")
            print(f"  Platform: {profile_data.get('platform', 'N/A')}")
            print(f"  Display Name: {profile_data.get('display_name', 'N/A')}")
            print(f"  Followers: {profile_data.get('followers_count', 'N/A')}")
            print(f"  Posts: {profile_data.get('posts_count', 'N/A')}")
            print(f"  Verified: {profile_data.get('is_verified', 'N/A')}")
            print(f"  Private: {profile_data.get('is_private', 'N/A')}")
            print(f"  Error: {profile_data.get('error', 'None')}")
            print(f"  Captcha Detected: {profile_data.get('captcha_detected', 'None')}")
            
            # Summary
            if profile_data.get('captcha_detected'):
                print(f"\n🛡️  CAPTCHA DETECTED: Anti-bot protection active")
            elif profile_data.get('followers_count', 0) > 0:
                print(f"\n✅ SUCCESS: Got {profile_data['followers_count']} followers!")
            elif profile_data.get('error'):
                print(f"\n❌ ERROR: {profile_data['error']}")
            else:
                print(f"\n⚠️  PARTIAL: Got some data but no followers")
                
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            try:
                scraper.close()
            except:
                pass
        
        # Add delay between tests
        if i < len(test_urls):
            print(f"\n⏳ Waiting 3 seconds before next test...")
            import time
            time.sleep(3)

if __name__ == "__main__":
    test_scrapfly_techniques()

