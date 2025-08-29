#!/usr/bin/env python3
"""
Debug script to see the raw HTML content from TikTok pages.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.url_scraper import URLScraper

def debug_raw_content(url):
    """Debug raw HTML content from TikTok page."""
    print(f"🔍 Debugging Raw HTML Content")
    print(f"URL: {url}")
    print(f"{'='*60}")
    
    try:
        scraper = URLScraper()
        
        # Extract username
        username = scraper.extract_username_from_url(url)
        print(f"Username: {username}")
        
        # Test HTTP method
        print("\n📡 Testing HTTP Method...")
        url_to_test = f"https://www.tiktok.com/@{username}"
        
        response = scraper.session.get(url_to_test, timeout=15)
        print(f"HTTP Status: {response.status_code}")
        print(f"Content Length: {len(response.text)} characters")
        
        if response.status_code == 200:
            page_source = response.text
            
            # Show first 1000 characters
            print(f"\n📄 First 1000 characters of page:")
            print("-" * 50)
            print(page_source[:1000])
            print("-" * 50)
            
            # Show last 1000 characters
            print(f"\n📄 Last 1000 characters of page:")
            print("-" * 50)
            print(page_source[-1000:])
            print("-" * 50)
            
            # Look for any script tags
            print(f"\n🔍 Looking for script tags...")
            import re
            script_tags = re.findall(r'<script[^>]*>(.*?)</script>', page_source, re.DOTALL | re.IGNORECASE)
            print(f"Found {len(script_tags)} script tags")
            
            for i, script in enumerate(script_tags[:3]):  # Show first 3
                print(f"\nScript {i+1} (first 200 chars):")
                print(script[:200])
            
            # Look for any div tags with follower/video related content
            print(f"\n🔍 Looking for follower/video related divs...")
            follower_divs = re.findall(r'<div[^>]*>[^<]*[Ff]ollowers?[^<]*</div>', page_source, re.IGNORECASE)
            video_divs = re.findall(r'<div[^>]*>[^<]*[Vv]ideos?[^<]*</div>', page_source, re.IGNORECASE)
            
            print(f"Follower divs found: {len(follower_divs)}")
            for div in follower_divs[:3]:
                print(f"  {div}")
                
            print(f"Video divs found: {len(video_divs)}")
            for div in video_divs[:3]:
                print(f"  {div}")
                
        else:
            print(f"❌ HTTP request failed: {response.status_code}")
            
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
    url = "https://www.tiktok.com/@tylermmtbth"
    debug_raw_content(url)

