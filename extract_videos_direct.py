#!/usr/bin/env python3
"""
Extract video data directly from TikTok tab using Chrome DevTools Protocol.
"""

import requests
import json
import time

def extract_videos_direct():
    """Extract video data directly from TikTok tab."""
    
    print(f"🎬 Extracting Videos Directly from TikTok Tab")
    print(f"{'='*60}")
    
    # Chrome debugging port
    debug_port = 9222
    
    try:
        print(f"🔌 Connecting to Chrome on port {debug_port}...")
        
        # Get list of tabs
        response = requests.get(f'http://localhost:{debug_port}/json/list', timeout=5)
        if response.status_code == 200:
            tabs = response.json()
            print(f"✅ Found {len(tabs)} tabs")
            
            # Find TikTok tab
            tiktok_tab = None
            for tab in tabs:
                if 'tiktok.com' in tab.get('url', ''):
                    tiktok_tab = tab
                    break
            
            if tiktok_tab:
                print(f"🎯 Found TikTok tab: {tiktok_tab['title']}")
                print(f"🔗 URL: {tiktok_tab['url']}")
                
                # Get the WebSocket debugger URL
                ws_url = tiktok_tab['webSocketDebuggerUrl']
                print(f"🔌 WebSocket URL: {ws_url}")
                
                # Use CDP to execute JavaScript and extract video data
                session_id = tiktok_tab['id']
                
                # Execute JavaScript to get video data
                js_code = """
                (function() {
                    console.log('🔍 Starting video extraction...');
                    
                    // Wait a bit for content to load
                    return new Promise((resolve) => {
                        setTimeout(() => {
                            try {
                                // Method 1: Look for video grid items
                                let videos = [];
                                
                                // Try multiple selectors for video items
                                const selectors = [
                                    '[data-e2e="user-post-item"]',
                                    '[data-e2e*="post"]',
                                    '[data-e2e*="video"]',
                                    '.video-feed-item',
                                    '.user-post-item',
                                    '[class*="post"]',
                                    '[class*="video"]'
                                ];
                                
                                for (let selector of selectors) {
                                    const elements = document.querySelectorAll(selector);
                                    if (elements.length > 0) {
                                        console.log(`✅ Found ${elements.length} elements with selector: ${selector}`);
                                        
                                        for (let i = 0; i < Math.min(elements.length, 10); i++) {
                                            const element = elements[i];
                                            try {
                                                const videoData = {
                                                    selector: selector,
                                                    index: i,
                                                    text: element.innerText?.substring(0, 100) || '',
                                                    classes: element.className || '',
                                                    href: element.href || element.querySelector('a')?.href || '',
                                                    images: Array.from(element.querySelectorAll('img')).map(img => ({
                                                        src: img.src || '',
                                                        alt: img.alt || ''
                                                    }))
                                                };
                                                videos.push(videoData);
                                            } catch (e) {
                                                console.log(`⚠️ Error processing element ${i}:`, e.message);
                                            }
                                        }
                                        break; // Use first working selector
                                    }
                                }
                                
                                // Method 2: Look for video links
                                const videoLinks = document.querySelectorAll('a[href*="/video/"]');
                                console.log(`🔗 Found ${videoLinks.length} video links`);
                                
                                // Method 3: Look for video thumbnails
                                const videoImages = document.querySelectorAll('img[src*="video"], img[src*="post"]');
                                console.log(`🖼️ Found ${videoImages.length} video-related images`);
                                
                                // Method 4: Check page source for video indicators
                                const pageText = document.body.innerText;
                                const videoCount = (pageText.match(/video/gi) || []).length;
                                const postCount = (pageText.match(/post/gi) || []).length;
                                
                                const result = {
                                    videos: videos,
                                    videoLinks: videoLinks.length,
                                    videoImages: videoImages.length,
                                    pageText: {
                                        videoCount: videoCount,
                                        postCount: postCount,
                                        totalLength: pageText.length
                                    },
                                    timestamp: new Date().toISOString()
                                };
                                
                                console.log('📊 Video extraction complete:', result);
                                resolve(result);
                                
                            } catch (error) {
                                console.error('❌ Error during video extraction:', error);
                                resolve({
                                    error: error.message,
                                    timestamp: new Date().toISOString()
                                });
                            }
                        }, 3000); // Wait 3 seconds for content to load
                    });
                })();
                """
                
                # Execute the JavaScript
                print(f"🚀 Executing JavaScript in TikTok tab...")
                
                # Use CDP to evaluate JavaScript
                cdp_url = f"http://localhost:{debug_port}/json/new"
                cdp_response = requests.post(cdp_url, json={
                    "id": 1,
                    "method": "Runtime.evaluate",
                    "params": {
                        "expression": js_code,
                        "returnByValue": True,
                        "awaitPromise": True
                    }
                })
                
                if cdp_response.status_code == 200:
                    result = cdp_response.json()
                    print(f"✅ JavaScript executed successfully")
                    print(f"📊 Result: {json.dumps(result, indent=2)}")
                else:
                    print(f"❌ Failed to execute JavaScript: {cdp_response.status_code}")
                    print(f"Response: {cdp_response.text}")
                
            else:
                print(f"❌ No TikTok tab found")
                print(f"Available tabs:")
                for tab in tabs:
                    print(f"  - {tab['title']}: {tab['url']}")
        
        else:
            print(f"❌ Failed to get tabs: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    extract_videos_direct()



