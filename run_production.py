"""
Smart Agriculture - Production WSGI Server (Waitress)
=====================================================
Production-grade WSGI runner for high concurrency, thread safety, and stability.
Usage:
    python run_production.py
"""
import os
import sys

# Ensure backend directory is in python path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from app import app, print_startup_banner, init_db
import config

if __name__ == "__main__":
    init_db()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    threads = int(os.environ.get("WAITRESS_THREADS", 8))

    print_startup_banner(host, port)
    print(f" [WSGI ENGINE] Serving with Waitress Production Server (threads={threads})")
    print("=" * 76)

    try:
        from waitress import serve
        serve(app, host=host, port=port, threads=threads, url_scheme="http", channel_timeout=120)
    except ImportError:
        print("[!] Waitress not found. Falling back to Flask built-in server.")
        app.run(host=host, port=port, debug=config.FLASK_DEBUG, use_reloader=False)
