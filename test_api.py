import requests
import json

# Test the scrape URL API
url = "http://127.0.0.1:8000/api/scrape-url/"
data = {
    "url": "https://www.tiktok.com/@skylastephh",
    "create_snapshot": False,
    "mark_as_competitor": False
}

try:
    response = requests.post(url, json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"Error: {e}")
