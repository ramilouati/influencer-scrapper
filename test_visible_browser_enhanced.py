#!/usr/bin/env python3
"""
Enhanced test script for visible browser with captcha resolution waiting.
This will wait for you to solve the captcha, then continue scraping.
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.playwright_scraper import PlaywrightScraper

def test_visible_browser_with_captcha_wait():
    """Test visible browser with captcha resolution waiting."""
    
    url = "https://www.tiktok.com/@maxfinn00"
    
    print(f"🧪 Testing Visible Browser with Captcha Resolution Waiting")
    print(f"URL: {url}")
    print(f"{'='*70}")
    
    try:
        with PlaywrightScraper(headless=False) as scraper:
            print(f"🚀 Opening visible browser...")
            print(f"📝 If you see a captcha, please solve it manually.")
            print(f"⏳ Waiting for captcha resolution...")
            
            # Navigate to the profile
            page = scraper.context.new_page()
            page.goto(url, timeout=30000)
            
            # Wait for captcha to appear and be resolved
            print(f"🔍 Looking for captcha or verification...")
            
            # Wait for either captcha resolution or profile data
            max_wait_time = 60  # Wait up to 60 seconds
            start_time = time.time()
            
            while time.time() - start_time < max_wait_time:
                # Check if we're still on a captcha/verification page
                page_content = page.content()
                
                if any(keyword in page_content.lower() for keyword in ['captcha', 'verify', 'verification', 'robot']):
                    print(f"🛡️  Captcha/verification detected. Please solve it manually...")
                    print(f"⏳ Waiting... ({int(time.time() - start_time)}s elapsed)")
                    time.sleep(5)  # Wait 5 seconds before checking again
                    continue
                
                # Check if we have profile data
                try:
                    # Look for follower count
                    followers_element = page.query_selector('a[href*="followers"] strong, [data-e2e="followers-count"]')
                    if followers_element:
                        followers_text = followers_element.text_content()
                        print(f"✅ Found followers: {followers_text}")
                        
                        # Extract all profile data
                        profile_data = scraper.scrape_tiktok_profile("maxfinn00", url)
                        
                        print(f"\n📊 FINAL RESULTS:")
                        print(f"  Username: {profile_data.get('username', 'N/A')}")
                        print(f"  Followers: {profile_data.get('followers_count', 'N/A')}")
                        print(f"  Posts: {profile_data.get('posts_count', 'N/A')}")
                        print(f"  Display Name: {profile_data.get('display_name', 'N/A')}")
                        print(f"  Captcha Detected: {profile_data.get('captcha_detected', 'None')}")
                        
                        if profile_data.get('followers_count', 0) > 0:
                            print(f"\n🎉 SUCCESS! Got {profile_data['followers_count']} followers!")
                        else:
                            print(f"\n⚠️  Got profile but no follower count")
                        
                        return profile_data
                        
                except Exception as e:
                    print(f"🔍 Still checking for data... ({int(time.time() - start_time)}s elapsed)")
                    time.sleep(3)
                    continue
            
            print(f"⏰ Timeout reached. Could not get profile data.")
            return {'error': 'Timeout waiting for captcha resolution'}
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return {'error': str(e)}

if __name__ == "__main__":
    test_visible_browser_with_captcha_wait()

