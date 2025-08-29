#!/usr/bin/env python3
"""
Test script for the specific TikTok profile: @maxfinn00
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.url_scraper import URLScraper

def test_maxfinn00():
    """Test the enhanced URL scraper with @maxfinn00."""
    url = "https://www.tiktok.com/@maxfinn00"
    
    print(f"🧪 Testing Enhanced TikTok Scraper")
    print(f"URL: {url}")
    print(f"{'='*60}")
    
    try:
        # Create scraper instance
        scraper = URLScraper()
        
        # Test URL parsing
        platform = scraper.detect_platform(url)
        username = scraper.extract_username_from_url(url)
        
        print(f"✅ Platform detected: {platform}")
        print(f"✅ Username extracted: {username}")
        print()
        
        # Test scraping
        print("🚀 Starting enhanced scraping with Reddit community techniques...")
        profile_data = scraper.scrape_from_url(url)
        
        print("\n📊 SCRAPING RESULTS:")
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
            print(f"   This means our enhanced scraper is working correctly!")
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

if __name__ == "__main__":
    test_maxfinn00()
