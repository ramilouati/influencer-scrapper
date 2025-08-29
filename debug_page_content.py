#!/usr/bin/env python3
"""
Debug script to see exactly what content we're getting from TikTok pages.
This will help us understand why follower/video counts are 0.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scraping.url_scraper import URLScraper
import json

def debug_tiktok_page(url):
    """Debug TikTok page content to see what we're getting."""
    print(f"🔍 Debugging TikTok Page Content")
    print(f"URL: {url}")
    print(f"{'='*60}")
    
    try:
        scraper = URLScraper()
        
        # Extract username
        username = scraper.extract_username_from_url(url)
        print(f"Username: {username}")
        
        # Test HTTP method first
        print("\n📡 Testing HTTP Method...")
        url_to_test = f"https://www.tiktok.com/@{username}"
        
        response = scraper.session.get(url_to_test, timeout=15)
        print(f"HTTP Status: {response.status_code}")
        
        if response.status_code == 200:
            page_source = response.text
            
            # Look for SIGI_STATE
            print("\n🔍 Looking for SIGI_STATE...")
            sigi_match = re.search(r'<script id="SIGI_STATE" type="application/json">(.*?)</script>', page_source, re.DOTALL)
            if sigi_match:
                print("✅ Found SIGI_STATE script")
                try:
                    sigi_data = json.loads(sigi_match.group(1))
                    print(f"SIGI_STATE keys: {list(sigi_data.keys())}")
                    
                    # Look for UserModule
                    if 'UserModule' in sigi_data:
                        print("✅ Found UserModule")
                        users = sigi_data['UserModule'].get('users', {})
                        print(f"Users found: {len(users)}")
                        
                        # Find our user
                        for user_id, user_data in users.items():
                            if user_data.get('uniqueId', '').lower() == username.lower():
                                print(f"✅ Found user data for {username}")
                                print(f"User data keys: {list(user_data.keys())}")
                                
                                # Check for follower/video counts
                                follower_count = user_data.get('followerCount', 'N/A')
                                video_count = user_data.get('videoCount', 'N/A')
                                print(f"Follower Count: {follower_count}")
                                print(f"Video Count: {video_count}")
                                break
                        else:
                            print(f"❌ User {username} not found in UserModule")
                    else:
                        print("❌ No UserModule found")
                        
                except json.JSONDecodeError as e:
                    print(f"❌ Failed to parse SIGI_STATE: {e}")
            else:
                print("❌ No SIGI_STATE script found")
            
            # Look for __UNIVERSAL_DATA_FOR_REHYDRATION__
            print("\n🔍 Looking for __UNIVERSAL_DATA_FOR_REHYDRATION__...")
            universal_match = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__" type="application/json">(.*?)</script>', page_source, re.DOTALL)
            if universal_match:
                print("✅ Found __UNIVERSAL_DATA_FOR_REHYDRATION__ script")
                try:
                    universal_data = json.loads(universal_match.group(1))
                    print(f"Universal data keys: {list(universal_data.keys())}")
                    
                    if 'defaultScope' in universal_data:
                        user_detail = universal_data['defaultScope'].get('webapp.user-detail', {})
                        print(f"User detail keys: {list(user_detail.keys())}")
                        
                        if 'userInfo' in user_detail:
                            user_info = user_detail['userInfo'].get('user', {})
                            print(f"User info keys: {list(user_info.keys())}")
                            
                            follower_count = user_info.get('followerCount', 'N/A')
                            video_count = user_info.get('videoCount', 'N/A')
                            print(f"Follower Count: {follower_count}")
                            print(f"Video Count: {video_count}")
                            
                except json.JSONDecodeError as e:
                    print(f"❌ Failed to parse universal data: {e}")
            else:
                print("❌ No __UNIVERSAL_DATA_FOR_REHYDRATION__ script found")
            
            # Look for follower/video patterns in raw HTML
            print("\n🔍 Looking for follower/video patterns in raw HTML...")
            follower_patterns = [
                r'"followerCount":\s*(\d+)',
                r'"followers":\s*(\d+)',
                r'(\d+(?:,\d+)*)\s*[Ff]ollowers?',
                r'[Ff]ollowers?\s*(\d+(?:,\d+)*)'
            ]
            
            for pattern in follower_patterns:
                matches = re.findall(pattern, page_source, re.IGNORECASE)
                if matches:
                    print(f"✅ Found follower pattern '{pattern}': {matches}")
                    break
            else:
                print("❌ No follower patterns found in raw HTML")
            
            video_patterns = [
                r'"videoCount":\s*(\d+)',
                r'"videos":\s*(\d+)',
                r'(\d+)\s*[Vv]ideos?',
                r'[Vv]ideos?\s*(\d+)'
            ]
            
            for pattern in video_patterns:
                matches = re.findall(pattern, page_source, re.IGNORECASE)
                if matches:
                    print(f"✅ Found video pattern '{pattern}': {matches}")
                    break
            else:
                print("❌ No video patterns found in raw HTML")
            
            # Check if page contains captcha indicators
            print("\n🔍 Checking for captcha/verification...")
            captcha_indicators = ['captcha', 'verify', 'robot', 'human verification', 'security check']
            for indicator in captcha_indicators:
                if indicator.lower() in page_source.lower():
                    print(f"⚠️  Found captcha indicator: '{indicator}'")
                    break
            else:
                print("✅ No captcha indicators found")
                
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
    import re
    url = "https://www.tiktok.com/@tylermmtbth"
    debug_tiktok_page(url)

