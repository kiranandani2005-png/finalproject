"""
Smart Agriculture - Public Tunneling & Sharing Guide
=====================================================
This script checks available tunneling tools on your system (Cloudflare Tunnel,
ngrok, localtunnel) and helps you generate public HTTPS URLs to share your
Smart Agriculture portals with anyone on the internet.
"""
import os
import sys
import shutil
import subprocess

PORT = 5000

def check_tools():
    print("=" * 68)
    print(" Smart Agriculture - Public Sharing Setup")
    print("=" * 68)
    print("To share your local application with people outside your Wi-Fi network,")
    print("you can use any of the following free secure tunneling options:\n")

    has_cloudflared = shutil.which("cloudflared") is not None
    has_ngrok = shutil.which("ngrok") is not None
    has_npx = shutil.which("npx") is not None

    print(f" 1. Cloudflare Tunnel (cloudflared): {'[INSTALLED]' if has_cloudflared else '[NOT INSTALLED]'}")
    print("    - Free, unlimited HTTPS tunnels, no account required.")
    print(f"    - Command: cloudflared tunnel --url http://127.0.0.1:{PORT}\n")

    print(f" 2. ngrok:                           {'[INSTALLED]' if has_ngrok else '[NOT INSTALLED]'}")
    print(f"    - Command: ngrok http {PORT}\n")

    print(f" 3. localtunnel (via npm/npx):       {'[INSTALLED]' if has_npx else '[NOT INSTALLED]'}")
    print(f"    - Command: npx localtunnel --port {PORT}\n")

    print("-" * 68)
    print("HOW TO APPLY YOUR PUBLIC URL:")
    print("Once your tunnel prints your public HTTPS URL (e.g., https://xyz.trycloudflare.com):")
    print("1. Open backend/.env")
    print("2. Set: PUBLIC_BASE_URL=https://xyz.trycloudflare.com")
    print("3. Restart backend (python backend/app.py)")
    print("The terminal banner will automatically display your 3 public portal links!")
    print("=" * 68)

if __name__ == "__main__":
    check_tools()
