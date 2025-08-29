#!/usr/bin/env python3
"""
Simple video extraction using Chrome DevTools Protocol.
"""

import requests
import json
import time

def extract_videos_simple():
    """Extract video data using simple CDP approach."""
    
    print(f"🎬 Simple Video Extraction from TikTok")
    print(f"{'='*50}")
    
    debug_port = 9222
    
    try:
        # Get tabs
        response = requests.get(f'http://localhost:{debug_port}/json/list', timeout=5)
        if response.status_code != 200:
            print(f"❌ Failed to get tabs: {response.status_code}")
            return
            
        tabs = response.json()
        tiktok_tab = None
        
        for tab in tabs:
            if 'tiktok.com' in tab.get('url', ''):
                tiktok_tab = tab
                break
        
        if not tiktok_tab:
            print(f"❌ No TikTok tab found")
            return
            
        print(f"🎯 Found TikTok tab: {tiktok_tab['title']}")
        
        # Get the tab ID
        tab_id = tiktok_tab['id']
        print(f"🆔 Tab ID: {tab_id}")
        
        # Try to get page content directly
        print(f"📄 Getting page content...")
        
        # Method 1: Try to get page source
        try:
            page_response = requests.get(f'http://localhost:{debug_port}/json/protocol/Runtime.evaluate', 
                                      params={'id': tab_id}, timeout=10)
            print(f"📊 Page response status: {page_response.status_code}")
        except Exception as e:
            print(f"⚠️ Page source method failed: {e}")
        
        # Method 2: Try to get page info
        try:
            info_response = requests.get(f'http://localhost:{debug_port}/json/protocol/Page.getResourceTree', 
                                      params={'id': tab_id}, timeout=10)
            print(f"📊 Info response status: {info_response.status_code}")
        except Exception as e:
            print(f"⚠️ Info method failed: {e}")
        
        # Method 3: Try to get DOM
        try:
            dom_response = requests.get(f'http://localhost:{debug_port}/json/protocol/DOM.getDocument', 
                                     params={'id': tab_id}, timeout=10)
            print(f"📊 DOM response status: {dom_response.status_code}")
        except Exception as e:
            print(f"⚠️ DOM method failed: {e}")
        
        print(f"\n🔍 Manual Inspection Required:")
        print(f"  1. Open Chrome DevTools (F12)")
        print(f"  2. Go to Console tab")
        print(f"  3. Run this JavaScript code:")
        print(f"     document.querySelectorAll('[data-e2e*=\"post\"]').length")
        print(f"     document.querySelectorAll('[data-e2e*=\"video\"]').length")
        print(f"     document.querySelectorAll('img[src*=\"video\"]').length")
        print(f"     document.querySelectorAll('a[href*=\"/video/\"]').length")
        
        # Try a different approach - use the tab's WebSocket URL
        ws_url = tiktok_tab['webSocketDebuggerUrl']
        print(f"\n🔌 WebSocket URL: {ws_url}")
        print(f"💡 You can use Chrome DevTools to inspect this tab directly")
        
        # Check if we can get any basic info
        print(f"\n📋 Basic Tab Info:")
        print(f"  Title: {tiktok_tab.get('title', 'N/A')}")
        print(f"  URL: {tiktok_tab.get('url', 'N/A')}")
        print(f"  Type: {tiktok_tab.get('type', 'N/A')}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    extract_videos_simple()



