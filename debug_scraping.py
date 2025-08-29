import subprocess
import sys

# Test the scraping command output
url = "https://www.tiktok.com/@maxfinn00"

print("Testing scraping command...")
result = subprocess.run([
    sys.executable, 'manage.py', 'scrape_url', url
], capture_output=True, text=True, cwd='.')

print(f"Return code: {result.returncode}")
print(f"STDOUT:\n{result.stdout}")
print(f"STDERR:\n{result.stderr}")

# Test the parsing logic
output_lines = result.stdout.strip().split('\n')
creator_data = {}

print(f"\nParsing {len(output_lines)} lines...")
print(f"First few lines: {output_lines[:5]}")

for line in output_lines:
    line = line.strip()
    if ':' in line and not line.startswith('🔍') and not line.startswith('✅') and not line.startswith('🎉') and not line.startswith('📊') and not line.startswith('🔄'):
        try:
            key, value = line.split(':', 1)
            key = key.strip().lower().replace(' ', '_').replace('/', '_')
            value = value.strip()
            
            print(f"Parsing line: key='{key}', value='{value}'")
            
            if key == 'followers':
                try:
                    creator_data['followers_count'] = int(value.replace(',', ''))
                    print(f"Set followers_count: {creator_data['followers_count']}")
                except ValueError:
                    creator_data['followers_count'] = 0
            elif key == 'posts_videos':
                try:
                    creator_data['posts_count'] = int(value.replace(',', ''))
                    print(f"Set posts_count: {creator_data['posts_count']}")
                except ValueError:
                    creator_data['posts_count'] = 0
            elif key == 'username':
                creator_data['username'] = value
                print(f"Set username: {value}")
            elif key == 'platform':
                creator_data['platform'] = value
                print(f"Set platform: {value}")
        except Exception as e:
            print(f"Error parsing line '{line}': {str(e)}")
            continue

print(f"\nFinal creator_data: {creator_data}")
print(f"Has username: {'username' in creator_data}")
print(f"Has platform: {'platform' in creator_data}")

