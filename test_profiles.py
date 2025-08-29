#!/usr/bin/env python3
"""
Comprehensive test script for the enhanced URL scraper.
Easily test different TikTok profiles and see detailed results.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.url_scraper import URLScraper

def test_single_profile(url):
    """Test a single profile and show detailed results."""
    print(f"\n{'='*60}")
    print(f"Testing: {url}")
    print(f"{'='*60}")
    
    try:
        scraper = URLScraper()
        
        # Test URL parsing
        platform = scraper.detect_platform(url)
        username = scraper.extract_username_from_url(url)
        
        print(f"✅ Platform: {platform}")
        print(f"✅ Username: {username}")
        print()
        
        # Test scraping
        print("🚀 Starting enhanced scraping...")
        profile_data = scraper.scrape_from_url(url)
        
        print("\n📊 RESULTS:")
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

def test_multiple_profiles():
    """Test multiple profiles from the list you provided."""
    
    # Your TikTok profiles to test
    profiles = [
        "https://www.tiktok.com/@claim.app",
        "https://www.tiktok.com/@tryclaim", 
        "https://www.tiktok.com/@siaslifestyle0",
        "https://www.tiktok.com/@tylat22",
        "https://www.tiktok.com/@momo123sakamoto",
        "https://www.tiktok.com/@livwellstyle",
        "https://www.tiktok.com/@sabrinajohnson776",
        "https://www.tiktok.com/@nwamalife",
        "https://www.tiktok.com/@dee20811",
        "https://www.tiktok.com/@callmemarkel"
    ]
    
    print(f"🧪 Testing {len(profiles)} TikTok Profiles")
    print(f"{'='*60}")
    
    for i, url in enumerate(profiles, 1):
        print(f"\n[{i}/{len(profiles)}] Testing profile...")
        test_single_profile(url)
        
        # Add delay between tests to avoid rate limiting
        if i < len(profiles):
            print("\n⏳ Waiting 3 seconds before next test...")
            import time
            time.sleep(3)

def interactive_test():
    """Interactive testing - enter URLs manually."""
    print("🧪 Interactive TikTok Profile Testing")
    print("Enter TikTok URLs to test (or 'quit' to exit)")
    print(f"{'='*60}")
    
    while True:
        url = input("\nEnter TikTok URL: ").strip()
        
        if url.lower() in ['quit', 'exit', 'q']:
            break
            
        if not url:
            continue
            
        if 'tiktok.com' not in url:
            print("❌ Please enter a valid TikTok URL")
            continue
            
        test_single_profile(url)

def main():
    """Main testing menu."""
    print("🧪 Enhanced TikTok Scraper Testing Suite")
    print(f"{'='*60}")
    print("1. Test single profile")
    print("2. Test multiple profiles (batch)")
    print("3. Interactive testing")
    print("4. Exit")
    
    while True:
        choice = input("\nChoose option (1-4): ").strip()
        
        if choice == '1':
            url = input("Enter TikTok URL: ").strip()
            if url:
                test_single_profile(url)
            break
        elif choice == '2':
            test_multiple_profiles()
            break
        elif choice == '3':
            interactive_test()
            break
        elif choice == '4':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1-4.")

if __name__ == "__main__":
    main()

