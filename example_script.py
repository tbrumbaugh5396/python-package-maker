#!/usr/bin/env python3
"""
Example Script for Testing Executable Building

This is a simple Python script that can be used to test the 
executable building functionality of PyPI Package Maker.
"""

import sys
import os
from datetime import datetime


def main():
    """Main function for the example script"""
    print("=" * 50)
    print("  Example Python Application")
    print("=" * 50)
    print()

    print(f"Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python version: {sys.version}")
    print(f"Operating system: {os.name}")
    print(f"Current directory: {os.getcwd()}")
    print()

    # Simple user interaction
    try:
        name = input("Enter your name: ")
        if name.strip():
            print(f"Hello, {name}! Welcome to the example application.")
        else:
            print("Hello, anonymous user!")

        print("\nThis application was built using PyPI Package Maker!")
        print("Press Enter to exit...")
        input()

    except KeyboardInterrupt:
        print("\n\nGoodbye!")

    except Exception as e:
        print(f"An error occurred: {e}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
