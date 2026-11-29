"""
Smart Agriculture - Application Root Entrypoint
================================================
Allows running 'python app.py' directly from the project root directory.
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# Import backend/app.py cleanly avoiding namespace shadowing
import importlib.util
_backend_app_path = os.path.join(BACKEND_DIR, "app.py")
_spec = importlib.util.spec_from_file_location("backend_app_module", _backend_app_path)
_backend_module = importlib.util.module_from_spec(_spec)
sys.modules["backend_app_module"] = _backend_module
_spec.loader.exec_module(_backend_module)

app = _backend_module.app
init_db = _backend_module.init_db
print_startup_banner = _backend_module.print_startup_banner
config = _backend_module.config

if __name__ == "__main__":
    init_db()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    print_startup_banner(host, port)
    app.run(host=host, port=port, debug=config.FLASK_DEBUG, threaded=True, use_reloader=os.environ.get("FLASK_USE_RELOADER", "true").lower() in ("true", "1", "yes"))
