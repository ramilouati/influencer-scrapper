#!/usr/bin/env python3
"""
Test Django API with @maxfinn00 TikTok profile.
"""

import requests
import json

def test_api_maxfinn00():
    """Test the Django API endpoint with @maxfinn00."""
    api_url = "http://127.0.0.1:8000/api/scrape-url/"
    
    data = {
        'url': 'https://www.tiktok.com/@maxfinn00',
        'create_snapshot': False,
        'mark_as_competitor': False
    }
    
    print(f"🧪 Testing Django API with @maxfinn00")
    print(f"📡 API Endpoint: {api_url}")
    print(f"{'='*60}")
    
    try:
        response = requests.post(api_url, json=data)
        
        print(f"📊 Response Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ SUCCESS Response:")
            print(f"  Success: {result.get('success')}")
            print(f"  Creator ID: {result.get('creator', {}).get('id', 'N/A')}")
            print(f"  Username: {result.get('creator', {}).get('username', 'N/A')}")
            print(f"  Followers: {result.get('scraped_data', {}).get('followers_count', 'N/A')}")
            print(f"  Posts: {result.get('scraped_data', {}).get('posts_count', 'N/A')}")
            
        elif response.status_code == 400:
            result = response.json()
            print(f"🛡️  CAPTCHA/ERROR Response:")
            print(f"  Success: {result.get('success')}")
            print(f"  Error: {result.get('error', 'N/A')}")
            print(f"  Captcha Detected: {result.get('captcha_detected', 'N/A')}")
            
        else:
            print(f"❌ Unexpected Status: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure Django server is running!")
        print("   Run: python manage.py runserver")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_api_maxfinn00()

