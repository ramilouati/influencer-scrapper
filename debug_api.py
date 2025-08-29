#!/usr/bin/env python3
"""
Debug script to test the API endpoint and see what's happening.
"""

import requests
import json

# Test the scrape URL API
url = "http://127.0.0.1:8000/api/scrape-url/"
data = {
    "url": "https://www.tiktok.com/@lilaaaa5179",
    "create_snapshot": False,
    "mark_as_competitor": False
}

try:
    print("Testing TikTok scraping API...")
    print(f"URL: {data['url']}")
    print("=" * 50)
    
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Success: {result.get('success')}")
        
        if result.get('success'):
            creator = result.get('creator', {})
            print(f"Creator ID: {creator.get('id')}")
            print(f"Username: {creator.get('username')}")
            print(f"Platform: {creator.get('platform')}")
            print(f"Followers: {creator.get('followers_count')}")
            print(f"Posts: {creator.get('posts_count')}")
            print(f"Display Name: {creator.get('display_name')}")
        else:
            print(f"Error: {result.get('error')}")
            print(f"Captcha Detected: {result.get('captcha_detected', False)}")
    else:
        print(f"HTTP Error: {response.status_code}")
        print(f"Response: {response.text}")
        
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 50)
print("Now testing with a different URL to see if it's cached:")
print("=" * 50)

# Test with a different URL
data2 = {
    "url": "https://www.tiktok.com/@testuser123",
    "create_snapshot": False,
    "mark_as_competitor": False
}

try:
    response2 = requests.post(url, json=data2)
    print(f"Status Code: {response2.status_code}")
    
    if response2.status_code == 200:
        result2 = response2.json()
        print(f"Success: {result2.get('success')}")
        
        if result2.get('success'):
            creator2 = result2.get('creator', {})
            print(f"Creator ID: {creator2.get('id')}")
            print(f"Username: {creator2.get('username')}")
            print(f"Platform: {creator2.get('platform')}")
        else:
            print(f"Error: {result2.get('error')}")
            print(f"Captcha Detected: {result2.get('captcha_detected', False)}")
    else:
        print(f"HTTP Error: {response2.status_code}")
        print(f"Response: {response2.text}")
        
except Exception as e:
    print(f"Error: {e}")

