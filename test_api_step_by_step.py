#!/usr/bin/env python3
"""
Step-by-step debug test for the TikTok scraping API.
"""

import requests
import json

def test_api_step_by_step():
    """Test the API step by step to see what's happening."""
    url = "https://www.tiktok.com/@lilaaaa5179"
    
    print(f"Testing TikTok scraping API step by step...")
    print(f"URL: {url}")
    print("=" * 60)
    
    try:
        # Make the API request
        print("1. Making API request...")
        response = requests.post(
            'http://127.0.0.1:8000/api/scrape-url/',
            json={'url': url},
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"2. Response received:")
        print(f"   Status Code: {response.status_code}")
        print(f"   Response Length: {len(response.text)} characters")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"\n3. Parsed JSON Response:")
                print(f"   Success: {data.get('success')}")
                
                if 'creator' in data:
                    creator = data['creator']
                    print(f"   Creator ID: {creator.get('id')}")
                    print(f"   Username: {creator.get('username')}")
                    print(f"   Platform: {creator.get('platform')}")
                    print(f"   Followers: {creator.get('followers_count')}")
                    print(f"   Posts: {creator.get('total_videos')}")
                    print(f"   Display Name: {creator.get('display_name')}")
                    print(f"   Last Updated: {creator.get('last_updated')}")
                else:
                    print("   No creator data in response")
                
                # Check if we have scraped data
                if 'scraped_data' in data:
                    print(f"\n4. Scraped Data:")
                    scraped = data['scraped_data']
                    print(f"   Platform: {scraped.get('platform')}")
                    print(f"   Followers: {scraped.get('followers_count')}")
                    print(f"   Posts: {scraped.get('posts_count')}")
                    print(f"   Verified: {scraped.get('is_verified')}")
                    print(f"   Private: {scraped.get('is_private')}")
                else:
                    print("\n4. No scraped_data in response")
                    
                # Check if we have any error messages
                if 'error' in data:
                    print(f"\n5. Error Message: {data['error']}")
                else:
                    print("\n5. No error messages")
                    
            except json.JSONDecodeError as e:
                print(f"Failed to parse JSON: {e}")
                print(f"Raw response: {response.text[:500]}")
        else:
            print(f"API request failed with status {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_api_step_by_step()

