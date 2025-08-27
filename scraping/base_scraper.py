"""
Base scraper class for social media platforms.
Provides common functionality for all scrapers.
"""

import time
import random
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from undetected_chromedriver import Chrome, ChromeOptions
from fake_useragent import UserAgent
from bs4 import BeautifulSoup
import requests

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Base class for all social media scrapers."""
    
    def __init__(self, headless: bool = True, use_undetected: bool = True):
        self.headless = headless
        self.use_undetected = use_undetected
        self.driver = None
        self.ua = UserAgent()
        self.session = requests.Session()
        self.setup_session()
    
    def setup_session(self):
        """Setup requests session with headers."""
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def get_driver(self) -> webdriver.Chrome:
        """Initialize and return Chrome driver."""
        if self.driver:
            return self.driver
        
        try:
            if self.use_undetected:
                options = ChromeOptions()
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                options.add_argument('--disable-blink-features=AutomationControlled')
                options.add_argument('--disable-extensions')
                options.add_argument('--disable-plugins')
                options.add_argument('--disable-images')
                options.add_argument('--disable-javascript')
                
                if self.headless:
                    options.add_argument('--headless')
                
                self.driver = Chrome(options=options)
            else:
                options = Options()
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                options.add_argument(f'--user-agent={self.ua.random}')
                options.add_argument('--disable-extensions')
                options.add_argument('--disable-plugins')
                
                if self.headless:
                    options.add_argument('--headless')
                
                self.driver = webdriver.Chrome(options=options)
            
            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
        except Exception as e:
            logger.error(f"Error initializing Chrome driver: {e}")
            # Fallback to regular Chrome driver
            options = Options()
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-extensions')
            
            if self.headless:
                options.add_argument('--headless')
            
            self.driver = webdriver.Chrome(options=options)
        
        return self.driver
    
    def random_delay(self, min_seconds: float = 1.0, max_seconds: float = 3.0):
        """Add random delay to avoid detection."""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def safe_find_element(self, by: By, value: str, timeout: int = 10) -> Optional[Any]:
        """Safely find element with timeout."""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return element
        except TimeoutException:
            logger.warning(f"Element not found: {value}")
            return None
    
    def safe_find_elements(self, by: By, value: str, timeout: int = 10) -> List[Any]:
        """Safely find elements with timeout."""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            return self.driver.find_elements(by, value)
        except TimeoutException:
            logger.warning(f"Elements not found: {value}")
            return []
    
    def scroll_to_bottom(self, pause_time: float = 1.0, max_scrolls: int = 10):
        """Scroll to bottom of page to load more content."""
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        scrolls = 0
        
        while scrolls < max_scrolls:
            # Scroll down to bottom
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            
            # Wait to load page
            time.sleep(pause_time)
            
            # Calculate new scroll height and compare with last scroll height
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
            scrolls += 1
    
    def extract_text_safely(self, element: Any) -> str:
        """Safely extract text from element."""
        try:
            return element.text.strip() if element else ""
        except Exception:
            return ""
    
    def extract_attribute_safely(self, element: Any, attribute: str) -> str:
        """Safely extract attribute from element."""
        try:
            return element.get_attribute(attribute) if element else ""
        except Exception:
            return ""
    
    def parse_number(self, text: str) -> int:
        """Parse number from text (handles K, M suffixes)."""
        if not text:
            return 0
        
        text = text.replace(',', '').replace(' ', '').lower()
        
        if 'k' in text:
            return int(float(text.replace('k', '')) * 1000)
        elif 'm' in text:
            return int(float(text.replace('m', '')) * 1000000)
        elif 'b' in text:
            return int(float(text.replace('b', '')) * 1000000000)
        else:
            try:
                return int(text)
            except ValueError:
                return 0
    
    def close(self):
        """Close driver and session."""
        if self.driver:
            self.driver.quit()
            self.driver = None
        self.session.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
    
    @abstractmethod
    def scrape_profile(self, username: str) -> Dict[str, Any]:
        """Scrape profile information."""
        pass
    
    @abstractmethod
    def scrape_posts(self, username: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Scrape posts/videos from profile."""
        pass
    
    @abstractmethod
    def scrape_post_details(self, post_url: str) -> Dict[str, Any]:
        """Scrape detailed information from a specific post."""
        pass
