import os
import sys

try:
    from colorama import init, Fore, Style
    init()
    HAS_COLORAMA = True
except ImportError:
    HAS_COLORAMA = False

# Global jobs registry
JOBS = []

def print_error(msg):
    if HAS_COLORAMA:
        print(f"{Fore.RED}Error: {msg}{Style.RESET_ALL}")
    else:
        print(f"Error: {msg}")

def print_success(msg):
    if HAS_COLORAMA:
        print(f"{Fore.GREEN}{msg}{Style.RESET_ALL}")
    else:
        print(msg)

def print_info(msg):
    if HAS_COLORAMA:
        print(f"{Fore.BLUE}{msg}{Style.RESET_ALL}")
    else:
        print(msg)

def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"
