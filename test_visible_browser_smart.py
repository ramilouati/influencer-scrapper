#!/usr/bin/env python3
"""
Smart test script for visible browser with intelligent captcha resolution detection.
This will better detect when captcha is solved and profile is loaded.
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.playwright_scraper import PlaywrightScraper

def test_visible_browser_smart():
    """Test visible browser with smart captcha resolution detection."""
    
    url = "https://www.tiktok.com/@maxfinn00"
    
    print(f"🧪 Testing Visible Browser with Smart Detection")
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
            max_wait_time = 120  # Wait up to 2 minutes
            start_time = time.time()
            
            while time.time() - start_time < max_wait_time:
                current_time = int(time.time() - start_time)
                
                # Check if we have profile data (this is the key!)
                try:
                    # Look for multiple indicators that we're on a profile page
                    profile_indicators = []
                    
                    # Check for username in URL or page
                    current_url = page.url
                    if '@maxfinn00' in current_url or 'tiktok.com' in current_url:
                        profile_indicators.append("✅ On TikTok profile page")
                    
                    # Check for follower count elements
                    followers_selectors = [
                        'a[href*="followers"] strong',
                        '[data-e2e="followers-count"]',
                        'strong[data-e2e="followers-count"]',
                        'a[href*="followers"] span',
                        'div[data-e2e="followers-count"]'
                    ]
                    
                    followers_found = False
                    for selector in followers_selectors:
                        try:
                            element = page.query_selector(selector)
                            if element:
                                followers_text = element.text_content().strip()
                                if followers_text and followers_text != '0':
                                    print(f"✅ Found followers: {followers_text}")
                                    followers_found = True
                                    profile_indicators.append(f"✅ Followers: {followers_text}")
                                    break
                        except:
                            continue
                    
                    # Check for other profile elements
                    try:
                        # Look for bio or description
                        bio_element = page.query_selector('[data-e2e="user-bio"], .user-bio, .profile-bio')
                        if bio_element:
                            profile_indicators.append("✅ Bio found")
                        
                        # Look for profile picture
                        avatar_element = page.query_selector('img[alt*="avatar"], .avatar img, .profile-pic img')
                        if avatar_element:
                            profile_indicators.append("✅ Profile picture found")
                            
                    except:
                        pass
                    
                    # If we have multiple profile indicators, we're probably on the right page
                    if len(profile_indicators) >= 2:
                        print(f"\n🎯 PROFILE PAGE DETECTED!")
                        for indicator in profile_indicators:
                            print(f"  {indicator}")
                        
                        # Try to extract all profile data
                        print(f"\n🔍 Extracting complete profile data...")
                        profile_data = scraper.scrape_tiktok_profile("maxfinn00", url, skip_captcha_check=True)
                        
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
                    
                    # If we don't have profile data yet, check if we're still on captcha
                    page_content = page.content().lower()
                    captcha_keywords = ['captcha', 'verify', 'verification', 'robot', 'human verification']
                    
                    if any(keyword in page_content for keyword in captcha_keywords):
                        print(f"🛡️  Captcha/verification still active... ({current_time}s elapsed)")
                        print(f"   Please complete the verification in the browser window")
                    else:
                        print(f"🔍 Checking for profile data... ({current_time}s elapsed)")
                        print(f"   Current indicators: {len(profile_indicators)}")
                    
                    time.sleep(5)  # Wait 5 seconds before checking again
                    
                except Exception as e:
                    print(f"🔍 Error checking page: {e} ({current_time}s elapsed)")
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
    test_visible_browser_smart()

