#!/usr/bin/env python3
"""
Detailed debug test for the TikTok scraping API.
"""

import requests
import json

def test_api_debug():
    """Test the API with detailed debugging."""
    url = "https://www.tiktok.com/@lilaaaa5179"
    
    print(f"Testing TikTok scraping API with detailed debugging...")
    print(f"URL: {url}")
    print("=" * 60)
    
    try:
        # Make the API request
        response = requests.post(
            'http://127.0.0.1:8000/api/scrape-url/',
            json={'url': url},
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print(f"Response Text: {response.text}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"\nParsed JSON Response:")
                print(f"  Success: {data.get('success')}")
                print(f"  Creator ID: {data.get('creator', {}).get('id')}")
                print(f"  Platform: {data.get('creator', {}).get('platform')}")
                print(f"  Followers: {data.get('creator', {}).get('followers_count')}")
                print(f"  Posts: {data.get('creator', {}).get('total_videos')}")
                print(f"  Display Name: {data.get('creator', {}).get('display_name')}")
                
                # Check if we have scraped data
                if 'scraped_data' in data:
                    print(f"\nScraped Data:")
                    print(f"  Platform: {data['scraped_data'].get('platform')}")
                    print(f"  Followers: {data['scraped_data'].get('followers_count')}")
                    print(f"  Posts: {data['scraped_data'].get('posts_count')}")
                else:
                    print("\nNo scraped_data in response")
                    
            except json.JSONDecodeError as e:
                print(f"Failed to parse JSON: {e}")
        else:
            print(f"API request failed with status {response.status_code}")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_api_debug()

