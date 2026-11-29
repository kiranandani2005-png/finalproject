"""
Smart Agriculture - Community Farmer Communication Module
==========================================================
Direct, secure, role-enforced communication platform between Farmers,
Agriculture Officers, and System Administrators.

Features:
- Structured agricultural support queries (crop, category, location, image)
- Chronological message history with clear sender role identities
- Real-time status tracking (open, in_progress, answered, resolved, closed)
- Farmer feedback & rating system for resolved advisories
- Officer/Admin thread management with full cascading deletion
- Secure, authenticated attachment upload and retrieval
"""

import os
import uuid
import mimetypes
import re
import io
from flask import Blueprint, jsonify, request, send_file
from werkzeug.utils import secure_filename
from database import get_conn, now, write_audit
from auth import role_required, role_required_any_source

community_bp = Blueprint("community", __name__, url_prefix="/api/community")

COMMUNITY_IMAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads", "community_images")
os.makedirs(COMMUNITY_IMAGE_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".pdf"}
MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024  # 10MB

VALID_STATUSES = {"open", "in_progress", "answered", "waiting_for_farmer", "resolved", "closed"}
VALID_PRIORITIES = {"low", "normal", "high", "urgent"}
VALID_CATEGORIES = [
    "Crop Health & Pest Issues",
    "Fertilizer & Soil Management",
    "Weather Impact & Risk",
    "Government Schemes & Subsidies",
    "Mandi & Pricing Advice",
    "Irrigation & Water Planning",
    "Seed & Variety Selection",
    "General Farming Practice"
]


def _save_attachment(file_obj):
    """Safely validate and save an uploaded image or document."""
    if not file_obj or not file_obj.filename:
        return None, None
    
    _, ext = os.path.splitext(file_obj.filename)
    ext = ext.lower()
    
    if ext not in ALLOWED_EXTENSIONS:
        return None, "File type not supported. Allowed: JPG, PNG, WEBP, PDF."
    
    # Check size
    file_obj.seek(0, os.SEEK_END)
    size = file_obj.tell()
    file_obj.seek(0)
    
    if size > MAX_ATTACHMENT_BYTES:
        return None, "File size exceeds the 10MB limit."
    
    unique_name = f"comm_{uuid.uuid4().hex[:16]}{ext}"
    dest_path = os.path.join(COMMUNITY_IMAGE_DIR, unique_name)
    if hasattr(file_obj, "save"):
        file_obj.save(dest_path)
    else:
        with open(dest_path, "wb") as f_out:
            f_out.write(file_obj.read())
    return unique_name, None


def _remove_attachment(filename):
    """Safely delete an attachment file from disk."""
    if not filename:
        return
    safe_name = os.path.basename(filename)
    path = os.path.join(COMMUNITY_IMAGE_DIR, safe_name)
    if os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass


# -------------------------------------------------------------
# 1. LIST CONVERSATIONS
# -------------------------------------------------------------
@community_bp.route("/conversations", methods=["GET"])
@role_required("farmer", "officer", "admin")
def list_conversations(user):
    """
    List conversations matching filters.
    Farmers only see their own.
    Officers/Admins see all (with farmer details).
    """
    status_filter = request.args.get("status", "").strip().lower()
    category_filter = request.args.get("category", "").strip()
    crop_filter = request.args.get("crop", "").strip().lower()
    search_query = request.args.get("search", "").strip().lower()
    unread_only = request.args.get("unread_only", "").strip().lower() in ("1", "true")
    my_assigned = request.args.get("my_assigned", "").strip().lower() in ("1", "true")

    conn = get_conn()
    params = []
    where_clauses = []

    if user["role"] == "farmer":
        where_clauses.append("c.farmer_id = ?")
        params.append(user["id"])
        where_clauses.append("(c.status IS NULL OR c.status != 'deleted')")
        if unread_only:
            where_clauses.append("c.farmer_unread = 1")
    else:
        # Officer / Admin
        if my_assigned and user["role"] == "officer":
            where_clauses.append("c.assigned_officer_id = ?")
            params.append(user["id"])
        if unread_only:
            where_clauses.append("c.staff_unread = 1")
        if status_filter != "deleted":
            where_clauses.append("(c.status IS NULL OR c.status != 'deleted')")

    if status_filter and status_filter != "all":
        where_clauses.append("LOWER(c.status) = ?")
        params.append(status_filter)

    if category_filter and category_filter != "all":
        where_clauses.append("c.category = ?")
        params.append(category_filter)

    if crop_filter:
        where_clauses.append("LOWER(c.crop_name) LIKE ?")
        params.append(f"%{crop_filter}%")

    if search_query:
        where_clauses.append("(LOWER(c.subject) LIKE ? OR LOWER(c.crop_name) LIKE ? OR LOWER(c.farming_location) LIKE ? OR LOWER(uf.name) LIKE ?)")
        sq = f"%{search_query}%"
        params.extend([sq, sq, sq, sq])

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

    query = f"""
        SELECT 
            c.id, c.farmer_id, c.assigned_officer_id, c.subject, c.category,
            c.crop_name, c.farming_location, c.advisory_id, c.status, c.priority,
            c.last_message_at, c.farmer_unread, c.staff_unread, c.created_at, c.updated_at,
            uf.name AS farmer_name, uf.phone AS farmer_phone, uf.location AS farmer_profile_location,
            uo.name AS assigned_officer_name,
            (SELECT COUNT(*) FROM community_messages m WHERE m.conversation_id = c.id) AS message_count,
            (SELECT m.message_text FROM community_messages m WHERE m.conversation_id = c.id ORDER BY m.created_at DESC LIMIT 1) AS last_message_preview,
            fb.rating AS feedback_rating, fb.feedback_text AS feedback_text
        FROM community_conversations c
        JOIN users uf ON c.farmer_id = uf.id
        LEFT JOIN users uo ON c.assigned_officer_id = uo.id
        LEFT JOIN community_feedback fb ON fb.conversation_id = c.id
        {where_sql}
        ORDER BY c.last_message_at DESC
    """

    rows = conn.execute(query, params).fetchall()
    conn.close()

    conversations = []
    for r in rows:
        conversations.append({
            "id": r["id"],
            "farmer_id": r["farmer_id"],
            "farmer_name": r["farmer_name"],
            "farmer_phone": r["farmer_phone"],
            "farmer_location": r["farming_location"] or r["farmer_profile_location"] or "Karnataka, India",
            "assigned_officer_id": r["assigned_officer_id"],
            "assigned_officer_name": r["assigned_officer_name"],
            "subject": r["subject"],
            "category": r["category"],
            "crop_name": r["crop_name"],
            "advisory_id": r["advisory_id"],
            "status": r["status"],
            "priority": r["priority"],
            "last_message_at": r["last_message_at"],
            "farmer_unread": bool(r["farmer_unread"]),
            "staff_unread": bool(r["staff_unread"]),
            "message_count": r["message_count"],
            "last_message_preview": r["last_message_preview"],
            "has_feedback": r["feedback_rating"] is not None,
            "feedback_rating": r["feedback_rating"],
            "feedback_text": r["feedback_text"],
            "created_at": r["created_at"],
            "updated_at": r["updated_at"]
        })

    return jsonify({
        "status": "success",
        "conversations": conversations,
        "count": len(conversations)
    })


# -------------------------------------------------------------
def _parse_fallback_multipart(raw_bytes):
    """Fallback multipart/form-data parser for requests where client sent multipart data under application/json."""
    fields = {}
    files = {}
    if not raw_bytes or not raw_bytes.startswith(b"--"):
        return fields, files
    first_line = raw_bytes.split(b"\r\n", 1)[0].strip()
    if not first_line.startswith(b"--"):
        return fields, files
    boundary = first_line
    parts = raw_bytes.split(boundary)
    for part in parts:
        if not part or part == b"--" or part == b"--\r\n":
            continue
        if b"\r\n\r\n" not in part:
            continue
        header_bytes, body_bytes = part.split(b"\r\n\r\n", 1)
        if body_bytes.endswith(b"\r\n"):
            body_bytes = body_bytes[:-2]
        header_text = header_bytes.decode("utf-8", errors="ignore")
        name_match = re.search(r'name=["\']([^"\']+)["\']', header_text)
        if not name_match:
            continue
        field_name = name_match.group(1)
        filename_match = re.search(r'filename=["\']([^"\']+)["\']', header_text)
        if filename_match:
            filename = filename_match.group(1)
            files[field_name] = (filename, body_bytes)
        else:
            fields[field_name] = body_bytes.decode("utf-8", errors="ignore").strip()
    return fields, files


# -------------------------------------------------------------
# 2. CREATE NEW QUESTION / CONVERSATION
# -------------------------------------------------------------
@community_bp.route("/conversations", methods=["POST"])
@role_required("farmer", "officer", "admin")
def create_conversation(user):
    """
    Start a new agricultural inquiry thread.
    Farmers submit questions directly; Officers/Admins can also record on behalf of a farmer.
    """
    is_form = bool(request.form) or bool(request.files)
    if is_form:
        req_data = request.form
    else:
        req_data = request.get_json(silent=True) or {}

    subject = (req_data.get("subject") or "").strip()
    fallback_file_tuple = None

    # Fallback: if subject is empty, attempt raw multipart recovery
    if not subject:
        raw_body = request.get_data()
        if raw_body and (b"Content-Disposition" in raw_body or raw_body.startswith(b"--")):
            fb_fields, fb_files = _parse_fallback_multipart(raw_body)
            if fb_fields:
                req_data = fb_fields
                subject = (req_data.get("subject") or "").strip()
            if "attachment" in fb_files:
                fallback_file_tuple = fb_files["attachment"]
            elif "image" in fb_files:
                fallback_file_tuple = fb_files["image"]
    category = (req_data.get("category") or "").strip() or "Crop Health & Pest Issues"
    crop_name = (req_data.get("crop_name") or "").strip()
    user_loc = ""
    try:
        user_loc = user["location"] or ""
    except Exception:
        pass
    farming_location = (req_data.get("farming_location") or "").strip() or user_loc
    advisory_id = req_data.get("advisory_id")
    priority = (req_data.get("priority") or "normal").strip().lower()
    message_text = (req_data.get("message") or "").strip()

    if not subject:
        return jsonify({"error": "Please provide a subject or title for your question."}), 400
    if len(subject) < 3:
        return jsonify({"error": "Subject must be at least 3 characters long."}), 400
    if not message_text:
        return jsonify({"error": "Please write your question or problem description."}), 400
    if priority not in VALID_PRIORITIES:
        priority = "normal"

    try:
        advisory_id = int(advisory_id) if advisory_id else None
    except (ValueError, TypeError):
        advisory_id = None

    # Handle image or document attachment
    attachment_name = None
    original_doc_name = None
    if "attachment" in request.files or "image" in request.files:
        uploaded_file = request.files.get("attachment") or request.files.get("image")
        if uploaded_file and uploaded_file.filename:
            saved_name, err = _save_attachment(uploaded_file)
            if err:
                return jsonify({"error": err}), 400
            attachment_name = saved_name
            _, original_ext = os.path.splitext(uploaded_file.filename)
            original_doc_name = secure_filename(uploaded_file.filename) or f"attachment{original_ext.lower()}"
    elif fallback_file_tuple:
        fb_filename, fb_bytes = fallback_file_tuple
        if fb_filename and fb_bytes:
            import io
            mock_file = io.BytesIO(fb_bytes)
            mock_file.filename = fb_filename
            saved_name, err = _save_attachment(mock_file)
            if not err and saved_name:
                attachment_name = saved_name
                _, original_ext = os.path.splitext(fb_filename)
                original_doc_name = secure_filename(fb_filename) or f"attachment{original_ext.lower()}" 

    timestamp = now()
    conn = get_conn()

    cur = conn.cursor()
    cur.execute("""
        INSERT INTO community_conversations (
            farmer_id, assigned_officer_id, subject, category, crop_name,
            farming_location, advisory_id, status, priority, last_message_at,
            farmer_unread, staff_unread, created_at, updated_at
        ) VALUES (?, NULL, ?, ?, ?, ?, ?, 'open', ?, ?, 0, 1, ?, ?)
    """, (
        user["id"], subject, category, crop_name,
        farming_location, advisory_id, priority, timestamp,
        timestamp, timestamp
    ))
    conv_id = cur.lastrowid

    # Insert initial message
    cur.execute("""
        INSERT INTO community_messages (
            conversation_id, sender_id, sender_role, sender_name,
            message_text, image_path, document_name, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        conv_id, user["id"], user["role"], user["name"],
        message_text, attachment_name, original_doc_name, timestamp
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "status": "success",
        "message": "Question submitted successfully to Agriculture Officers.",
        "conversation_id": conv_id
    }), 201


# -------------------------------------------------------------
# 3. GET CONVERSATION DETAILS & THREAD
# -------------------------------------------------------------
@community_bp.route("/conversations/<int:conv_id>", methods=["GET"])
@role_required("farmer", "officer", "admin")
def get_conversation(user, conv_id):
    """
    Fetch full conversation details, message history, feedback, and advisory link.
    Enforces that farmers can only view their own conversations.
    Automatically clears unread flags for the viewing role.
    """
    conn = get_conn()

    conv = conn.execute("""
        SELECT 
            c.*,
            uf.name AS farmer_name, uf.phone AS farmer_phone, uf.location AS farmer_profile_location,
            uo.name AS assigned_officer_name, uo.phone AS assigned_officer_phone
        FROM community_conversations c
        JOIN users uf ON c.farmer_id = uf.id
        LEFT JOIN users uo ON c.assigned_officer_id = uo.id
        WHERE c.id = ?
    """, (conv_id,)).fetchone()

    if not conv:
        conn.close()
        return jsonify({"error": "Conversation not found."}), 404

    # Security check: Farmers can only access their own conversations
    if user["role"] == "farmer" and conv["farmer_id"] != user["id"]:
        conn.close()
        return jsonify({"error": "Access denied. You can only view your own conversations."}), 403

    # Clear unread flags
    if user["role"] == "farmer" and conv["farmer_unread"]:
        conn.execute("UPDATE community_conversations SET farmer_unread = 0 WHERE id = ?", (conv_id,))
        conn.commit()
    elif user["role"] in ("officer", "admin") and conv["staff_unread"]:
        conn.execute("UPDATE community_conversations SET staff_unread = 0 WHERE id = ?", (conv_id,))
        conn.commit()

    # Fetch messages
    msg_rows = conn.execute("""
        SELECT 
            m.id, m.conversation_id, m.sender_id, m.sender_role, m.sender_name,
            m.message_text, m.image_path, m.document_name, m.created_at
        FROM community_messages m
        WHERE m.conversation_id = ?
        ORDER BY m.created_at ASC, m.id ASC
    """, (conv_id,)).fetchall()

    messages = []
    for m in msg_rows:
        messages.append({
            "id": m["id"],
            "conversation_id": m["conversation_id"],
            "sender_id": m["sender_id"],
            "sender_role": m["sender_role"],
            "sender_name": m["sender_name"],
            "message_text": m["message_text"],
            "image_path": m["image_path"],
            "document_name": m["document_name"],
            "has_attachment": bool(m["image_path"]),
            "attachment_url": f"/api/community/attachments/{m['image_path']}" if m["image_path"] else None,
            "created_at": m["created_at"],
            "is_me": (m["sender_id"] == user["id"])
        })

    # Fetch feedback if exists
    fb_row = conn.execute("""
        SELECT id, rating, feedback_text, created_at
        FROM community_feedback
        WHERE conversation_id = ?
    """, (conv_id,)).fetchone()

    feedback = None
    if fb_row:
        feedback = {
            "id": fb_row["id"],
            "rating": fb_row["rating"],
            "feedback_text": fb_row["feedback_text"],
            "created_at": fb_row["created_at"]
        }

    # Fetch advisory summary if linked
    advisory_summary = None
    if conv["advisory_id"]:
        adv_row = conn.execute("""
            SELECT id, crop_name, soil_type, district, state, created_at, workflow_status
            FROM personal_advisories
            WHERE id = ?
        """, (conv["advisory_id"],)).fetchone()
        if adv_row:
            advisory_summary = {
                "id": adv_row["id"],
                "crop_name": adv_row["crop_name"],
                "soil_type": adv_row["soil_type"],
                "location": f"{adv_row['district'] or ''}, {adv_row['state'] or ''}".strip(", "),
                "created_at": adv_row["created_at"],
                "workflow_status": adv_row["workflow_status"]
            }

    conv_data = {
        "id": conv["id"],
        "farmer_id": conv["farmer_id"],
        "farmer_name": conv["farmer_name"],
        "farmer_phone": conv["farmer_phone"],
        "farmer_location": conv["farming_location"] or conv["farmer_profile_location"] or "Karnataka, India",
        "assigned_officer_id": conv["assigned_officer_id"],
        "assigned_officer_name": conv["assigned_officer_name"],
        "assigned_officer_phone": conv["assigned_officer_phone"] if (conv["assigned_officer_phone"] and conv["assigned_officer_phone"] not in ("9000000002", "9000000001")) else "9380448143",
        "helpline_phone": "9380448143",
        "subject": conv["subject"],
        "category": conv["category"],
        "crop_name": conv["crop_name"],
        "advisory_id": conv["advisory_id"],
        "status": conv["status"],
        "priority": conv["priority"],
        "last_message_at": conv["last_message_at"],
        "farmer_unread": bool(conv["farmer_unread"]),
        "staff_unread": bool(conv["staff_unread"]),
        "created_at": conv["created_at"],
        "updated_at": conv["updated_at"]
    }

    conn.close()

    return jsonify({
        "status": "success",
        "conversation": conv_data,
        "messages": messages,
        "feedback": feedback,
        "advisory": advisory_summary
    })


# -------------------------------------------------------------
# 4. POST REPLY TO THREAD
# -------------------------------------------------------------
@community_bp.route("/conversations/<int:conv_id>/messages", methods=["POST"])
@role_required("farmer", "officer", "admin")
def post_reply(user, conv_id):
    """
    Post a reply message in an existing conversation thread.
    Updates conversation timestamp, unread flags, and optionally status.
    """
    conn = get_conn()
    conv = conn.execute("SELECT * FROM community_conversations WHERE id = ?", (conv_id,)).fetchone()
    if not conv:
        conn.close()
        return jsonify({"error": "Conversation not found."}), 404

    # Security: farmer can only reply to their own conversations
    if user["role"] == "farmer" and conv["farmer_id"] != user["id"]:
        conn.close()
        return jsonify({"error": "Access denied. You can only reply to your own conversations."}), 403

    is_form = bool(request.form) or bool(request.files)
    if is_form:
        req_data = request.form
    else:
        req_data = request.get_json(silent=True) or {}

    message_text = (req_data.get("message") or "").strip()
    status_change = req_data.get("status")

    if not message_text:
        conn.close()
        return jsonify({"error": "Reply message cannot be empty."}), 400

    # Handle optional attachment
    attachment_name = None
    original_doc_name = None
    if "attachment" in request.files or "image" in request.files:
        uploaded_file = request.files.get("attachment") or request.files.get("image")
        if uploaded_file and uploaded_file.filename:
            saved_name, err = _save_attachment(uploaded_file)
            if err:
                conn.close()
                return jsonify({"error": err}), 400
            attachment_name = saved_name
            original_doc_name = secure_filename(uploaded_file.filename)

    timestamp = now()
    cur = conn.cursor()

    # Insert reply message
    cur.execute("""
        INSERT INTO community_messages (
            conversation_id, sender_id, sender_role, sender_name,
            message_text, image_path, document_name, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        conv_id, user["id"], user["role"], user["name"],
        message_text, attachment_name, original_doc_name, timestamp
    ))
    msg_id = cur.lastrowid

    # Compute status and unread flags
    new_status = conv["status"]
    assigned_officer_id = conv["assigned_officer_id"]

    if user["role"] == "farmer":
        farmer_unread = 0
        staff_unread = 1
        # If conversation was answered or waiting for farmer, it moves to in_progress
        if conv["status"] in ("answered", "waiting_for_farmer"):
            new_status = "in_progress"
        elif conv["status"] == "resolved":
            new_status = "open"  # Re-opened by farmer
    else:
        # Officer or Admin reply
        farmer_unread = 1
        staff_unread = 0
        if status_change and status_change in VALID_STATUSES:
            new_status = status_change
        elif conv["status"] in ("open", "in_progress", "waiting_for_farmer"):
            new_status = "answered"

        # Assign to this officer if unassigned
        if user["role"] == "officer" and not assigned_officer_id:
            assigned_officer_id = user["id"]

    cur.execute("""
        UPDATE community_conversations
        SET status = ?, assigned_officer_id = ?, last_message_at = ?,
            farmer_unread = ?, staff_unread = ?, updated_at = ?
        WHERE id = ?
    """, (
        new_status, assigned_officer_id, timestamp,
        farmer_unread, staff_unread, timestamp, conv_id
    ))

    conn.commit()
    conn.close()

    if user["role"] in ("officer", "admin"):
        write_audit(user, "COMMUNITY_REPLY", "community_conversations", conv_id,
                    f"Replied to question #{conv_id} as {user['role']} (Status: {new_status})")

    return jsonify({
        "status": "success",
        "message": "Reply posted successfully.",
        "reply": {
            "id": msg_id,
            "conversation_id": conv_id,
            "sender_id": user["id"],
            "sender_role": user["role"],
            "sender_name": user["name"],
            "message_text": message_text,
            "image_path": attachment_name,
            "document_name": original_doc_name,
            "attachment_url": f"/api/community/attachments/{attachment_name}" if attachment_name else None,
            "created_at": timestamp,
            "is_me": True
        },
        "conversation_status": new_status
    }), 201


# -------------------------------------------------------------
# 5. UPDATE CONVERSATION STATUS
# -------------------------------------------------------------
@community_bp.route("/conversations/<int:conv_id>/status", methods=["PUT"])
@role_required("farmer", "officer", "admin")
def update_status(user, conv_id):
    """
    Update status of a conversation.
    Farmers can mark their conversation as resolved, closed, or open.
    Officers/Admins can set any valid status.
    """
    data = request.get_json(silent=True) or request.form
    new_status = (data.get("status") or "").strip().lower()

    if new_status not in VALID_STATUSES:
        return jsonify({"error": f"Invalid status. Must be one of: {', '.join(sorted(VALID_STATUSES))}"}), 400

    conn = get_conn()
    conv = conn.execute("SELECT * FROM community_conversations WHERE id = ?", (conv_id,)).fetchone()
    if not conv:
        conn.close()
        return jsonify({"error": "Conversation not found."}), 404

    if user["role"] == "farmer":
        if conv["farmer_id"] != user["id"]:
            conn.close()
            return jsonify({"error": "Access denied."}), 403
        if new_status not in ("resolved", "closed", "open"):
            conn.close()
            return jsonify({"error": "Farmers can only mark status as resolved, closed, or re-open."}), 400

    timestamp = now()
    conn.execute("""
        UPDATE community_conversations
        SET status = ?, updated_at = ?
        WHERE id = ?
    """, (new_status, timestamp, conv_id))
    conn.commit()
    conn.close()

    if user["role"] in ("officer", "admin"):
        write_audit(user, "COMMUNITY_STATUS_UPDATE", "community_conversations", conv_id,
                    f"Status changed from {conv['status']} to {new_status}")

    return jsonify({
        "status": "success",
        "message": f"Conversation status updated to '{new_status}'.",
        "conversation_id": conv_id,
        "new_status": new_status
    })


# -------------------------------------------------------------
# 6. FARMER FEEDBACK SUBMISSION
# -------------------------------------------------------------
@community_bp.route("/conversations/<int:conv_id>/feedback", methods=["POST"])
@role_required("farmer")
def submit_feedback(user, conv_id):
    """
    Allow farmers to rate (1-5 stars) and review the guidance received.
    Automatically marks conversation as resolved if not closed.
    """
    data = request.get_json(silent=True) or request.form
    rating = data.get("rating")
    feedback_text = (data.get("feedback_text") or "").strip()

    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            raise ValueError()
    except (ValueError, TypeError):
        return jsonify({"error": "Please provide a valid rating between 1 and 5 stars."}), 400

    conn = get_conn()
    conv = conn.execute("SELECT * FROM community_conversations WHERE id = ?", (conv_id,)).fetchone()
    if not conv:
        conn.close()
        return jsonify({"error": "Conversation not found."}), 404

    if conv["farmer_id"] != user["id"]:
        conn.close()
        return jsonify({"error": "Access denied. You can only give feedback on your own questions."}), 403

    timestamp = now()
    officer_id = conv["assigned_officer_id"]

    # Upsert feedback
    conn.execute("""
        INSERT INTO community_feedback (
            conversation_id, farmer_id, officer_id, rating, feedback_text, created_at
        ) VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(conversation_id, farmer_id) DO UPDATE SET
            rating = excluded.rating,
            feedback_text = excluded.feedback_text,
            created_at = excluded.created_at
    """, (conv_id, user["id"], officer_id, rating, feedback_text, timestamp))

    # Mark as resolved if still open/answered
    if conv["status"] != "closed":
        conn.execute("""
            UPDATE community_conversations
            SET status = 'resolved', updated_at = ?
            WHERE id = ?
        """, (timestamp, conv_id))

    conn.commit()
    conn.close()

    return jsonify({
        "status": "success",
        "message": "Thank you! Your feedback and rating have been recorded.",
        "feedback": {
            "conversation_id": conv_id,
            "rating": rating,
            "feedback_text": feedback_text,
            "created_at": timestamp
        }
    })


# -------------------------------------------------------------
# 7. CASCADING DELETE CONVERSATION (OFFICER / ADMIN ONLY)
# -------------------------------------------------------------
@community_bp.route("/conversations/<int:conv_id>", methods=["DELETE"])
@role_required("officer", "admin")
def delete_conversation(user, conv_id):
    """
    Permanently delete a conversation thread.
    Cascades through database: deletes conversation, all messages, and feedback.
    Cleans up any associated image/attachment files from disk.
    Writes full audit trail.
    """
    conn = get_conn()
    conv = conn.execute("SELECT * FROM community_conversations WHERE id = ?", (conv_id,)).fetchone()
    if not conv:
        conn.close()
        return jsonify({"error": "Conversation not found."}), 404

    # Find attachments to delete from disk
    messages = conn.execute("SELECT image_path FROM community_messages WHERE conversation_id = ? AND image_path IS NOT NULL", (conv_id,)).fetchall()
    for m in messages:
        if m["image_path"]:
            _remove_attachment(m["image_path"])

    # Delete conversation row (Foreign key cascades remove messages and feedback)
    conn.execute("DELETE FROM community_conversations WHERE id = ?", (conv_id,))
    conn.commit()
    conn.close()

    write_audit(user, "COMMUNITY_CONVERSATION_DELETED", "community_conversations", conv_id,
                f"Permanently deleted community question #{conv_id} ('{conv['subject']}') submitted by farmer ID {conv['farmer_id']}")

    return jsonify({
        "status": "success",
        "message": f"Conversation #{conv_id} and all related messages and attachments were deleted."
    })


# -------------------------------------------------------------
# 8. SECURE ATTACHMENT RETRIEVAL
# -------------------------------------------------------------
@community_bp.route("/attachments/<filename>", methods=["GET"])
@role_required_any_source("farmer", "officer", "admin")
def get_attachment(user, filename):
    """
    Serve uploaded community images/documents securely.
    Verifies token and validates that the file belongs to an authorized conversation.
    """
    safe_name = os.path.basename(filename)
    file_path = os.path.join(COMMUNITY_IMAGE_DIR, safe_name)

    if not os.path.isfile(file_path):
        return jsonify({"error": "Attachment not found."}), 404

    # Enforce role check: Farmers can only see attachments belonging to their own conversations
    if user["role"] == "farmer":
        conn = get_conn()
        match = conn.execute("""
            SELECT c.farmer_id 
            FROM community_messages m
            JOIN community_conversations c ON m.conversation_id = c.id
            WHERE m.image_path = ?
        """, (safe_name,)).fetchone()
        conn.close()
        if not match or match["farmer_id"] != user["id"]:
            return jsonify({"error": "Access denied to this attachment."}), 403

    mimetype, _ = mimetypes.guess_type(file_path)
    return send_file(file_path, mimetype=mimetype or "application/octet-stream")


# -------------------------------------------------------------
# 9. UNREAD NOTIFICATION COUNT
# -------------------------------------------------------------
@community_bp.route("/unread-count", methods=["GET"])
@role_required("farmer", "officer", "admin")
def get_unread_count(user):
    """
    Return unread badge counts for sidebar navigation.
    Farmers: unread replies from officers.
    Officers/Admins: unread incoming farmer questions.
    """
    conn = get_conn()
    if user["role"] == "farmer":
        row = conn.execute("""
            SELECT COUNT(*) AS cnt 
            FROM community_conversations 
            WHERE farmer_id = ? AND farmer_unread = 1
        """, (user["id"],)).fetchone()
    else:
        # Officer/Admin sees all pending or unread questions
        row = conn.execute("""
            SELECT COUNT(*) AS cnt 
            FROM community_conversations 
            WHERE staff_unread = 1 OR status = 'open'
        """).fetchone()

    conn.close()
    return jsonify({"status": "success", "unread_count": row["cnt"] if row else 0})


# -------------------------------------------------------------
# 10. COMMUNITY DASHBOARD STATS (OFFICER / ADMIN)
# -------------------------------------------------------------
@community_bp.route("/stats", methods=["GET"])
@role_required("officer", "admin")
def get_stats(user):
    """
    Summary metrics for Agriculture Officer & Admin dashboard cards.
    """
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) AS cnt FROM community_conversations").fetchone()["cnt"]
    open_cnt = conn.execute("SELECT COUNT(*) AS cnt FROM community_conversations WHERE status = 'open'").fetchone()["cnt"]
    in_progress = conn.execute("SELECT COUNT(*) AS cnt FROM community_conversations WHERE status = 'in_progress'").fetchone()["cnt"]
    answered = conn.execute("SELECT COUNT(*) AS cnt FROM community_conversations WHERE status = 'answered'").fetchone()["cnt"]
    resolved = conn.execute("SELECT COUNT(*) AS cnt FROM community_conversations WHERE status = 'resolved'").fetchone()["cnt"]
    avg_rating_row = conn.execute("SELECT AVG(rating) AS avg_r, COUNT(*) AS count_r FROM community_feedback").fetchone()

    conn.close()
    return jsonify({
        "status": "success",
        "stats": {
            "total_conversations": total,
            "open_questions": open_cnt,
            "in_progress": in_progress,
            "answered": answered,
            "resolved": resolved,
            "average_rating": round(avg_rating_row["avg_r"], 1) if avg_rating_row["avg_r"] else 5.0,
            "total_feedbacks": avg_rating_row["count_r"] or 0
        }
    })
