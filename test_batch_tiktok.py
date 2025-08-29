#!/usr/bin/env python3
"""
Comprehensive batch testing script for the URL scraper with multiple TikTok profiles.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.url_scraper import URLScraper
import time

def test_batch_tiktok():
    """Test the URL scraper with multiple TikTok profiles."""
    
    # List of TikTok profiles to test
    tiktok_profiles = [
        "https://www.tiktok.com/@claim.app",
        "https://www.tiktok.com/@tryclaim",
        "https://www.tiktok.com/@siaslifestyle0",
        "https://www.tiktok.com/@tylat22",
        "https://www.tiktok.com/@momo123sakamoto",
        "https://www.tiktok.com/@livwellstyle",
        "https://www.tiktok.com/@sabrinajohnson776",
        "https://www.tiktok.com/@nwamalife",
        "https://www.tiktok.com/@dee20811",
        "https://www.tiktok.com/@callmemarkel",
        "https://www.tiktok.com/@claimingwcolton",
        "https://www.tiktok.com/@danielle.casey",
        "https://www.tiktok.com/@skylastephh",
        "https://www.tiktok.com/@bre1048",
        "https://www.tiktok.com/@mannysvids",
        "https://www.tiktok.com/@kayleyrose_",
        "https://www.tiktok.com/@gracejohnman",
        "https://www.tiktok.com/@sarahaustinclaimu",
        "https://www.tiktok.com/@ricardo74vroom",
        "https://www.tiktok.com/@likaaakk",
        "https://www.tiktok.com/@maxfinn00",
        "https://www.tiktok.com/@finance.gal6",
        "https://www.tiktok.com/@via52057",
        "https://www.tiktok.com/@tylermmtbth",
        "https://www.tiktok.com/@blair3sween",
        "https://www.tiktok.com/@gigi_123025",
        "https://www.tiktok.com/@madelyn.hang",
        "https://www.tiktok.com/@jawnsaidwhatt",
        "https://www.tiktok.com/@lilaaaa5179",
        "https://www.tiktok.com/@bl4kerivers",
        "https://www.tiktok.com/@irisbeverly",
        "https://www.tiktok.com/@trackstarweb"
    ]
    
    print(f"Testing URL scraper with {len(tiktok_profiles)} TikTok profiles")
    print("=" * 80)
    
    # Create scraper instance
    scraper = URLScraper()
    
    # Results tracking
    successful = 0
    captcha_detected = 0
    errors = 0
    partial_data = 0
    
    try:
        for i, url in enumerate(tiktok_profiles, 1):
            print(f"\n[{i:2d}/{len(tiktok_profiles)}] Testing: {url}")
            print("-" * 60)
            
            try:
                # Test URL parsing
                platform = scraper.detect_platform(url)
                username = scraper.extract_username_from_url(url)
                
                print(f"Platform: {platform}")
                print(f"Username: {username}")
                
                # Test scraping
                print("Scraping...")
                start_time = time.time()
                profile_data = scraper.scrape_from_url(url)
                end_time = time.time()
                
                # Display results
                print(f"Time taken: {end_time - start_time:.2f}s")
                print(f"Followers: {profile_data.get('followers_count', 'N/A')}")
                print(f"Posts: {profile_data.get('posts_count', 'N/A')}")
                print(f"Display Name: {profile_data.get('display_name', 'N/A')}")
                print(f"Error: {profile_data.get('error', 'None')}")
                print(f"Captcha Detected: {profile_data.get('captcha_detected', 'None')}")
                
                # Categorize result
                if profile_data.get('followers_count', 0) > 0 or profile_data.get('posts_count', 0) > 0:
                    print("✅ SUCCESS: Got data!")
                    successful += 1
                elif profile_data.get('captcha_detected'):
                    print("🛡️ CAPTCHA: Anti-bot protection detected")
                    captcha_detected += 1
                elif profile_data.get('error'):
                    print(f"❌ ERROR: {profile_data['error']}")
                    errors += 1
                else:
                    print("⚠️ PARTIAL: Got some data but no followers/posts")
                    partial_data += 1
                
                # Add delay between requests to avoid rate limiting
                if i < len(tiktok_profiles):
                    print("Waiting 2 seconds before next request...")
                    time.sleep(2)
                    
            except Exception as e:
                print(f"❌ EXCEPTION: {str(e)}")
                errors += 1
                continue
        
        # Print summary
        print("\n" + "=" * 80)
        print("BATCH TESTING SUMMARY")
        print("=" * 80)
        print(f"Total Profiles Tested: {len(tiktok_profiles)}")
        print(f"✅ Successful: {successful}")
        print(f"🛡️ Captcha Detected: {captcha_detected}")
        print(f"❌ Errors: {errors}")
        print(f"⚠️ Partial Data: {partial_data}")
        print(f"Success Rate: {(successful / len(tiktok_profiles)) * 100:.1f}%")
        
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            scraper.close()
        except:
            pass

if __name__ == "__main__":
    test_batch_tiktok()

