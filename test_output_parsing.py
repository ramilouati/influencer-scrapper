#!/usr/bin/env python3
"""
Test script to see what the management command outputs and test parsing logic.
"""

import subprocess
import sys

def test_management_command():
    """Test the management command output."""
    url = "https://www.tiktok.com/@lilaaaa5179"
    
    print(f"Testing management command with URL: {url}")
    print("=" * 60)
    
    try:
        # Run the scrape_url management command
        result = subprocess.run([
            sys.executable, 'manage.py', 'scrape_url', url
        ], capture_output=True, text=True, cwd='.', encoding='utf-8', errors='replace')
        
        print(f"Return code: {result.returncode}")
        print(f"STDOUT:")
        print(result.stdout)
        print(f"STDERR:")
        print(result.stderr)
        
        # Test parsing logic
        print("\n" + "=" * 60)
        print("Testing parsing logic:")
        
        output_lines = result.stdout.strip().split('\n')
        creator_data = {}
        
        for line in output_lines:
            line = line.strip()
            print(f"Processing line: '{line}'")
            
            # Look for lines that contain profile data
            if ':' in line and any(keyword in line.lower() for keyword in ['platform:', 'username:', 'followers:', 'posts/videos:', 'display name:', 'captcha detected:']):
                try:
                    key, value = line.split(':', 1)
                    key = key.strip().lower().replace(' ', '_').replace('/', '_')
                    value = value.strip()
                    
                    print(f"  Parsed: key='{key}', value='{value}'")
                    
                    if key == 'captcha_detected':
                        creator_data['captcha_detected'] = value.lower() == 'yes'
                        print(f"  Set captcha_detected: {creator_data['captcha_detected']}")
                    elif key == 'followers':
                        try:
                            creator_data['followers_count'] = int(value.replace(',', ''))
                            print(f"  Set followers_count: {creator_data['followers_count']}")
                        except ValueError:
                            creator_data['followers_count'] = 0
                    elif key == 'posts_videos':
                        try:
                            creator_data['posts_count'] = int(value.replace(',', ''))
                            print(f"  Set posts_count: {creator_data['posts_count']}")
                        except ValueError:
                            creator_data['posts_count'] = 0
                    elif key == 'username':
                        creator_data['username'] = value
                        print(f"  Set username: {value}")
                    elif key == 'platform':
                        creator_data['platform'] = value
                        print(f"  Set platform: {value}")
                    elif key == 'display_name':
                        creator_data['display_name'] = value
                        print(f"  Set display_name: {value}")
                except Exception as e:
                    print(f"  Error parsing line: {str(e)}")
            else:
                print(f"  Skipped (no relevant data)")
        
        print(f"\nFinal creator_data: {creator_data}")
        
        # Check if we have captcha detection
        if creator_data.get('captcha_detected'):
            print("✅ Captcha detected - should not create creator")
        else:
            print("❌ No captcha detection found")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_management_command()

