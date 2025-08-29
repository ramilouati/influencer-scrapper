#!/usr/bin/env python3
"""
Simple test script to debug video extraction step by step.
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.playwright_scraper import PlaywrightScraper

def test_simple_video_extraction():
    """Test video extraction with detailed debugging."""
    
    url = "https://www.tiktok.com/@maxfinn00"
    
    print(f"🧪 Testing Simple Video Extraction")
    print(f"URL: {url}")
    print(f"{'='*70}")
    
    try:
        with PlaywrightScraper(headless=False) as scraper:
            print(f"🚀 Opening visible browser...")
            
            # Navigate to the profile
            page = scraper.context.new_page()
            page.goto(url, timeout=30000)
            
            print(f"📝 Page loaded. Let's inspect what we can find...")
            
            # Wait a bit for content to load
            time.sleep(5)
            
            # Check what elements are available
            print(f"\n🔍 Checking available elements...")
            
            # Look for any video-related elements
            selectors_to_try = [
                '[data-e2e="user-post-item"]',
                '[data-e2e="user-post-item-list"]',
                '.video-feed-item',
                '.user-post-item',
                '[data-e2e*="video"]',
                'img[src*="tiktok"]',
                'a[href*="/video/"]',
                '.tiktok-',
                '[class*="video"]'
            ]
            
            for selector in selectors_to_try:
                try:
                    elements = page.locator(selector).all()
                    count = len(elements)
                    print(f"  {selector}: {count} elements found")
                    
                    if count > 0:
                        print(f"    ✅ First element text: {elements[0].inner_text()[:100]}...")
                        
                        # Try to get more details about the first element
                        try:
                            first_element = elements[0]
                            classes = first_element.get_attribute('class') or 'No class'
                            print(f"    📋 Classes: {classes}")
                            
                            # Look for links
                            links = first_element.locator('a').all()
                            print(f"    🔗 Links found: {len(links)}")
                            
                            # Look for images
                            images = first_element.locator('img').all()
                            print(f"    🖼️  Images found: {len(images)}")
                            
                        except Exception as e:
                            print(f"    ⚠️  Error inspecting element: {e}")
                            
                except Exception as e:
                    print(f"  {selector}: Error - {e}")
            
            # Try to scroll down to see if more content loads
            print(f"\n📜 Trying to scroll down...")
            try:
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(3)
                print(f"  ✅ Scrolled down")
                
                # Check again for videos
                print(f"  🔍 Checking again after scroll...")
                for selector in selectors_to_try[:3]:  # Just check first few
                    try:
                        elements = page.locator(selector).all()
                        count = len(elements)
                        print(f"    {selector}: {count} elements found")
                    except:
                        pass
                        
            except Exception as e:
                print(f"  ⚠️  Scroll failed: {e}")
            
            # Get page source to see what's actually there
            print(f"\n📄 Checking page source for video indicators...")
            try:
                page_source = page.content()
                
                # Look for video-related text
                video_indicators = ['video', 'post', 'content', 'feed', 'grid']
                for indicator in video_indicators:
                    count = page_source.lower().count(indicator)
                    if count > 0:
                        print(f"  '{indicator}' appears {count} times in page source")
                
                # Look for specific TikTok patterns
                tiktok_patterns = ['tiktok-', 'data-e2e', 'user-post', 'video-feed']
                for pattern in tiktok_patterns:
                    count = page_source.count(pattern)
                    if count > 0:
                        print(f"  '{pattern}' appears {count} times in page source")
                        
            except Exception as e:
                print(f"  ⚠️  Page source check failed: {e}")
            
            print(f"\n🎯 Summary:")
            print(f"  - Profile loaded successfully")
            print(f"  - Check the browser window to see what's visible")
            print(f"  - Look for video grid or content feed")
            print(f"  - If you see videos, they might be using different selectors")
            
            # Keep browser open for manual inspection
            input(f"\n⏸️  Press Enter to close browser...")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_simple_video_extraction()



