#!/usr/bin/env python3
"""
Test script for the fallback TikTok scraping method.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.url_scraper import URLScraper

def test_fallback_scraper():
    """Test the fallback TikTok scraping method."""
    username = "lilaaaa5179"
    
    print(f"Testing fallback TikTok scraper with username: {username}")
    print("=" * 60)
    
    try:
        # Create scraper instance
        scraper = URLScraper()
        
        # Test the fallback method directly
        print("Testing fallback method...")
        profile_data = scraper._fallback_tiktok_scraping(username)
        
        print("Fallback scraping results:")
        print(f"  Username: {profile_data.get('username', 'N/A')}")
        print(f"  Platform: {profile_data.get('platform', 'N/A')}")
        print(f"  Display Name: {profile_data.get('display_name', 'N/A')}")
        print(f"  Followers: {profile_data.get('followers_count', 'N/A')}")
        print(f"  Posts: {profile_data.get('posts_count', 'N/A')}")
        print(f"  Verified: {profile_data.get('is_verified', 'N/A')}")
        print(f"  Private: {profile_data.get('is_private', 'N/A')}")
        print(f"  Error: {profile_data.get('error', 'None')}")
        
        # Check if we got any useful data
        if profile_data.get('followers_count', 0) > 0:
            print("\n✅ SUCCESS: Got follower count!")
        elif profile_data.get('error'):
            print(f"\n❌ ERROR: {profile_data['error']}")
        else:
            print("\n⚠️  PARTIAL: Got some data but no followers")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        try:
            scraper.close()
        except:
            pass

if __name__ == "__main__":
    test_fallback_scraper()

