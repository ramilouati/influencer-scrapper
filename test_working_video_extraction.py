#!/usr/bin/env python3
"""
Working video extraction script based on actual TikTok selectors.
"""

import sys
import os
import time
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.playwright_scraper import PlaywrightScraper

def test_working_video_extraction():
    """Test video extraction with working selectors."""
    
    url = "https://www.tiktok.com/@maxfinn00"
    
    print(f"🧪 Testing Working Video Extraction")
    print(f"URL: {url}")
    print(f"{'='*70}")
    
    try:
        with PlaywrightScraper(headless=False) as scraper:
            print(f"🚀 Opening visible browser...")
            
            # Navigate to the profile
            page = scraper.context.new_page()
            page.goto(url, timeout=30000)
            
            print(f"📝 Page loaded. Extracting videos with working selectors...")
            
            # Wait for content to load
            time.sleep(5)
            
            # Method 1: Try to find the video grid container
            print(f"\n🔍 Method 1: Looking for video grid container...")
            
            # Look for the element we found: [data-e2e*="video"] with class css-ypt6a5-PPost
            video_container = page.locator('[data-e2e*="video"]').first
            if video_container.count() > 0:
                print(f"  ✅ Found video container: {video_container.inner_text()}")
                
                # Try to find videos within this container
                video_items = video_container.locator('div, a, img').all()
                print(f"  📹 Found {len(video_items)} potential video elements in container")
                
                # Look for actual video content
                for i, item in enumerate(video_items[:10]):  # Check first 10
                    try:
                        text = item.inner_text().strip()
                        classes = item.get_attribute('class') or ''
                        href = item.get_attribute('href') or ''
                        
                        if text or 'video' in classes.lower() or '/video/' in href:
                            print(f"    {i+1}. Text: {text[:50]}... | Classes: {classes[:50]} | Href: {href[:50]}")
                    except:
                        continue
            else:
                print(f"  ❌ Video container not found")
            
            # Method 2: Look for any elements with video-related classes
            print(f"\n🔍 Method 2: Looking for video-related classes...")
            
            # Search for elements with TikTok-specific classes that might contain videos
            tiktok_classes = page.locator('[class*="tiktok-"], [class*="css-"]').all()
            print(f"  📋 Found {len(tiktok_classes)} elements with TikTok classes")
            
            # Filter for elements that might be videos
            potential_videos = []
            for element in tiktok_classes[:20]:  # Check first 20
                try:
                    classes = element.get_attribute('class') or ''
                    text = element.inner_text().strip()
                    
                    # Look for video-like indicators
                    if any(keyword in classes.lower() for keyword in ['post', 'item', 'video', 'feed']):
                        potential_videos.append(element)
                        print(f"    📹 Potential video: {classes[:50]} | Text: {text[:30]}...")
                except:
                    continue
            
            # Method 3: Look for any images that might be video thumbnails
            print(f"\n🔍 Method 3: Looking for video thumbnails...")
            
            all_images = page.locator('img').all()
            print(f"  🖼️  Found {len(all_images)} total images")
            
            video_thumbnails = []
            for i, img in enumerate(all_images[:10]):  # Check first 10
                try:
                    src = img.get_attribute('src') or ''
                    alt = img.get_attribute('alt') or ''
                    classes = img.get_attribute('class') or ''
                    
                    # Look for video-like images
                    if any(keyword in src.lower() for keyword in ['video', 'post', 'content']) or \
                       any(keyword in classes.lower() for keyword in ['post', 'item', 'video']):
                        video_thumbnails.append(img)
                        print(f"    {i+1}. Src: {src[:50]}... | Alt: {alt[:30]} | Classes: {classes[:30]}")
                except:
                    continue
            
            # Method 4: Try to find video links by searching the entire page
            print(f"\n🔍 Method 4: Searching for video links...")
            
            try:
                # Get all links and look for video URLs
                all_links = page.locator('a').all()
                video_links = []
                
                for link in all_links:
                    try:
                        href = link.get_attribute('href') or ''
                        if '/video/' in href or 'tiktok.com' in href:
                            video_links.append(link)
                            text = link.inner_text().strip()[:30]
                            print(f"    🔗 Video link: {href[:50]}... | Text: {text}...")
                    except:
                        continue
                
                print(f"  ✅ Found {len(video_links)} video links")
                
            except Exception as e:
                print(f"  ⚠️  Error finding video links: {e}")
            
            # Method 5: Try to scroll and look for lazy-loaded content
            print(f"\n🔍 Method 5: Scrolling to load more content...")
            
            try:
                # Scroll down multiple times to trigger lazy loading
                for scroll_num in range(3):
                    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    time.sleep(2)
                    print(f"    📜 Scroll {scroll_num + 1} completed")
                    
                    # Check if new content appeared
                    new_images = page.locator('img').all()
                    if len(new_images) > len(all_images):
                        print(f"    🆕 New images appeared after scroll {scroll_num + 1}")
                        all_images = new_images
                
            except Exception as e:
                print(f"  ⚠️  Scroll failed: {e}")
            
            # Summary
            print(f"\n🎯 EXTRACTION SUMMARY:")
            print(f"  - Video container: {'✅ Found' if video_container.count() > 0 else '❌ Not found'}")
            print(f"  - Potential videos: {len(potential_videos)}")
            print(f"  - Video thumbnails: {len(video_thumbnails)}")
            print(f"  - Video links: {len(video_links) if 'video_links' in locals() else 'N/A'}")
            
            print(f"\n💡 RECOMMENDATIONS:")
            if video_container.count() > 0:
                print(f"  - Use the video container: [data-e2e*='video']")
            if potential_videos:
                print(f"  - Focus on elements with classes: {potential_videos[0].get_attribute('class')[:50]}...")
            if video_thumbnails:
                print(f"  - Extract from thumbnail images")
            
            # Keep browser open for manual inspection
            input(f"\n⏸️  Press Enter to close browser...")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_working_video_extraction()



