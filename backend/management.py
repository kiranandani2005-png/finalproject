"""
Smart Agriculture - Universal Role-Based Management & Audit API
================================================================
Empowers Officers and Administrators to inspect, manage, view details,
delete, and restore records across all farmer-facing modules with full
audit trail tracking in the central database.

Enforces strict role permissions:
- Farmers: retain existing read/write scope; no access to management routes.
- Officers: can view active records, view complete record details, and delete
  authorized records (soft-deletion removing from active farmer views).
- Administrators: full system access — inspect all active and deleted records,
  view complete record details, see who deleted records and when, delete,
  restore records, and review comprehensive audit histories.
"""

import json
from flask import Blueprint, jsonify, request
from database import get_conn, now, write_audit
from auth import role_required

management_bp = Blueprint("management", __name__, url_prefix="/api/management")


def _row_to_dict(r):
    return dict(r) if r else {}


# ==============================================================================
# 1. LIST RECORDS PER MODULE
# ==============================================================================

@management_bp.route("/<module>/records", methods=["GET"])
@role_required("officer", "admin")
def list_records(user, module):
    if module == "personal_advisory":
        module = "advisory"
    elif module in ("community_forum", "community_farmer_forum"):
        module = "community_farmer"
    status_filter = request.args.get("status", "all" if user["role"] == "admin" else "active").strip().lower()
    q = request.args.get("q", "").strip().lower()

    conn = get_conn()
    records = []

    try:
        if module == "mandi":
            query = """
                SELECT id, title, category, content, audience, status,
                       created_by, updated_by, created_at, updated_at,
                       deleted_by, deleted_by_name, deleted_by_role, deleted_at, deletion_reason
                FROM agri_info
                WHERE (category = 'Market Price' OR category = 'APMC / Mandi Rates')
            """
            params = []
            if status_filter == "active":
                query += " AND status = 'published'"
            elif status_filter == "deleted":
                query += " AND status = 'deleted'"

            query += " ORDER BY id DESC, created_at DESC LIMIT 300"
            rows = conn.execute(query, params).fetchall()

            for r in rows:
                d = _row_to_dict(r)
                content = d.get("content") or ""
                # Parse mandi components
                item = {
                    "id": d["id"],
                    "title": d["title"],
                    "category": d["category"],
                    "commodity": d["title"].split("Rates")[0].replace("(", "").replace(")", "").strip(),
                    "variety": "Standard Grade",
                    "mandi": "Local APMC Yard",
                    "district": "Karnataka",
                    "state": "Karnataka",
                    "modal_price": "Market Rate Active",
                    "min_price": "—",
                    "max_price": "—",
                    "status": d.get("status") or "published",
                    "created_at": d.get("created_at"),
                    "deleted_at": d.get("deleted_at"),
                    "deleted_by_name": d.get("deleted_by_name"),
                    "deleted_by_role": d.get("deleted_by_role"),
                    "deletion_reason": d.get("deletion_reason"),
                    "raw_content": content
                }
                for part in content.split("|"):
                    if ":" in part:
                        k, v = part.split(":", 1)
                        k, v = k.strip().lower(), v.strip()
                        if "commodity" in k: item["commodity"] = v
                        elif "variety" in k: item["variety"] = v
                        elif "mandi" in k: item["mandi"] = v
                        elif "district" in k: item["district"] = v
                        elif "state" in k: item["state"] = v
                        elif "modal" in k: item["modal_price"] = v
                        elif "min" in k: item["min_price"] = v
                        elif "max" in k: item["max_price"] = v

                if q:
                    s_str = f"{item['commodity']} {item['variety']} {item['mandi']} {item['district']} {item['state']}".lower()
                    if q not in s_str: continue
                records.append(item)

        elif module == "schemes":
            query = """
                SELECT id, title, category, content, audience, status,
                       created_by, updated_by, created_at, updated_at,
                       deleted_by, deleted_by_name, deleted_by_role, deleted_at, deletion_reason
                FROM agri_info
                WHERE category NOT IN ('Market Price', 'APMC / Mandi Rates', 'Agriculture')
            """
            if status_filter == "active":
                query += " AND status = 'published'"
            elif status_filter == "deleted":
                query += " AND status = 'deleted'"
            query += " ORDER BY id DESC, created_at DESC"
            rows = conn.execute(query).fetchall()

            for r in rows:
                d = _row_to_dict(r)
                content = d.get("content") or ""
                item = {
                    "id": d["id"],
                    "title": d["title"],
                    "category": d["category"],
                    "department": "Department of Agriculture",
                    "benefits": content[:160] + ("..." if len(content) > 160 else ""),
                    "eligibility": "Registered farmers in Karnataka",
                    "status": d.get("status") or "published",
                    "created_at": d.get("created_at"),
                    "deleted_at": d.get("deleted_at"),
                    "deleted_by_name": d.get("deleted_by_name"),
                    "deleted_by_role": d.get("deleted_by_role"),
                    "deletion_reason": d.get("deletion_reason"),
                    "raw_content": content
                }
                for part in content.split("|"):
                    if ":" in part:
                        k, v = part.split(":", 1)
                        k, v = k.strip().lower(), v.strip()
                        if "benefit" in k or "subsidy" in k: item["benefits"] = v
                        elif "eligib" in k: item["eligibility"] = v
                        elif "dept" in k or "department" in k: item["department"] = v

                if q:
                    s_str = f"{item['title']} {item['category']} {item['benefits']} {item['eligibility']}".lower()
                    if q not in s_str: continue
                records.append(item)

        elif module == "news":
            query = """
                SELECT id, title, category, content, audience, status,
                       created_by, updated_by, created_at, updated_at,
                       deleted_by, deleted_by_name, deleted_by_role, deleted_at, deletion_reason
                FROM agri_info
                WHERE category = 'Agriculture'
            """
            if status_filter == "active":
                query += " AND status = 'published'"
            elif status_filter == "deleted":
                query += " AND status = 'deleted'"
            query += " ORDER BY id DESC, created_at DESC"
            rows = conn.execute(query).fetchall()

            for r in rows:
                d = _row_to_dict(r)
                content = d.get("content") or ""
                item = {
                    "id": d["id"],
                    "title": d["title"],
                    "category": "Agriculture News",
                    "summary": content[:180] + ("..." if len(content) > 180 else ""),
                    "status": d.get("status") or "published",
                    "created_at": d.get("created_at"),
                    "deleted_at": d.get("deleted_at"),
                    "deleted_by_name": d.get("deleted_by_name"),
                    "deleted_by_role": d.get("deleted_by_role"),
                    "deletion_reason": d.get("deletion_reason"),
                    "raw_content": content
                }
                if q and q not in (item["title"] + " " + item["summary"]).lower(): continue
                records.append(item)

        elif module == "marketplace":
            query = """
                SELECT id, title, category, brand, package_size, seller_name, seller_contact,
                       location_name, district, taluk, state, price_min, price_max, price_unit,
                       availability, status, verified, created_at, updated_at,
                       deleted_by, deleted_by_name, deleted_by_role, deleted_at, deletion_reason,
                       description
                FROM marketplace_listings
                WHERE 1=1
            """
            if status_filter == "active":
                query += " AND status != 'deleted'"
            elif status_filter == "deleted":
                query += " AND status = 'deleted'"
            query += " ORDER BY id DESC, created_at DESC"
            rows = conn.execute(query).fetchall()

            for r in rows:
                d = _row_to_dict(r)
                price_str = "Price on inquiry"
                if d.get("price_min") is not None or d.get("price_max") is not None:
                    p_min = d.get("price_min")
                    p_max = d.get("price_max")
                    if p_min == p_max or p_max is None:
                        price_str = f"₹{p_min}"
                    elif p_min is None:
                        price_str = f"₹{p_max}"
                    else:
                        price_str = f"₹{p_min} – ₹{p_max}"
                    if d.get("price_unit"): price_str += f" / {d['price_unit']}"

                item = {
                    "id": d["id"],
                    "title": d["title"],
                    "category": d["category"],
                    "brand": d.get("brand") or "Verified Manufacturer",
                    "seller_name": d["seller_name"],
                    "seller_contact": d.get("seller_contact") or "—",
                    "location_name": d.get("location_name") or "Karnataka",
                    "district": d.get("district") or "",
                    "price_display": price_str,
                    "availability": d.get("availability") or "available",
                    "status": d.get("status") or "published",
                    "verified": bool(d.get("verified")),
                    "created_at": d.get("created_at"),
                    "deleted_at": d.get("deleted_at"),
                    "deleted_by_name": d.get("deleted_by_name"),
                    "deleted_by_role": d.get("deleted_by_role"),
                    "deletion_reason": d.get("deletion_reason"),
                    "description": d.get("description")
                }
                if q:
                    s_str = f"{item['title']} {item['category']} {item['seller_name']} {item['brand']}".lower()
                    if q not in s_str: continue
                records.append(item)

        elif module == "disease":
            query = """
                SELECT d.id, d.user_id, d.crop, d.condition, d.confidence, d.symptoms,
                       d.status, d.created_at, d.filename, d.reason,
                       d.deleted_by, d.deleted_by_name, d.deleted_by_role, d.deleted_at, d.deletion_reason,
                       u.name as farmer_name, u.phone as farmer_phone, u.location as farmer_location
                FROM disease_scans d
                LEFT JOIN users u ON d.user_id = u.id
                WHERE 1=1
            """
            if status_filter == "active":
                query += " AND (d.status IS NULL OR d.status != 'deleted')"
            elif status_filter == "deleted":
                query += " AND d.status = 'deleted'"
            query += " ORDER BY d.id DESC, d.created_at DESC"
            rows = conn.execute(query).fetchall()

            for r in rows:
                d = _row_to_dict(r)
                conf_pct = round(float(d.get("confidence") or 0.85) * 100, 1) if float(d.get("confidence") or 0) <= 1 else round(float(d.get("confidence")), 1)
                item = {
                    "id": d["id"],
                    "farmer_name": d.get("farmer_name") or "Farmer User",
                    "farmer_phone": d.get("farmer_phone") or "—",
                    "farmer_location": d.get("farmer_location") or "Karnataka",
                    "crop": d.get("crop") or "Crop Sample",
                    "condition": d.get("condition") or "Healthy / Detected Condition",
                    "confidence": f"{conf_pct}%",
                    "symptoms": d.get("symptoms") or d.get("reason") or "Verified diagnostic leaf analysis.",
                    "status": "deleted" if d.get("status") == "deleted" else "active",
                    "created_at": d.get("created_at"),
                    "deleted_at": d.get("deleted_at"),
                    "deleted_by_name": d.get("deleted_by_name"),
                    "deleted_by_role": d.get("deleted_by_role"),
                    "deletion_reason": d.get("deletion_reason"),
                    "filename": d.get("filename")
                }
                if q:
                    s_str = f"{item['farmer_name']} {item['crop']} {item['condition']}".lower()
                    if q not in s_str: continue
                records.append(item)

        elif module == "advisory":
            query = """
                SELECT a.id, a.farmer_id, a.crop_name, a.crop_stage, a.location_name,
                       a.soil_type, a.water_supply, a.status, a.workflow_status,
                       a.created_at, a.generated_at,
                       a.deleted_by, a.deleted_by_name, a.deleted_by_role, a.deleted_at, a.deletion_reason,
                       u.name as farmer_name, u.phone as farmer_phone
                FROM personal_advisories a
                LEFT JOIN users u ON a.farmer_id = u.id
                WHERE 1=1
            """
            if status_filter == "active":
                query += " AND a.status != 'deleted'"
            elif status_filter == "deleted":
                query += " AND a.status = 'deleted'"
            query += " ORDER BY a.id DESC, a.created_at DESC"
            rows = conn.execute(query).fetchall()

            alert_map = {}
            try:
                alert_rows = conn.execute("""
                    SELECT advisory_id, title, message, severity, created_at 
                    FROM advisory_alerts 
                    WHERE status != 'deleted'
                    ORDER BY id DESC
                """).fetchall()
                for al in alert_rows:
                    aid = al["advisory_id"]
                    if aid not in alert_map:
                        alert_map[aid] = dict(al)
            except Exception:
                alert_map = {}

            for r in rows:
                d = _row_to_dict(r)
                al = alert_map.get(d["id"])
                item = {
                    "id": d["id"],
                    "farmer_name": d.get("farmer_name") or "Farmer User",
                    "farmer_phone": d.get("farmer_phone") or "—",
                    "crop_name": d.get("crop_name") or "Field Crop",
                    "crop_stage": d.get("crop_stage") or "Vegetative Phase",
                    "location_name": d.get("location_name") or "Karnataka",
                    "soil_type": d.get("soil_type") or "Standard Soil",
                    "water_supply": d.get("water_supply") or "Irrigated",
                    "status": "deleted" if d.get("status") == "deleted" else (d.get("status") or "ready_for_review"),
                    "workflow_status": d.get("workflow_status") or "advisory_generated",
                    "created_at": d.get("created_at"),
                    "deleted_at": d.get("deleted_at"),
                    "deleted_by_name": d.get("deleted_by_name"),
                    "deleted_by_role": d.get("deleted_by_role"),
                    "deletion_reason": d.get("deletion_reason"),
                    "has_officer_alert": bool(al),
                    "latest_alert_title": al["title"] if al else "",
                    "latest_alert_message": al["message"] if al else "",
                    "latest_alert_severity": al["severity"] if al else ""
                }
                if q:
                    s_str = f"{item['farmer_name']} {item['crop_name']} {item['location_name']}".lower()
                    if q not in s_str: continue
                records.append(item)

        elif module == "community_farmer":
            query = """
                SELECT c.id, c.farmer_id, c.subject, c.category, c.crop_name,
                       c.farming_location, c.status, c.priority, c.last_message_at,
                       c.created_at,
                       c.deleted_by, c.deleted_by_name, c.deleted_by_role, c.deleted_at, c.deletion_reason,
                       u.name as farmer_name, u.phone as farmer_phone,
                       (SELECT m.message_text FROM community_messages m WHERE m.conversation_id = c.id ORDER BY m.created_at ASC, m.id ASC LIMIT 1) AS initial_question,
                       (SELECT COUNT(*) FROM community_messages m WHERE m.conversation_id = c.id) AS message_count
                FROM community_conversations c
                LEFT JOIN users u ON c.farmer_id = u.id
                WHERE 1=1
            """
            if status_filter == "active":
                query += " AND (c.status IS NULL OR c.status != 'deleted')"
            elif status_filter == "deleted":
                query += " AND c.status = 'deleted'"
            query += " ORDER BY c.id DESC, c.created_at DESC"
            rows = conn.execute(query).fetchall()

            for r in rows:
                d = _row_to_dict(r)
                item = {
                    "id": d["id"],
                    "conversation_id": d["id"],
                    "farmer_name": d.get("farmer_name") or "Farmer User",
                    "farmer_phone": d.get("farmer_phone") or "—",
                    "subject": d.get("subject") or "Agricultural Inquiry",
                    "question": d.get("initial_question") or d.get("subject") or "Agricultural Inquiry",
                    "category": d.get("category") or "General Practice",
                    "crop_name": d.get("crop_name") or "All Crops",
                    "location_name": d.get("farming_location") or "Karnataka",
                    "status": d.get("status") or "open",
                    "priority": d.get("priority") or "normal",
                    "message_count": d.get("message_count") or 1,
                    "created_at": d.get("created_at"),
                    "last_message_at": d.get("last_message_at") or d.get("created_at"),
                    "deleted_at": d.get("deleted_at"),
                    "deleted_by_name": d.get("deleted_by_name"),
                    "deleted_by_role": d.get("deleted_by_role"),
                    "deletion_reason": d.get("deletion_reason")
                }
                if q:
                    s_str = f"{item['farmer_name']} {item['subject']} {item['question']} {item['category']} {item['crop_name']} {item['location_name']}".lower()
                    if q not in s_str: continue
                records.append(item)

        elif module == "cropmatch":
            query = """
                SELECT cm.*, u.name as u_farmer_name
                FROM crop_match_evaluations cm
                LEFT JOIN users u ON cm.farmer_id = u.id
                WHERE 1=1
            """
            if status_filter == "active":
                query += " AND cm.status != 'deleted'"
            elif status_filter == "deleted":
                query += " AND cm.status = 'deleted'"
            query += " ORDER BY cm.id DESC, cm.created_at DESC"
            rows = conn.execute(query).fetchall()

            for r in rows:
                d = _row_to_dict(r)
                item = {
                    "id": d["id"],
                    "farmer_name": d.get("farmer_name") or d.get("u_farmer_name") or "Farmer User",
                    "location_name": d.get("location_name") or "Karnataka",
                    "agro_climatic_zone": d.get("agro_climatic_zone") or "General Agro-Climatic Zone",
                    "soil_type": d.get("soil_type") or "Loamy Soil",
                    "water_supply": d.get("water_supply") or "Irrigated",
                    "season": d.get("season") or "Kharif",
                    "duration_preference": d.get("duration_preference") or "Any Duration",
                    "top_crops_summary": d.get("top_crops_summary") or "Verified recommendations active",
                    "status": d.get("status") or "active",
                    "created_at": d.get("created_at"),
                    "deleted_at": d.get("deleted_at"),
                    "deleted_by_name": d.get("deleted_by_name"),
                    "deleted_by_role": d.get("deleted_by_role"),
                    "deletion_reason": d.get("deletion_reason")
                }
                if q:
                    s_str = f"{item['farmer_name']} {item['location_name']} {item['top_crops_summary']}".lower()
                    if q not in s_str: continue
                records.append(item)

        elif module == "weather":
            query = """
                SELECT id, title, message, category, severity, crop_name, expected_date,
                       days_until, status, created_at, updated_at,
                       deleted_by, deleted_by_name, deleted_by_role, deleted_at, deletion_reason
                FROM advisory_alerts
                WHERE 1=1
            """
            if status_filter == "active":
                query += " AND status NOT IN ('dismissed', 'deleted')"
            elif status_filter == "deleted":
                query += " AND status = 'deleted'"
            query += " ORDER BY id DESC, created_at DESC"
            rows = conn.execute(query).fetchall()

            for r in rows:
                d = _row_to_dict(r)
                item = {
                    "id": d["id"],
                    "title": d.get("title") or "Weather Alert",
                    "message": d.get("message") or "Agro-meteorological condition active.",
                    "category": d.get("category") or "Weather Warning",
                    "severity": d.get("severity") or "watch",
                    "crop_name": d.get("crop_name") or "General Field Crops",
                    "expected_date": d.get("expected_date") or "Current Season",
                    "status": d.get("status") or "generated",
                    "created_at": d.get("created_at"),
                    "deleted_at": d.get("deleted_at"),
                    "deleted_by_name": d.get("deleted_by_name"),
                    "deleted_by_role": d.get("deleted_by_role"),
                    "deletion_reason": d.get("deletion_reason")
                }
                if q and q not in (item["title"] + " " + item["message"]).lower(): continue
                records.append(item)

        elif module == "fertilizer":
            # Search custom nutrient management records in agri_info
            query = """
                SELECT id, title, category, content, audience, status,
                       created_by, updated_by, created_at, updated_at,
                       deleted_by, deleted_by_name, deleted_by_role, deleted_at, deletion_reason
                FROM agri_info
                WHERE category IN ('Soil Health', 'Fertilizer Guide', 'Nutrient Management')
                   OR title LIKE '%Fertilizer%' OR title LIKE '%Nutrient%'
            """
            if status_filter == "active":
                query += " AND status = 'published'"
            elif status_filter == "deleted":
                query += " AND status = 'deleted'"
            query += " ORDER BY id DESC, created_at DESC"
            rows = conn.execute(query).fetchall()

            for r in rows:
                d = _row_to_dict(r)
                content = d.get("content") or ""
                item = {
                    "id": d["id"],
                    "title": d["title"],
                    "category": "Nutrient Guide",
                    "guidelines": content[:180] + ("..." if len(content) > 180 else ""),
                    "status": d.get("status") or "published",
                    "created_at": d.get("created_at"),
                    "deleted_at": d.get("deleted_at"),
                    "deleted_by_name": d.get("deleted_by_name"),
                    "deleted_by_role": d.get("deleted_by_role"),
                    "deletion_reason": d.get("deletion_reason"),
                    "raw_content": content
                }
                if q and q not in (item["title"] + " " + item["guidelines"]).lower(): continue
                records.append(item)

        elif module == "forum":
            query = """
                SELECT p.id, p.farmer_id, p.title, p.category, p.content, p.status,
                       p.reply_count, p.is_official, p.created_at,
                       u.name as author_name
                FROM forum_posts p
                LEFT JOIN users u ON p.farmer_id = u.id
                WHERE 1=1
            """
            if status_filter == "active":
                query += " AND p.status != 'deleted'"
            elif status_filter == "deleted":
                query += " AND p.status = 'deleted'"
            query += " ORDER BY p.id DESC, p.created_at DESC"
            rows = conn.execute(query).fetchall()

            for r in rows:
                d = _row_to_dict(r)
                item = {
                    "id": d["id"],
                    "title": d["title"],
                    "category": d["category"],
                    "author_name": d.get("author_name") or "Community Member",
                    "content": d["content"][:160] + ("..." if len(d["content"]) > 160 else ""),
                    "reply_count": d.get("reply_count") or 0,
                    "status": d.get("status") or "active",
                    "created_at": d.get("created_at")
                }
                if q and q not in (item["title"] + " " + item["content"]).lower(): continue
                records.append(item)

        else:
            conn.close()
            return jsonify({"error": f"Unknown module '{module}'"}), 400

    except Exception as e:
        conn.close()
        return jsonify({"error": f"Database error querying {module}: {str(e)}"}), 500

    conn.close()
    return jsonify({
        "status": "success",
        "module": module,
        "filter": status_filter,
        "count": len(records),
        "records": records,
        "timestamp": now()
    })


# ==============================================================================
# 2. VIEW DETAILS OF A SPECIFIC RECORD
# ==============================================================================

@management_bp.route("/<module>/record/<int:rec_id>", methods=["GET"])
@role_required("officer", "admin")
def get_record_details(user, module, rec_id):
    if module == "personal_advisory":
        module = "advisory"
    elif module in ("community_forum", "community_farmer_forum"):
        module = "community_farmer"
    conn = get_conn()

    try:
        if module in ("mandi", "schemes", "news", "fertilizer"):
            row = conn.execute("SELECT * FROM agri_info WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Record not found."}), 404
            d = _row_to_dict(row)
            # Fetch who created it if user_id exists
            creator = conn.execute("SELECT name, email, role FROM users WHERE id=?", (d.get("created_by"),)).fetchone()
            d["creator_info"] = _row_to_dict(creator)

        elif module == "marketplace":
            row = conn.execute("SELECT * FROM marketplace_listings WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Marketplace listing not found."}), 404
            d = _row_to_dict(row)

        elif module == "disease":
            row = conn.execute("""
                SELECT d.*, u.name as farmer_name, u.phone as farmer_phone, u.location as farmer_location, u.email as farmer_email
                FROM disease_scans d
                LEFT JOIN users u ON d.user_id = u.id
                WHERE d.id=?
            """, (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Disease scan not found."}), 404
            d = _row_to_dict(row)

        elif module == "advisory":
            row = conn.execute("""
                SELECT a.*, u.name as farmer_name, u.phone as farmer_phone, u.email as farmer_email
                FROM personal_advisories a
                LEFT JOIN users u ON a.farmer_id = u.id
                WHERE a.id=?
            """, (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Personal advisory record not found."}), 404
            d = _row_to_dict(row)
            # Parse advisory report json if present
            try:
                d["advisory_report_parsed"] = json.loads(d.get("advisory_report_json") or "{}")
            except Exception:
                d["advisory_report_parsed"] = {}

            # Also fetch guidance records
            guidance = conn.execute("SELECT * FROM officer_advisory_guidance WHERE advisory_id=? ORDER BY created_at DESC", (rec_id,)).fetchall()
            d["guidance_records"] = [_row_to_dict(g) for g in guidance]

        elif module == "community_farmer":
            row = conn.execute("""
                SELECT c.*, u.name as farmer_name, u.phone as farmer_phone, u.email as farmer_email
                FROM community_conversations c
                LEFT JOIN users u ON c.farmer_id = u.id
                WHERE c.id=?
            """, (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Community conversation not found."}), 404
            d = _row_to_dict(row)
            messages = conn.execute("SELECT * FROM community_messages WHERE conversation_id=? ORDER BY created_at ASC", (rec_id,)).fetchall()
            d["messages"] = [_row_to_dict(m) for m in messages]

        elif module == "cropmatch":
            row = conn.execute("""
                SELECT cm.*, u.name as u_farmer_name, u.email as u_farmer_email
                FROM crop_match_evaluations cm
                LEFT JOIN users u ON cm.farmer_id = u.id
                WHERE cm.id=?
            """, (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Crop match evaluation not found."}), 404
            d = _row_to_dict(row)
            try:
                d["results_parsed"] = json.loads(d.get("results_json") or "{}")
            except Exception:
                d["results_parsed"] = {}

        elif module == "weather":
            row = conn.execute("SELECT * FROM advisory_alerts WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Weather alert not found."}), 404
            d = _row_to_dict(row)

        elif module == "forum":
            row = conn.execute("""
                SELECT p.*, u.name as author_name, u.role as author_role,
                       u.phone as author_phone, u.location as author_location, u.email as author_email
                FROM forum_posts p
                LEFT JOIN users u ON p.farmer_id = u.id
                WHERE p.id=?
            """, (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Forum post not found."}), 404
            d = _row_to_dict(row)
            replies = conn.execute("""
                SELECT r.id, r.post_id, r.user_id, r.content, r.is_official, r.status, r.created_at, r.updated_at,
                       COALESCE(r.author_name, u.name, 'Community Member') as user_name,
                       COALESCE(r.author_role, u.role, 'farmer') as user_role
                FROM forum_replies r
                LEFT JOIN users u ON r.user_id = u.id
                WHERE r.post_id=? AND (r.status IS NULL OR r.status != 'deleted')
                ORDER BY r.created_at ASC, r.id ASC
            """, (rec_id,)).fetchall()
            d["replies"] = [_row_to_dict(r) for r in replies]

        else:
            conn.close()
            return jsonify({"error": f"Unknown module '{module}'"}), 400

    except Exception as e:
        conn.close()
        return jsonify({"error": f"Database error: {str(e)}"}), 500

    conn.close()
    return jsonify({
        "status": "success",
        "module": module,
        "record": d
    })


# ==============================================================================
# 3. DELETE RECORD (SOFT-DELETE WITH AUDIT TRAIL)
# ==============================================================================

@management_bp.route("/<module>/record/<int:rec_id>", methods=["DELETE"])
@role_required("officer", "admin")
def delete_record(user, module, rec_id):
    if module == "personal_advisory":
        module = "advisory"
    elif module in ("community_forum", "community_farmer_forum"):
        module = "community_farmer"
    """
    Safely delete / soft-delete a record from the database.
    Immediately removes the information from Farmer views while preserving
    complete audit history and enabling Admin inspection and restoration.
    """
    d = request.get_json(silent=True) or {}
    reason = (d.get("reason") or "Authorized removal by staff").strip()

    conn = get_conn()

    try:
        record_title = f"{module} #{rec_id}"

        if module in ("mandi", "schemes", "news", "fertilizer"):
            row = conn.execute("SELECT title FROM agri_info WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Record not found."}), 404
            record_title = row["title"]
            conn.execute("""
                UPDATE agri_info
                SET status = 'deleted',
                    deleted_at = ?,
                    deleted_by = ?,
                    deleted_by_name = ?,
                    deleted_by_role = ?,
                    deletion_reason = ?
                WHERE id = ?
            """, (now(), user["id"], user["name"], user["role"], reason, rec_id))

        elif module == "marketplace":
            row = conn.execute("SELECT title FROM marketplace_listings WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Marketplace listing not found."}), 404
            record_title = row["title"]
            conn.execute("""
                UPDATE marketplace_listings
                SET status = 'deleted',
                    availability = 'unavailable',
                    deleted_at = ?,
                    deleted_by = ?,
                    deleted_by_name = ?,
                    deleted_by_role = ?,
                    deletion_reason = ?
                WHERE id = ?
            """, (now(), user["id"], user["name"], user["role"], reason, rec_id))

        elif module == "disease":
            row = conn.execute("SELECT crop, condition FROM disease_scans WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Disease scan not found."}), 404
            record_title = f"Scan #{rec_id} ({row['crop']} - {row['condition']})"
            conn.execute("""
                UPDATE disease_scans
                SET status = 'deleted',
                    deleted_at = ?,
                    deleted_by = ?,
                    deleted_by_name = ?,
                    deleted_by_role = ?,
                    deletion_reason = ?
                WHERE id = ?
            """, (now(), user["id"], user["name"], user["role"], reason, rec_id))

        elif module == "advisory":
            row = conn.execute("SELECT crop_name, location_name FROM personal_advisories WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Personal advisory record not found."}), 404
            record_title = f"Advisory #{rec_id} ({row['crop_name']} in {row['location_name']})"
            conn.execute("""
                UPDATE personal_advisories
                SET status = 'deleted',
                    deleted_at = ?,
                    deleted_by = ?,
                    deleted_by_name = ?,
                    deleted_by_role = ?,
                    deletion_reason = ?
                WHERE id = ?
            """, (now(), user["id"], user["name"], user["role"], reason, rec_id))

        elif module == "community_farmer":
            row = conn.execute("SELECT subject FROM community_conversations WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Community conversation not found."}), 404
            record_title = f"Conversation #{rec_id} ('{row['subject']}')"
            conn.execute("""
                UPDATE community_conversations
                SET status = 'deleted',
                    deleted_at = ?,
                    deleted_by = ?,
                    deleted_by_name = ?,
                    deleted_by_role = ?,
                    deletion_reason = ?
                WHERE id = ?
            """, (now(), user["id"], user["name"], user["role"], reason, rec_id))

        elif module == "cropmatch":
            row = conn.execute("SELECT location_name, top_crops_summary FROM crop_match_evaluations WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Crop match evaluation not found."}), 404
            record_title = f"Crop Match #{rec_id} ({row['location_name']})"
            conn.execute("""
                UPDATE crop_match_evaluations
                SET status = 'deleted',
                    deleted_at = ?,
                    deleted_by = ?,
                    deleted_by_name = ?,
                    deleted_by_role = ?,
                    deletion_reason = ?
                WHERE id = ?
            """, (now(), user["id"], user["name"], user["role"], reason, rec_id))

        elif module == "weather":
            row = conn.execute("SELECT title FROM advisory_alerts WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Weather alert not found."}), 404
            record_title = row["title"]
            conn.execute("""
                UPDATE advisory_alerts
                SET status = 'deleted',
                    deleted_at = ?,
                    deleted_by = ?,
                    deleted_by_name = ?,
                    deleted_by_role = ?,
                    deletion_reason = ?
                WHERE id = ?
            """, (now(), user["id"], user["name"], user["role"], reason, rec_id))

        elif module == "forum":
            row = conn.execute("SELECT title FROM forum_posts WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Forum post not found."}), 404
            record_title = row["title"]
            conn.execute("UPDATE forum_posts SET status='deleted', updated_at=? WHERE id=?", (now(), rec_id))

        else:
            conn.close()
            return jsonify({"error": f"Unknown module '{module}'"}), 400

        conn.commit()
        conn.close()

        # Audit trail logging
        audit_details = f"Deleted {module} record #{rec_id} ('{record_title}') by {user['role']} {user['name']}. Reason: {reason}"
        write_audit(user, "DELETE", module, rec_id, audit_details)

        return jsonify({
            "success": True,
            "message": f"{record_title} has been removed from active farmer views.",
            "record_id": rec_id,
            "module": module,
            "deleted_by": user["name"],
            "deleted_at": now()
        })

    except Exception as e:
        conn.close()
        return jsonify({"error": f"Failed to delete record: {str(e)}"}), 500


# ==============================================================================
# 3B. EDIT / UPDATE RECORD (OFFICER & ADMIN)
# ==============================================================================

@management_bp.route("/<module>/record/<int:rec_id>", methods=["PUT"])
@role_required("officer", "admin")
def update_record(user, module, rec_id):
    if module == "personal_advisory":
        module = "advisory"
    elif module in ("community_forum", "community_farmer_forum"):
        module = "community_farmer"
    """
    Update an existing record across modules.
    Enforces role validation, persists changes, and logs to central audit trail.
    """
    payload = request.get_json(silent=True) or request.form or {}
    conn = get_conn()
    updated_fields = []

    try:
        if module == "community_farmer":
            row = conn.execute("SELECT * FROM community_conversations WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Conversation not found."}), 404
            
            allowed = ["status", "priority", "category", "crop_name", "farming_location", "subject"]
            updates = []
            vals = []
            for field in allowed:
                if field in payload and payload[field] is not None:
                    val = str(payload[field]).strip()
                    if field == "status" and val not in ("open", "in_progress", "answered", "waiting_for_farmer", "resolved", "closed", "deleted"):
                        continue
                    if field == "priority" and val not in ("low", "normal", "high", "urgent"):
                        continue
                    updates.append(f"{field} = ?")
                    vals.append(val)
                    updated_fields.append(f"{field}='{val}'")
            
            if updates:
                updates.append("updated_at = ?")
                vals.append(now())
                vals.append(rec_id)
                conn.execute(f"UPDATE community_conversations SET {', '.join(updates)} WHERE id=?", vals)

        elif module in ("mandi", "schemes", "news", "fertilizer"):
            row = conn.execute("SELECT * FROM agri_info WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Record not found."}), 404
            
            title = (payload.get("title") or row["title"]).strip()
            category = (payload.get("category") or row["category"]).strip()
            content = payload.get("content") or payload.get("raw_content") or row["content"]
            
            # If mandi fields provided, rebuild content cleanly
            if module == "mandi":
                commodity = payload.get("commodity") or title.split("Rates")[0].replace("(", "").replace(")", "").strip()
                variety = payload.get("variety") or "Standard Grade"
                mandi_yard = payload.get("mandi") or "Karnataka APMC Yard"
                district = payload.get("district") or "Karnataka"
                state = payload.get("state") or "Karnataka"
                modal_price = payload.get("modal_price") or "Market Rate Active"
                min_price = payload.get("min_price") or "—"
                max_price = payload.get("max_price") or "—"
                title = f"{commodity} ({variety}) Rates - {mandi_yard}"
                content = f"Commodity: {commodity} | Variety: {variety} | Mandi: {mandi_yard} | District: {district} | State: {state} | Min Price: {min_price} | Max Price: {max_price} | Modal Price: {modal_price}"
                updated_fields.extend(["title", "commodity", "modal_price", "mandi"])
            elif module == "schemes":
                dept = payload.get("department") or "Department of Agriculture"
                benefits = payload.get("benefits") or "Financial assistance"
                elig = payload.get("eligibility") or "Registered farmers"
                content = f"Department: {dept} | Benefits: {benefits} | Eligibility: {elig}"
                updated_fields.extend(["title", "category", "benefits"])
            else:
                updated_fields.extend(["title", "content"])
            
            conn.execute("""
                UPDATE agri_info
                SET title = ?, category = ?, content = ?, updated_by = ?, updated_at = ?
                WHERE id = ?
            """, (title, category, content, user["id"], now(), rec_id))

        elif module == "marketplace":
            row = conn.execute("SELECT * FROM marketplace_listings WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Marketplace listing not found."}), 404
            
            title = (payload.get("title") or row["title"]).strip()
            category = (payload.get("category") or row["category"]).strip()
            brand = payload.get("brand") or row["brand"]
            package_size = payload.get("package_size") or row["package_size"]
            seller_name = payload.get("seller_name") or row["seller_name"]
            seller_contact = payload.get("seller_contact") or row["seller_contact"]
            location_name = payload.get("location_name") or row["location_name"]
            district = payload.get("district") or row["district"]
            price_min = payload.get("price_min") if payload.get("price_min") is not None else row["price_min"]
            price_max = payload.get("price_max") if payload.get("price_max") is not None else row["price_max"]
            price_unit = payload.get("price_unit") or row["price_unit"]
            availability = payload.get("availability") or row["availability"]
            description = payload.get("description") or row["description"]
            
            conn.execute("""
                UPDATE marketplace_listings
                SET title=?, category=?, brand=?, package_size=?, seller_name=?, seller_contact=?,
                    location_name=?, district=?, price_min=?, price_max=?, price_unit=?,
                    availability=?, description=?, updated_by=?, updated_at=?
                WHERE id=?
            """, (title, category, brand, package_size, seller_name, seller_contact,
                  location_name, district, price_min, price_max, price_unit,
                  availability, description, user["id"], now(), rec_id))
            updated_fields.extend(["title", "price", "availability", "seller"])

        elif module == "weather":
            row = conn.execute("SELECT * FROM advisory_alerts WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Weather alert not found."}), 404
            title = (payload.get("title") or row["title"]).strip()
            message = (payload.get("message") or row["message"]).strip()
            severity = payload.get("severity") or row["severity"]
            crop_name = payload.get("crop_name") or row["crop_name"]
            expected_date = payload.get("expected_date") or row["expected_date"]
            conn.execute("""
                UPDATE advisory_alerts
                SET title=?, message=?, severity=?, crop_name=?, expected_date=?, updated_at=?
                WHERE id=?
            """, (title, message, severity, crop_name, expected_date, now(), rec_id))
            updated_fields.extend(["title", "severity", "message"])

        elif module == "disease":
            row = conn.execute("SELECT * FROM disease_scans WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Disease scan not found."}), 404
            crop = payload.get("crop") or row["crop"]
            condition = payload.get("condition") or row["condition"]
            symptoms = payload.get("symptoms") or row["symptoms"]
            conn.execute("UPDATE disease_scans SET crop=?, condition=?, symptoms=? WHERE id=?",
                         (crop, condition, symptoms, rec_id))
            updated_fields.extend(["crop", "condition"])

        elif module == "advisory":
            row = conn.execute("SELECT * FROM personal_advisories WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Personal advisory record not found."}), 404
            crop_name = (payload.get("crop_name") or row["crop_name"]).strip()
            crop_stage = (payload.get("crop_stage") or row["crop_stage"]).strip()
            soil_type = (payload.get("soil_type") or row["soil_type"]).strip()
            water_supply = (payload.get("water_supply") or row["water_supply"]).strip()
            wf_status = (payload.get("workflow_status") or row["workflow_status"]).strip()
            location_name = (payload.get("location_name") or row["location_name"]).strip()
            conn.execute("""
                UPDATE personal_advisories
                SET crop_name=?, crop_stage=?, soil_type=?, water_supply=?, workflow_status=?, location_name=?, updated_at=?
                WHERE id=?
            """, (crop_name, crop_stage, soil_type, water_supply, wf_status, location_name, now(), rec_id))
            updated_fields.extend(["crop_name", "crop_stage", "workflow_status"])

        elif module == "cropmatch":
            row = conn.execute("SELECT * FROM crop_match_evaluations WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Crop match evaluation not found."}), 404
            summary = payload.get("top_crops_summary") or row["top_crops_summary"]
            soil = payload.get("soil_type") or row["soil_type"]
            water = payload.get("water_supply") or row["water_supply"]
            season = payload.get("season") or row["season"]
            conn.execute("""
                UPDATE crop_match_evaluations
                SET top_crops_summary=?, soil_type=?, water_supply=?, season=?
                WHERE id=?
            """, (summary, soil, water, season, rec_id))
            updated_fields.extend(["top_crops_summary", "season"])

        elif module == "forum":
            row = conn.execute("SELECT * FROM forum_posts WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Forum post not found."}), 404
            title = payload.get("title") or row["title"]
            category = payload.get("category") or row["category"]
            content = payload.get("content") or row["content"]
            conn.execute("UPDATE forum_posts SET title=?, category=?, content=?, updated_at=? WHERE id=?",
                         (title, category, content, now(), rec_id))
            updated_fields.extend(["title", "category"])

        else:
            conn.close()
            return jsonify({"error": f"Editing module '{module}' is not supported."}), 400

        conn.commit()
        conn.close()

        # Audit log entry
        audit_details = f"Edited {module} #{rec_id} by {user['role']} {user['name']}. Updated: {', '.join(updated_fields) if updated_fields else 'details updated'}."
        write_audit(user, "UPDATE", module, rec_id, audit_details)

        return jsonify({
            "success": True,
            "message": f"{module.capitalize()} record #{rec_id} has been successfully updated.",
            "record_id": rec_id,
            "module": module,
            "updated_by": user["name"],
            "updated_at": now()
        })

    except Exception as e:
        conn.close()
        return jsonify({"error": f"Failed to update record: {str(e)}"}), 500


# ==============================================================================
# 3C. REPLY TO COMMUNITY FARMER CONVERSATION (OFFICER & ADMIN)
# ==============================================================================

@management_bp.route("/community_farmer/record/<int:rec_id>/reply", methods=["POST"])
@role_required("officer", "admin")
def post_community_reply(user, rec_id):
    """
    Dedicated reply endpoint for Officer and Admin.
    Posts reply into community_messages with real sender identity,
    updates conversation status, marks farmer_unread=1, and audits action.
    """
    d = request.get_json(silent=True) or request.form or {}
    message_text = (d.get("message") or d.get("reply_text") or "").strip()
    status_change = (d.get("status") or "answered").strip().lower()

    if not message_text:
        return jsonify({"error": "Reply message cannot be empty."}), 400

    conn = get_conn()
    try:
        conv = conn.execute("SELECT * FROM community_conversations WHERE id=?", (rec_id,)).fetchone()
        if not conv:
            conn.close()
            return jsonify({"error": "Community conversation not found."}), 404

        timestamp = now()
        cur = conn.cursor()

        # Insert reply message with actual authenticated officer/admin name and role
        cur.execute("""
            INSERT INTO community_messages (
                conversation_id, sender_id, sender_role, sender_name,
                message_text, image_path, document_name, created_at
            ) VALUES (?, ?, ?, ?, ?, NULL, NULL, ?)
        """, (
            rec_id, user["id"], user["role"], user["name"],
            message_text, timestamp
        ))
        msg_id = cur.lastrowid

        # Update conversation status and timestamps
        new_status = status_change if status_change in ("open", "in_progress", "answered", "waiting_for_farmer", "resolved", "closed") else "answered"
        assigned_officer_id = conv["assigned_officer_id"] or (user["id"] if user["role"] == "officer" else None)

        conn.execute("""
            UPDATE community_conversations
            SET status = ?,
                assigned_officer_id = ?,
                last_message_at = ?,
                farmer_unread = 1,
                staff_unread = 0,
                updated_at = ?
            WHERE id = ?
        """, (new_status, assigned_officer_id, timestamp, timestamp, rec_id))

        conn.commit()
        conn.close()

        # Audit trail
        audit_details = f"Replied to question #{rec_id} ('{conv['subject']}') by {user['role']} {user['name']}. Status set to: {new_status}"
        write_audit(user, "COMMUNITY_REPLY", "community_conversations", rec_id, audit_details)

        return jsonify({
            "success": True,
            "message": f"Reply successfully sent to farmer by {user['name']}.",
            "conversation_id": rec_id,
            "reply": {
                "id": msg_id,
                "conversation_id": rec_id,
                "sender_id": user["id"],
                "sender_name": user["name"],
                "sender_role": user["role"],
                "message_text": message_text,
                "created_at": timestamp
            },
            "new_status": new_status
        })

    except Exception as e:
        conn.close()
        return jsonify({"error": f"Failed to post reply: {str(e)}"}), 500


@management_bp.route("/forum/record/<int:rec_id>/reply", methods=["POST"])
@role_required("officer", "admin")
def post_forum_reply(user, rec_id):
    """
    Dedicated reply endpoint for Officer and Admin on Community Forum Discussions.
    Saves reply permanently in forum_replies with authenticated Officer/Admin name,
    role, is_official=1, updates forum_posts reply_count, and logs audit record.
    """
    d = request.get_json(silent=True) or request.form or {}
    message_text = (d.get("message") or d.get("reply_text") or d.get("content") or "").strip()

    if not message_text:
        return jsonify({"error": "Reply message cannot be empty."}), 400
    if len(message_text) < 3:
        return jsonify({"error": "Reply must be at least 3 characters."}), 400

    conn = get_conn()
    try:
        post = conn.execute("SELECT * FROM forum_posts WHERE id=?", (rec_id,)).fetchone()
        if not post:
            conn.close()
            return jsonify({"error": "Forum discussion post not found."}), 404

        if post["status"] == "deleted":
            conn.close()
            return jsonify({"error": "Cannot reply to a deleted discussion."}), 400

        timestamp = now()
        cur = conn.cursor()

        # Insert reply into forum_replies with actual authenticated Officer/Admin identity
        cur.execute("""
            INSERT INTO forum_replies (
                post_id, user_id, author_name, author_role,
                content, is_official, status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, 1, 'active', ?, ?)
        """, (
            rec_id, user["id"], user["name"], user["role"],
            message_text, timestamp, timestamp
        ))
        reply_id = cur.lastrowid

        # Update forum_posts reply_count and updated_at
        conn.execute("""
            UPDATE forum_posts
            SET reply_count = reply_count + 1,
                updated_at = ?
            WHERE id = ?
        """, (timestamp, rec_id))

        conn.commit()
        conn.close()

        # Audit trail
        audit_details = f"Official reply #{reply_id} posted to forum discussion #{rec_id} ('{post['title']}') by {user['role']} {user['name']}"
        write_audit(user, "FORUM_OFFICER_REPLY", "forum_replies", reply_id, audit_details)

        return jsonify({
            "success": True,
            "message": f"Reply successfully posted to discussion by {user['name']}.",
            "discussion_id": rec_id,
            "reply": {
                "id": reply_id,
                "post_id": rec_id,
                "user_id": user["id"],
                "author_name": user["name"],
                "author_role": user["role"],
                "user_name": user["name"],
                "user_role": user["role"],
                "content": message_text,
                "is_official": True,
                "created_at": timestamp,
                "updated_at": timestamp
            }
        })

    except Exception as e:
        conn.close()
        return jsonify({"error": f"Failed to post forum reply: {str(e)}"}), 500


# ==============================================================================
# 4. RESTORE RECORD (ADMIN PERMISSION ONLY)
# ==============================================================================

@management_bp.route("/<module>/record/<int:rec_id>/restore", methods=["POST"])
@role_required("admin")
def restore_record(user, module, rec_id):
    if module == "personal_advisory":
        module = "advisory"
    elif module in ("community_forum", "community_farmer_forum"):
        module = "community_farmer"
    """
    Restore a soft-deleted record back to active / published status.
    Immediately makes the information visible again in Farmer and Officer views.
    """
    conn = get_conn()

    try:
        record_title = f"{module} #{rec_id}"

        if module in ("mandi", "schemes", "news", "fertilizer"):
            row = conn.execute("SELECT title FROM agri_info WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Record not found."}), 404
            record_title = row["title"]
            conn.execute("""
                UPDATE agri_info
                SET status = 'published',
                    deleted_at = NULL,
                    deleted_by = NULL,
                    deleted_by_name = NULL,
                    deleted_by_role = NULL,
                    deletion_reason = NULL,
                    updated_at = ?
                WHERE id = ?
            """, (now(), rec_id))

        elif module == "marketplace":
            row = conn.execute("SELECT title FROM marketplace_listings WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Marketplace listing not found."}), 404
            record_title = row["title"]
            conn.execute("""
                UPDATE marketplace_listings
                SET status = 'published',
                    availability = 'available',
                    deleted_at = NULL,
                    deleted_by = NULL,
                    deleted_by_name = NULL,
                    deleted_by_role = NULL,
                    deletion_reason = NULL,
                    updated_at = ?
                WHERE id = ?
            """, (now(), rec_id))

        elif module == "disease":
            row = conn.execute("SELECT crop, condition FROM disease_scans WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Disease scan not found."}), 404
            record_title = f"Scan #{rec_id} ({row['crop']})"
            conn.execute("""
                UPDATE disease_scans
                SET status = 'completed',
                    deleted_at = NULL,
                    deleted_by = NULL,
                    deleted_by_name = NULL,
                    deleted_by_role = NULL,
                    deletion_reason = NULL
                WHERE id = ?
            """, (rec_id,))

        elif module == "advisory":
            row = conn.execute("SELECT crop_name FROM personal_advisories WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Personal advisory record not found."}), 404
            record_title = f"Advisory #{rec_id} ({row['crop_name']})"
            conn.execute("""
                UPDATE personal_advisories
                SET status = 'ready_for_review',
                    deleted_at = NULL,
                    deleted_by = NULL,
                    deleted_by_name = NULL,
                    deleted_by_role = NULL,
                    deletion_reason = NULL,
                    updated_at = ?
                WHERE id = ?
            """, (now(), rec_id))

        elif module == "community_farmer":
            row = conn.execute("SELECT subject FROM community_conversations WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Community conversation not found."}), 404
            record_title = f"Conversation #{rec_id}"
            conn.execute("""
                UPDATE community_conversations
                SET status = 'open',
                    deleted_at = NULL,
                    deleted_by = NULL,
                    deleted_by_name = NULL,
                    deleted_by_role = NULL,
                    deletion_reason = NULL,
                    updated_at = ?
                WHERE id = ?
            """, (now(), rec_id))

        elif module == "cropmatch":
            row = conn.execute("SELECT location_name FROM crop_match_evaluations WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Crop match evaluation not found."}), 404
            record_title = f"Crop Match #{rec_id}"
            conn.execute("""
                UPDATE crop_match_evaluations
                SET status = 'active',
                    deleted_at = NULL,
                    deleted_by = NULL,
                    deleted_by_name = NULL,
                    deleted_by_role = NULL,
                    deletion_reason = NULL
                WHERE id = ?
            """, (rec_id,))

        elif module == "weather":
            row = conn.execute("SELECT title FROM advisory_alerts WHERE id=?", (rec_id,)).fetchone()
            if not row:
                conn.close()
                return jsonify({"error": "Weather alert not found."}), 404
            record_title = row["title"]
            conn.execute("""
                UPDATE advisory_alerts
                SET status = 'generated',
                    deleted_at = NULL,
                    deleted_by = NULL,
                    deleted_by_name = NULL,
                    deleted_by_role = NULL,
                    deletion_reason = NULL,
                    updated_at = ?
                WHERE id = ?
            """, (now(), rec_id))

        elif module == "forum":
            conn.execute("UPDATE forum_posts SET status='active', updated_at=? WHERE id=?", (now(), rec_id))

        else:
            conn.close()
            return jsonify({"error": f"Unknown module '{module}'"}), 400

        conn.commit()
        conn.close()

        # Audit trail logging
        audit_details = f"Restored {module} record #{rec_id} ('{record_title}') to active status by Admin {user['name']}."
        write_audit(user, "RESTORE", module, rec_id, audit_details)

        return jsonify({
            "success": True,
            "message": f"{record_title} has been restored and returned to active farmer views.",
            "record_id": rec_id,
            "module": module,
            "restored_by": user["name"],
            "restored_at": now()
        })

    except Exception as e:
        conn.close()
        return jsonify({"error": f"Failed to restore record: {str(e)}"}), 500


# ==============================================================================
# 5. AUDIT HISTORY FOR A MODULE
# ==============================================================================

@management_bp.route("/<module>/audit", methods=["GET"])
@role_required("officer", "admin")
def get_module_audit(user, module):
    if module == "personal_advisory":
        module = "advisory"
    elif module in ("community_forum", "community_farmer_forum"):
        module = "community_farmer"
    conn = get_conn()

    # Search audit_log for entity matching module or details mentioning module
    search_terms = [module]
    if module == "mandi": search_terms.extend(["agri_info", "market_price", "mandi"])
    elif module == "schemes": search_terms.extend(["agri_info", "scheme"])
    elif module == "news": search_terms.extend(["agri_info", "news"])
    elif module == "marketplace": search_terms.extend(["marketplace_listings", "marketplace_orders"])
    elif module == "disease": search_terms.extend(["disease_scan", "disease_advisory"])
    elif module == "advisory": search_terms.extend(["personal_advisories", "officer_advisory_guidance"])
    elif module == "community_farmer": search_terms.extend(["community_conversations", "community_messages"])
    elif module == "cropmatch": search_terms.extend(["crop_match_evaluations"])
    elif module == "weather": search_terms.extend(["advisory_alerts"])
    elif module == "fertilizer": search_terms.extend(["agri_info", "fertilizer"])
    elif module == "forum": search_terms.extend(["forum_posts", "forum_replies"])

    placeholders = ",".join(["?" for _ in search_terms])
    query = f"""
        SELECT id, user_id, user_name, user_role, action, entity, entity_id, details, timestamp
        FROM audit_log
        WHERE entity IN ({placeholders}) OR details LIKE ?
        ORDER BY timestamp DESC
        LIMIT 100
    """
    params = list(search_terms) + [f"%{module}%"]

    rows = conn.execute(query, params).fetchall()
    conn.close()

    logs = [_row_to_dict(r) for r in rows]
    return jsonify({
        "status": "success",
        "module": module,
        "count": len(logs),
        "audit_logs": logs
    })
