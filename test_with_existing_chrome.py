#!/usr/bin/env python3
"""
Extract video data using existing Chrome profile with captcha-solving extension.
"""

import sys
import os
import time
import re
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def extract_videos_with_existing_chrome():
    """Extract video data using existing Chrome profile."""
    
    url = "https://www.tiktok.com/@maxfinn00"
    
    print(f"🎬 Extracting Videos with Existing Chrome Profile")
    print(f"URL: {url}")
    print(f"{'='*70}")
    
    print(f"🔧 SETUP INSTRUCTIONS:")
    print(f"  1. Open your regular Chrome browser (where extension is installed)")
    print(f"  2. Go to: {url}")
    print(f"  3. Let the captcha extension solve any verification")
    print(f"  4. Wait for videos to load")
    print(f"  5. Keep this Chrome window open")
    print(f"  6. Run this script to extract data from the open browser")
    
    input(f"\n⏸️  Press Enter after you've opened TikTok in Chrome and solved any captchas...")
    
    print(f"\n🔍 Now let's extract video data from your open Chrome browser...")
    
    # Try to connect to existing Chrome
    try:
        import subprocess
        import json
        
        # Method 1: Try to use Chrome DevTools Protocol
        print(f"\n🔍 Method 1: Connecting to existing Chrome...")
        
        # Get Chrome user data directory
        if os.name == 'nt':  # Windows
            chrome_path = os.path.expanduser('~') + r'\AppData\Local\Google\Chrome\User Data'
        else:  # Linux/Mac
            chrome_path = os.path.expanduser('~') + '/.config/google-chrome'
        
        print(f"  📁 Chrome profile path: {chrome_path}")
        
        # Look for Chrome processes
        try:
            if os.name == 'nt':  # Windows
                result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq chrome.exe'], 
                                      capture_output=True, text=True)
            else:  # Linux/Mac
                result = subprocess.run(['pgrep', '-f', 'chrome'], 
                                      capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"  ✅ Chrome is running")
                
                # Try to connect to Chrome's debugging port
                print(f"  🔌 Attempting to connect to Chrome debugging port...")
                
                # Method 2: Use requests to connect to Chrome DevTools
                try:
                    import requests
                    
                    # Try common debugging ports
                    debug_ports = [9222, 9223, 9224, 9225, 9226]
                    
                    for port in debug_ports:
                        try:
                            response = requests.get(f'http://localhost:{port}/json/version', timeout=2)
                            if response.status_code == 200:
                                print(f"  ✅ Connected to Chrome on port {port}")
                                
                                # Get list of tabs
                                tabs_response = requests.get(f'http://localhost:{port}/json/list', timeout=2)
                                if tabs_response.status_code == 200:
                                    tabs = tabs_response.json()
                                    
                                    # Find TikTok tab
                                    tiktok_tab = None
                                    for tab in tabs:
                                        if 'tiktok.com' in tab.get('url', ''):
                                            tiktok_tab = tab
                                            break
                                    
                                    if tiktok_tab:
                                        print(f"  🎯 Found TikTok tab: {tiktok_tab['title']}")
                                        
                                        # Extract data from the tab
                                        tab_id = tiktok_tab['id']
                                        
                                        # Execute JavaScript to extract video data
                                        js_code = """
                                        (function() {
                                            // Look for video elements
                                            const videos = [];
                                            
                                            // Method 1: Video grid items
                                            const videoItems = document.querySelectorAll('[data-e2e="user-post-item"], [data-e2e*="video"], .video-feed-item, .user-post-item');
                                            
                                            if (videoItems.length > 0) {
                                                console.log('Found video items:', videoItems.length);
                                                
                                                for (let i = 0; i < Math.min(12, videoItems.length); i++) {
                                                    const item = videoItems[i];
                                                    const videoData = {
                                                        index: i + 1,
                                                        url: '',
                                                        thumbnail: '',
                                                        caption: '',
                                                        views: 0,
                                                        likes: 0,
                                                        comments: 0,
                                                        shares: 0
                                                    };
                                                    
                                                    // Extract URL
                                                    const link = item.querySelector('a[href*="/video/"]');
                                                    if (link) {
                                                        videoData.url = link.href;
                                                    }
                                                    
                                                    // Extract thumbnail
                                                    const img = item.querySelector('img');
                                                    if (img) {
                                                        videoData.thumbnail = img.src;
                                                    }
                                                    
                                                    // Extract caption
                                                    const text = item.textContent.trim();
                                                    if (text && text.length > 10) {
                                                        videoData.caption = text.substring(0, 100);
                                                    }
                                                    
                                                    // Extract engagement metrics
                                                    const viewSelectors = ['[data-e2e="video-views"]', '.video-count', '.view-count', 'span:contains("views")'];
                                                    const likeSelectors = ['[data-e2e="like-count"]', '.like-count', 'span:contains("like")'];
                                                    const commentSelectors = ['[data-e2e="comment-count"]', '.comment-count', 'span:contains("comment")'];
                                                    const shareSelectors = ['[data-e2e="share-count"]', '.share-count', 'span:contains("share")'];
                                                    
                                                    // Parse counts (simplified)
                                                    const allText = item.textContent;
                                                    
                                                    // Look for view count
                                                    const viewMatch = allText.match(/(\d+(?:,\d+)*)\s*views?/i);
                                                    if (viewMatch) {
                                                        videoData.views = parseInt(viewMatch[1].replace(/,/g, ''));
                                                    }
                                                    
                                                    // Look for like count
                                                    const likeMatch = allText.match(/(\d+(?:,\d+)*)\s*likes?/i);
                                                    if (likeMatch) {
                                                        videoData.likes = parseInt(likeMatch[1].replace(/,/g, ''));
                                                    }
                                                    
                                                    // Look for comment count
                                                    const commentMatch = allText.match(/(\d+(?:,\d+)*)\s*comments?/i);
                                                    if (commentMatch) {
                                                        videoData.comments = parseInt(commentMatch[1].replace(/,/g, ''));
                                                    }
                                                    
                                                    // Look for share count
                                                    const shareMatch = allText.match(/(\d+(?:,\d+)*)\s*shares?/i);
                                                    if (shareMatch) {
                                                        videoData.shares = parseInt(shareMatch[1].replace(/,/g, ''));
                                                    }
                                                    
                                                    // Calculate total engagement
                                                    videoData.engagement = videoData.views + videoData.likes + videoData.comments + videoData.shares;
                                                    
                                                    videos.push(videoData);
                                                }
                                            } else {
                                                console.log('No video items found with standard selectors');
                                                
                                                // Alternative: Look for any clickable elements
                                                const clickableElements = document.querySelectorAll('a[href*="/video/"], [class*="video"], [class*="post"]');
                                                console.log('Alternative elements found:', clickableElements.length);
                                                
                                                for (let i = 0; i < Math.min(12, clickableElements.length); i++) {
                                                    const elem = clickableElements[i];
                                                    videos.push({
                                                        index: i + 1,
                                                        url: elem.href || '',
                                                        thumbnail: elem.querySelector('img')?.src || '',
                                                        caption: elem.textContent.trim().substring(0, 100) || '',
                                                        views: 0,
                                                        likes: 0,
                                                        comments: 0,
                                                        shares: 0,
                                                        engagement: 0
                                                    });
                                                }
                                            }
                                            
                                            return videos;
                                        })();
                                        """
                                        
                                        # Execute JavaScript in the tab
                                        execute_response = requests.post(
                                            f'http://localhost:{port}/json/protocol/Runtime/evaluate',
                                            json={
                                                'id': 1,
                                                'method': 'Runtime.evaluate',
                                                'params': {
                                                    'expression': js_code,
                                                    'returnByValue': True
                                                }
                                            },
                                            timeout=5
                                        )
                                        
                                        if execute_response.status_code == 200:
                                            result = execute_response.json()
                                            if 'result' in result and 'value' in result['result']:
                                                videos = result['result']['value']
                                                
                                                if videos:
                                                    print(f"\n🎉 SUCCESS! Extracted {len(videos)} videos!")
                                                    print(f"\n📊 VIDEO DATA:")
                                                    
                                                    total_views = sum(v.get('views', 0) for v in videos)
                                                    total_likes = sum(v.get('likes', 0) for v in videos)
                                                    total_comments = sum(v.get('comments', 0) for v in videos)
                                                    total_shares = sum(v.get('shares', 0) for v in videos)
                                                    
                                                    print(f"  - Total videos: {len(videos)}")
                                                    print(f"  - Total views: {total_views:,}")
                                                    print(f"  - Total likes: {total_likes:,}")
                                                    print(f"  - Total comments: {total_comments:,}")
                                                    print(f"  - Total shares: {total_shares:,}")
                                                    print(f"  - Total engagement: {total_views + total_likes + total_comments + total_shares:,}")
                                                    
                                                    # Show video details
                                                    for i, video in enumerate(videos[:5]):  # Show first 5
                                                        print(f"\n  📹 Video {i+1}:")
                                                        print(f"    URL: {video.get('url', 'N/A')[:50]}...")
                                                        print(f"    Caption: {video.get('caption', 'N/A')[:50]}...")
                                                        print(f"    Views: {video.get('views', 0):,}")
                                                        print(f"    Likes: {video.get('likes', 0):,}")
                                                        print(f"    Comments: {video.get('comments', 0):,}")
                                                        print(f"    Shares: {video.get('shares', 0):,}")
                                                        print(f"    Engagement: {video.get('engagement', 0):,}")
                                                    
                                                    return videos
                                                else:
                                                    print(f"  ❌ No videos extracted from JavaScript")
                                            else:
                                                print(f"  ❌ JavaScript execution failed")
                                        else:
                                            print(f"  ❌ Failed to execute JavaScript in tab")
                                    
                                    else:
                                        print(f"  ❌ No TikTok tab found in Chrome")
                                        print(f"  Please make sure TikTok is open in Chrome")
                                else:
                                    print(f"  ❌ Failed to get Chrome tabs")
                            else:
                                print(f"  ❌ Chrome not accessible on port {port}")
                                
                        except requests.exceptions.RequestException:
                            continue
                    
                    print(f"  ❌ Could not connect to Chrome debugging port")
                    print(f"  Chrome may not be running with --remote-debugging-port")
                    
                except ImportError:
                    print(f"  ❌ Requests library not available")
                    print(f"  Install with: pip install requests")
                
            else:
                print(f"  ❌ Chrome is not running")
                print(f"  Please open Chrome first")
        
        except Exception as e:
            print(f"  ❌ Error checking Chrome: {e}")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"\n💡 ALTERNATIVE APPROACH:")
    print(f"  If the above doesn't work, you can:")
    print(f"  1. Manually copy video data from Chrome")
    print(f"  2. Use browser developer tools to inspect elements")
    print(f"  3. Take screenshots of the video grid")
    
    return []

if __name__ == "__main__":
    videos = extract_videos_with_existing_chrome()
    
    if videos:
        print(f"\n🎉 SUCCESS! Extracted {len(videos)} videos with engagement data!")
        print(f"  You can now get video counts, views, likes, comments, and shares!")
    else:
        print(f"\n😞 Video extraction failed.")
        print(f"  Try the alternative approaches mentioned above.")



