#!/usr/bin/env python3
"""
Test script to compare different headless techniques for TikTok scraping.
This will test various approaches to see which works best.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.url_scraper import URLScraper

def test_headless_techniques():
    """Test different headless techniques for TikTok scraping."""
    
    url = "https://www.tiktok.com/@maxfinn00"
    
    print(f"🧪 Testing Different Headless Techniques for TikTok Scraping")
    print(f"URL: {url}")
    print(f"{'='*70}")
    
    # Test 1: Current Enhanced Scraper (HTTP + Playwright headless)
    print(f"\n🔍 TEST 1: Current Enhanced Scraper (HTTP + Playwright headless)")
    print("-" * 60)
    
    try:
        scraper = URLScraper()
        profile_data = scraper.scrape_from_url(url)
        
        print(f"  Username: {profile_data.get('username', 'N/A')}")
        print(f"  Followers: {profile_data.get('followers_count', 'N/A')}")
        print(f"  Posts: {profile_data.get('posts_count', 'N/A')}")
        print(f"  Captcha Detected: {profile_data.get('captcha_detected', 'None')}")
        print(f"  Error: {profile_data.get('error', 'None')}")
        
        if profile_data.get('captcha_detected'):
            print(f"  🛡️  RESULT: Captcha detected (expected)")
        elif profile_data.get('followers_count', 0) > 0:
            print(f"  ✅ RESULT: SUCCESS! Got {profile_data['followers_count']} followers")
        else:
            print(f"  ⚠️  RESULT: Partial data, no followers")
            
    except Exception as e:
        print(f"  ❌ Error: {e}")
    finally:
        try:
            scraper.close()
        except:
            pass
    
    # Test 2: Try with visible browser (non-headless)
    print(f"\n👁️  TEST 2: Visible Browser (non-headless)")
    print("-" * 60)
    
    try:
        from scraping.playwright_scraper import PlaywrightScraper
        
        with PlaywrightScraper(headless=False) as scraper:
            profile_data = scraper.scrape_tiktok_profile("maxfinn00", url)
            
            print(f"  Username: {profile_data.get('username', 'N/A')}")
            print(f"  Followers: {profile_data.get('followers_count', 'N/A')}")
            print(f"  Posts: {profile_data.get('posts_count', 'N/A')}")
            print(f"  Captcha Detected: {profile_data.get('captcha_detected', 'None')}")
            print(f"  Error: {profile_data.get('error', 'None')}")
            
            if profile_data.get('captcha_detected'):
                print(f"  🛡️  RESULT: Captcha detected (even with visible browser)")
            elif profile_data.get('followers_count', 0) > 0:
                print(f"  ✅ RESULT: SUCCESS! Got {profile_data['followers_count']} followers")
            else:
                print(f"  ⚠️  RESULT: Partial data, no followers")
                
    except Exception as e:
        print(f"  ❌ Error: {e}")
    
    # Test 3: Check if undetected ChromeDriver is available
    print(f"\n🕵️  TEST 3: Undetected ChromeDriver Check")
    print("-" * 60)
    
    try:
        import undetected_chromedriver as uc
        print(f"  ✅ Undetected ChromeDriver is available!")
        print(f"  💡 We could implement this for better stealth")
    except ImportError:
        print(f"  ❌ Undetected ChromeDriver not installed")
        print(f"  💡 Install with: pip install undetected-chromedriver")
    
    print(f"\n📊 SUMMARY:")
    print(f"  • Test 1: Our current enhanced scraper")
    print(f"  • Test 2: Visible browser (non-headless)")
    print(f"  • Test 3: Undetected ChromeDriver availability")
    print(f"\n🎯 RECOMMENDATION:")
    print(f"  If all tests show captchas, TikTok's protection is very strong.")
    print(f"  We should focus on user experience rather than trying to bypass it.")

if __name__ == "__main__":
    test_headless_techniques()
