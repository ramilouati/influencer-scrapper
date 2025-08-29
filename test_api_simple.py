#!/usr/bin/env python3
"""
Simple API test script for the Django scrape-url endpoint.
Tests the API without starting the full Django server.
"""

import requests
import json

def test_api_endpoint(url):
    """Test the Django API endpoint with a TikTok URL."""
    api_url = "http://127.0.0.1:8000/api/scrape-url/"
    
    data = {
        'url': url,
        'create_snapshot': False,
        'mark_as_competitor': False
    }
    
    print(f"🧪 Testing API: {url}")
    print(f"📡 API Endpoint: {api_url}")
    print(f"{'='*60}")
    
    try:
        response = requests.post(api_url, json=data)
        
        print(f"📊 Response Status: {response.status_code}")
        print(f"📊 Response Headers: {dict(response.headers)}")
        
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

def main():
    """Main testing function."""
    print("🧪 Django API Testing Suite")
    print(f"{'='*60}")
    
    # Test URLs
    test_urls = [
        "https://www.tiktok.com/@lilaaaa5179",
        "https://www.tiktok.com/@claim.app",
        "https://www.tiktok.com/@tryclaim"
    ]
    
    for url in test_urls:
        test_api_endpoint(url)
        print("\n" + "="*60 + "\n")
        
        # Ask if user wants to continue
        if url != test_urls[-1]:
            input("Press Enter to test next profile...")

if __name__ == "__main__":
    main()

