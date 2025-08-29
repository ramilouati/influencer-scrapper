#!/usr/bin/env python3
"""
Launch Chrome with existing profile to use captcha-solving extension.
"""

import sys
import os
import time
import subprocess
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def launch_chrome_with_profile():
    """Launch Chrome with existing profile to use extensions."""
    
    url = "https://www.tiktok.com/@maxfinn00"
    
    print(f"🚀 Launching Chrome with Your Profile & Extensions")
    print(f"URL: {url}")
    print(f"{'='*70}")
    
    try:
        # Get Chrome user data directory
        if os.name == 'nt':  # Windows
            chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            user_data_dir = os.path.expanduser('~') + r'\AppData\Local\Google\Chrome\User Data'
        else:  # Linux/Mac
            chrome_path = "/usr/bin/google-chrome"
            user_data_dir = os.path.expanduser('~') + '/.config/google-chrome'
        
        print(f"🔍 Chrome path: {chrome_path}")
        print(f"📁 User data directory: {user_data_dir}")
        
        # Check if Chrome exists
        if not os.path.exists(chrome_path):
            print(f"❌ Chrome not found at: {chrome_path}")
            print(f"💡 Please update the chrome_path variable with your Chrome location")
            return False
        
        # Check if user data directory exists
        if not os.path.exists(user_data_dir):
            print(f"❌ Chrome user data not found at: {user_data_dir}")
            print(f"💡 Please check your Chrome installation")
            return False
        
        print(f"✅ Chrome and user data found!")
        
        # Launch Chrome with profile and debugging
        print(f"\n🚀 Launching Chrome with your profile...")
        
        chrome_args = [
            chrome_path,
            f"--user-data-dir={user_data_dir}",
            "--remote-debugging-port=9222",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-default-apps",
            "--disable-popup-blocking",
            "--disable-web-security",
            "--disable-features=VizDisplayCompositor",
            url
        ]
        
        print(f"🔧 Chrome command:")
        print(f"  {' '.join(chrome_args)}")
        
        # Launch Chrome
        try:
            print(f"\n🎯 Launching Chrome...")
            chrome_process = subprocess.Popen(
                chrome_args,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            print(f"✅ Chrome launched with PID: {chrome_process.pid}")
            print(f"🔌 Debugging port: 9222")
            print(f"🌐 Opening: {url}")
            
            # Wait for Chrome to load
            print(f"\n⏳ Waiting for Chrome to load...")
            time.sleep(5)
            
            print(f"\n💡 INSTRUCTIONS:")
            print(f"  1. Chrome should now be open with your profile")
            print(f"  2. Your captcha-solving extension should be active")
            print(f"  3. Wait for any verification to be solved")
            print(f"  4. Videos should load normally")
            print(f"  5. Keep Chrome open for data extraction")
            
            print(f"\n🔍 Now you can:")
            print(f"  - Use the other script to extract data")
            print(f"  - Manually inspect the page")
            print(f"  - Check if videos are visible")
            
            # Keep Chrome running
            input(f"\n⏸️  Press Enter when you're ready to close Chrome...")
            
            # Close Chrome
            print(f"🔄 Closing Chrome...")
            chrome_process.terminate()
            chrome_process.wait(timeout=5)
            print(f"✅ Chrome closed successfully")
            
            return True
            
        except subprocess.TimeoutExpired:
            print(f"⚠️  Chrome didn't close gracefully, forcing...")
            chrome_process.kill()
            return True
        except Exception as e:
            print(f"❌ Error launching Chrome: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = launch_chrome_with_profile()
    
    if success:
        print(f"\n🎉 Chrome launched successfully with your profile!")
        print(f"  Your captcha-solving extension should now work!")
    else:
        print(f"\n😞 Failed to launch Chrome with profile.")
        print(f"  Check the error messages above.")



