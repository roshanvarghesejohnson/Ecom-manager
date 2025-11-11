#!/usr/bin/env python3
"""Check if Tkinter is available"""

try:
    import tkinter as tk
    print("✅ Tkinter is available!")
    print(f"Tkinter version: {tk.TkVersion}")
    
    # Try to create a root window
    root = tk.Tk()
    root.withdraw()  # Hide the window
    print("✅ Successfully created Tkinter root window!")
    root.destroy()
    
except ImportError as e:
    print("❌ Tkinter is NOT available")
    print(f"Error: {e}")
    print("\nTo install Tkinter on Ubuntu/Debian:")
    print("  sudo apt-get install python3-tk")

