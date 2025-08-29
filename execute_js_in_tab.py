#!/usr/bin/env python3
"""
Execute JavaScript in TikTok tab to extract video data.
"""

import requests
import json
import time

def execute_js_in_tab():
    """Execute JavaScript in TikTok tab to extract video data."""
    
    print(f"🎬 Executing JavaScript in TikTok Tab")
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
        tab_id = tiktok_tab['id']
        
        # Create a new CDP session
        print(f"🔌 Creating CDP session...")
        
        # Method 1: Try to attach to the target
        attach_url = f"http://localhost:{debug_port}/json/attach/{tab_id}"
        print(f"🔗 Attach URL: {attach_url}")
        
        try:
            # Try to get target info
            target_info = requests.get(f"http://localhost:{debug_port}/json/protocol/Target.getTargetInfo", 
                                    params={'targetId': tab_id}, timeout=10)
            print(f"📊 Target info status: {target_info.status_code}")
            if target_info.status_code == 200:
                print(f"✅ Target info: {target_info.text[:200]}...")
        except Exception as e:
            print(f"⚠️ Target info failed: {e}")
        
        # Method 2: Try to evaluate JavaScript directly
        print(f"\n🚀 Trying to evaluate JavaScript...")
        
        # Simple JavaScript to count elements
        js_code = """
        {
            "postElements": document.querySelectorAll('[data-e2e*="post"]').length,
            "videoElements": document.querySelectorAll('[data-e2e*="video"]').length,
            "videoLinks": document.querySelectorAll('a[href*="/video/"]').length,
            "videoImages": document.querySelectorAll('img[src*="video"]').length,
            "totalImages": document.querySelectorAll('img').length,
            "totalLinks": document.querySelectorAll('a').length,
            "bodyText": document.body.innerText.substring(0, 500),
            "title": document.title,
            "url": window.location.href
        }
        """
        
        # Try to execute via CDP
        try:
            # Use the Runtime.evaluate method
            eval_url = f"http://localhost:{debug_port}/json/protocol/Runtime.evaluate"
            eval_data = {
                "id": 1,
                "method": "Runtime.evaluate",
                "params": {
                    "expression": js_code,
                    "returnByValue": True
                }
            }
            
            print(f"📡 Sending evaluation request...")
            eval_response = requests.post(eval_url, json=eval_data, timeout=10)
            print(f"📊 Evaluation response: {eval_response.status_code}")
            
            if eval_response.status_code == 200:
                result = eval_response.json()
                print(f"✅ JavaScript executed successfully!")
                print(f"📊 Result: {json.dumps(result, indent=2)}")
            else:
                print(f"❌ Evaluation failed: {eval_response.text}")
                
        except Exception as e:
            print(f"⚠️ CDP evaluation failed: {e}")
        
        # Method 3: Manual inspection instructions
        print(f"\n🔍 Manual Inspection Instructions:")
        print(f"  1. In Chrome, press F12 to open DevTools")
        print(f"  2. Go to Console tab")
        print(f"  3. Copy and paste this code:")
        print(f"     {js_code}")
        print(f"  4. Press Enter to execute")
        print(f"  5. Share the results with me")
        
        # Method 4: Check if we can get page source
        print(f"\n📄 Trying to get page source...")
        try:
            # Try to get the page content via CDP
            source_url = f"http://localhost:{debug_port}/json/protocol/Page.getResourceContent"
            source_data = {
                "id": 2,
                "method": "Page.getResourceContent",
                "params": {
                    "frameId": tab_id,
                    "url": tiktok_tab['url']
                }
            }
            
            source_response = requests.post(source_url, json=source_data, timeout=10)
            print(f"📊 Source response: {source_response.status_code}")
            
            if source_response.status_code == 200:
                source_result = source_response.json()
                print(f"✅ Page source retrieved!")
                print(f"📊 Source result: {json.dumps(source_result, indent=2)}")
            else:
                print(f"❌ Source retrieval failed: {source_response.text}")
                
        except Exception as e:
            print(f"⚠️ Source retrieval failed: {e}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    execute_js_in_tab()



