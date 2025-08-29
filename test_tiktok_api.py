#!/usr/bin/env python3
"""
Test script for TikTok scraping API endpoint.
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
    else:
        print(f"HTTP Error: {response.status_code}")
        print(f"Response: {response.text}")
        
except Exception as e:
    print(f"Error: {e}")

