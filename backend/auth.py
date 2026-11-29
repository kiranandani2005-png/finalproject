"""
Smart Agriculture - Authentication & Role-Based Access Control
===============================================================
- Token-based sessions (Bearer token in Authorization header)
- Server-side role enforcement: frontend/API manipulation CANNOT bypass
  permissions, because every route re-validates the token against the DB.
"""
import secrets
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
from database import get_conn, now

SESSION_HOURS = 12


def create_session(user):
    token = secrets.token_hex(32)
    expires = (datetime.now() + timedelta(hours=SESSION_HOURS)).strftime("%Y-%m-%d %H:%M:%S")
    conn = get_conn()
    conn.execute("INSERT INTO sessions (token,user_id,role,created_at,expires_at) VALUES (?,?,?,?,?)",
                 (token, user["id"], user["role"], now(), expires))
    conn.commit()
    conn.close()
    return token


def destroy_session(token):
    conn = get_conn()
    conn.execute("DELETE FROM sessions WHERE token=?", (token,))
    conn.commit()
    conn.close()


def get_current_user(required_role=None):
    """Validate Bearer token -> return user Row or None. Role is checked here."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    token = header[7:]
    conn = get_conn()
    row = conn.execute("""
        SELECT u.id, u.role, u.name, u.email, u.phone, u.location, u.approved, s.token, s.expires_at
        FROM sessions s JOIN users u ON u.id = s.user_id
        WHERE s.token = ?""", (token,)).fetchone()
    conn.close()
    if not row:
        return None
    if row["expires_at"] < now():
        destroy_session(token)
        return None
    if row["approved"] != 1:
        return None
    if required_role and row["role"] != required_role:
        return None
    return row


def get_user_by_token(token, required_role=None):
    """Validate an explicit token (header or URL) against the sessions table."""
    if not token:
        return None
    conn = get_conn()
    row = conn.execute("""
        SELECT u.id, u.role, u.name, u.email, u.phone, u.location, u.approved, s.token, s.expires_at
        FROM sessions s JOIN users u ON u.id = s.user_id
        WHERE s.token = ?""", (token,)).fetchone()
    conn.close()
    if not row:
        return None
    if row["expires_at"] < now():
        destroy_session(token)
        return None
    if row["approved"] != 1:
        return None
    if required_role and row["role"] != required_role:
        return None
    return row


def role_required_any_source(*roles):
    """Like role_required, but also accepts ?token= for browser <img>/<a> loads.

    Only used by evidence-file read routes (soil photographs), never by state
    changing endpoints, so role checks still apply in every case.
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            header = request.headers.get("Authorization", "")
            token = header[7:] if header.startswith("Bearer ") else ""
            user = get_user_by_token(token)
            if not user:
                user = get_user_by_token(request.args.get("token", ""))
            if not user:
                return jsonify({"error": "Authentication required. Please login."}), 401
            if roles and user["role"] not in roles:
                return jsonify({"error": "Access denied: your role is not permitted to perform this action."}), 403
            return fn(user, *args, **kwargs)
        return wrapper
    return decorator


def role_required(*roles):
    """Decorator factory. Usage: @role_required('admin') or @role_required('officer','admin')"""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                return jsonify({"error": "Authentication required. Please login."}), 401
            if roles and user["role"] not in roles:
                return jsonify({"error": "Access denied: your role is not permitted to perform this action."}), 403
            return fn(user, *args, **kwargs)
        return wrapper
    return decorator
