#!/usr/bin/env python3
"""
Test script to handle TikTok's new verification system and extract videos.
"""

import sys
import os
import time
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.playwright_scraper import PlaywrightScraper

def test_verification_bypass():
    """Test bypassing TikTok's new verification system."""
    
    url = "https://www.tiktok.com/@maxfinn00"
    
    print(f"🧪 Testing TikTok Verification Bypass")
    print(f"URL: {url}")
    print(f"{'='*70}")
    
    try:
        with PlaywrightScraper(headless=False) as scraper:
            print(f"🚀 Opening visible browser...")
            
            # Navigate to the profile
            page = scraper.context.new_page()
            page.goto(url, timeout=30000)
            
            print(f"📝 Page loaded. Looking for verification challenges...")
            
            # Wait for content to load
            time.sleep(5)
            
            # Check for various verification challenges
            print(f"\n🔍 Checking for verification challenges...")
            
            verification_indicators = [
                'verification',
                'verify',
                'puzzle',
                'inactivity',
                'live',
                'human',
                'robot',
                'captcha',
                'challenge'
            ]
            
            page_content = page.content().lower()
            found_verifications = []
            
            for indicator in verification_indicators:
                if indicator in page_content:
                    count = page_content.count(indicator)
                    found_verifications.append((indicator, count))
                    print(f"  🔍 '{indicator}' found {count} times")
            
            if found_verifications:
                print(f"\n⚠️  VERIFICATION DETECTED!")
                print(f"  TikTok is showing verification challenges")
                print(f"  This explains why video extraction failed")
                
                # Look for verification elements
                verification_selectors = [
                    '[data-e2e*="verification"]',
                    '[data-e2e*="puzzle"]',
                    '[data-e2e*="challenge"]',
                    '.verification',
                    '.puzzle',
                    '.challenge',
                    '[class*="verification"]',
                    '[class*="puzzle"]',
                    '[class*="challenge"]'
                ]
                
                for selector in verification_selectors:
                    try:
                        elements = page.locator(selector).all()
                        if elements:
                            print(f"  📋 Verification element found: {selector}")
                            for i, elem in enumerate(elements[:3]):
                                text = elem.inner_text().strip()[:100]
                                print(f"    {i+1}. Text: {text}...")
                    except:
                        continue
                
                print(f"\n💡 VERIFICATION BYPASS STRATEGIES:")
                print(f"  1. Wait for manual verification completion")
                print(f"  2. Try refreshing the page after verification")
                print(f"  3. Look for hidden content that appears after verification")
                print(f"  4. Check if videos load after solving puzzles")
                
            else:
                print(f"  ✅ No obvious verification challenges detected")
            
            # Try to find the video section even if verification is active
            print(f"\n🎬 Looking for video section structure...")
            
            # Check the video container we found earlier
            video_container = page.locator('[data-e2e*="video"]').first
            if video_container.count() > 0:
                print(f"  ✅ Video container found: {video_container.inner_text()}")
                
                # Get the container's HTML structure
                try:
                    container_html = video_container.inner_html()
                    print(f"  📋 Container HTML length: {len(container_html)} characters")
                    
                    # Look for any video-related content in the container
                    if 'video' in container_html.lower():
                        print(f"  🎥 Video content detected in container HTML")
                        
                        # Try to find video elements within the container
                        video_elements = video_container.locator('*').all()
                        print(f"  📹 Container has {len(video_elements)} child elements")
                        
                        # Look for elements that might be videos
                        for i, elem in enumerate(video_elements[:10]):
                            try:
                                classes = elem.get_attribute('class') or ''
                                text = elem.inner_text().strip()
                                
                                if any(keyword in classes.lower() for keyword in ['post', 'item', 'video', 'content']):
                                    print(f"    {i+1}. Potential video: {classes[:50]} | Text: {text[:30]}...")
                            except:
                                continue
                    else:
                        print(f"  ❌ No video content found in container HTML")
                        
                except Exception as e:
                    print(f"  ⚠️  Error inspecting container: {e}")
            else:
                print(f"  ❌ Video container not found")
            
            # Try to interact with the page to trigger content loading
            print(f"\n🔄 Trying to trigger content loading...")
            
            # Method 1: Click on the video tab if it exists
            try:
                video_tab = page.locator('[data-e2e="user-post-item-list"], [data-e2e*="video"], .video-tab, .videos-tab').first
                if video_tab.count() > 0:
                    print(f"  📱 Found video tab, clicking to load content...")
                    video_tab.click()
                    time.sleep(3)
                    
                    # Check if videos appeared
                    new_video_elements = page.locator('[data-e2e*="post"], [data-e2e*="item"], [class*="post"], [class*="item"]').all()
                    print(f"  📹 After clicking video tab: {len(new_video_elements)} potential video elements")
                    
            except Exception as e:
                print(f"  ⚠️  Error clicking video tab: {e}")
            
            # Method 2: Try scrolling to trigger lazy loading
            try:
                print(f"  📜 Scrolling to trigger content loading...")
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(3)
                
                # Check for new content
                all_elements = page.locator('*').all()
                print(f"  📊 Total page elements after scroll: {len(all_elements)}")
                
            except Exception as e:
                print(f"  ⚠️  Scroll failed: {e}")
            
            # Method 3: Check if verification was bypassed
            print(f"\n🔓 Checking if verification was bypassed...")
            
            # Look for actual video content that might have appeared
            video_indicators = [
                '[data-e2e*="post"]',
                '[data-e2e*="item"]',
                '[class*="post"]',
                '[class*="item"]',
                '[class*="video"]',
                'img[src*="video"]',
                'a[href*="/video/"]'
            ]
            
            for selector in video_indicators:
                try:
                    elements = page.locator(selector).all()
                    if elements:
                        print(f"  ✅ {selector}: {len(elements)} elements found")
                        
                        # Show details of first few elements
                        for i, elem in enumerate(elements[:3]):
                            try:
                                text = elem.inner_text().strip()[:50]
                                classes = elem.get_attribute('class') or ''
                                href = elem.get_attribute('href') or ''
                                print(f"    {i+1}. Text: {text}... | Classes: {classes[:30]} | Href: {href[:30]}")
                            except:
                                continue
                except Exception as e:
                    print(f"  ⚠️  Error with {selector}: {e}")
            
            # Summary and recommendations
            print(f"\n🎯 VERIFICATION BYPASS SUMMARY:")
            if found_verifications:
                print(f"  - Verification challenges detected: {len(found_verifications)}")
                print(f"  - Videos are likely hidden behind verification")
                print(f"  - Manual verification required before extraction")
            else:
                print(f"  - No verification challenges detected")
                print(f"  - Videos should be accessible")
            
            print(f"\n💡 NEXT STEPS:")
            print(f"  1. Complete any verification challenges manually")
            print(f"  2. Wait for page to fully load after verification")
            print(f"  3. Try video extraction again after verification")
            print(f"  4. Look for dynamic content that appears after verification")
            
            # Keep browser open for manual verification
            input(f"\n⏸️  Complete any verification challenges, then press Enter to continue...")
            
            # Final check after verification
            print(f"\n🔍 Final check after verification...")
            final_video_elements = page.locator('[data-e2e*="post"], [data-e2e*="item"], [class*="post"], [class*="item"]').all()
            print(f"  📹 Final video element count: {len(final_video_elements)}")
            
            if final_video_elements:
                print(f"  🎉 Videos found! Verification bypass successful!")
            else:
                print(f"  ❌ Still no videos found. Verification may be more complex.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_verification_bypass()



