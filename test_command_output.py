#!/usr/bin/env python3
"""
Test script to see the exact output format of the scrape_url management command.
"""

import subprocess
import sys

def test_command_output():
    """Test the scrape_url command output format."""
    url = "https://www.tiktok.com/@lilaaaa5179"
    
    print(f"Testing scrape_url command with: {url}")
    print("=" * 60)
    
    try:
        # Run the management command
        result = subprocess.run([
            sys.executable, 'manage.py', 'scrape_url', url
        ], capture_output=True, text=True, cwd='.', encoding='utf-8', errors='replace')
        
        print(f"Return code: {result.returncode}")
        print(f"STDOUT ({len(result.stdout)} chars):")
        print("-" * 40)
        print(result.stdout)
        print("-" * 40)
        
        if result.stderr:
            print(f"STDERR ({len(result.stderr)} chars):")
            print("-" * 40)
            print(result.stderr)
            print("-" * 40)
        
        # Parse the output lines
        output_lines = result.stdout.strip().split('\n')
        print(f"\nParsed {len(output_lines)} lines:")
        for i, line in enumerate(output_lines):
            print(f"  {i:2d}: '{line}'")
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_command_output()

