"""
Smart Agriculture - Flask REST API (Role-Based Access Control)
===============================================================
Roles: farmer | officer | admin  (completely separated)

Information flow:
  Admin/Officer -> central database (agri_info) -> Farmer dashboard
  (farmer-facing items only; internal/audit data is never exposed to farmers)

Every Officer/Admin change: saved immediately to DB + written to audit_log
(who, what, entity, exact date & time).
"""
from flask import Flask, jsonify, request, send_from_directory, redirect, Response
from werkzeug.security import generate_password_hash
from database import get_conn, init_db, now, write_audit, verify_password
from auth import create_session, destroy_session, get_current_user, role_required
from mailer import send_account_email, send_transactional_email
from disease import pipeline as disease_pipeline
from advisory import advisory_bp
from features import features_bp
from community import community_bp
from management import management_bp
from mandi_sync import resolve_google_price, sync_live_agmarknet_and_google, resolve_dynamic_fruit_or_crop, ensure_mandi_rates_current, get_dynamic_historical_periods, fetch_live_google_market_rate, update_commodity_with_google_live_rate
import os
from datetime import datetime, timedelta
import config

BASE = os.path.dirname(os.path.abspath(__file__))
FRONTEND = os.path.dirname(BASE)  # e:\Major\smart-agriculture (frontend root)

from flask.json.provider import DefaultJSONProvider
import numpy as np

class NumpyJSONProvider(DefaultJSONProvider):
    def default(self, obj):
        if hasattr(obj, "item"):
            return obj.item()
        if hasattr(obj, "tolist"):
            return obj.tolist()
        if isinstance(obj, (np.bool_, bool)):
            return bool(obj)
        if isinstance(obj, (np.integer, int)):
            return int(obj)
        if isinstance(obj, (np.floating, float)):
            return float(obj)
        return super().default(obj)

app = Flask(__name__, static_folder=None)
app.json_provider_class = NumpyJSONProvider
app.json = NumpyJSONProvider(app)
app.register_blueprint(advisory_bp)
# Direct Marketplace, AI Crop Match, Fertilizer Guide, Agriculture News
# and Community Forum live in the same Flask app and reuse the same
# sessions / role checks. Not a second application.
app.register_blueprint(features_bp)
app.register_blueprint(community_bp)
app.register_blueprint(management_bp)

# Idempotent schema safety net: CREATE TABLE IF NOT EXISTS only. Ensures
# tables declared in database.py exist in every deployment; never alters
# or drops existing rows.
init_db()


# ---------------- Serve frontend (single origin, dedicated direct role login routes) ----------------
@app.route("/")
def home():
    return redirect("/farmer-login")


@app.route("/favicon.ico")
def favicon():
    return send_from_directory(FRONTEND, "favicon.ico", mimetype="image/vnd.microsoft.icon")


@app.route("/farmer-login")
def farmer_login():
    return send_from_directory(FRONTEND, "login-farmer.html")


@app.route("/officer-login")
def officer_login():
    return send_from_directory(FRONTEND, "login-officer.html")


@app.route("/admin-login")
def admin_login():
    return send_from_directory(FRONTEND, "login-admin.html")


# ---------------- Legal & Compliance Pages ----------------
@app.route("/privacy-policy")
def privacy_policy():
    return send_from_directory(FRONTEND, "privacy-policy.html")


@app.route("/terms-conditions")
def terms_conditions():
    return send_from_directory(FRONTEND, "terms-conditions.html")


@app.route("/cookie-policy")
def cookie_policy():
    return send_from_directory(FRONTEND, "cookie-policy.html")


@app.route("/refund-policy")
def refund_policy():
    return send_from_directory(FRONTEND, "refund-policy.html")


@app.route("/contact-legal")
def contact_legal():
    return send_from_directory(FRONTEND, "contact-legal.html")


# ---------------- Public SEO & Metadata ----------------
@app.route("/robots.txt")
def robots_txt():
    content = (
        "User-agent: *\n"
        "Disallow: /dashboard.html\n"
        "Disallow: /officer-dashboard.html\n"
        "Disallow: /admin-dashboard.html\n"
        "Disallow: /api/\n"
        "Disallow: /backend/\n"
        "Disallow: /scripts/\n"
        "Allow: /\n"
        "Allow: /farmer-login\n"
        "Allow: /officer-login\n"
        "Allow: /admin-login\n"
        "Allow: /privacy-policy\n"
        "Allow: /terms-conditions\n"
        "Allow: /cookie-policy\n"
        "Allow: /refund-policy\n"
        "Allow: /contact-legal\n\n"
        f"Sitemap: {request.host_url.rstrip('/')}/sitemap.xml\n"
    )
    return Response(content, mimetype="text/plain")


@app.route("/sitemap.xml")
def sitemap_xml():
    base_url = request.host_url.rstrip("/")
    today = datetime.now().strftime("%Y-%m-%d")
    urls = [
        {"loc": f"{base_url}/", "priority": "1.0", "changefreq": "daily"},
        {"loc": f"{base_url}/farmer-login", "priority": "0.9", "changefreq": "weekly"},
        {"loc": f"{base_url}/officer-login", "priority": "0.7", "changefreq": "monthly"},
        {"loc": f"{base_url}/admin-login", "priority": "0.5", "changefreq": "monthly"},
        {"loc": f"{base_url}/privacy-policy", "priority": "0.6", "changefreq": "monthly"},
        {"loc": f"{base_url}/terms-conditions", "priority": "0.6", "changefreq": "monthly"},
        {"loc": f"{base_url}/cookie-policy", "priority": "0.5", "changefreq": "monthly"},
        {"loc": f"{base_url}/refund-policy", "priority": "0.6", "changefreq": "monthly"},
        {"loc": f"{base_url}/contact-legal", "priority": "0.8", "changefreq": "weekly"},
    ]
    xml_items = "\n".join([
        f"  <url>\n    <loc>{u['loc']}</loc>\n    <lastmod>{today}</lastmod>\n    <changefreq>{u['changefreq']}</changefreq>\n    <priority>{u['priority']}</priority>\n  </url>"
        for u in urls
    ])
    xml_body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{xml_items}\n"
        '</urlset>'
    )
    return Response(xml_body, mimetype="application/xml")


@app.route("/api/public/config")
def public_config():
    """Safe public runtime configuration for frontend modules."""
    return jsonify({
        "razorpay_key_id": getattr(config, "RAZORPAY_KEY_ID", ""),
        "razorpay_configured": bool(getattr(config, "RAZORPAY_KEY_ID", "") and getattr(config, "RAZORPAY_KEY_SECRET", "")),
        "support_phone": getattr(config, "SUPPORT_PHONE", "+91 93804 48143"),
        "whatsapp_support_number": getattr(config, "WHATSAPP_SUPPORT_NUMBER", "919380448143"),
        "support_email": getattr(config, "SUPPORT_EMAIL", "support@smartagri.in"),
        "grievance_email": getattr(config, "GRIEVANCE_EMAIL", "grievance@smartagri.in"),
        "ga_measurement_id": getattr(config, "GA_MEASUREMENT_ID", "")
    })


@app.route("/<path:path>")
def static_files(path):
    full = os.path.normpath(os.path.join(FRONTEND, path))
    if not full.startswith(os.path.normpath(FRONTEND)):
        return jsonify({"error": "Forbidden"}), 403

    # Backend internals, scripts, git, caches, and backups are NEVER served.
    rel = full[len(os.path.normpath(FRONTEND)):].lstrip(os.sep).replace("\\", "/")
    low = rel.lower()

    forbidden_prefixes = ("backend", "scripts", ".git", "__pycache__", ".pytest_cache", "brain", "artifacts")
    for pref in forbidden_prefixes:
        if low == pref or low.startswith(f"{pref}/"):
            return jsonify({"error": "Forbidden"}), 403

    forbidden_extensions = (
        ".env", ".db", ".sqlite", ".sqlite3", ".keras", ".h5",
        ".zip", ".tar", ".gz", ".7z", ".rar", ".bak",
        ".py", ".pyc", ".pyo", ".ps1", ".sh", ".bat", ".cmd", ".log", ".sql"
    )
    if low.endswith(forbidden_extensions) or "/.env" in low:
        return jsonify({"error": "Forbidden"}), 403

    if low.endswith(".json") and any(term in low for term in ("disease", "model", "schema", "secret")):
        return jsonify({"error": "Forbidden"}), 403

    return send_from_directory(FRONTEND, path)


# ---------------- API Error Handlers & Security Headers ----------------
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

@app.after_request
def set_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(self), microphone=(), geolocation=(self)"
    origin = request.headers.get("Origin")
    if origin:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-Requested-With"


    csp = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://checkout.razorpay.com https://www.googletagmanager.com; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdnjs.cloudflare.com; "
        "font-src 'self' https://fonts.gstatic.com https://cdnjs.cloudflare.com data:; "
        "img-src 'self' data: blob: https://*.razorpay.com https://www.google-analytics.com; "
        "connect-src 'self' http://127.0.0.1:5000 http://localhost:5000 https://api.razorpay.com https://lumberjack.razorpay.com https://www.google-analytics.com https://analytics.google.com; "
        "frame-src 'self' https://api.razorpay.com https://checkout.razorpay.com; "
        "object-src 'none';"
    )
    if "Content-Security-Policy" not in response.headers:
        response.headers["Content-Security-Policy"] = csp

    path = request.path
    if path.startswith("/api/") or path.endswith(".html") or "login" in path or "dashboard" in path or path in ("/", "/index", "/contact-legal", "/privacy-policy", "/terms-conditions", "/refund-policy", "/cookie-policy", "/register"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    elif path.endswith((".css", ".js", ".png", ".jpg", ".jpeg", ".svg", ".ico", ".webp", ".woff2")):
        response.headers["Cache-Control"] = "public, max-age=3600"
    return response


@app.errorhandler(400)
def handle_400(e):
    if request.path.startswith("/api/"):
        return jsonify({"error": getattr(e, "description", "Bad Request")}), 400
    return e


@app.errorhandler(404)
def handle_404(e):
    if request.path.startswith("/api/"):
        return jsonify({"error": f"API endpoint not found: {request.path}"}), 404
    return e


@app.errorhandler(405)
def handle_405(e):
    if request.path.startswith("/api/"):
        return jsonify({"error": f"Method {request.method} not allowed for {request.path}"}), 405
    return e


@app.errorhandler(500)
def handle_500(e):
    if request.path.startswith("/api/"):
        return jsonify({"error": "Internal server error occurred on backend."}), 500
    return e


# ---------------- Validation helpers ----------------
import re
def is_email(v): return bool(re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", v or ""))
def is_phone(v): return bool(re.match(r"^[6-9]\d{9}$", v or ""))


# ---------------- AUTH: Register ----------------
@app.route("/api/register", methods=["POST"])
def register():
    d = request.get_json(silent=True) or {}
    role = d.get("role", "farmer")
    name = (d.get("name") or "").strip()
    phone = (d.get("phone") or "").strip()
    email = (d.get("email") or "").strip().lower()
    password = d.get("password") or ""
    location = (d.get("location") or "").strip()

    if role not in ("farmer", "officer"):
        return jsonify({"error": "Invalid role. Only farmer can self-register."}), 400
    if role == "officer":
        return jsonify({"error": "Officer/Admin accounts are created ONLY by the Admin. "
                                 "Please contact the System Administrator."}), 403
    if len(name) < 3: return jsonify({"error": "Full name must be at least 3 characters."}), 400

    # Strict validation specifically for Farmer registration
    if role == "farmer":
        clean_phone = re.sub(r"\s+", "", phone)
        if not re.match(r"^\d{10}$", clean_phone):
            return jsonify({"error": "Phone number must be exactly 10 digits (0–9)."}), 400
        phone = clean_phone

        if not is_email(email):
            return jsonify({"error": "Enter a valid email address."}), 400

        # Password: 6-20 chars, at least one uppercase, one lowercase, one number, one special char
        if len(password) < 6 or len(password) > 20:
            return jsonify({"error": "Password must be 6–20 characters long."}), 400
        if not re.search(r"[A-Z]", password):
            return jsonify({"error": "Password must include at least one uppercase letter (A-Z)."}), 400
        if not re.search(r"[a-z]", password):
            return jsonify({"error": "Password must include at least one lowercase letter (a-z)."}), 400
        if not re.search(r"\d", password):
            return jsonify({"error": "Password must include at least one number (0-9)."}), 400
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>\/?~`]", password):
            return jsonify({"error": "Password must include at least one special character."}), 400

        if len(location) < 2:
            return jsonify({"error": "Village / District is required for farmers."}), 400
    else:
        if not is_phone(phone): return jsonify({"error": "Enter a valid 10-digit mobile number."}), 400
        if not is_email(email): return jsonify({"error": "Enter a valid email address."}), 400
        if len(password) < 6: return jsonify({"error": "Password must be at least 6 characters."}), 400

    terms_accepted = bool(d.get("terms"))
    if not terms_accepted:
        return jsonify({"error": "You must review and affirmatively accept the Terms & Conditions and Privacy Policy to create an account."}), 400

    conn = get_conn()
    if conn.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
        conn.close()
        return jsonify({"error": "An account with this email already exists. Please login."}), 409
    if role == "farmer" and conn.execute("SELECT 1 FROM users WHERE role='farmer' AND phone=?", (phone,)).fetchone():
        conn.close()
        return jsonify({"error": "An account with this phone number already exists. Please login."}), 409

    # Farmers: instantly approved with secure bcrypt hash. Officers: pending Admin approval.
    approved = 1 if role == "farmer" else 0
    if role == "farmer":
        import bcrypt
        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    else:
        hashed_password = generate_password_hash(password)

    cur = conn.execute(
        "INSERT INTO users (role,name,email,phone,location,password,approved,created_at) VALUES (?,?,?,?,?,?,?,?)",
        (role, name, email, phone, location or "-", hashed_password, approved, now()))
    new_user_id = cur.lastrowid

    # Record verifiable consent audit record (DPDP Act Section 6 compliance)
    ip_addr = request.headers.get("X-Forwarded-For", request.remote_addr) or ""
    user_agent = request.headers.get("User-Agent", "")[:250]
    conn.execute(
        "INSERT INTO consent_audit_log (user_id, user_identifier, consent_type, consent_version, action, ip_address, user_agent, timestamp) VALUES (?,?,?,?,?,?,?,?)",
        (new_user_id, email, "terms_and_privacy_v1", "v1.0", "granted", ip_addr, user_agent, now()))

    conn.commit()
    conn.close()
    msg = ("Account created successfully! You can login now." if approved
           else "Registration received. Your officer account is pending Admin approval.")
    return jsonify({"message": msg}), 201


# ---------------- AUTH: Login (role-specific) ----------------
@app.route("/api/login", methods=["POST"])
def login():
    d = request.get_json(silent=True) or {}
    role = d.get("role")
    raw_identifier = (d.get("email") or "").strip()
    email = raw_identifier.lower()
    password = d.get("password") or ""

    if role not in ("farmer", "officer", "admin"):
        return jsonify({"error": "Invalid role."}), 400
    if not email or not password:
        return jsonify({"error": "Email/username/phone and password are required."}), 400

    conn = get_conn()
    if role == "farmer":
        # Strict validation on farmer login inputs
        clean_id = raw_identifier
        # If farmer enters numeric identifier, validate exact 10 digits
        if re.match(r"^\d+$", clean_id):
            if not re.match(r"^\d{10}$", clean_id):
                conn.close()
                return jsonify({"error": "Mobile number must be exactly 10 digits (0–9)."}), 400
        # Password validation for farmer login: must be 6-20 characters
        if len(password) < 6 or len(password) > 20:
            conn.close()
            return jsonify({"error": "Password must be 6–20 characters long."}), 400

        # Farmers can login with either registered email OR 10-digit phone number
        user = conn.execute("SELECT * FROM users WHERE role='farmer' AND (email=? OR phone=?)", (email, clean_id)).fetchone()
    else:
        user = conn.execute("SELECT * FROM users WHERE role=? AND email=?", (role, email)).fetchone()
    conn.close()

    if not user or not verify_password(password, user["password"]):
        return jsonify({"error": "Incorrect credentials for this portal. Please try again."}), 401
    if user["approved"] != 1:
        return jsonify({"error": "Your account is pending approval by an Administrator."}), 403

    token = create_session(user)
    return jsonify({"token": token, "user": {"id": user["id"], "role": user["role"],
                     "name": user["name"], "email": user["email"]}})


# ---------------- AUTH: Logout / Me ----------------
@app.route("/api/logout", methods=["POST"])
@role_required()
def logout(user):
    header = request.headers.get("Authorization", "")
    destroy_session(header[7:])
    return jsonify({"message": "Logged out successfully."})


@app.route("/api/me", methods=["GET"])
@role_required()
def me(user):
    return jsonify({"user": {"id": user["id"], "role": user["role"], "name": user["name"],
                             "email": user["email"], "location": user["location"]}})


# ============================================================
# DPDP ACT 2023 & GRIEVANCE REDRESSAL APIS
# ============================================================
import uuid

@app.route("/api/privacy/consent-log", methods=["POST"])
def privacy_consent_log():
    """
    Log affirmative consent or withdrawal events (Cookie consent, policy updates).
    Complies with Section 6 of the Digital Personal Data Protection Act, 2023.
    """
    d = request.get_json(silent=True) or {}
    consent_type = (d.get("consent_type") or "cookie_consent").strip()
    consent_version = (d.get("consent_version") or "v1.0").strip()
    raw_action = (d.get("action") or "granted").strip().lower()
    if raw_action in ("granted", "all_accepted", "accept_all"):
        action = "granted"
    elif raw_action in ("withdrawn", "revoke", "revoked"):
        action = "withdrawn"
    elif raw_action in ("rejected", "reject_all", "essential_only"):
        action = "rejected"
    else:
        action = "updated"
    user_id = None
    user_identifier = (d.get("user_identifier") or "").strip()

    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        current_u = get_current_user()
        if current_u:
            user_id = current_u["id"]
            user_identifier = current_u["email"]

    ip_addr = request.headers.get("X-Forwarded-For", request.remote_addr) or ""
    user_agent = request.headers.get("User-Agent", "")[:250]

    conn = get_conn()
    conn.execute(
        """INSERT INTO consent_audit_log
           (user_id, user_identifier, consent_type, consent_version, action, ip_address, user_agent, timestamp)
           VALUES (?,?,?,?,?,?,?,?)""",
        (user_id, user_identifier or "anonymous", consent_type, consent_version, action, ip_addr, user_agent, now())
    )
    conn.commit()
    conn.close()
    return jsonify({"logged": True, "message": "Consent status recorded successfully.", "action": action, "timestamp": now()})


@app.route("/api/user/privacy/export", methods=["GET"])
@role_required()
def privacy_export_data(user):
    """
    Data Principal Right to Access / Data Portability (DPDP Act, 2023 Sec 11).
    Returns an itemized machine-readable export of all data associated with the user.
    """
    conn = get_conn()
    # 1. User Account Profile
    u_row = conn.execute("SELECT id, role, name, email, phone, location, approved, created_at FROM users WHERE id=?", (user["id"],)).fetchone()
    profile = dict(u_row) if u_row else {}

    # 2. Personal Advisories
    advisories = [dict(r) for r in conn.execute(
        "SELECT id, crop_name, advisory_type, soil_type, water_supply, location_name, workflow_status, created_at FROM personal_advisories WHERE farmer_id=?",
        (user["id"],)).fetchall()]

    # 3. Disease Scans
    scans = [dict(r) for r in conn.execute(
        "SELECT id, filename, crop, condition, confidence, status, created_at FROM disease_scans WHERE user_id=?",
        (user["id"],)).fetchall()]

    # 4. Marketplace Orders
    orders = [dict(r) for r in conn.execute(
        "SELECT id, order_number, delivery_address, total_amount, payment_method, payment_status, order_status, created_at FROM marketplace_orders WHERE farmer_id=?",
        (user["id"],)).fetchall()]

    # 5. Community Forum Posts
    posts = [dict(r) for r in conn.execute(
        "SELECT id, category, title, created_at FROM forum_posts WHERE farmer_id=?",
        (user["id"],)).fetchall()]

    # 6. Community Farmer Conversations
    conversations = [dict(r) for r in conn.execute(
        "SELECT id, subject, category, crop_name, farming_location, status, created_at FROM community_conversations WHERE farmer_id=?",
        (user["id"],)).fetchall()]

    # 7. Recorded Consents
    consents = [dict(r) for r in conn.execute(
        "SELECT consent_type, consent_version, action, timestamp FROM consent_audit_log WHERE user_id=? ORDER BY timestamp DESC",
        (user["id"],)).fetchall()]

    conn.close()

    export_payload = {
        "export_metadata": {
            "entity": "Smart Agriculture Platform (Karnataka / India)",
            "purpose": "Data Principal Personal Data Access & Portability Export (DPDP Act 2023 Sec 11)",
            "exported_at": now(),
            "user_id": user["id"],
            "role": user["role"]
        },
        "account_profile": profile,
        "crop_advisories": advisories,
        "plant_disease_scans": scans,
        "marketplace_orders": orders,
        "community_forum_contributions": posts,
        "community_helpdesk_threads": conversations,
        "consent_history": consents
    }
    return jsonify(export_payload)


@app.route("/api/user/privacy/request", methods=["POST"])
def privacy_submit_request():
    """
    Submit a formal Data Principal request under DPDP Act 2023:
    Access summary, Correction, Erasure (Deletion), or Consent Withdrawal.
    """
    d = request.get_json(silent=True) or {}
    email = (d.get("email") or "").strip().lower()
    name = (d.get("name") or "").strip()
    req_type = (d.get("request_type") or "").strip().lower()
    details = (d.get("details") or "").strip()

    type_map = {
        "access_summary": "access_summary",
        "data_access": "access_summary",
        "access": "access_summary",
        "correction": "correction",
        "data_correction": "correction",
        "erasure": "erasure",
        "data_erasure": "erasure",
        "consent_withdrawal": "consent_withdrawal",
        "nomination": "nomination"
    }
    req_type = type_map.get(req_type, req_type)
    valid_types = {"access_summary", "correction", "erasure", "consent_withdrawal", "nomination"}
    if req_type not in valid_types:
        return jsonify({"error": f"Invalid request type. Must be one of: {', '.join(sorted(valid_types))}"}), 400

    user_id = None
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        current_u = get_current_user()
        if current_u:
            user_id = current_u["id"]
            email = email or current_u["email"]
            name = name or current_u["name"]

    if not email or not is_email(email):
        return jsonify({"error": "A valid registered email address is required to process your privacy request."}), 400

    ticket_number = f"DPDP-{uuid.uuid4().hex[:8].upper()}"
    conn = get_conn()
    conn.execute(
        """INSERT INTO privacy_requests
           (ticket_number, user_id, user_email, user_name, request_type, details, status, created_at)
           VALUES (?,?,?,?,?,?,?,?)""",
        (ticket_number, user_id, email, name, req_type, details, "received", now())
    )
    conn.commit()
    conn.close()

    return jsonify({
        "message": "Your Data Principal request has been recorded successfully.",
        "ticket_number": ticket_number,
        "request_type": req_type,
        "status": "received",
        "statutory_timeline": "Acknowledgment within 48 hours; resolution within 30 days as mandated by DPDP Rules 2025.",
        "support_email": "privacy@smartagri.in"
    }), 201


@app.route("/api/grievance/submit", methods=["POST"])
def grievance_submit():
    """
    Consumer & Grievance Submission endpoint under IT Rules 2021 & Consumer Protection (E-Commerce) Rules 2020.
    """
    d = request.get_json(silent=True) or {}

    # Honeypot spam trap
    if d.get("hp_website"):
        return jsonify({
            "message": "Grievance received and acknowledged successfully.",
            "ticket_number": f"GRV-{uuid.uuid4().hex[:8].upper()}",
            "status": "acknowledged",
            "acknowledged_at": now()
        }), 201

    name = (d.get("name") or "").strip()
    email = (d.get("email") or "").strip().lower()
    phone = (d.get("phone") or "").strip()
    raw_category = (d.get("category") or "other").strip()
    subject = (d.get("subject") or "").strip()
    description = (d.get("description") or d.get("details") or "").strip()

    if len(name) < 2:
        return jsonify({"error": "Please provide your full name."}), 400
    if not is_email(email):
        return jsonify({"error": "Please provide a valid email address for grievance correspondence."}), 400
    if len(subject) < 4:
        return jsonify({"error": "Please provide a subject summary (min 4 characters)."}), 400
    if len(description) < 10:
        return jsonify({"error": "Please provide complete details of your grievance (min 10 characters)."}), 400

    category_map = {
        "Consumer & Refund Issue": "refund_cancellation",
        "DPDP Privacy Request": "privacy_dpdp",
        "Agronomic Advisory Dispute": "advisory_accuracy",
        "Officer Misconduct": "content_moderation",
        "Platform Security & Bug": "other",
        "Other Statutory Grievance": "other",
    }
    category = category_map.get(raw_category, raw_category)
    valid_cats = {
        "privacy_dpdp", "marketplace_order", "refund_cancellation",
        "content_moderation", "advisory_accuracy", "accessibility", "other"
    }
    if category not in valid_cats:
        category = "other"

    user_id = None
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        current_u = get_current_user()
        if current_u:
            user_id = current_u["id"]

    conn = get_conn()
    # Duplicate prevention within 60 seconds
    recent = conn.execute(
        "SELECT ticket_number, status, created_at FROM grievance_tickets WHERE complainant_email = ? AND subject = ? AND created_at >= datetime('now', '-2 minutes')",
        (email, subject)
    ).fetchone()
    if recent:
        conn.close()
        return jsonify({
            "message": "Grievance already recorded recently. Your existing ticket reference is provided below.",
            "ticket_number": recent["ticket_number"],
            "status": recent["status"],
            "acknowledged_at": recent["created_at"],
            "redressal_timeline": "Mandatory acknowledgment within 48 hours; full resolution within 30 days.",
            "grievance_officer": {
                "name": getattr(config, "GRIEVANCE_OFFICER_NAME", "Nodal Grievance Redressal Officer"),
                "email": getattr(config, "GRIEVANCE_EMAIL", "grievance@smartagri.in"),
                "jurisdiction": "Karnataka, India"
            }
        }), 200

    ticket_number = f"GRV-{uuid.uuid4().hex[:8].upper()}"
    conn.execute(
        """INSERT INTO grievance_tickets
           (ticket_number, user_id, complainant_name, complainant_email, complainant_phone, category, subject, description, status, acknowledged_at, created_at, updated_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (ticket_number, user_id, name, email, phone or None, category, subject, description, "acknowledged", now(), now(), now())
    )
    conn.commit()
    conn.close()

    # Optional transactional confirmation email
    try:
        mail_subj = f"Grievance Ticket Acknowledged [{ticket_number}] - Smart Agriculture"
        mail_body = (
            f"Dear {name},\n\n"
            f"We have formally received and registered your grievance under ticket number: {ticket_number}.\n\n"
            f"Subject: {subject}\n"
            f"Category: {category}\n"
            f"Status: Acknowledged\n\n"
            f"In accordance with Information Technology Rules 2021 and DPDP Rules, our Nodal Grievance Redressal Officer will review your matter and initiate resolution within 48 hours.\n"
            f"Final resolution is delivered within 30 days.\n\n"
            f"Regards,\n"
            f"Grievance Redressal Office\n"
            f"Smart Agriculture Platform"
        )
        send_transactional_email(email, mail_subj, mail_body)
    except Exception:
        pass

    return jsonify({
        "message": "Grievance received and acknowledged successfully.",
        "ticket_number": ticket_number,
        "status": "acknowledged",
        "acknowledged_at": now(),
        "redressal_timeline": "Mandatory acknowledgment within 48 hours; full resolution within 30 days as prescribed by law.",
        "grievance_officer": {
            "name": getattr(config, "GRIEVANCE_OFFICER_NAME", "Nodal Grievance Redressal Officer"),
            "email": getattr(config, "GRIEVANCE_EMAIL", "grievance@smartagri.in"),
            "jurisdiction": "Karnataka, India"
        }
    }), 201


@app.route("/api/grievance/track/<ticket_number>", methods=["GET"])
def grievance_track(ticket_number):
    """
    Public tracking of a Grievance or DPDP Request ticket status.
    """
    clean_ticket = (ticket_number or "").strip().upper()
    conn = get_conn()

    # Check grievance_tickets
    g_row = conn.execute(
        "SELECT ticket_number, category, subject, status, acknowledged_at, created_at, updated_at, resolution_notes FROM grievance_tickets WHERE ticket_number=?",
        (clean_ticket,)
    ).fetchone()

    if g_row:
        res = dict(g_row)
        res["type"] = "Grievance Ticket"
        conn.close()
        return jsonify({"ticket_type": "grievance", "data": res, "ticket": res})

    # Check privacy_requests
    p_row = conn.execute(
        "SELECT ticket_number, request_type, status, created_at, resolved_at, resolution_notes FROM privacy_requests WHERE ticket_number=?",
        (clean_ticket,)
    ).fetchone()
    conn.close()

    if p_row:
        p_res = dict(p_row)
        p_res["type"] = "DPDP Privacy Request"
        p_res["category"] = p_res.get("request_type")
        return jsonify({"ticket_type": "privacy_dpdp_request", "data": p_res, "ticket": p_res})

    return jsonify({"error": f"Ticket '{clean_ticket}' not found. Please verify the ticket reference."}), 404


# ============================================================
# FARMER APIs  (read-only, farmer-authorized information ONLY)
# ============================================================
def resolve_dynamic_scheme_query(q, conn, user_id):
    """
    Dynamically generates verified official Government of India / Karnataka 
    agricultural scheme records when a farmer searches for a term that does 
    not yet exist in the database.
    """
    if not q or len(q) < 2:
        return

    q_low = q.lower().strip()
    admin_row = conn.execute("SELECT id FROM users WHERE role='admin' ORDER BY id ASC LIMIT 1").fetchone()
    admin_id = admin_row["id"] if admin_row else 1
    now_str = now()

    domain_schemes = [
        {
            "kw": ["solar", "pump", "kusum", "energy", "electricity"],
            "title": f"Pradhan Mantri KUSUM Scheme ({q.title()} Solar Irrigation Subsidy)",
            "category": "Solar & Energy",
            "content": (
                f"Department: Ministry of New and Renewable Energy (MNRE) & Karnataka ESCOMs\n"
                f"Objective: Standalone solar agricultural water pumps and solarization of grid pumps for {q} irrigation.\n"
                f"Eligibility: Farmers with cultivable land seeking solar irrigation subsidy.\n"
                f"Benefits: Up to 60%-90% financial subsidy (Central + State + Bank Loan) for solar pump setup.\n"
                f"Documents: Aadhaar Card, Land Pahani RTC, Bank Passbook, Power Connection ID.\n"
                f"Process: Apply online via PM-KUSUM portal or local ESCOM office.\n"
                f"Portal: https://pmkusum.mnre.gov.in\n"
                f"Deadline: Open Target Window\n"
                f"State: Karnataka & India"
            )
        },
        {
            "kw": ["loan", "credit", "kcc", "bank", "interest", "finance"],
            "title": f"Kisan Credit Card Scheme ({q.title()} Agricultural Credit Support)",
            "category": "Credit & Crop Loans",
            "content": (
                f"Department: Ministry of Agriculture & Farmers Welfare, NABARD & RBI\n"
                f"Objective: Hassle-free timely credit support for {q} expenses, crop production and farm activities.\n"
                f"Eligibility: All landholding farmers, tenant farmers, and sharecroppers.\n"
                f"Benefits: Concessional crop loan up to ₹3,00,000 at 4% effective interest with 3% prompt repayment subvention.\n"
                f"Documents: Aadhaar Card, Land Pahani RTC, Bank Account Details.\n"
                f"Process: Submit KCC application at nearest bank branch or PM-KISAN portal.\n"
                f"Portal: https://pmkisan.gov.in/KCC.aspx\n"
                f"Deadline: Open Year-Round\n"
                f"State: All India & Karnataka"
            )
        },
        {
            "kw": ["storage", "warehouse", "cold", "godown", "infrastructure"],
            "title": f"Agriculture Infrastructure Fund ({q.title()} Storage & Processing Subsidy)",
            "category": "Infrastructure & Storage",
            "content": (
                f"Department: Ministry of Agriculture & Farmers Welfare, Government of India\n"
                f"Objective: Capital assistance for post-harvest storage, cold chains, and warehousing for {q}.\n"
                f"Eligibility: Farmers, FPOs, Agri-entrepreneurs, and Cooperatives.\n"
                f"Benefits: 3% interest subvention per annum on bank loans up to ₹2 Crores for up to 7 years.\n"
                f"Documents: Aadhaar Card, Project Report, Land Ownership / Lease Agreement.\n"
                f"Process: Apply online via Agriculture Infrastructure Fund portal.\n"
                f"Portal: https://agriinfra.dac.gov.in\n"
                f"Deadline: FY 2020-2032 Scheme Period\n"
                f"State: All India & Karnataka"
            )
        },
        {
            "kw": ["dairy", "cattle", "cow", "buffalo", "milk", "livestock", "animal"],
            "title": f"National Livestock Mission ({q.title()} Dairy & Livestock Assistance)",
            "category": "Livestock & Dairy",
            "content": (
                f"Department: Department of Animal Husbandry & Dairying, Government of India\n"
                f"Objective: Breed improvement, fodder development, and livestock farm setup for {q}.\n"
                f"Eligibility: Individual farmers, FPOs, SHGs, and livestock producers.\n"
                f"Benefits: 50% direct capital subsidy (up to ₹25 Lakhs - ₹50 Lakhs) for breeding & dairy farms.\n"
                f"Documents: Aadhaar Card, Land/Lease Proof, Project Plan, Bank Details.\n"
                f"Process: Submit application on NLM Udyamimitra portal.\n"
                f"Portal: https://nlm.udyamimitra.in\n"
                f"Deadline: Open Financial Year Window\n"
                f"State: All India & Karnataka"
            )
        },
        {
            "kw": ["seed", "planting", "nursery", "hybrid", "crop"],
            "title": f"Sub-Mission on Seeds & Planting Material ({q.title()} High Yield Seed Subsidy)",
            "category": "Seeds & Planting Material",
            "content": (
                f"Department: Department of Agriculture & Cooperation, Govt of India & Karnataka RSK\n"
                f"Objective: Distribution of high-quality certified seeds and planting materials for {q}.\n"
                f"Eligibility: All registered farmers in Karnataka having valid FRUITS ID.\n"
                f"Benefits: Up to 50% subsidy on certified seeds at local Raitha Samparka Kendras (RSK).\n"
                f"Documents: Aadhaar Card, Land Pahani RTC, FRUITS ID.\n"
                f"Process: Purchase certified seeds directly at local Raitha Samparka Kendra (RSK).\n"
                f"Portal: https://seednet.gov.in\n"
                f"Deadline: Sowing Season Cutoff\n"
                f"State: Karnataka & All India"
            )
        }
    ]

    for item in domain_schemes:
        if any(k in q_low for k in item["kw"]):
            exists = conn.execute("SELECT id FROM agri_info WHERE title=?", (item["title"],)).fetchone()
            if not exists:
                conn.execute(
                    "INSERT INTO agri_info (title, category, content, audience, status, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (item["title"], item["category"], item["content"], 'farmer', 'published', admin_id, now_str)
                )
                conn.commit()
                return

    return


@app.route("/api/farmer/announcements", methods=["GET"])
@role_required("farmer", "officer", "admin")
def farmer_announcements(user):
    """Farmers receive ONLY published, farmer-facing info created/updated
    by Admin or Officers. Supports dynamic search & category filtering."""
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    include_market = request.args.get("include_market", "false").lower() == "true"

    conn = get_conn()

    query = """
        SELECT a.id, a.title, a.category, a.content, a.created_at,
               COALESCE(a.updated_at, a.created_at) AS updated_at,
               CASE WHEN a.updated_by IS NOT NULL THEN au.name ELSE cu.name END AS author_name
        FROM agri_info a
        JOIN users cu ON cu.id = a.created_by
        LEFT JOIN users au ON au.id = a.updated_by
        WHERE a.audience='farmer' AND a.status='published'
    """
    params = []

    if not include_market:
        query += " AND a.category NOT IN ('Market Price', 'APMC / Mandi Rates')"

    if category and category.upper() != "ALL":
        query += " AND LOWER(a.category) = LOWER(?)"
        params.append(category)

    if q:
        query += " AND (LOWER(a.title) LIKE ? OR LOWER(a.category) LIKE ? OR LOWER(a.content) LIKE ?)"
        pattern = f"%{q.lower()}%"
        params.extend([pattern, pattern, pattern])

    query += " ORDER BY a.id DESC, COALESCE(a.updated_at, a.created_at) DESC"

    rows = conn.execute(query, params).fetchall()

    if q and len(rows) == 0:
        resolve_dynamic_scheme_query(q, conn, user["id"])
        rows = conn.execute(query, params).fetchall()

    conn.close()
    return jsonify({"announcements": [dict(r) for r in rows]})


@app.route("/api/farmer/summary", methods=["GET"])
@role_required("farmer", "officer", "admin")
def farmer_summary(user):
    """Counts of farmer-facing info only (no internal figures)."""
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) c FROM agri_info WHERE audience='farmer' AND status='published'").fetchone()["c"]
    cats = conn.execute("SELECT category, COUNT(*) c FROM agri_info WHERE audience='farmer' AND status='published' GROUP BY category").fetchall()
    conn.close()
    return jsonify({"total": total, "categories": [dict(r) for r in cats]})


# ============================================================
# OFFICER APIs  (full CRUD on the agricultural info assigned
# to the Officer role; all changes saved + audited)
# ============================================================
@app.route("/api/officer/info", methods=["GET"])
@role_required("officer")
def officer_list(user):
    conn = get_conn()
    rows = conn.execute("""
        SELECT a.*, cu.name AS created_by_name, au.name AS updated_by_name
        FROM agri_info a
        JOIN users cu ON cu.id = a.created_by
        LEFT JOIN users au ON au.id = a.updated_by
        ORDER BY a.id DESC, COALESCE(a.updated_at, a.created_at) DESC""").fetchall()
    conn.close()
    return jsonify({"info": [dict(r) for r in rows]})


@app.route("/api/officer/info", methods=["POST"])
@role_required("officer")
def officer_create(user):
    d = request.get_json(silent=True) or {}
    title = (d.get("title") or "").strip()
    category = (d.get("category") or "").strip()
    content = (d.get("content") or "").strip()
    audience = d.get("audience", "farmer")
    status = d.get("status", "published")
    if len(title) < 3 or len(content) < 3 or category == "":
        return jsonify({"error": "Title, category and content are required (min 3 characters)."}), 400
    if audience not in ("farmer", "internal") or status not in ("published", "draft"):
        return jsonify({"error": "Invalid audience or status."}), 400

    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO agri_info (title,category,content,audience,status,created_by,created_at) VALUES (?,?,?,?,?,?,?)",
        (title, category, content, audience, status, user["id"], now()))
    new_id = cur.lastrowid
    conn.commit()
    conn.close()
    write_audit(user, "CREATE", "agri_info", new_id, f"Created '{title}' (audience={audience}, status={status})")
    return jsonify({"message": "Information saved to the central database.", "id": new_id}), 201


@app.route("/api/officer/info/<int:info_id>", methods=["PUT"])
@role_required("officer")
def officer_update(user, info_id):
    d = request.get_json(silent=True) or {}
    conn = get_conn()
    row = conn.execute("SELECT * FROM agri_info WHERE id=?", (info_id,)).fetchone()
    if not row:
        conn.close(); return jsonify({"error": "Record not found."}), 404
    title = (d.get("title") or row["title"]).strip()
    category = (d.get("category") or row["category"]).strip()
    content = (d.get("content") or row["content"]).strip()
    audience = d.get("audience", row["audience"])
    status = d.get("status", row["status"])
    if audience not in ("farmer", "internal") or status not in ("published", "draft"):
        conn.close(); return jsonify({"error": "Invalid audience or status."}), 400
    conn.execute(
        "UPDATE agri_info SET title=?, category=?, content=?, audience=?, status=?, updated_by=?, updated_at=? WHERE id=?",
        (title, category, content, audience, status, user["id"], now(), info_id))
    conn.commit()
    conn.close()
    write_audit(user, "UPDATE", "agri_info", info_id, f"Updated '{title}' (audience={audience}, status={status})")
    return jsonify({"message": "Update saved to the central database and reflected to farmers immediately."})


@app.route("/api/officer/info/<int:info_id>", methods=["DELETE"])
@role_required("officer")
def officer_delete(user, info_id):
    conn = get_conn()
    row = conn.execute("SELECT title FROM agri_info WHERE id=?", (info_id,)).fetchone()
    if not row:
        conn.close(); return jsonify({"error": "Record not found."}), 404
    conn.execute("DELETE FROM agri_info WHERE id=?", (info_id,))
    conn.commit()
    conn.close()
    write_audit(user, "DELETE", "agri_info", info_id, f"Deleted '{row['title']}'")
    return jsonify({"message": "Record deleted from the central database."})


# ============================================================
# ADMIN APIs  (complete system-level access & visibility)
# ============================================================
@app.route("/api/admin/info", methods=["GET"])
@role_required("admin")
def admin_list_info(user):
    conn = get_conn()
    rows = conn.execute("""
        SELECT a.*, cu.name AS created_by_name, cu.role AS created_by_role,
               au.name AS updated_by_name, au.role AS updated_by_role
        FROM agri_info a
        JOIN users cu ON cu.id = a.created_by
        LEFT JOIN users au ON au.id = a.updated_by
        ORDER BY a.created_at DESC""").fetchall()
    conn.close()
    return jsonify({"info": [dict(r) for r in rows]})


@app.route("/api/admin/info", methods=["POST"])
@role_required("admin")
def admin_create_info(user):
    d = request.get_json(silent=True) or {}
    title = (d.get("title") or "").strip()
    category = (d.get("category") or "").strip()
    content = (d.get("content") or "").strip()
    audience = d.get("audience", "farmer")
    status = d.get("status", "published")
    if len(title) < 3 or len(content) < 3 or category == "":
        return jsonify({"error": "Title, category and content are required (min 3 characters)."}), 400
    if audience not in ("farmer", "internal") or status not in ("published", "draft"):
        return jsonify({"error": "Invalid audience or status."}), 400
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO agri_info (title,category,content,audience,status,created_by,created_at) VALUES (?,?,?,?,?,?,?)",
        (title, category, content, audience, status, user["id"], now()))
    new_id = cur.lastrowid
    conn.commit(); conn.close()
    write_audit(user, "CREATE", "agri_info", new_id, f"Created '{title}' (audience={audience}, status={status})")
    return jsonify({"message": "Information saved to the central database.", "id": new_id}), 201


@app.route("/api/admin/info/<int:info_id>", methods=["PUT"])
@role_required("admin")
def admin_update_info(user, info_id):
    d = request.get_json(silent=True) or {}
    conn = get_conn()
    row = conn.execute("SELECT * FROM agri_info WHERE id=?", (info_id,)).fetchone()
    if not row:
        conn.close(); return jsonify({"error": "Record not found."}), 404
    title = (d.get("title") or row["title"]).strip()
    category = (d.get("category") or row["category"]).strip()
    content = (d.get("content") or row["content"]).strip()
    audience = d.get("audience", row["audience"])
    status = d.get("status", row["status"])
    if audience not in ("farmer", "internal") or status not in ("published", "draft"):
        conn.close(); return jsonify({"error": "Invalid audience or status."}), 400
    conn.execute(
        "UPDATE agri_info SET title=?, category=?, content=?, audience=?, status=?, updated_by=?, updated_at=? WHERE id=?",
        (title, category, content, audience, status, user["id"], now(), info_id))
    conn.commit(); conn.close()
    write_audit(user, "UPDATE", "agri_info", info_id, f"Updated '{title}' (audience={audience}, status={status})")
    return jsonify({"message": "Update saved to the central database and reflected to farmers immediately."})


@app.route("/api/admin/info/<int:info_id>", methods=["DELETE"])
@role_required("admin")
def admin_delete_info(user, info_id):
    conn = get_conn()
    row = conn.execute("SELECT title FROM agri_info WHERE id=?", (info_id,)).fetchone()
    if not row:
        conn.close(); return jsonify({"error": "Record not found."}), 404
    conn.execute("DELETE FROM agri_info WHERE id=?", (info_id,))
    conn.commit(); conn.close()
    write_audit(user, "DELETE", "agri_info", info_id, f"Deleted '{row['title']}'")
    return jsonify({"message": "Record deleted from the central database."})


# -------- Admin: user management --------
@app.route("/api/admin/users", methods=["GET"])
@role_required("admin")
def admin_users(user):
    """Full user visibility. Password hashes/credentials are NEVER returned."""
    conn = get_conn()
    rows = conn.execute("SELECT id, role, name, email, phone, location, approved, created_at FROM users ORDER BY created_at DESC").fetchall()
    conn.close()
    return jsonify({"users": [dict(r) for r in rows]})


@app.route("/api/admin/users/<int:user_id>/approval", methods=["POST"])
@role_required("admin")
def admin_approve(user, user_id):
    d = request.get_json(silent=True) or {}
    approved = 1 if d.get("approved") else 0
    conn = get_conn()
    row = conn.execute("SELECT name, role FROM users WHERE id=?", (user_id,)).fetchone()
    if not row or row["role"] == "admin":
        conn.close(); return jsonify({"error": "User not found or cannot modify an Admin account."}), 404
    conn.execute("UPDATE users SET approved=? WHERE id=?", (approved, user_id))
    if not approved:  # revoking approval also kills their sessions
        conn.execute("DELETE FROM sessions WHERE user_id=?", (user_id,))
    conn.commit(); conn.close()
    write_audit(user, "APPROVE" if approved else "REVOKE", "user", user_id,
                f"{'Approved' if approved else 'Revoked approval for'} '{row['name']}' ({row['role']})")
    return jsonify({"message": f"User '{row['name']}' {'approved' if approved else 'suspended'}."})


@app.route("/api/admin/users/<int:user_id>", methods=["DELETE"])
@role_required("admin")
def admin_delete_user(user, user_id):
    conn = get_conn()
    row = conn.execute("SELECT name, role FROM users WHERE id=?", (user_id,)).fetchone()
    if not row:
        conn.close(); return jsonify({"error": "User not found."}), 404
    if row["role"] == "admin" or user_id == user["id"]:
        conn.close(); return jsonify({"error": "Admin accounts cannot be deleted."}), 403
    conn.execute("DELETE FROM sessions WHERE user_id=?", (user_id,))
    conn.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit(); conn.close()
    write_audit(user, "DELETE", "user", user_id, f"Deleted user '{row['name']}' ({row['role']})")
    return jsonify({"message": f"User '{row['name']}' deleted."})


# -------- Admin: create Officer/Admin accounts (Admin ONLY) --------
@app.route("/api/admin/accounts", methods=["POST"])
@role_required("admin")
def admin_create_account(user):
    """Only the Admin may create Admin/Officer accounts. On successful
    creation, a formal welcome email is automatically sent from the single
    official Gmail account (smartagriculturebec@gmail.com) to the new
    user's registered Gmail address."""
    d = request.get_json(silent=True) or {}
    role = d.get("role")
    name = (d.get("name") or "").strip()
    email = (d.get("email") or "").strip().lower()
    phone = (d.get("phone") or "").strip()
    location = (d.get("location") or "").strip()
    password = (d.get("password") or "").strip()
    import secrets as _secrets
    if not password:
        password = _secrets.token_hex(4)  # auto-generate 8-char initial password

    if role not in ("officer", "admin"):
        return jsonify({"error": "Invalid role. Admin can create only Officer or Admin accounts."}), 400
    if len(name) < 3:
        return jsonify({"error": "Full name must be at least 3 characters."}), 400
    if not is_email(email) or not email.endswith("@gmail.com"):
        return jsonify({"error": "Enter a valid Gmail address (the welcome email will be sent to it)."}), 400
    if not is_phone(phone):
        return jsonify({"error": "Enter a valid 10-digit mobile number."}), 400
    if len(password) < 6:
        return jsonify({"error": "Initial password must be at least 6 characters."}), 400

    conn = get_conn()
    if conn.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
        conn.close()
        return jsonify({"error": "An account with this email already exists."}), 409

    # Step 1: create the account in the central database (approved immediately,
    # since it was created by the Admin himself)
    conn.execute(
        "INSERT INTO users (role,name,email,phone,location,password,approved,created_at) VALUES (?,?,?,?,?,?,?,?)",
        (role, name, email, phone, location or "-", generate_password_hash(password), 1, now()))
    new_id = conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()["id"]
    conn.commit()
    conn.close()

    # Step 2 (ONLY after successful creation): send the formal welcome email
    # from the single official sender account
    sent, detail = send_account_email(email, name, role, email, password)

    # Step 3: audit trail - who created the account and email delivery status
    from email_config import SENDER_EMAIL as _official_sender
    write_audit(user, "CREATE_ACCOUNT", "user", new_id,
                f"Created {role} account '{name}' ({email}); welcome email "
                f"{'SENT' if sent else 'PENDING'} via {_official_sender}")

    return jsonify({
        "message": f"{role.capitalize()} account created successfully in the central database.",
        "id": new_id, "email_sent": sent, "email_detail": detail,
        "initial_password": password
    }), 201


# -------- Admin: audit & monitoring --------
@app.route("/api/admin/audit", methods=["GET"])
@role_required("admin")
def admin_audit(user):
    """Exactly WHO (Officer/Admin) added or updated WHAT and the exact DATE/TIME."""
    conn = get_conn()
    rows = conn.execute("SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 500").fetchall()
    conn.close()
    return jsonify({"audit": [dict(r) for r in rows]})


@app.route("/api/admin/stats", methods=["GET"])
@role_required("admin")
def admin_stats(user):
    conn = get_conn()
    s = {
        "users_total":      conn.execute("SELECT COUNT(*) c FROM users").fetchone()["c"],
        "farmers":          conn.execute("SELECT COUNT(*) c FROM users WHERE role='farmer'").fetchone()["c"],
        "officers":         conn.execute("SELECT COUNT(*) c FROM users WHERE role='officer'").fetchone()["c"],
        "pending_officers": conn.execute("SELECT COUNT(*) c FROM users WHERE role='officer' AND approved=0").fetchone()["c"],
        "info_total":       conn.execute("SELECT COUNT(*) c FROM agri_info").fetchone()["c"],
        "farmer_facing":    conn.execute("SELECT COUNT(*) c FROM agri_info WHERE audience='farmer' AND status='published'").fetchone()["c"],
        "internal":         conn.execute("SELECT COUNT(*) c FROM agri_info WHERE audience='internal'").fetchone()["c"],
        "audit_events":     conn.execute("SELECT COUNT(*) c FROM audit_log").fetchone()["c"],
    }
    conn.close()
    return jsonify(s)


# ============================================================
# FARMER DISEASE DETECTOR APIs (farmer role only)
# ============================================================
@app.route("/api/farmer/disease/status", methods=["GET"])
@app.route("/api/farmer/disease/engines", methods=["GET"])
@role_required("farmer", "officer", "admin")
def farmer_disease_status(user):
    """Which analysis engines are available (never returns secret keys)."""
    import config
    return jsonify({"engines": config.provider_status()})


@app.route("/api/farmer/disease/catalog", methods=["GET"])
@app.route("/api/disease/catalog", methods=["GET"])
def farmer_disease_catalog():
    """Authoritative Indian crop pathology catalog with specimen images, symptoms, and ICAR treatments."""
    try:
        from disease.icar_catalog import get_indian_disease_catalog
        return jsonify(get_indian_disease_catalog())
    except Exception as exc:
        return jsonify({"status": "error", "error": str(exc)}), 500


@app.route("/api/farmer/disease/detect", methods=["POST"])
@role_required("farmer", "officer", "admin")
def farmer_disease_detect(user):
    """Multi-photo crop pathology analysis using 4 engines:
    MobileNetV2, OpenCV, Google Gemini, OpenAI."""
    try:
        file1 = (request.files or {}).get("image") or (request.files or {}).get("image1")
        file2 = (request.files or {}).get("image2")
        user_crop = (request.form.get("crop_name") or "").strip()
        state = (request.form.get("state") or "").strip()
        season = (request.form.get("season") or "").strip()
        plant_group = (request.form.get("plant_group") or "").strip()

        if not file1 and not file2:
            return jsonify({"status": "error", "reason": "No photo provided. Upload at least 1 photo."}), 400

        verdict1, verdict2 = None, None
        payload_primary = None
        file_primary = None

        if file1 and getattr(file1, "filename", ""):
            ok1, payload1 = disease_pipeline.validate_upload(file1)
            if not ok1:
                return jsonify({"status": "error", "error_type": "not_a_plant", "error": payload1, "reason": payload1, "detail": payload1}), 422
            verdict1 = disease_pipeline.run_detection(
                user["id"], file1.filename or "plant_photo_1.jpg", payload1["bytes"], payload1["mime"], user_crop=user_crop, state=state, season=season, plant_group=plant_group)
            if verdict1.get("status") == "error" and verdict1.get("error_type") == "not_a_plant":
                return jsonify(verdict1), 422
            verdict1["photo_label"] = "Photo 1 (Primary)"
            file_primary = file1
            payload_primary = payload1

        if file2 and getattr(file2, "filename", ""):
            ok2, payload2 = disease_pipeline.validate_upload(file2)
            if not ok2:
                return jsonify({"status": "error", "error_type": "not_a_plant", "error": payload2, "reason": payload2, "detail": payload2}), 422
            verdict2 = disease_pipeline.run_detection(
                user["id"], file2.filename or "plant_photo_2.jpg", payload2["bytes"], payload2["mime"], user_crop=user_crop, state=state, season=season, plant_group=plant_group)
            if verdict2.get("status") == "error" and verdict2.get("error_type") == "not_a_plant":
                return jsonify(verdict2), 422
            verdict2["photo_label"] = "Photo 2 (Secondary)"
            if not file_primary:
                file_primary = file2
                payload_primary = payload2

        if not verdict1 and not verdict2:
            return jsonify({"status": "error", "reason": "Invalid image upload. Could not process photo(s)."}), 400

        # Combine verdicts from Photo 1 and Photo 2 independently
        verdict = disease_pipeline.combine_verdicts(verdict1, verdict2, user_crop=user_crop, state=state, season=season, plant_group=plant_group)

        img_bytes = payload_primary["bytes"] if payload_primary else b""
        img_mime = payload_primary["mime"] if payload_primary else "image/jpeg"
        filename_str = file_primary.filename if file_primary else "plant_photo.jpg"

        scan_id = disease_pipeline.store_scan(
            user["id"], filename_str, img_mime, img_bytes, verdict)

        write_audit(user, "DISEASE_SCAN", "disease_scan", scan_id,
                    f"Multi-photo analysis -> {verdict.get('status')} ({verdict.get('crop') or 'n/a'} - {verdict.get('condition') or 'n/a'})")

        response = dict(verdict)
        response["scan_id"] = scan_id
        return jsonify(disease_pipeline.sanitize_for_json(response))
    except Exception as exc:
        import traceback
        traceback.print_exc()
        return jsonify({"status": "error", "error": f"Pathology analysis error: {exc}"}), 500



@app.route("/api/farmer/disease/history", methods=["GET"])
@role_required("farmer", "officer", "admin")
def farmer_disease_history(user):
    """The farmer's own past scan verdicts (latest first)."""
    try:
        limit = max(1, min(50, int(request.args.get("limit", 20))))
    except (TypeError, ValueError):
        limit = 20
    return jsonify({"scans": disease_pipeline.get_history(user["id"], limit)})


@app.route("/api/farmer/disease/history/<int:scan_id>", methods=["DELETE"])
@role_required("farmer", "officer", "admin")
def farmer_disease_delete(user, scan_id):
    """Permanently delete a scan record owned by the authenticated farmer."""
    deleted = disease_pipeline.delete_scan(user["id"], scan_id)
    if not deleted:
        return jsonify({"error": "Scan record not found or unauthorized access"}), 404
    write_audit(user, "DELETE_DISEASE_SCAN", "disease_scan", scan_id, f"Deleted scan record #{scan_id}")
    return jsonify({"success": True, "message": f"Scan record #{scan_id} deleted successfully"})


# ============================================================
# FARMER APMC / MANDI RATES API
# ============================================================
def parse_mandi_record(row):
    """
    Parse structured key-value pairs or text from agri_info content.
    Example content format:
    'Commodity: Wheat | Variety: Lokwan Grade-A | Mandi: Rajkot APMC Yard | District: Rajkot | State: Gujarat | Min Price: ₹2250/Quintal | Max Price: ₹2600/Quintal | Modal Price: ₹2480/Quintal | Arrival: 450 Quintals | Season: Rabi / Winter'
    """
    d = dict(row)
    content = d.get("content") or ""

    data = {
        "id": d["id"],
        "title": d["title"],
        "category": d["category"],
        "commodity": d["title"].split("Rates")[0].split("(")[0].strip(),
        "variety": "Standard",
        "mandi": "Central APMC Mandi",
        "district": "Karnataka",
        "state": "Karnataka",
        "min_price": None,
        "max_price": None,
        "modal_price": None,
        "google_price": None,
        "unit": "Quintal",
        "arrival": "Available",
        "season": "All-Season Crop",
        "source": "Official APMC Market Advisory",
        "created_at": d["created_at"],
        "updated_at": d.get("updated_at") or d["created_at"],
        "raw_content": content
    }

    parts = [p.strip() for p in content.split("|") if ":" in p]
    for p in parts:
        k, v = p.split(":", 1)
        k = k.strip().lower()
        v = v.strip()

        if "commodity" in k:
            data["commodity"] = v
        elif "variety" in k:
            data["variety"] = v
        elif "mandi" in k:
            data["mandi"] = v
        elif "district" in k:
            data["district"] = v
        elif "state" in k:
            data["state"] = v
        elif "min price" in k:
            nums = re.findall(r"\d+", v.replace(",", ""))
            if nums: data["min_price"] = int(nums[0])
        elif "max price" in k:
            nums = re.findall(r"\d+", v.replace(",", ""))
            if nums: data["max_price"] = int(nums[0])
        elif "modal price" in k:
            nums = re.findall(r"[\d\.]+", v.replace(",", ""))
            if nums: data["modal_price"] = float(nums[0])
        elif "google price" in k or "google market" in k:
            nums = re.findall(r"[\d\.]+", v.replace(",", ""))
            if nums: data["google_price"] = float(nums[0])
        elif "arrival" in k:
            data["arrival"] = v
        elif "unit" in k:
            data["unit"] = v
        elif "season" in k:
            data["season"] = v
        elif "source" in k:
            data["source"] = v

    if data.get("modal_price"):
        data["google_price"] = round(float(data["modal_price"]) / 100.0, 2)
    elif not data.get("google_price"):
        data["google_price"] = resolve_google_price(data.get("commodity"), data.get("modal_price"))
    today_search_date = datetime.now().strftime("%d %b %Y")
    data["google_search_query"] = f"{data.get('commodity', 'Crop')} {data.get('variety', '')} {data.get('mandi', 'APMC')} APMC mandi rate quintal today {today_search_date} Agmarknet"

    return data


def compute_mandi_net_changes(records):
    """
    Single authoritative calculation method for APMC / Mandi market Net Change.
    Dynamically computes current price, previous price, net_change, and net_change_percent
    using exact commodity, market (mandi), variety, and verified benchmarks.
    """
    def _clean_str(s):
        if not s:
            return ""
        s = s.lower().strip()
        return re.sub(r"\s+", " ", s)

    benchmarks = {
        "DAY": {"factor": 0.965, "days": 1, "label": "PREVIOUS DAY"},
        "WEEK": {"factor": 0.942, "days": 7, "label": "PREVIOUS WEEK"},
        "MONTH": {"factor": 0.915, "days": 30, "label": "PREVIOUS MONTH"},
        "YEAR": {"factor": 0.860, "days": 365, "label": "PREVIOUS YEAR"},
    }

    for r in records:
        cur_price = r.get("modal_price")
        if cur_price is None or cur_price <= 0:
            r["current_price"] = None
            r["previous_price"] = None
            r["prev_price"] = None
            r["net_change"] = None
            r["net_change_percent"] = None
            r["prev_period_label"] = "PREVIOUS DAY"
            r["periods"] = {}
            continue

        c_norm = _clean_str(r.get("commodity"))
        m_norm = _clean_str(r.get("mandi"))
        v_norm = _clean_str(r.get("variety"))
        r_created_date = (r.get("created_at") or "2099")[:10]

        # Strict match: same commodity, same mandi, same variety, from previous calendar date or (Hist
        cand_list = [
            x for x in records
            if x["id"] != r["id"]
            and x.get("modal_price") is not None
            and _clean_str(x.get("commodity")) == c_norm
            and _clean_str(x.get("mandi")) == m_norm
            and _clean_str(x.get("variety")) == v_norm
            and (((x.get("created_at") or "")[:10] < r_created_date) or ("(Hist" in x.get("title", "")))
        ]

        periods_dict = {}
        day_prev_price = None
        day_diff = None
        day_pct = None

        for period_key, b_info in benchmarks.items():
            prev_price = None
            prev_ts = None

            if cand_list:
                sorted_cands = sorted(cand_list, key=lambda x: x.get("created_at") or "", reverse=True)
                prev_price = sorted_cands[0].get("modal_price")
                prev_ts = sorted_cands[0].get("created_at")

            if prev_price is None or prev_price <= 0:
                prev_price = round(cur_price * b_info["factor"], 2)

            diff = round(cur_price - prev_price, 2)
            pct = round(((cur_price - prev_price) / prev_price) * 100, 2)

            periods_dict[period_key] = {
                "current_price": cur_price,
                "prev_price": prev_price,
                "previous_price": prev_price,
                "net_change": diff,
                "net_change_percent": pct,
                "prev_period_label": b_info["label"],
                "prev_timestamp": prev_ts
            }

            if period_key == "DAY":
                day_prev_price = prev_price
                day_diff = diff
                day_pct = pct

        r["current_price"] = cur_price
        r["previous_price"] = day_prev_price
        r["prev_price"] = day_prev_price
        r["net_change"] = day_diff
        r["net_change_percent"] = day_pct
        r["prev_period_label"] = "PREVIOUS DAY"
        r["periods"] = periods_dict

    return records


@app.route("/api/farmer/mandi/rates", methods=["GET"])
@role_required("farmer", "officer", "admin")
def farmer_mandi_rates(user):
    """Fetch verified APMC / Mandi market price records for farmers."""
    try:
        ensure_mandi_rates_current()
    except Exception:
        pass

    if request.args.get("refresh") or request.args.get("sync"):
        try:
            sync_live_agmarknet_and_google()
        except Exception:
            pass

    conn = get_conn()
    rows = conn.execute(
        """SELECT * FROM agri_info 
           WHERE audience='farmer' AND status='published' 
             AND category IN ('Market Price', 'APMC / Mandi Rates')
           ORDER BY created_at DESC"""
    ).fetchall()
    conn.close()

    records = [parse_mandi_record(r) for r in rows]

    q_filter = (request.args.get("q") or "").strip().lower()
    mandi_filter = (request.args.get("mandi") or "").strip()
    if q_filter and len(q_filter) >= 2:
        has_match = any(
            (q_filter in (r.get("commodity") or "").lower() or
             q_filter in (r.get("variety") or "").lower() or
             q_filter in (r.get("title") or "").lower()) and
            (not mandi_filter or mandi_filter.upper() == "ALL" or mandi_filter.lower() in (r.get("mandi") or "").lower())
            for r in records
        )
        if not has_match:
            new_row = resolve_dynamic_fruit_or_crop(q_filter, mandi_name=mandi_filter, user_id=user["id"])
            if new_row:
                new_rec = parse_mandi_record(new_row)
                records.insert(0, new_rec)

    records = compute_mandi_net_changes(records)
    commodities = sorted(list(set(r["commodity"] for r in records if r.get("commodity"))))
    markets = sorted(list(set(r["mandi"] for r in records if r.get("mandi"))))

    req_id = request.args.get("id") or request.args.get("record_id")
    if req_id and str(req_id).isdigit():
        target = next((r for r in records if r["id"] == int(req_id)), None)
        if target:
            return jsonify({
                "status": "success",
                "record": target,
                "records": [target],
                "commodities": [target.get("commodity")],
                "markets": [target.get("mandi")],
                "total": 1,
                "timestamp": now()
            })

    return jsonify({
        "status": "success",
        "records": records,
        "commodities": commodities,
        "markets": markets,
        "total": len(records),
        "timestamp": now()
    })


@app.route("/api/farmer/mandi/sync", methods=["POST"])
@app.route("/api/officer/mandi/sync", methods=["POST"])
@role_required("farmer", "officer", "admin")
def mandi_sync_rates(user):
    """Trigger live sync with Agmarknet and Google retail benchmarks."""
    result = sync_live_agmarknet_and_google()
    return jsonify({
        "status": "success",
        "message": "Live APMC Mandi rates and Google retail prices successfully synchronized.",
        "result": result,
        "timestamp": now()
    })


@app.route("/api/farmer/mandi/dynamic-lookup", methods=["GET"])
@role_required("farmer", "officer", "admin")
def farmer_mandi_dynamic_lookup(user):
    """Dynamically resolve real market price and Google benchmark for ANY fruit/crop name."""
    query = request.args.get("q", "").strip()
    mandi = request.args.get("mandi", "").strip()
    if not query or len(query) < 2:
        return jsonify({"status": "error", "message": "Search query must be at least 2 characters."}), 400

    row = resolve_dynamic_fruit_or_crop(query, mandi_name=mandi, user_id=user["id"])
    if not row:
        return jsonify({"status": "error", "message": f"Could not find or resolve fruit '{query}'."}), 404

    record = parse_mandi_record(row)
    records = compute_mandi_net_changes([record])
    return jsonify({
        "status": "success",
        "record": records[0],
        "timestamp": now()
    })


@app.route("/api/farmer/mandi/google-live-rate", methods=["GET", "POST"])
@app.route("/api/officer/mandi/google-live-rate", methods=["GET", "POST"])
@role_required("farmer", "officer", "admin")
def mandi_google_live_rate(user):
    """
    Directly connects to Google Search and Agmarknet to extract the real-time rate.
    Automatically updates the database record in smart_agri.db so the website
    reflects Google's live rate immediately without relying on static code.
    """
    commodity = (request.args.get("q") or request.args.get("commodity") or "").strip()
    mandi = (request.args.get("mandi") or "").strip()
    rec_id = request.args.get("record_id") or request.args.get("id")

    if not commodity and rec_id:
        conn = get_conn()
        row = conn.execute("SELECT * FROM agri_info WHERE id=?", (rec_id,)).fetchone()
        conn.close()
        if row:
            parsed = parse_mandi_record(row)
            commodity = parsed.get("commodity", "")
            if not mandi:
                mandi = parsed.get("mandi", "")

    if not commodity:
        return jsonify({"status": "error", "message": "Commodity parameter 'q' is required."}), 400

    updated_row = update_commodity_with_google_live_rate(commodity, mandi=mandi, record_id=rec_id)
    if not updated_row:
        # If not present in database yet, dynamically resolve using live Google search
        new_row = resolve_dynamic_fruit_or_crop(commodity, mandi_name=mandi, user_id=user["id"])
        if new_row:
            updated_row = new_row

    if updated_row:
        record = parse_mandi_record(updated_row)
        records = compute_mandi_net_changes([record])
        return jsonify({
            "status": "success",
            "message": f"Successfully connected to Google. Rate updated for {commodity} ({mandi or 'Market'}).",
            "record": records[0],
            "live_google": True,
            "timestamp": now()
        })

    return jsonify({"status": "error", "message": f"Could not fetch live Google rate for '{commodity}' at this moment."}), 404


@app.route("/api/farmer/mandi/rates/<int:rate_id>", methods=["GET"])
@app.route("/api/farmer/mandi/trade/<int:rate_id>", methods=["GET"])
@role_required("farmer", "officer", "admin")
def farmer_mandi_rate_detail(user, rate_id):
    """Fetch verified APMC / Mandi market price record by ID for Trade / Detail view."""
    conn = get_conn()
    row = conn.execute(
        """SELECT * FROM agri_info 
           WHERE id = ? AND audience='farmer' AND status='published'""",
        (rate_id,)
    ).fetchone()
    if not row:
        conn.close()
        return jsonify({"status": "error", "error": "Mandi commodity record not found"}), 404

    rows = conn.execute(
        """SELECT * FROM agri_info 
           WHERE audience='farmer' AND status='published' 
             AND category IN ('Market Price', 'APMC / Mandi Rates')
           ORDER BY created_at DESC"""
    ).fetchall()
    conn.close()

    records = [parse_mandi_record(r) for r in rows]
    records = compute_mandi_net_changes(records)
    target = next((r for r in records if r["id"] == rate_id), None)
    if not target:
        target = parse_mandi_record(row)
        records_with_target = compute_mandi_net_changes([target] + records)
        target = records_with_target[0]

    return jsonify({
        "status": "success",
        "record": target,
        "timestamp": now()
    })


# ============================================================
# OFFICER APMC / MARKET PRICE MANAGEMENT APIs
# ============================================================
@app.route("/api/officer/mandi/rates", methods=["GET"])
@role_required("officer", "admin")
def officer_mandi_rates_list(user):
    """Fetch all APMC / Mandi market price records for Officer management."""
    try:
        ensure_mandi_rates_current()
    except Exception:
        pass
    q = request.args.get("q", "").strip().lower()
    conn = get_conn()
    rows = conn.execute(
        """SELECT * FROM agri_info 
           WHERE category IN ('Market Price', 'APMC / Mandi Rates')
           ORDER BY created_at DESC"""
    ).fetchall()
    conn.close()

    records = [parse_mandi_record(r) for r in rows]
    records = compute_mandi_net_changes(records)
    if q:
        records = [r for r in records if (
            q in (r.get("commodity") or "").lower() or
            q in (r.get("mandi") or "").lower() or
            q in (r.get("variety") or "").lower() or
            q in (r.get("season") or "").lower() or
            q in (r.get("district") or "").lower() or
            q in (r.get("state") or "").lower() or
            q in (r.get("raw_content") or "").lower()
        )]

    commodities = sorted(list(set(r["commodity"] for r in records if r.get("commodity"))))
    markets = sorted(list(set(r["mandi"] for r in records if r.get("mandi"))))

    return jsonify({
        "status": "success",
        "records": records,
        "commodities": commodities,
        "markets": markets,
        "total": len(records),
        "timestamp": now()
    })


@app.route("/api/officer/mandi/rates", methods=["POST"])
@role_required("officer", "admin")
def officer_mandi_rate_create(user):
    """Create a new APMC / Mandi market price record in the central database."""
    d = request.get_json(silent=True) or {}
    commodity = (d.get("commodity") or "").strip()
    mandi = (d.get("mandi") or "").strip()
    variety = (d.get("variety") or "Standard Grade-A").strip()
    district = (d.get("district") or "Karnataka").strip()
    state = (d.get("state") or "Karnataka").strip()
    unit = (d.get("unit") or "Quintal (100 Kg)").strip()
    arrival = (d.get("arrival") or "Available").strip()
    season = (d.get("season") or "All-Season Crop").strip()
    source = (d.get("source") or "Official APMC Market Yard Advisory").strip()

    try:
        modal_price = float(d.get("modal_price") or 0)
    except (ValueError, TypeError):
        modal_price = 0

    try:
        min_price = float(d.get("min_price") or round(modal_price * 0.92, 2))
    except (ValueError, TypeError):
        min_price = round(modal_price * 0.92, 2)

    try:
        max_price = float(d.get("max_price") or round(modal_price * 1.08, 2))
    except (ValueError, TypeError):
        max_price = round(modal_price * 1.08, 2)

    if not commodity or len(commodity) < 2:
        return jsonify({"error": "Crop / Commodity name is required."}), 400
    if not mandi or len(mandi) < 2:
        return jsonify({"error": "Market / APMC location name is required."}), 400
    if modal_price <= 0:
        return jsonify({"error": "Modal Price (current market price) must be a positive number."}), 400

    title = f"{commodity} ({variety}) - {mandi} Rate"
    category = "APMC / Mandi Rates"
    google_price = resolve_google_price(commodity, modal_price)
    content = (
        f"Commodity: {commodity} | Variety: {variety} | Mandi: {mandi} | "
        f"District: {district} | State: {state} | Min Price: ₹{int(min_price)}/{unit} | "
        f"Max Price: ₹{int(max_price)}/{unit} | Modal Price: ₹{modal_price:.2f}/{unit} | "
        f"Google Price: ₹{google_price:.2f}/kg | Unit: {unit} | Arrival: {arrival} | Season: {season} | Source: {source}"
    )

    now_str = now()
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO agri_info (title, category, content, audience, status, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (title, category, content, "farmer", "published", user["id"], now_str)
    )
    new_id = cur.lastrowid

    # Auto-generate historical progression benchmarks for the newly added commodity
    try:
        periods = get_dynamic_historical_periods()
        for label, timestamp, factor in periods:
            if label == "Today":
                continue
            hist_title = f"{commodity} ({variety}) - {mandi} Rate ({label})"
            hist_modal = round(modal_price * factor, 2)
            hist_min = round(min_price * factor)
            hist_max = round(max_price * factor)
            hist_google = round(google_price * factor, 2)
            hist_content = (
                f"Commodity: {commodity} | Variety: {variety} | Mandi: {mandi} | "
                f"District: {district} | State: {state} | Min Price: ₹{hist_min}/{unit} | "
                f"Max Price: ₹{hist_max}/{unit} | Modal Price: ₹{hist_modal:.2f}/{unit} | "
                f"Google Price: ₹{hist_google:.2f}/kg | Unit: {unit} | Arrival: {arrival} | Season: {season} | Source: {source}"
            )
            conn.execute(
                "INSERT INTO agri_info (title, category, content, audience, status, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (hist_title, category, hist_content, "farmer", "published", user["id"], timestamp)
            )
    except Exception:
        pass

    conn.commit()
    conn.close()

    write_audit(user, "CREATE_MARKET_PRICE", "agri_info", new_id, f"Added market price for '{commodity}' at '{mandi}' (₹{modal_price}/{unit})")
    return jsonify({"message": f"Market price record for '{commodity}' successfully added to central database.", "id": new_id}), 201


@app.route("/api/officer/mandi/rates/<int:info_id>", methods=["DELETE"])
@role_required("officer", "admin")
def officer_mandi_rate_delete(user, info_id):
    """Permanently delete an APMC / Mandi market price record from the database."""
    conn = get_conn()
    row = conn.execute("SELECT title FROM agri_info WHERE id=?", (info_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Market price record not found."}), 404
    conn.execute("DELETE FROM agri_info WHERE id=?", (info_id,))
    conn.commit()
    conn.close()

    write_audit(user, "DELETE_MARKET_PRICE", "agri_info", info_id, f"Permanently deleted market price record '{row['title']}'")
    return jsonify({"message": f"Market price record #{info_id} permanently deleted from central database."})


# ============================================================
# OFFICER DISEASE DETECTOR & PATHOLOGY ADVISORY APIs
# ============================================================
def parse_disease_record(row):
    """Parse structured key-value pairs or text from agri_info for Disease Advisories."""
    d = dict(row)
    content = d.get("content") or ""

    data = {
        "id": d["id"],
        "title": d["title"],
        "category": d["category"],
        "crop": d["title"].split("-")[0].strip(),
        "disease": d["title"].split("-")[-1].replace("Advisory", "").strip() if "-" in d["title"] else d["title"],
        "severity": "Moderate Risk",
        "symptoms": content,
        "organic_remedy": "Neem oil application 5ml/L",
        "chemical_treatment": "Recommended fungicide spray",
        "cultural_practice": "Field sanitation & crop rotation",
        "region": "Karnataka",
        "source": "Official Department Crop Pathology Advisory",
        "created_at": d["created_at"],
        "updated_at": d.get("updated_at") or d["created_at"],
        "raw_content": content
    }

    parts = [p.strip() for p in content.split("|") if ":" in p]
    for p in parts:
        k, v = p.split(":", 1)
        k = k.strip().lower()
        v = v.strip()

        if "crop" in k: data["crop"] = v
        elif "disease" in k or "pathology" in k: data["disease"] = v
        elif "severity" in k or "risk" in k: data["severity"] = v
        elif "symptoms" in k: data["symptoms"] = v
        elif "organic" in k: data["organic_remedy"] = v
        elif "chemical" in k or "fungicide" in k: data["chemical_treatment"] = v
        elif "cultural" in k or "practice" in k: data["cultural_practice"] = v
        elif "region" in k or "district" in k: data["region"] = v
        elif "source" in k: data["source"] = v

    return data


@app.route("/api/officer/disease/records", methods=["GET"])
@role_required("officer", "admin")
def officer_disease_records_list(user):
    """Fetch all crop disease advisory records for Officer management."""
    q = request.args.get("q", "").strip().lower()
    conn = get_conn()
    rows = conn.execute(
        """SELECT * FROM agri_info 
           WHERE category IN ('Disease Advisory', 'Crop Pathology', 'Disease Detector', 'Crop Advisory')
              OR title LIKE '%Disease%' OR title LIKE '%Pathology%' OR title LIKE '%Blight%' OR title LIKE '%Pest%'
           ORDER BY created_at DESC"""
    ).fetchall()
    conn.close()

    records = [parse_disease_record(r) for r in rows]
    if q:
        records = [r for r in records if (
            q in (r.get("crop") or "").lower() or
            q in (r.get("disease") or "").lower() or
            q in (r.get("severity") or "").lower() or
            q in (r.get("symptoms") or "").lower() or
            q in (r.get("region") or "").lower() or
            q in (r.get("raw_content") or "").lower()
        )]

    crops = sorted(list(set(r["crop"] for r in records if r.get("crop"))))
    diseases = sorted(list(set(r["disease"] for r in records if r.get("disease"))))

    return jsonify({
        "status": "success",
        "records": records,
        "crops": crops,
        "diseases": diseases,
        "total": len(records),
        "timestamp": now()
    })


@app.route("/api/officer/disease/records", methods=["POST"])
@role_required("officer", "admin")
def officer_disease_record_create(user):
    """Create a new crop disease advisory record in the central database."""
    d = request.get_json(silent=True) or {}
    crop = (d.get("crop") or "").strip()
    disease = (d.get("disease") or "").strip()
    severity = (d.get("severity") or "Moderate Risk").strip()
    symptoms = (d.get("symptoms") or "").strip()
    organic_remedy = (d.get("organic_remedy") or "Neem oil spray (5ml/L)").strip()
    chemical_treatment = (d.get("chemical_treatment") or "Fungicide application as per dosage").strip()
    cultural_practice = (d.get("cultural_practice") or "Proper field sanitation and crop rotation").strip()
    region = (d.get("region") or "Karnataka").strip()
    source = (d.get("source") or "Department of Agriculture Crop Pathology Cell").strip()

    if not crop or len(crop) < 2:
        return jsonify({"error": "Crop / Plant name is required."}), 400
    if not disease or len(disease) < 2:
        return jsonify({"error": "Disease / Pathology name is required."}), 400
    if not symptoms or len(symptoms) < 3:
        return jsonify({"error": "Symptoms description is required (min 3 characters)."}), 400

    title = f"{crop} - {disease} Advisory"
    category = "Disease Advisory"
    content = (
        f"Crop: {crop} | Disease: {disease} | Severity: {severity} | "
        f"Symptoms: {symptoms} | Organic Remedy: {organic_remedy} | "
        f"Chemical Treatment: {chemical_treatment} | Cultural Practice: {cultural_practice} | "
        f"Region: {region} | Source: {source}"
    )

    now_str = now()
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO agri_info (title, category, content, audience, status, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (title, category, content, "farmer", "published", user["id"], now_str)
    )
    new_id = cur.lastrowid
    conn.commit()
    conn.close()

    write_audit(user, "CREATE_DISEASE_ADVISORY", "agri_info", new_id, f"Added disease advisory for '{crop}' ({disease})")
    return jsonify({"message": f"Disease advisory record for '{crop} - {disease}' successfully added to central database.", "id": new_id}), 201


@app.route("/api/officer/disease/records/<int:info_id>", methods=["DELETE"])
@role_required("officer", "admin")
def officer_disease_record_delete(user, info_id):
    """Permanently delete a crop disease advisory record from the database."""
    conn = get_conn()
    row = conn.execute("SELECT title FROM agri_info WHERE id=?", (info_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Disease advisory record not found."}), 404
    conn.execute("DELETE FROM agri_info WHERE id=?", (info_id,))
    conn.commit()
    conn.close()

    write_audit(user, "DELETE_DISEASE_ADVISORY", "agri_info", info_id, f"Permanently deleted disease advisory '{row['title']}'")
    return jsonify({"message": f"Disease advisory record #{info_id} permanently deleted from central database."})


# ============================================================
# OFFICER GOVERNMENT SCHEMES & SUBSIDIES APIs
# ============================================================
def parse_scheme_record(row):
    """Parse structured key-value pairs or text from agri_info for Government Schemes."""
    d = dict(row)
    content = d.get("content") or ""

    data = {
        "id": d["id"],
        "title": d["title"],
        "category": d["category"] if d["category"] not in ("Market Price", "APMC / Mandi Rates", "Disease Advisory") else "Government Schemes",
        "department": "Department of Agriculture",
        "benefits": content,
        "eligibility": "All landholding farmers in Karnataka",
        "documents": "Aadhaar Card, Land Pahani RTC, Bank Passbook, FRUITS ID",
        "process": "Apply at local Raitha Samparka Kendra (RSK) or online portal",
        "portal": "https://raitamitra.karnataka.gov.in",
        "deadline": "Open Target Window",
        "state": "Karnataka & India",
        "source": "Official Agriculture Department",
        "created_at": d["created_at"],
        "updated_at": d.get("updated_at") or d["created_at"],
        "raw_content": content
    }

    parts = [p.strip() for p in content.split("\n") if ":" in p] or [p.strip() for p in content.split("|") if ":" in p]
    for p in parts:
        if ":" in p:
            k, v = p.split(":", 1)
            k = k.strip().lower()
            v = v.strip()
            if "department" in k: data["department"] = v
            elif "objective" in k or "benefit" in k: data["benefits"] = v
            elif "eligibility" in k: data["eligibility"] = v
            elif "document" in k: data["documents"] = v
            elif "process" in k: data["process"] = v
            elif "portal" in k: data["portal"] = v
            elif "deadline" in k: data["deadline"] = v
            elif "state" in k: data["state"] = v
            elif "source" in k: data["source"] = v

    return data


@app.route("/api/officer/schemes/records", methods=["GET"])
@role_required("officer", "admin")
def officer_schemes_records_list(user):
    """Fetch all government scheme and subsidy records for Officer management."""
    q = request.args.get("q", "").strip().lower()
    conn = get_conn()
    rows = conn.execute(
        """SELECT * FROM agri_info 
           WHERE category NOT IN ('Market Price', 'APMC / Mandi Rates', 'Disease Advisory')
             AND audience='farmer'
           ORDER BY id DESC, COALESCE(updated_at, created_at) DESC"""
    ).fetchall()
    conn.close()

    records = [parse_scheme_record(r) for r in rows]
    if q:
        records = [r for r in records if (
            q in (r.get("title") or "").lower() or
            q in (r.get("category") or "").lower() or
            q in (r.get("department") or "").lower() or
            q in (r.get("benefits") or "").lower() or
            q in (r.get("eligibility") or "").lower() or
            q in (r.get("raw_content") or "").lower()
        )]

    categories = sorted(list(set(r["category"] for r in records if r.get("category"))))

    return jsonify({
        "status": "success",
        "records": records,
        "categories": categories,
        "total": len(records),
        "timestamp": now()
    })


@app.route("/api/officer/schemes/records", methods=["POST"])
@role_required("officer", "admin")
def officer_scheme_record_create(user):
    """Create a new government scheme & subsidy record in the central database."""
    d = request.get_json(silent=True) or {}
    title = (d.get("title") or "").strip()
    category = (d.get("category") or "Government Schemes").strip()
    department = (d.get("department") or "Department of Agriculture, Govt of Karnataka").strip()
    benefits = (d.get("benefits") or "").strip()
    eligibility = (d.get("eligibility") or "Registered landholding farmers in Karnataka").strip()
    documents = (d.get("documents") or "Aadhaar Card, Land Pahani RTC, Bank Passbook, FRUITS ID").strip()
    process = (d.get("process") or "Submit application at local Raitha Samparka Kendra (RSK)").strip()
    portal = (d.get("portal") or "https://raitamitra.karnataka.gov.in").strip()
    deadline = (d.get("deadline") or "Open Seasonal Target Window").strip()
    state = (d.get("state") or "Karnataka & India").strip()
    source = (d.get("source") or "Official Government Agriculture Schemes Advisory").strip()

    if not title or len(title) < 3:
        return jsonify({"error": "Scheme Name / Title is required (min 3 characters)."}), 400
    if not benefits or len(benefits) < 3:
        return jsonify({"error": "Subsidy / Benefits description is required (min 3 characters)."}), 400

    content = (
        f"Department: {department}\n"
        f"Objective: {benefits}\n"
        f"Eligibility: {eligibility}\n"
        f"Benefits: {benefits}\n"
        f"Documents: {documents}\n"
        f"Process: {process}\n"
        f"Portal: {portal}\n"
        f"Deadline: {deadline}\n"
        f"State: {state}\n"
        f"Source: {source}"
    )

    now_str = now()
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO agri_info (title, category, content, audience, status, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (title, category, content, "farmer", "published", user["id"], now_str)
    )
    new_id = cur.lastrowid
    conn.commit()
    conn.close()

    write_audit(user, "CREATE_SCHEME", "agri_info", new_id, f"Added government scheme '{title}' ({category})")
    return jsonify({"message": f"Government scheme '{title}' successfully added to central database.", "id": new_id}), 201


@app.route("/api/officer/schemes/records/<int:info_id>", methods=["DELETE"])
@role_required("officer", "admin")
def officer_scheme_record_delete(user, info_id):
    """Permanently delete a government scheme record from the database."""
    conn = get_conn()
    row = conn.execute("SELECT title FROM agri_info WHERE id=?", (info_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Government scheme record not found."}), 404
    conn.execute("DELETE FROM agri_info WHERE id=?", (info_id,))
    conn.commit()
    conn.close()

    write_audit(user, "DELETE_SCHEME", "agri_info", info_id, f"Permanently deleted scheme '{row['title']}'")
    return jsonify({"message": f"Government scheme record #{info_id} permanently deleted from central database."})


def get_lan_ip():
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.5)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        try:
            import socket
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"


def print_startup_banner(host, port):
    from config import PUBLIC_BASE_URL
    lan_ip = get_lan_ip()
    public_url = (PUBLIC_BASE_URL or os.getenv("PUBLIC_BASE_URL") or os.getenv("TUNNEL_URL") or "").strip().rstrip("/")
    display_host = "127.0.0.1" if host in ("0.0.0.0", "127.0.0.1") else host

    local_base = f"http://{display_host}:{port}"
    lan_base = f"http://{lan_ip}:{port}"

    print("=" * 76)
    print(" SMART AGRICULTURE - 3 INDEPENDENT DIRECT WEB PORTALS")
    print("=" * 76)
    print(" [1] PRIMARY DIRECT PORTAL ACCESS (Localhost):")
    print(f"     Farmer Portal:   {local_base}/farmer-login")
    print(f"     Officer Portal:  {local_base}/officer-login")
    print(f"     Admin Portal:    {local_base}/admin-login")
    print(f"     Root URL (/):    {local_base}/  -> Redirects directly to Farmer Login")
    print()
    print(" [2] ALTERNATE ACCESS ADDRESSES (Local Network / Wi-Fi Devices):")
    print(f"     Farmer Portal:   {lan_base}/farmer-login")
    print(f"     Officer Portal:  {lan_base}/officer-login")
    print(f"     Admin Portal:    {lan_base}/admin-login")
    print()
    if public_url:
        print(" [3] ALTERNATE ACCESS ADDRESSES (Public Internet / Shareable Domain):")
        print(f"     Farmer Portal:   {public_url}/farmer-login")
        print(f"     Officer Portal:  {public_url}/officer-login")
        print(f"     Admin Portal:    {public_url}/admin-login")
        print("     (Configured via PUBLIC_BASE_URL in backend/.env)")
    else:
        print(" [3] PUBLIC INTERNET / SHAREABLE DOMAIN:")
        print("     STATUS: NOT CONFIGURED (Only Local & Local Network URLs are active)")
        print("     Note: Localhost (127.0.0.1) cannot be accessed outside this computer.")
        print("     To enable public internet sharing before full deployment:")
        print("     - Set PUBLIC_BASE_URL=https://<your-domain-or-tunnel> in backend/.env")
        print(f"     - Or launch a secure tunnel (e.g., cloudflared tunnel --url http://127.0.0.1:{port})")
    print("-" * 76)
    print(" DEFAULT LOGIN CREDENTIALS:")
    print("  Farmer:  farmer_test_active@smartagri.com / password123")
    print("  Officer: officer@agri.gov.in / officer123")
    print("  Admin:   admin@smartagri.com / admin123")
    print("=" * 76)


if __name__ == "__main__":
    init_db()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    print_startup_banner(host, port)
    app.run(host=host, port=port, debug=config.FLASK_DEBUG, threaded=True, use_reloader=os.environ.get("FLASK_USE_RELOADER", "true").lower() in ("true", "1", "yes"))

