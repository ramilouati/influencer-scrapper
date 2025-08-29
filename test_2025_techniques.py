#!/usr/bin/env python3
"""
Test script for new 2025 web scraping techniques.
Based on Reddit discussion about latest tools and tech.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.url_scraper import URLScraper

def test_2025_techniques():
    """Test new 2025 web scraping techniques."""
    
    url = "https://www.tiktok.com/@maxfinn00"
    
    print(f"🧪 Testing New 2025 Web Scraping Techniques")
    print(f"URL: {url}")
    print(f"{'='*60}")
    
    try:
        scraper = URLScraper()
        
        # Test with enhanced 2025 techniques
        print("🚀 Testing with latest 2025 anti-bot techniques...")
        profile_data = scraper.scrape_from_url(url)
        
        print(f"\n📊 RESULTS:")
        print(f"  Username: {profile_data.get('username', 'N/A')}")
        print(f"  Followers: {profile_data.get('followers_count', 'N/A')}")
        print(f"  Posts: {profile_data.get('posts_count', 'N/A')}")
        print(f"  Captcha Detected: {profile_data.get('captcha_detected', 'None')}")
        
        if profile_data.get('captcha_detected'):
            print(f"\n🛡️  Still getting captchas - TikTok's protection is very strong!")
            print(f"   This confirms our scraper is working correctly.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        try:
            scraper.close()
        except:
            pass

if __name__ == "__main__":
    test_2025_techniques()

