#!/usr/bin/env python3
"""
Simple debug script to examine TikTok page structure.
"""

import asyncio
from playwright.async_api import async_playwright
import re

async def debug_tiktok_page(username):
    """Debug TikTok page to find correct selectors."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)  # Headless for speed
        context = await browser.new_context()
        page = await context.new_page()
        
        url = f"https://www.tiktok.com/@{username}"
        print(f"Navigating to: {url}")
        
        try:
            await page.goto(url, timeout=30000)
            await page.wait_for_timeout(3000)  # Wait just 3 seconds
            
            print("\n=== Page Title ===")
            title = await page.title()
            print(f"Title: {title}")
            
            print("\n=== Taking screenshot ===")
            await page.screenshot(path=f"tiktok_{username}.png")
            print(f"Screenshot saved as tiktok_{username}.png")
            
            print("\n=== Page source analysis ===")
            page_source = await page.content()
            
            # Look for follower-related patterns in the HTML
            follower_patterns = [
                r'(\d+(?:,\d+)*)\s*[Ff]ollowers?',
                r'[Ff]ollowers?\s*(\d+(?:,\d+)*)',
                r'"followerCount":\s*(\d+)',
                r'"followers":\s*(\d+)',
                r'(\d+(?:\.\d+)?[KM])\s*[Ff]ollowers?',
                r'[Ff]ollowers?\s*(\d+(?:\.\d+)?[KM])',
                r'(\d+(?:,\d+)*)\s*[Ff]ollowing',
                r'[Ff]ollowing\s*(\d+(?:,\d+)*)'
            ]
            
            for pattern in follower_patterns:
                matches = re.findall(pattern, page_source, re.IGNORECASE)
                if matches:
                    print(f"Pattern '{pattern}' found: {matches}")
            
            # Look for video count patterns
            video_patterns = [
                r'(\d+(?:,\d+)*)\s*[Vv]ideos?',
                r'[Vv]ideos?\s*(\d+(?:,\d+)*)',
                r'"videoCount":\s*(\d+)',
                r'"videos":\s*(\d+)'
            ]
            
            for pattern in video_patterns:
                matches = re.findall(pattern, page_source, re.IGNORECASE)
                if matches:
                    print(f"Pattern '{pattern}' found: {matches}")
            
            # Look for any numbers that might be follower counts
            print("\n=== Looking for any numbers in the page ===")
            number_pattern = r'(\d+(?:,\d+)*)'
            all_numbers = re.findall(number_pattern, page_source)
            if all_numbers:
                print(f"Found {len(all_numbers)} numbers in page source")
                # Show unique numbers
                unique_numbers = list(set(all_numbers))[:20]  # First 20 unique
                print(f"Sample numbers: {unique_numbers}")
            
        except Exception as e:
            print(f"Error: {e}")
        
        await browser.close()

if __name__ == "__main__":
    username = "finance.gal6"
    asyncio.run(debug_tiktok_page(username))
