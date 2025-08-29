#!/usr/bin/env python3
"""
Test script to test Playwright scraping directly.
This will help us see if Playwright can get real data when HTTP fails.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_playwright_only():
    """Test Playwright scraping directly."""
    url = "https://www.tiktok.com/@tylermmtbth"
    username = "tylermmtbth"
    
    print(f"🧪 Testing Playwright Scraping Only")
    print(f"URL: {url}")
    print(f"{'='*60}")
    
    try:
        # Import PlaywrightScraper directly
        from scraping.playwright_scraper import PlaywrightScraper
        
        print("✅ Playwright imported successfully")
        
        # Create Playwright scraper
        with PlaywrightScraper() as playwright_scraper:
            print("✅ Playwright scraper created")
            
            # Test scraping
            print("\n🚀 Starting Playwright scraping...")
            profile_data = playwright_scraper.scrape_tiktok_profile(username, url)
            
            print("\n📊 PLAYWRIGHT RESULTS:")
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
                
    except ImportError as e:
        print(f"❌ Playwright not available: {e}")
        print("   Install with: pip install playwright")
        print("   Then run: playwright install chromium")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_playwright_only()

