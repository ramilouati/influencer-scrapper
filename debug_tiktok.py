#!/usr/bin/env python3
"""
Debug script to examine TikTok page structure and find correct selectors.
"""

import asyncio
from playwright.async_api import async_playwright
import re

async def debug_tiktok_page(username):
    """Debug TikTok page to find correct selectors."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Set to False to see what's happening
        context = await browser.new_context()
        page = await context.new_page()
        
        url = f"https://www.tiktok.com/@{username}"
        print(f"Navigating to: {url}")
        
        await page.goto(url, wait_until='networkidle')
        await page.wait_for_timeout(5000)  # Wait for page to fully load
        
        print("\n=== Page Title ===")
        title = await page.title()
        print(f"Title: {title}")
        
        print("\n=== Looking for follower-related elements ===")
        
        # Try various selectors that might contain follower counts
        selectors_to_try = [
            '[data-e2e="followers-count"]',
            '[data-e2e="followers"]',
            'strong:has-text("Followers")',
            'span:has-text("Followers")',
            'div:has-text("Followers")',
            'a:has-text("Followers")',
            '[href*="followers"]',
            '[href*="following"]',
            'strong',
            'span',
            'div'
        ]
        
        for selector in selectors_to_try:
            try:
                elements = page.locator(selector)
                count = await elements.count()
                if count > 0:
                    print(f"\nSelector '{selector}' found {count} elements:")
                    for i in range(min(count, 5)):  # Show first 5 elements
                        try:
                            text = await elements.nth(i).inner_text()
                            if text.strip():
                                print(f"  Element {i}: '{text.strip()}'")
                        except Exception as e:
                            print(f"  Element {i}: Error reading text: {e}")
            except Exception as e:
                print(f"Selector '{selector}' error: {e}")
        
        print("\n=== Page source analysis ===")
        page_source = await page.content()
        
        # Look for follower-related patterns in the HTML
        follower_patterns = [
            r'(\d+(?:,\d+)*)\s*[Ff]ollowers?',
            r'[Ff]ollowers?\s*(\d+(?:,\d+)*)',
            r'"followerCount":\s*(\d+)',
            r'"followers":\s*(\d+)',
            r'(\d+(?:\.\d+)?[KM])\s*[Ff]ollowers?',
            r'[Ff]ollowers?\s*(\d+(?:\.\d+)?[KM])'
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
        
        await browser.close()

if __name__ == "__main__":
    username = "finance.gal6"
    asyncio.run(debug_tiktok_page(username))
