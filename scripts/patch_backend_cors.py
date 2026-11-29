with open("backend/app.py", "r", encoding="utf-8") as f:
    text = f.read()

# Add preflight handler before set_security_headers
preflight_code = """
@app.before_request
def handle_options_preflight():
    if request.method == "OPTIONS":
        resp = app.make_default_options_response()
        origin = request.headers.get("Origin")
        if origin:
            resp.headers["Access-Control-Allow-Origin"] = origin
            resp.headers["Access-Control-Allow-Credentials"] = "true"
            resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
            resp.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-Requested-With"
        return resp
"""

if "def handle_options_preflight():" not in text:
    target = '# ---------------- API Error Handlers & Security Headers ----------------\n@app.after_request'
    replacement = '# ---------------- API Error Handlers & Security Headers ----------------' + preflight_code + '\n@app.after_request'
    if target in text:
        text = text.replace(target, replacement, 1)
    else:
        text = text.replace(target.replace("\n", "\r\n"), replacement.replace("\n", "\r\n"), 1)

# Add CORS to set_security_headers
cors_addition = """    origin = request.headers.get("Origin")
    if origin:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-Requested-With"
"""

if 'response.headers["Access-Control-Allow-Origin"]' not in text:
    target_sec = 'response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(self)"'
    replacement_sec = target_sec + "\n" + cors_addition
    if target_sec in text:
        text = text.replace(target_sec, replacement_sec, 1)
    else:
        text = text.replace(target_sec, target_sec + "\r\n" + cors_addition.replace("\n", "\r\n"), 1)

# Update CSP connect-src
if "http://127.0.0.1:5000" not in text:
    text = text.replace(
        "\"connect-src 'self' https://api.razorpay.com",
        "\"connect-src 'self' http://127.0.0.1:5000 http://localhost:5000 https://api.razorpay.com"
    )

with open("backend/app.py", "w", encoding="utf-8") as f:
    f.write(text)

print("backend/app.py patched with CORS and connect-src successfully!")
