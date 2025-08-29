#!/usr/bin/env python3
"""
Debug script for the fallback TikTok scraping method.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.url_scraper import URLScraper

def debug_fallback():
    """Debug the fallback TikTok scraping method."""
    username = "lilaaaa5179"
    
    print(f"Debugging fallback TikTok scraper with username: {username}")
    print("=" * 60)
    
    try:
        # Create scraper instance
        scraper = URLScraper()
        
        # Test the fallback method directly
        print("Testing fallback method...")
        
        # Get the raw response first
        import requests
        
        url = f"https://www.tiktok.com/@{username}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        print(f"Making request to: {url}")
        response = requests.get(url, headers=headers, timeout=10)
        
        print(f"Response status: {response.status_code}")
        print(f"Response headers: {dict(response.headers)}")
        print(f"Response length: {len(response.text)} characters")
        
        # Show first 1000 characters of response
        print(f"\nFirst 1000 characters of response:")
        print("-" * 40)
        print(response.text[:1000])
        print("-" * 40)
        
        # Now test the actual fallback method
        print(f"\nTesting actual fallback method...")
        profile_data = scraper._fallback_tiktok_scraping(username)
        
        print(f"Fallback results: {profile_data}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_fallback()

