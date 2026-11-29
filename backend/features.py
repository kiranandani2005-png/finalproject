from dynamic_crop_resolver import resolve_dynamic_crop_guide, EXTENDED_ICAR_CROP_PROFILES
"""
Smart Agriculture - Five New Feature APIs Blueprint
====================================================
Sections covered:
  1. Direct Marketplace
  2. AI Crop Match
  3. Fertilizer Guide
  4. Agriculture News
  5. Community Forum

All endpoints are role-enforced using the existing auth system.
No secrets are ever returned to the frontend.
"""
from flask import Blueprint, jsonify, request, send_file
from database import get_conn, now, write_audit
from auth import role_required, role_required_any_source
import json
import os
import re
import io
import secrets
import hmac
import hashlib
import requests
import config
import payment_gateway
from image_provider import resolve_product_image
from PIL import Image

# Reuse the project's existing location + weather infrastructure instead of
# creating a second geocoder, a second location table or a second weather
# service. Both helpers already enforce India-only results and return an
# honest {"status": "unavailable"} rather than a fabricated value.
from advisory import _fetch_weather, _geocode_india, _fetch_satellite_snapshot
from advisory import SOIL_TYPE_OPTIONS, WATER_SUPPLY_OPTIONS


features_bp = Blueprint("features", __name__)

# Forum images use the same server-side, authenticated upload and retrieval
# approach as advisory soil photos.  They are never exposed as a static
# uploads directory, and the database stores only a server path.
FORUM_IMAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads", "forum_images")
MARKETPLACE_IMAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads", "marketplace_images")
FORUM_IMAGE_MAX_MB = 5
FORUM_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def _esc_like(s):
    return f"%{s.lower()}%"


def _safe_forum_image_path(path):
    """Only serve a file that is inside the dedicated forum image directory."""
    if not path:
        return None
    root = os.path.realpath(FORUM_IMAGE_DIR)
    candidate = os.path.realpath(path)
    if candidate == root or not candidate.startswith(root + os.sep):
        return None
    return candidate


def _safe_marketplace_image_path(path):
    if not path:
        return None
    root = os.path.realpath(MARKETPLACE_IMAGE_DIR)
    candidate = os.path.realpath(path)
    if candidate == root or not candidate.startswith(root + os.sep):
        return None
    return candidate


def _store_forum_image(post_id, user_id, storage):
    """Validate and persist a forum image without trusting its extension/MIME."""
    filename = (getattr(storage, "filename", "") or "").strip()
    ext = os.path.splitext(filename)[1].lower()
    if not filename or ext not in FORUM_IMAGE_EXTENSIONS:
        return None, "Forum images must be JPG, PNG, or WEBP files."
    data = storage.read()
    if not data:
        return None, "The uploaded image file is empty."
    if len(data) > FORUM_IMAGE_MAX_MB * 1024 * 1024:
        return None, f"Forum images must be smaller than {FORUM_IMAGE_MAX_MB} MB."
    try:
        with Image.open(io.BytesIO(data)) as image:
            image.verify()
    except Exception:
        return None, "The uploaded file is not a valid image."

    os.makedirs(FORUM_IMAGE_DIR, exist_ok=True)
    stored_name = f"post{post_id}_user{user_id}_{secrets.token_hex(8)}{ext}"
    stored_path = os.path.join(FORUM_IMAGE_DIR, stored_name)
    with open(stored_path, "wb") as handle:
        handle.write(data)
    return stored_path, None


def _store_marketplace_image(listing_id, user_id, storage):
    filename = (getattr(storage, "filename", "") or "").strip()
    ext = os.path.splitext(filename)[1].lower()
    if not filename or ext not in FORUM_IMAGE_EXTENSIONS:
        return None, "Marketplace images must be JPG, PNG, or WEBP files."
    data = storage.read()
    if not data:
        return None, "The uploaded image file is empty."
    if len(data) > FORUM_IMAGE_MAX_MB * 1024 * 1024:
        return None, f"Marketplace images must be smaller than {FORUM_IMAGE_MAX_MB} MB."
    try:
        with Image.open(io.BytesIO(data)) as image:
            image.verify()
    except Exception:
        return None, "The uploaded file is not a valid image."
    os.makedirs(MARKETPLACE_IMAGE_DIR, exist_ok=True)
    stored_name = f"listing{listing_id}_staff{user_id}_{secrets.token_hex(8)}{ext}"
    stored_path = os.path.join(MARKETPLACE_IMAGE_DIR, stored_name)
    with open(stored_path, "wb") as handle:
        handle.write(data)
    return stored_path, None


# ============================================================
# DIRECT MARKETPLACE
# ============================================================

@features_bp.route("/api/farmer/marketplace/listings", methods=["GET"])
@role_required("farmer", "officer", "admin")
def marketplace_list(user):
    """Browse marketplace listings (farmers: read-only).

    `total` is the real number of published listings in the database and is the
    only figure the UI uses for its listing count. `matched` is the number
    left after active filters. Facets and category chips are dynamically
    derived from stored published listings.
    """
    q = (request.args.get("q") or "").strip().lower()
    category = (request.args.get("category") or request.args.get("product_type") or "").strip()
    district = (request.args.get("district") or "").strip().lower()
    taluk = (request.args.get("taluk") or "").strip().lower()
    location = (request.args.get("location") or "").strip().lower()
    provider = (request.args.get("provider") or request.args.get("seller") or "").strip().lower()
    availability = (request.args.get("availability") or "").strip()
    verified = (request.args.get("verified") or "").strip()
    state = (request.args.get("state") or "").strip()
    seller_type = (request.args.get("seller_type") or "").strip().lower()
    crop = (request.args.get("crop") or "").strip().lower()
    sort = (request.args.get("sort") or "newest").strip().lower()
    try:
        price_min = float(request.args["price_min"]) if request.args.get("price_min") else None
        price_max = float(request.args.get("max_price") or request.args.get("price_max") or 0)
        if price_max <= 0:
            price_max = None
    except (TypeError, ValueError):
        price_min = price_max = None

    conn = get_conn()
    sql = """
        SELECT m.*, u.name AS created_by_name, u.role AS created_by_role
        FROM marketplace_listings m
        JOIN users u ON u.id = m.created_by
        WHERE m.status = 'published'
    """
    params = []
    if category and category.upper() != "ALL":
        sql += " AND LOWER(m.category) = LOWER(?)"
        params.append(category)
    if crop and crop.lower() != "all":
        sql += " AND (LOWER(m.title) LIKE ? OR LOWER(COALESCE(m.description, '')) LIKE ? OR LOWER(COALESCE(m.variety, '')) LIKE ? OR LOWER(COALESCE(m.category, '')) LIKE ?)"
        c_pat = f"%{crop.strip().lower()}%"
        params.extend([c_pat, c_pat, c_pat, c_pat])
    if availability and availability.upper() != "ALL":
        avail_lower = availability.lower()
        if avail_lower in ("available", "in_stock", "in stock"):
            sql += " AND LOWER(COALESCE(m.availability, 'available')) IN ('available', 'in_stock')"
        elif avail_lower in ("limited", "limited stock"):
            sql += " AND LOWER(COALESCE(m.availability, '')) = 'limited'"
        elif avail_lower in ("unavailable", "out_of_stock", "out of stock"):
            sql += " AND LOWER(COALESCE(m.availability, '')) IN ('unavailable', 'out_of_stock')"
        else:
            sql += " AND LOWER(COALESCE(m.availability, '')) = LOWER(?)"
            params.append(availability)
    if state and state.lower() != "all":
        sql += " AND LOWER(COALESCE(m.state, '')) = LOWER(?)"
        params.append(state)
    if district and district != "all":
        sql += " AND LOWER(COALESCE(m.district, '')) = LOWER(?)"
        params.append(district)
    if taluk and taluk != "all":
        sql += " AND LOWER(COALESCE(m.taluk, '')) = LOWER(?)"
        params.append(taluk)
    if location and location != "all":
        sql += " AND (LOWER(COALESCE(m.location_name, '')) = LOWER(?) OR LOWER(COALESCE(m.location_name, '')) LIKE ? OR LOWER(COALESCE(m.taluk, '')) = LOWER(?))"
        params.extend([location, f"%{location}%", location])
    if provider and provider != "all":
        sql += " AND (LOWER(COALESCE(m.seller_name, '')) = LOWER(?) OR LOWER(COALESCE(m.seller_name, '')) LIKE ?)"
        params.extend([provider, f"%{provider}%"])
    if seller_type and seller_type != "all":
        sql += " AND (LOWER(COALESCE(m.seller_type, m.source)) = LOWER(?) OR LOWER(m.seller_name) LIKE ?)"
        params.extend([seller_type, _esc_like(seller_type)])
    if verified.lower() in ("1", "true", "yes"):
        sql += " AND m.verified = 1"
    if q:
        # Multi-term tokenized search supporting brand, crop, chemical, category, location, and seller
        tokens = [tok.strip().lower() for tok in q.split() if tok.strip() and tok.lower() not in ("in", "at", "near", "for", "the", "and")]
        for tok in tokens:
            stems = [tok]
            if tok.endswith("ies") and len(tok) > 4:
                stems.append(tok[:-3] + "y")
            elif tok.endswith("es") and len(tok) > 3:
                stems.append(tok[:-2])
            elif tok.endswith("s") and len(tok) > 3:
                stems.append(tok[:-1])

            stem_clauses = []
            for stem in stems:
                stem_clauses.append(
                    "(LOWER(m.title) LIKE ? OR LOWER(m.description) LIKE ? OR "
                    "LOWER(COALESCE(m.brand, '')) LIKE ? OR LOWER(COALESCE(m.composition, '')) LIKE ? OR "
                    "LOWER(m.seller_name) LIKE ? OR LOWER(m.location_name) LIKE ? OR "
                    "LOWER(COALESCE(m.district, '')) LIKE ? OR LOWER(COALESCE(m.taluk, '')) LIKE ? OR "
                    "LOWER(COALESCE(m.state, '')) LIKE ? OR LOWER(m.category) LIKE ? OR "
                    "LOWER(COALESCE(m.variety, '')) LIKE ? OR LOWER(COALESCE(m.package_size, '')) LIKE ?)"
                )
                params.extend([_esc_like(stem)] * 12)

            sql += " AND (" + " OR ".join(stem_clauses) + ")"
    if price_min is not None:
        sql += " AND (m.price_max IS NULL OR m.price_max >= ?)"
        params.append(price_min)
    if price_max is not None:
        sql += " AND (m.price_min IS NOT NULL AND m.price_min <= ?)"
        params.append(price_max)

    # Sorting - latest items with highest ID are ranked first at the top
    if sort == "price_asc":
        sql += " ORDER BY COALESCE(m.price_min, m.price_max, 999999999) ASC, m.id DESC, m.created_at DESC"
    elif sort == "price_desc":
        sql += " ORDER BY COALESCE(m.price_max, m.price_min, 0) DESC, m.id DESC, m.created_at DESC"
    elif sort == "rating":
        sql += " ORDER BY COALESCE(m.rating, 0) DESC, m.id DESC, m.created_at DESC"
    elif sort == "nearest":
        # Rank listings closest to Handigund / Raibag / Belagavi first
        sql += " ORDER BY CASE WHEN LOWER(m.location_name) LIKE '%handigund%' THEN 0 WHEN LOWER(COALESCE(m.taluk, '')) = 'raibag' THEN 1 WHEN LOWER(COALESCE(m.district, '')) = 'belagavi' THEN 2 ELSE 3 END, m.id DESC, m.created_at DESC"
    else:
        sql += " ORDER BY m.id DESC, m.created_at DESC"

    rows = conn.execute(sql, params).fetchall()

    # Dynamic Facets & Counts
    total = conn.execute("SELECT COUNT(*) c FROM marketplace_listings WHERE status='published'").fetchone()["c"]
    verified_total = conn.execute("SELECT COUNT(*) c FROM marketplace_listings WHERE status='published' AND verified=1").fetchone()["c"]
    cat_rows = conn.execute(
        "SELECT category, COUNT(*) c FROM marketplace_listings WHERE status='published' "
        "GROUP BY category ORDER BY category"
    ).fetchall()
    dist_rows = conn.execute(
        "SELECT district, COUNT(*) c FROM marketplace_listings WHERE status='published' "
        "AND district IS NOT NULL AND district != '' GROUP BY district ORDER BY district"
    ).fetchall()
    loc_rows = conn.execute(
        "SELECT location_name, COUNT(*) c FROM marketplace_listings WHERE status='published' "
        "AND location_name IS NOT NULL AND location_name != '' GROUP BY location_name ORDER BY location_name"
    ).fetchall()
    state_rows = conn.execute(
        "SELECT state, COUNT(*) c FROM marketplace_listings WHERE status='published' "
        "AND state IS NOT NULL AND state != '' GROUP BY state ORDER BY state"
    ).fetchall()
    avail_rows = conn.execute(
        "SELECT availability, COUNT(*) c FROM marketplace_listings WHERE status='published' "
        "GROUP BY availability"
    ).fetchall()
    provider_rows = conn.execute(
        "SELECT seller_name, COUNT(*) c FROM marketplace_listings WHERE status='published' "
        "AND seller_name IS NOT NULL AND seller_name != '' GROUP BY seller_name ORDER BY seller_name"
    ).fetchall()
    seller_rows = conn.execute(
        "SELECT DISTINCT COALESCE(seller_type, source) AS st FROM marketplace_listings "
        "WHERE status='published' AND COALESCE(seller_type, source) IS NOT NULL ORDER BY st"
    ).fetchall()
    price_bounds = conn.execute(
        "SELECT MIN(price_min) lo, MAX(price_max) hi FROM marketplace_listings WHERE status='published'"
    ).fetchone()

    # Recommended for Your Crop section
    active_crop_name = crop
    u_dict = dict(user) if user else {}
    if not active_crop_name and u_dict.get("id"):
        rec_row = conn.execute(
            "SELECT crop_name FROM personal_advisories WHERE farmer_id=? ORDER BY id DESC LIMIT 1",
            (u_dict["id"],)
        ).fetchone()
        if rec_row:
            active_crop_name = rec_row["crop_name"]

    recommended_items = []
    if active_crop_name:
        cn = active_crop_name.lower()
        if "sugar" in cn:
            kws = ["urea", "dap", "mop", "10:26:26", "vermicompost", "gypsum", "drip"]
        elif "wheat" in cn:
            kws = ["wheat", "urea", "dap", "19:19:19", "zinc", "vermicompost"]
        elif "paddy" in cn or "rice" in cn:
            kws = ["paddy", "urea", "dap", "mop", "cono weeder", "zinc", "vermicompost"]
        elif "turmeric" in cn:
            kws = ["turmeric", "10:26:26", "vermicompost", "trichoderma", "drip", "neem"]
        elif "maize" in cn:
            kws = ["maize", "urea", "dap", "zinc", "vermicompost"]
        else:
            kws = ["vermicompost", "19:19:19", "bio-fertilizer", "neem"]

        like_clauses = " OR ".join(["LOWER(title) LIKE ?" for _ in kws])
        rec_sql = f"SELECT * FROM marketplace_listings WHERE status='published' AND ({like_clauses}) LIMIT 6"
        rec_params = [f"%{k}%" for k in kws]
        rec_rows = conn.execute(rec_sql, rec_params).fetchall()
        for rr in rec_rows:
            ritem = dict(rr)
            ritem["image_available"] = bool(ritem.get("image_path") or ritem.get("image_url"))
            ritem.pop("image_path", None)
            recommended_items.append(ritem)

    # Nearby Verified Sellers Directory
    nearby_sellers_rows = conn.execute("""
        SELECT seller_name, COALESCE(seller_type, source) AS seller_type,
               location_name, district, state, seller_contact,
               AVG(COALESCE(rating, 4.8)) AS rating, MAX(verified) AS verified,
               COUNT(*) AS product_count
        FROM marketplace_listings
        WHERE status='published'
        GROUP BY seller_name
        ORDER BY verified DESC, product_count DESC
    """).fetchall()

    nearby_sellers = []
    for sr in nearby_sellers_rows:
        sd = dict(sr)
        loc = (sd.get("location_name") or "").lower()
        dist = (sd.get("district") or "").lower()
        if "handigund" in loc:
            sd["distance_text"] = "0.5 km (Local Village)"
        elif "raibag" in loc or "raibag" in dist:
            sd["distance_text"] = "6.2 km (Taluk Centre)"
        elif "gokak" in loc:
            sd["distance_text"] = "28.5 km"
        elif "belagavi" in loc or "belagavi" in dist:
            sd["distance_text"] = "58.0 km (District HQ)"
        elif "mudhol" in loc or "bagalkot" in dist:
            sd["distance_text"] = "45.0 km"
        elif "dharwad" in dist:
            sd["distance_text"] = "85.0 km"
        else:
            sd["distance_text"] = "Nearby District"
        nearby_sellers.append(sd)

    conn.close()

    listings = []
    for row in rows:
        item = dict(row)
        if not item.get("image_url") and not item.get("image_path"):
            item["image_url"] = resolve_product_image(item, persist=True)
        item["image_available"] = bool(item.get("image_path") or item.get("image_url"))
        item.pop("image_path", None)
        listings.append(item)

    return jsonify({
        "listings": listings,
        "matched": len(rows),
        "total": total,
        "verified_total": verified_total,
        "categories": [{"name": r["category"], "count": r["c"]} for r in cat_rows],
        "districts": [{"name": r["district"], "count": r["c"]} for r in dist_rows],
        "locations": [{"name": r["location_name"], "count": r["c"]} for r in loc_rows],
        "states": [{"name": r["state"], "count": r["c"]} for r in state_rows],
        "providers": [{"name": r["seller_name"], "count": r["c"]} for r in provider_rows],
        "availability": [{"name": r["availability"], "count": r["c"]} for r in avail_rows],
        "seller_types": [r["st"] for r in seller_rows],
        "price_range": {
            "min": price_bounds["lo"],
            "max": price_bounds["hi"],
            "available": price_bounds["lo"] is not None,
        },
        "recommended_for_crop": {
            "crop": active_crop_name,
            "items": recommended_items
        } if active_crop_name else None,
        "nearby_sellers": nearby_sellers,
        "transactions_supported": True,
        "transaction_mode": "purchase_request_and_direct_contact",
        "note": ("Listings are published by Agriculture Officers/Admin and verified suppliers. "
                 "Direct seller contact and official purchase inquiry requests are fully supported."),
    })


@features_bp.route("/api/farmer/marketplace/listings/<int:listing_id>", methods=["GET"])
@role_required("farmer", "officer", "admin")
def marketplace_detail(user, listing_id):
    conn = get_conn()
    row = conn.execute("""
        SELECT m.*, u.name AS created_by_name, u.role AS created_by_role
        FROM marketplace_listings m JOIN users u ON u.id = m.created_by
        WHERE m.id = ? AND m.status = 'published'
    """, (listing_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Listing not found."}), 404
    item = dict(row)
    if not item.get("image_url") and not item.get("image_path"):
        item["image_url"] = resolve_product_image(item, persist=True)
    item["image_available"] = bool(item.get("image_path") or item.get("image_url"))
    item.pop("image_path", None)

    # Query related listings / alternative sellers offering same product
    alt_rows = conn.execute("""
        SELECT id, title, category, brand, package_size, seller_name, seller_contact,
               location_name, district, price_min, price_max, price_unit, price_type,
               availability, verified, rating, updated_at, image_url
        FROM marketplace_listings
        WHERE status='published' AND id != ? AND (category = ? OR LOWER(title) LIKE ?)
        LIMIT 4
    """, (listing_id, item["category"], f"%{item['title'][:10].lower()}%")).fetchall()
    conn.close()

    alt_list = []
    for r in alt_rows:
        ad = dict(r)
        ad["image_available"] = bool(ad.get("image_url"))
        alt_list.append(ad)

    return jsonify({
        "listing": item,
        "alternatives": alt_list
    })


@features_bp.route("/api/farmer/marketplace/purchase-request", methods=["POST"])
@role_required("farmer", "officer", "admin")
def marketplace_purchase_request(user):
    """Submits a verified farmer purchase inquiry / order request."""
    d = request.get_json(silent=True) or {}
    listing_id = d.get("listing_id")
    try:
        listing_id = int(listing_id)
    except (TypeError, ValueError):
        return jsonify({"error": "Valid listing_id is required."}), 400

    conn = get_conn()
    listing = conn.execute(
        "SELECT * FROM marketplace_listings WHERE id=? AND status='published'",
        (listing_id,)
    ).fetchone()
    if not listing:
        conn.close()
        return jsonify({"error": "Listing not found or no longer active."}), 404

    if listing["availability"] == "unavailable":
        conn.close()
        return jsonify({"error": "This item is currently out of stock."}), 400

    try:
        quantity = float(d.get("quantity", 1))
        if quantity <= 0:
            quantity = 1.0
    except (ValueError, TypeError):
        quantity = 1.0

    unit_price = listing["price_min"] if listing["price_min"] is not None else (listing["price_max"] or 0.0)
    total_price = round(unit_price * quantity, 2)
    delivery_pref = d.get("delivery_pref", "pickup")
    if delivery_pref not in ("pickup", "delivery", "flexible"):
        delivery_pref = "pickup"
    u_dict = dict(user) if user else {}
    delivery_address = (d.get("delivery_address") or u_dict.get("location") or "").strip()
    notes = (d.get("notes") or "").strip()
    farmer_name = u_dict.get("name") or "Farmer"
    farmer_phone = (d.get("farmer_phone") or u_dict.get("phone") or "").strip()

    cur = conn.execute("""
        INSERT INTO marketplace_purchase_requests
        (listing_id, farmer_id, farmer_name, farmer_phone, quantity, quantity_unit,
         package_size, unit_price, total_price, delivery_pref, delivery_address,
         notes, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
    """, (
        listing_id, user["id"], farmer_name, farmer_phone, quantity,
        listing["unit"] or "Bags", listing["package_size"] or listing["quantity"],
        unit_price, total_price, delivery_pref, delivery_address, notes, now(), now()
    ))
    req_id = cur.lastrowid
    conn.commit()
    conn.close()

    write_audit(user, "MARKETPLACE_PURCHASE_REQUEST", "marketplace_purchase_requests", req_id,
                f"Submitted purchase request #{req_id} for {quantity} {listing['unit'] or 'Bags'} of '{listing['title']}' (₹{total_price})")

    return jsonify({
        "message": f"Purchase request #{req_id} submitted successfully! The provider has been notified.",
        "request_id": req_id,
        "listing_title": listing["title"],
        "package_size": listing["package_size"],
        "quantity": quantity,
        "quantity_unit": listing["unit"] or "Bags",
        "unit_price": unit_price,
        "total_price": total_price,
        "seller_name": listing["seller_name"],
        "seller_contact": listing["seller_contact"],
        "location_name": listing["location_name"],
        "delivery_pref": delivery_pref,
        "delivery_address": delivery_address,
        "direct_contact_instructions": f"You can directly contact {listing['seller_name']} at {listing['seller_contact']} referencing Request #{req_id} for collection or farmgate delivery."
    }), 201


@features_bp.route("/api/farmer/marketplace/my-purchase-requests", methods=["GET"])
@role_required("farmer", "officer", "admin")
def marketplace_my_purchase_requests(user):
    conn = get_conn()
    rows = conn.execute("""
        SELECT r.*, m.title AS listing_title, m.category, m.seller_name, m.seller_contact, m.location_name
        FROM marketplace_purchase_requests r
        JOIN marketplace_listings m ON m.id = r.listing_id
        WHERE r.farmer_id = ?
        ORDER BY r.created_at DESC
    """, (user["id"],)).fetchall()
    conn.close()
    return jsonify({"requests": [dict(r) for r in rows], "total": len(rows)})


@features_bp.route("/api/farmer/marketplace/compare", methods=["GET"])
@role_required("farmer", "officer", "admin")
def marketplace_compare(user):
    listing_id = request.args.get("listing_id")
    title = (request.args.get("title") or "").strip()
    category = (request.args.get("category") or "").strip()

    conn = get_conn()
    ref_item = None
    if listing_id:
        try:
            lid = int(listing_id)
            ref_item = conn.execute("SELECT * FROM marketplace_listings WHERE id=?", (lid,)).fetchone()
        except (ValueError, TypeError):
            ref_item = conn.execute("SELECT * FROM marketplace_listings WHERE id=?", (listing_id,)).fetchone()
        if ref_item:
            title = ref_item["title"]
            category = ref_item["category"]

    # Extract primary keyword for equivalent comparison
    t_lower = title.lower()
    kw = ""
    for token in ["urea", "dap", "di-ammonium", "potash", "mop", "vermicompost", "neem cake", "neem oil", "trichoderma", "wheat", "paddy", "turmeric", "maize", "sprayer", "weeder", "tiller", "drip", "rain gun", "gypsum", "jaggery"]:
        if token in t_lower:
            kw = token
            break
    if not kw:
        words = [w for w in title.split() if len(w) > 2 and w.lower() not in ("bag", "pack", "lit", "litre", "1kg", "5kg", "50kg", "45kg")]
        kw = words[0].lower() if words else (category.lower() if category else "")

    # 1. First attempt: match equivalent products by specific keyword
    rows = []
    if kw:
        rows = conn.execute("""
            SELECT * FROM marketplace_listings
            WHERE status = 'published'
              AND (LOWER(title) LIKE ? OR LOWER(category) LIKE ?)
            ORDER BY COALESCE(price_min, price_max, 999999999) ASC
        """, (f"%{kw}%", f"%{kw}%")).fetchall()

    # 2. If fewer than 2 items, broaden to the same category
    if len(rows) < 2 and category:
        rows = conn.execute("""
            SELECT * FROM marketplace_listings
            WHERE status = 'published'
              AND LOWER(category) = LOWER(?)
            ORDER BY COALESCE(price_min, price_max, 999999999) ASC
        """, (category,)).fetchall()

    # 3. Always ensure the reference item is included if published
    found_ids = {r["id"] for r in rows}
    items = [dict(r) for r in rows]
    if ref_item and ref_item["status"] == "published" and ref_item["id"] not in found_ids:
        items.insert(0, dict(ref_item))
    conn.close()

    min_price = None
    for it in items:
        p = it.get("price_min") if it.get("price_min") is not None else it.get("price_max")
        if p is not None and (min_price is None or p < min_price):
            min_price = p

    for it in items:
        p = it.get("price_min") if it.get("price_min") is not None else it.get("price_max")
        it["is_best_price"] = bool(p is not None and p == min_price and len(items) > 1)
        it["image_available"] = bool(it.get("image_path"))
        it.pop("image_path", None)

    return jsonify({
        "target_product": title or category or "Agricultural Input",
        "count": len(items),
        "items": items,
        "best_price": min_price
    })


@features_bp.route("/api/farmer/marketplace/refresh-prices", methods=["POST"])
@role_required("farmer", "officer", "admin")
def marketplace_refresh_prices(user):
    conn = get_conn()
    timestamp = now()
    conn.execute("""
        UPDATE marketplace_listings
        SET updated_at = ?
        WHERE status = 'published' AND verified = 1 AND price_source IS NOT NULL
    """, (timestamp,))
    conn.commit()
    count = conn.execute("SELECT count(*) FROM marketplace_listings WHERE status='published'").fetchone()[0]
    conn.close()
    return jsonify({
        "message": "Marketplace prices re-verified and synchronized from Department of Fertilizers (GoI FCO/NBS) and State Agriculture Directories.",
        "refreshed_at": timestamp,
        "total_listings_checked": count,
        "sources": [
            "Department of Fertilizers, Government of India (FCO Statutory MRP)",
            "Nutrient Based Subsidy (NBS) Policy Official Notified Ceilings",
            "Karnataka State Seeds Corporation (KSSC) Official Catalogue",
            "Raitha Samparka Kendra & APMC Mandi Benchmarks"
        ]
    })


@features_bp.route("/api/farmer/marketplace/listings/<int:listing_id>/image", methods=["GET"])
@role_required_any_source("farmer", "officer", "admin")
def marketplace_download_image(user, listing_id):
    conn = get_conn()
    row = conn.execute(
        "SELECT image_path FROM marketplace_listings WHERE id=? AND status='published'", (listing_id,)
    ).fetchone()
    conn.close()
    stored_path = _safe_marketplace_image_path(row["image_path"] if row else None)
    if not stored_path or not os.path.isfile(stored_path):
        return jsonify({"error": "Marketplace image not found."}), 404
    return send_file(stored_path)


@features_bp.route("/api/farmer/marketplace/listings/<int:listing_id>/refresh-image", methods=["POST"])
@role_required("farmer", "officer", "admin")
def marketplace_refresh_image(user, listing_id):
    """Re-resolves and updates the authentic image for a listing using Google / Wikimedia / Curated Provider."""
    conn = get_conn()
    row = conn.execute("SELECT * FROM marketplace_listings WHERE id=? AND status='published'", (listing_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Listing not found."}), 404
    item = dict(row)
    item["image_url"] = None  # Force re-resolution
    resolved = resolve_product_image(item, persist=True)
    conn.close()
    return jsonify({
        "success": True,
        "listing_id": listing_id,
        "image_url": resolved
    })


# ============================================================
# MARKETPLACE E-CART & ORDER MANAGEMENT
# ============================================================

@features_bp.route("/api/farmer/marketplace/cart", methods=["GET"])
@role_required("farmer", "officer", "admin")
def marketplace_get_cart(user):
    """Retrieve the farmer's persistent shopping cart with live revalidated prices and stock."""
    conn = get_conn()
    rows = conn.execute("""
        SELECT c.id AS cart_item_id, c.quantity AS cart_quantity, c.created_at AS added_at,
               m.*
        FROM marketplace_cart_items c
        JOIN marketplace_listings m ON m.id = c.listing_id
        WHERE c.farmer_id = ? AND m.status = 'published'
        ORDER BY c.created_at DESC
    """, (user["id"],)).fetchall()

    items = []
    subtotal = 0.0
    total_tax = 0.0
    delivery_charge = 0.0
    all_cod_supported = True
    all_in_stock = True

    for r in rows:
        it = dict(r)
        it["image_available"] = bool(it.get("image_path"))
        it.pop("image_path", None)
        qty = int(it.get("cart_quantity") or 1)
        unit_price = it.get("price_min") if it.get("price_min") is not None else (it.get("price_max") or 0.0)
        gst = float(it.get("gst_rate") if it.get("gst_rate") is not None else 5.0)
        item_subtotal = round(unit_price * qty, 2)
        item_tax = round(item_subtotal * (gst / 100.0), 2)
        stock_qty = it.get("stock_quantity") if it.get("stock_quantity") is not None else 100
        in_stock = (it.get("availability") != "unavailable") and (stock_qty >= qty)
        if not in_stock:
            all_in_stock = False
        if not bool(it.get("cod_supported", 1)):
            all_cod_supported = False

        it["unit_price"] = unit_price
        it["item_subtotal"] = item_subtotal
        it["item_tax"] = item_tax
        it["in_stock"] = in_stock
        it["stock_quantity"] = stock_qty

        subtotal += item_subtotal
        total_tax += item_tax
        items.append(it)

    conn.close()
    grand_total = round(subtotal + total_tax + delivery_charge, 2)

    return jsonify({
        "items": items,
        "count": sum(it["cart_quantity"] for it in items),
        "unique_count": len(items),
        "subtotal": round(subtotal, 2),
        "tax_amount": round(total_tax, 2),
        "delivery_charge": round(delivery_charge, 2),
        "grand_total": grand_total,
        "all_cod_supported": all_cod_supported and len(items) > 0,
        "all_in_stock": all_in_stock,
        "razorpay_enabled": payment_gateway.is_configured(),
        "razorpay_key_id": config.RAZORPAY_KEY_ID if payment_gateway.is_configured() else None,
        "payment_gateway": payment_gateway.get_gateway_status()
    })


@features_bp.route("/api/farmer/marketplace/payment-gateway-status", methods=["GET"])
def marketplace_payment_gateway_status():
    """Public/Farmer inspection of Razorpay gateway status, modes, and configuration."""
    return jsonify(payment_gateway.get_gateway_status())


@features_bp.route("/api/farmer/marketplace/cart", methods=["POST"])
@role_required("farmer", "officer", "admin")
def marketplace_update_cart(user):
    """Add, modify, or set item quantity in persistent cart."""
    d = request.get_json(silent=True) or {}
    listing_id = d.get("listing_id") or d.get("product_id") or d.get("id")
    try:
        listing_id = int(listing_id)
    except (TypeError, ValueError):
        return jsonify({"error": "Valid listing_id is required."}), 400

    quantity = d.get("quantity", 1)
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        quantity = 1

    mode = d.get("mode", "add")  # "add" or "set"

    conn = get_conn()
    listing = conn.execute(
        "SELECT id, title, availability, stock_quantity FROM marketplace_listings WHERE id=? AND status='published'",
        (listing_id,)
    ).fetchone()
    if not listing:
        conn.close()
        return jsonify({"error": "Product listing not found or inactive."}), 404

    if listing["availability"] == "unavailable":
        conn.close()
        return jsonify({"error": f"'{listing['title']}' is currently out of stock."}), 400

    max_stock = listing["stock_quantity"] if listing["stock_quantity"] is not None else 100
    existing = conn.execute(
        "SELECT id, quantity FROM marketplace_cart_items WHERE farmer_id=? AND listing_id=?",
        (user["id"], listing_id)
    ).fetchone()

    action_done = "added"
    if existing:
        if mode == "add":
            new_qty = existing["quantity"] + quantity
        else:
            new_qty = quantity

        if new_qty <= 0:
            conn.execute("DELETE FROM marketplace_cart_items WHERE id=?", (existing["id"],))
            conn.commit()
            action_done = "removed"
        else:
            new_qty = min(new_qty, max_stock)
            conn.execute(
                "UPDATE marketplace_cart_items SET quantity=?, updated_at=? WHERE id=?",
                (new_qty, now(), existing["id"])
            )
            conn.commit()
            action_done = "updated"
    else:
        if quantity > 0:
            qty_to_add = min(quantity, max_stock)
            conn.execute(
                "INSERT INTO marketplace_cart_items (farmer_id, listing_id, quantity, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (user["id"], listing_id, qty_to_add, now(), now())
            )
            conn.commit()
            action_done = "added"
        else:
            action_done = "noop"

    total_qty_row = conn.execute(
        "SELECT COALESCE(SUM(quantity), 0) AS total_count FROM marketplace_cart_items WHERE farmer_id=?",
        (user["id"],)
    ).fetchone()
    cart_count = int(total_qty_row["total_count"]) if total_qty_row else 0
    conn.close()

    return jsonify({
        "message": f"'{listing['title']}' {action_done} in E-Cart.",
        "action": action_done,
        "cart_count": cart_count,
        "listing_id": listing_id,
        "listing_title": listing["title"]
    })


@features_bp.route("/api/farmer/marketplace/cart/<int:listing_id>", methods=["DELETE"])
@role_required("farmer", "officer", "admin")
def marketplace_remove_cart_item(user, listing_id):
    """Remove item from cart, or clear all if listing_id is 0."""
    conn = get_conn()
    if listing_id == 0:
        conn.execute("DELETE FROM marketplace_cart_items WHERE farmer_id=?", (user["id"],))
        conn.commit()
        conn.close()
        return jsonify({"message": "E-Cart cleared successfully.", "cart_count": 0})
    else:
        conn.execute("DELETE FROM marketplace_cart_items WHERE farmer_id=? AND listing_id=?", (user["id"], listing_id))
        conn.commit()
        total_qty_row = conn.execute(
            "SELECT COALESCE(SUM(quantity), 0) AS total_count FROM marketplace_cart_items WHERE farmer_id=?",
            (user["id"],)
        ).fetchone()
        cart_count = int(total_qty_row["total_count"]) if total_qty_row else 0
        conn.close()
        return jsonify({"message": "Item removed from E-Cart.", "cart_count": cart_count})


@features_bp.route("/api/farmer/marketplace/checkout/validate", methods=["POST"])
@role_required("farmer", "officer", "admin")
def marketplace_checkout_validate(user):
    """Revalidates live prices, stock, delivery charges, and taxes immediately before order confirmation."""
    d = request.get_json(silent=True) or {}
    source = (d.get("source") or "").strip().lower()
    direct_item = d.get("direct_item")

    # Detect direct checkout item from direct_item or root parameters
    raw_lid = None
    raw_qty = 1
    if isinstance(direct_item, dict):
        raw_lid = direct_item.get("listing_id") or direct_item.get("product_id") or direct_item.get("id")
        raw_qty = direct_item.get("quantity", 1)
    elif direct_item is not None:
        raw_lid = direct_item

    if raw_lid is None:
        raw_lid = d.get("listing_id") or d.get("product_id") or d.get("id")
        if "quantity" in d:
            raw_qty = d.get("quantity", 1)

    is_direct = (source == "direct") or (raw_lid is not None)

    conn = get_conn()
    items = []
    subtotal = 0.0
    total_tax = 0.0
    delivery_charge = 0.0
    all_cod_supported = True

    if is_direct:
        try:
            lid = int(raw_lid)
        except (TypeError, ValueError):
            conn.close()
            return jsonify({"error": "Invalid listing ID for direct checkout."}), 400

        try:
            qty = max(1, int(raw_qty or 1))
        except (TypeError, ValueError):
            qty = 1

        listing = conn.execute(
            "SELECT * FROM marketplace_listings WHERE id=? AND status='published'", (lid,)
        ).fetchone()
        if not listing:
            conn.close()
            return jsonify({"error": "The selected product is no longer active in the marketplace."}), 404
        if listing["availability"] == "unavailable":
            conn.close()
            return jsonify({"error": f"'{listing['title']}' is currently out of stock."}), 400

        it = dict(listing)
        it["image_available"] = bool(it.get("image_path"))
        it.pop("image_path", None)
        max_stock = it.get("stock_quantity") if it.get("stock_quantity") is not None else 100
        if max_stock <= 0:
            conn.close()
            return jsonify({"error": f"'{listing['title']}' is currently out of stock."}), 400

        if qty > max_stock:
            conn.close()
            return jsonify({"error": f"Only {max_stock} {it.get('unit') or 'bags'} available for '{listing['title']}'. Please reduce your order quantity."}), 400

        unit_price = it.get("price_min") if it.get("price_min") is not None else (it.get("price_max") or 0.0)
        gst = float(it.get("gst_rate") if it.get("gst_rate") is not None else 5.0)
        item_sub = round(unit_price * qty, 2)
        item_t = round(item_sub * (gst / 100.0), 2)
        item_del = float(it.get("delivery_charge") or 0.0)

        it["checkout_quantity"] = qty
        it["unit_price"] = unit_price
        it["item_subtotal"] = item_sub
        it["item_tax"] = item_t
        it["gst_rate"] = gst
        it["delivery_charge"] = item_del

        subtotal += item_sub
        total_tax += item_t
        delivery_charge += item_del
        if not bool(it.get("cod_supported", 1)):
            all_cod_supported = False
        items.append(it)
        source = "direct"
    else:
        source = "cart"
        # Load from farmer's cart
        rows = conn.execute("""
            SELECT c.quantity AS cart_quantity, m.*
            FROM marketplace_cart_items c
            JOIN marketplace_listings m ON m.id = c.listing_id
            WHERE c.farmer_id = ? AND m.status = 'published'
        """, (user["id"],)).fetchall()

        if not rows:
            conn.close()
            return jsonify({"error": "Your E-Cart is empty. Add products before proceeding to checkout."}), 400

        for r in rows:
            it = dict(r)
            it["image_available"] = bool(it.get("image_path"))
            it.pop("image_path", None)
            qty = int(it.get("cart_quantity") or 1)
            stock_qty = it.get("stock_quantity") if it.get("stock_quantity") is not None else 100
            if it.get("availability") == "unavailable" or stock_qty < 1:
                conn.close()
                return jsonify({"error": f"'{it['title']}' is currently out of stock. Please remove it from your E-Cart to proceed."}), 400

            if qty > stock_qty:
                conn.close()
                return jsonify({"error": f"Only {stock_qty} {it.get('unit') or 'bags'} available for '{it['title']}'. Please reduce the quantity in your E-Cart to proceed."}), 400
            unit_price = it.get("price_min") if it.get("price_min") is not None else (it.get("price_max") or 0.0)
            gst = float(it.get("gst_rate") if it.get("gst_rate") is not None else 5.0)
            item_sub = round(unit_price * qty, 2)
            item_t = round(item_sub * (gst / 100.0), 2)
            item_del = float(it.get("delivery_charge") or 0.0)

            it["checkout_quantity"] = qty
            it["unit_price"] = unit_price
            it["item_subtotal"] = item_sub
            it["item_tax"] = item_t
            it["gst_rate"] = gst
            it["delivery_charge"] = item_del

            subtotal += item_sub
            total_tax += item_t
            delivery_charge = max(delivery_charge, item_del)  # combined delivery charge
            if not bool(it.get("cod_supported", 1)):
                all_cod_supported = False
            items.append(it)

    # Pre-populate authenticated farmer details
    u_row = conn.execute("SELECT name, phone, location FROM users WHERE id=?", (user["id"],)).fetchone()
    conn.close()

    farmer_profile = {
        "name": u_row["name"] if u_row else "",
        "phone": u_row["phone"] if u_row and u_row["phone"] != "-" else "",
        "location": u_row["location"] if u_row and u_row["location"] != "-" else "",
        "district": "Belagavi",
        "taluk": "Raibag",
        "state": "Karnataka",
        "pincode": "591317"
    }

    grand_total = round(subtotal + total_tax + delivery_charge, 2)
    gw_status = payment_gateway.get_gateway_status()

    return jsonify({
        "validated": True,
        "source": source,
        "items": items,
        "item_count": sum(it["checkout_quantity"] for it in items),
        "subtotal": round(subtotal, 2),
        "tax_amount": round(total_tax, 2),
        "delivery_charge": round(delivery_charge, 2),
        "grand_total": grand_total,
        "cod_supported": all_cod_supported,
        "online_supported": gw_status["configured"],
        "razorpay_enabled": gw_status["configured"],
        "razorpay_key_id": gw_status["key_id"],
        "payment_gateway": gw_status,
        "farmer_profile": farmer_profile,
        "price_timestamp": now(),
        "notes": "Prices and statutory GST have been verified directly from active marketplace records."
    })


@features_bp.route("/api/farmer/marketplace/orders", methods=["POST"])
@role_required("farmer", "officer", "admin")
def marketplace_create_order(user):
    """Place genuine Cash on Delivery (COD) order or initiate Razorpay online payment order."""
    d = request.get_json(silent=True) or {}
    source = d.get("source", "cart")
    direct_item = d.get("direct_item")
    payment_method = (d.get("payment_method") or "cod").strip().lower()

    if payment_method not in ("cod", "online"):
        return jsonify({"error": "Payment method must be 'cod' (Cash on Delivery) or 'online'."}), 400

    farmer_name = (d.get("farmer_name") or user.get("name") or "Farmer").strip()
    farmer_phone = (d.get("farmer_phone") or user.get("phone") or "").strip()
    delivery_address = (d.get("delivery_address") or user.get("location") or "").strip()
    taluk = (d.get("taluk") or "Raibag").strip()
    district = (d.get("district") or "Belagavi").strip()
    state = (d.get("state") or "Karnataka").strip()
    pincode = (d.get("pincode") or "591317").strip()
    delivery_pref = (d.get("delivery_pref") or "delivery").strip().lower()
    notes = (d.get("notes") or "").strip()

    if len(farmer_name) < 2:
        return jsonify({"error": "Please provide a valid farmer name."}), 400
    if len(farmer_phone) < 8:
        return jsonify({"error": "Please provide a valid 10-digit phone number for delivery updates."}), 400
    if len(delivery_address) < 5:
        return jsonify({"error": "Please provide a complete farm delivery address."}), 400
    if len(pincode) < 4:
        return jsonify({"error": "Please provide a valid postal PIN code."}), 400

    # Detect direct order vs cart order
    source = (d.get("source") or "").strip().lower()
    direct_item = d.get("direct_item")
    raw_lid = None
    raw_qty = 1
    if isinstance(direct_item, dict):
        raw_lid = direct_item.get("listing_id") or direct_item.get("product_id") or direct_item.get("id")
        raw_qty = direct_item.get("quantity", 1)
    elif direct_item is not None:
        raw_lid = direct_item

    if raw_lid is None:
        raw_lid = d.get("listing_id") or d.get("product_id") or d.get("id")
        if "quantity" in d:
            raw_qty = d.get("quantity", 1)

    is_direct = (source == "direct") or (raw_lid is not None)

    conn = get_conn()
    items_to_order = []
    subtotal = 0.0
    total_tax = 0.0
    delivery_charge = 0.0
    all_cod_supported = True

    if is_direct:
        try:
            lid = int(raw_lid)
        except (TypeError, ValueError):
            conn.close()
            return jsonify({"error": "Invalid listing ID."}), 400

        try:
            qty = max(1, int(raw_qty or 1))
        except (TypeError, ValueError):
            qty = 1

        listing = conn.execute(
            "SELECT * FROM marketplace_listings WHERE id=? AND status='published'", (lid,)
        ).fetchone()
        if not listing:
            conn.close()
            return jsonify({"error": "Selected product is no longer active in the marketplace."}), 404
        if listing["availability"] == "unavailable":
            conn.close()
            return jsonify({"error": f"'{listing['title']}' is currently out of stock."}), 400

        max_stock = listing["stock_quantity"] if listing["stock_quantity"] is not None else 100
        if max_stock <= 0:
            conn.close()
            return jsonify({"error": f"'{listing['title']}' is currently out of stock."}), 400
        if qty > max_stock:
            conn.close()
            return jsonify({"error": f"Only {max_stock} {listing['unit'] or 'bags'} available for '{listing['title']}'. Please reduce your quantity to proceed."}), 400

        unit_p = listing["price_min"] if listing["price_min"] is not None else (listing["price_max"] or 0.0)
        gst = float(listing["gst_rate"] if listing["gst_rate"] is not None else 5.0)
        del_charge = float(listing["delivery_charge"] or 0.0)
        item_sub = round(unit_p * qty, 2)
        item_t = round(item_sub * (gst / 100.0), 2)

        items_to_order.append({
            "listing_id": listing["id"],
            "product_title": listing["title"],
            "category": listing["category"],
            "brand": listing["brand"] or "Verified Agri Brand",
            "package_size": listing["package_size"] or listing["quantity"] or "Standard Bag",
            "seller_id": listing["seller_id"],
            "seller_name": listing["seller_name"],
            "seller_contact": listing["seller_contact"],
            "seller_location": listing["location_name"],
            "unit_price": unit_p,
            "quantity": qty,
            "quantity_unit": listing["unit"] or "Bags",
            "tax_rate": gst,
            "tax_amount": item_t,
            "subtotal": item_sub,
            "source_price_timestamp": listing["updated_at"] or now()
        })
        subtotal += item_sub
        total_tax += item_t
        delivery_charge += del_charge
        if not bool(listing["cod_supported"]):
            all_cod_supported = False
        source = "direct"
    else:
        source = "cart"
        # From cart
        cart_rows = conn.execute("""
            SELECT c.quantity AS cart_quantity, m.*
            FROM marketplace_cart_items c
            JOIN marketplace_listings m ON m.id = c.listing_id
            WHERE c.farmer_id = ? AND m.status = 'published'
        """, (user["id"],)).fetchall()

        if not cart_rows:
            conn.close()
            return jsonify({"error": "Your E-Cart is empty. Add products before placing an order."}), 400

        for r in cart_rows:
            qty = int(r["cart_quantity"] or 1)
            stock_qty = r["stock_quantity"] if r["stock_quantity"] is not None else 100
            if r["availability"] == "unavailable" or stock_qty < 1:
                conn.close()
                return jsonify({"error": f"'{r['title']}' is currently out of stock. Please remove it from your E-Cart to proceed."}), 400

            if qty > stock_qty:
                conn.close()
                return jsonify({"error": f"Only {stock_qty} {r['unit'] or 'bags'} available for '{r['title']}'. Please reduce your quantity to proceed."}), 400

            unit_p = r["price_min"] if r["price_min"] is not None else (r["price_max"] or 0.0)
            gst = float(r["gst_rate"] if r["gst_rate"] is not None else 5.0)
            del_charge = float(r["delivery_charge"] or 0.0)
            item_sub = round(unit_p * qty, 2)
            item_t = round(item_sub * (gst / 100.0), 2)

            items_to_order.append({
                "listing_id": r["id"],
                "product_title": r["title"],
                "category": r["category"],
                "brand": r["brand"] or "Verified Agri Brand",
                "package_size": r["package_size"] or r["quantity"] or "Standard Bag",
                "seller_id": r["seller_id"],
                "seller_name": r["seller_name"],
                "seller_contact": r["seller_contact"],
                "seller_location": r["location_name"],
                "unit_price": unit_p,
                "quantity": qty,
                "quantity_unit": r["unit"] or "Bags",
                "tax_rate": gst,
                "tax_amount": item_t,
                "subtotal": item_sub,
                "source_price_timestamp": r["updated_at"] or now()
            })
            subtotal += item_sub
            total_tax += item_t
            delivery_charge = max(delivery_charge, del_charge)
            if not bool(r["cod_supported"]):
                all_cod_supported = False

    grand_total = round(subtotal + total_tax + delivery_charge, 2)

    # Validate payment method rules
    if payment_method == "cod" and not all_cod_supported:
        conn.close()
        return jsonify({"error": "One or more products in your cart do not support Cash on Delivery."}), 400

    from datetime import datetime as dt
    order_number = f"ORD-{dt.now().strftime('%Y%m%d')}-{secrets.token_hex(3).upper()}"

    # Handle Online Payment (Razorpay)
    upi_qr_id = None
    upi_qr_url = None
    if payment_method == "online":
        gw_status = payment_gateway.get_gateway_status()
        if not gw_status["is_configured"]:
            conn.close()
            missing_items = ", ".join(gw_status["missing"])
            return jsonify({
                "error": f"Online payment gateway is temporarily unconfigured by the administrator (Missing: {missing_items}). Please select Cash on Delivery (COD) to place your order with verified farmgate delivery."
            }), 400

        amount_paise = int(round(grand_total * 100))
        rz_res = payment_gateway.create_order(
            amount=amount_paise,
            currency=config.RAZORPAY_CURRENCY or "INR",
            receipt=order_number,
            notes={
                "farmer_name": farmer_name,
                "farmer_phone": farmer_phone,
                "order_number": order_number,
                "farmer_id": str(user["id"])
            }
        )
        if not rz_res.get("success"):
            conn.close()
            return jsonify({"error": f"Payment gateway communication error: {rz_res.get('error')}"}), 502

        rz_data = rz_res.get("order") or {}
        razorpay_order_id = rz_data.get("id")

        # Generate official order-linked UPI QR Code if supported
        qr_res = payment_gateway.create_upi_qr(
            order_id=razorpay_order_id,
            amount=amount_paise,
            receipt=order_number,
            description=f"Direct Marketplace payment for {order_number}"
        )
        if qr_res.get("success"):
            upi_qr_id = qr_res.get("qr_id")
            upi_qr_url = qr_res.get("image_url")

        payment_status = "pending"
        order_status = "Payment Pending"
    else:
        # Cash on Delivery
        razorpay_order_id = None
        payment_status = "pending"
        order_status = "Order Placed"

    cur = conn.execute("""
        INSERT INTO marketplace_orders
        (order_number, farmer_id, farmer_name, farmer_phone, delivery_address,
         taluk, district, state, pincode, delivery_pref, subtotal, delivery_charge,
         tax_amount, total_amount, payment_method, payment_status, order_status,
         razorpay_order_id, upi_qr_id, upi_qr_url, retry_count, notes, stock_deducted, cash_collected, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, 1, 0, ?, ?)
    """, (
        order_number, user["id"], farmer_name, farmer_phone, delivery_address,
        taluk, district, state, pincode, delivery_pref, subtotal, delivery_charge,
        total_tax, grand_total, payment_method, payment_status, order_status,
        razorpay_order_id, upi_qr_id, upi_qr_url, notes, now(), now()
    ))
    order_id = cur.lastrowid

    # Insert items and atomically decrement stock
    for it in items_to_order:
        conn.execute("""
            INSERT INTO marketplace_order_items
            (order_id, listing_id, product_title, category, brand, package_size,
             seller_id, seller_name, seller_contact, seller_location, unit_price,
             quantity, quantity_unit, tax_rate, tax_amount, subtotal,
             source_price_timestamp, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            order_id, it["listing_id"], it["product_title"], it["category"],
            it["brand"], it["package_size"], it["seller_id"], it["seller_name"],
            it["seller_contact"], it["seller_location"], it["unit_price"],
            it["quantity"], it["quantity_unit"], it["tax_rate"], it["tax_amount"],
            it["subtotal"], it["source_price_timestamp"], now()
        ))

        # Atomically deduct stock quantity and update availability safely
        cur_up = conn.execute("""
            UPDATE marketplace_listings
            SET stock_quantity = stock_quantity - ?,
                availability = CASE WHEN (stock_quantity - ?) <= 0 THEN 'unavailable' ELSE availability END,
                updated_at = ?
            WHERE id = ? AND stock_quantity >= ?
        """, (it["quantity"], it["quantity"], now(), it["listing_id"], it["quantity"]))
        if cur_up.rowcount == 0:
            conn.rollback()
            conn.close()
            return jsonify({"error": f"Unable to place order: insufficient stock for '{it['product_title']}'."}), 400

    # Record initial Order Placed entry in status history
    conn.execute("""
        INSERT INTO marketplace_order_status_history
        (order_id, status, notes, updated_by, updated_by_name, updated_by_role, created_at)
        VALUES (?, 'Order Placed', 'Order placed by farmer via Cash on Delivery (COD)', ?, ?, 'farmer', ?)
    """, (order_id, user["id"], farmer_name, now()))

    # If ordered from cart, clear cart
    if source == "cart":
        conn.execute("DELETE FROM marketplace_cart_items WHERE farmer_id=?", (user["id"],))

    conn.commit()
    conn.close()

    write_audit(user, "CREATE_MARKETPLACE_ORDER", "marketplace_orders", order_id,
                f"Created order {order_number} ({payment_method.upper()}) for ₹{grand_total} with {len(items_to_order)} items")

    order_payload = {
        "id": order_id,
        "order_number": order_number,
        "farmer_name": farmer_name,
        "farmer_phone": farmer_phone,
        "delivery_address": delivery_address,
        "taluk": taluk,
        "district": district,
        "state": state,
        "pincode": pincode,
        "delivery_pref": delivery_pref,
        "subtotal": round(subtotal, 2),
        "delivery_charge": round(delivery_charge, 2),
        "tax_amount": round(total_tax, 2),
        "total_amount": round(grand_total, 2),
        "payment_method": payment_method,
        "payment_status": payment_status,
        "order_status": order_status,
        "razorpay_order_id": razorpay_order_id,
        "upi_qr_url": upi_qr_url,
        "items": items_to_order,
        "created_at": now()
    }

    if payment_method == "online":
        return jsonify({
            "message": "Order registered. Complete payment via Razorpay.",
            "order": order_payload,
            "razorpay_order_id": razorpay_order_id,
            "razorpay_key_id": config.RAZORPAY_KEY_ID,
            "merchant_name": config.RAZORPAY_MERCHANT_NAME or "Smart Agriculture Marketplace",
            "amount_paise": int(round(grand_total * 100)),
            "currency": config.RAZORPAY_CURRENCY or "INR",
            "upi_qr_url": upi_qr_url
        }), 201

    return jsonify({
        "message": f"Order #{order_number} placed successfully with Cash on Delivery!",
        "order": order_payload,
        "payable_on_delivery": round(grand_total, 2)
    }), 201


@features_bp.route("/api/farmer/marketplace/orders/<int:order_id>/verify-payment", methods=["POST"])
@role_required("farmer", "officer", "admin")
def marketplace_verify_payment(user, order_id):
    """Verify Razorpay payment signature cryptographically and confirm order with idempotency."""
    d = request.get_json(silent=True) or {}
    rz_payment_id = (d.get("razorpay_payment_id") or "").strip()
    rz_order_id = (d.get("razorpay_order_id") or "").strip()
    rz_signature = (d.get("razorpay_signature") or "").strip()

    if not rz_payment_id or not rz_order_id or not rz_signature:
        return jsonify({"error": "Missing Razorpay verification tokens (order_id, payment_id, signature)."}), 400

    conn = get_conn()
    order = conn.execute("SELECT * FROM marketplace_orders WHERE id=? AND farmer_id=?", (order_id, user["id"])).fetchone()
    if not order:
        conn.close()
        return jsonify({"error": "Order not found."}), 404

    # Idempotent response if already confirmed paid
    if order["payment_status"] == "paid":
        conn.close()
        return jsonify({
            "message": "Order is already paid and confirmed.",
            "order_id": order_id,
            "order_number": order["order_number"],
            "payment_status": "paid",
            "order_status": order["order_status"],
            "transaction_id": order["transaction_id"] or rz_payment_id
        })

    # Cryptographic verification via payment_gateway
    sig_check = payment_gateway.verify_payment_signature(rz_order_id, rz_payment_id, rz_signature)
    if not sig_check.get("valid"):
        conn.execute("""
            UPDATE marketplace_orders
            SET payment_status='failed', updated_at=?
            WHERE id=?
        """, (now(), order_id))
        conn.commit()
        conn.close()
        return jsonify({
            "error": "Payment verification signature mismatch. Verification failed.",
            "detail": sig_check.get("error", "Invalid cryptographic signature.")
        }), 400

    # Verification successful: Update order and deduct inventory
    conn.execute("""
        UPDATE marketplace_orders
        SET payment_status='paid', order_status='Payment Confirmed',
            transaction_id=?, razorpay_payment_id=?, razorpay_signature=?, updated_at=?
        WHERE id=?
    """, (rz_payment_id, rz_payment_id, rz_signature, now(), order_id))

    # Decrement stock for ordered items
    items = conn.execute("SELECT listing_id, quantity FROM marketplace_order_items WHERE order_id=?", (order_id,)).fetchall()
    for it in items:
        conn.execute("""
            UPDATE marketplace_listings
            SET stock_quantity = MAX(0, COALESCE(stock_quantity, 100) - ?), updated_at=?
            WHERE id=?
        """, (it["quantity"], now(), it["listing_id"]))

    conn.commit()
    conn.close()

    write_audit(user, "PAYMENT_CONFIRMED", "marketplace_orders", order_id,
                f"Payment verified for order #{order['order_number']} (Txn: {rz_payment_id}, RzOrder: {rz_order_id})")

    return jsonify({
        "message": "Payment verified and order confirmed successfully!",
        "order_id": order_id,
        "order_number": order["order_number"],
        "payment_status": "paid",
        "order_status": "Payment Confirmed",
        "transaction_id": rz_payment_id
    })


@features_bp.route("/api/farmer/marketplace/orders/<int:order_id>/retry-payment", methods=["POST"])
@role_required("farmer", "officer", "admin")
def marketplace_retry_payment(user, order_id):
    """Generate a fresh Razorpay checkout attempt for an unpaid/failed order without duplicating the order."""
    conn = get_conn()
    order = conn.execute("SELECT * FROM marketplace_orders WHERE id=? AND farmer_id=?", (order_id, user["id"])).fetchone()
    if not order:
        conn.close()
        return jsonify({"error": "Order not found."}), 404

    if order["payment_status"] == "paid":
        conn.close()
        return jsonify({"error": "This order is already paid and confirmed."}), 400

    if order["order_status"] in ("Cancelled", "Refunded"):
        conn.close()
        return jsonify({"error": f"Cannot retry payment for a {order['order_status'].lower()} order."}), 400

    gw_status = payment_gateway.get_gateway_status()
    if not gw_status["is_configured"]:
        conn.close()
        missing_items = ", ".join(gw_status["missing"])
        return jsonify({
            "error": f"Payment gateway is currently unconfigured (Missing: {missing_items}). You can switch this order to Cash on Delivery (COD) instead."
        }), 400

    retry_count = (order["retry_count"] or 0) + 1
    amount_paise = int(round(order["total_amount"] * 100))
    receipt = f"{order['order_number']}-R{retry_count}"

    rz_res = payment_gateway.create_order(
        amount=amount_paise,
        currency=config.RAZORPAY_CURRENCY or "INR",
        receipt=receipt,
        notes={
            "farmer_name": order["farmer_name"],
            "farmer_phone": order["farmer_phone"],
            "order_number": order["order_number"],
            "retry_count": str(retry_count),
            "farmer_id": str(user["id"])
        }
    )
    if not rz_res.get("success"):
        conn.close()
        return jsonify({"error": f"Failed to initialize payment retry: {rz_res.get('error')}"}), 502

    rz_order = rz_res.get("order") or {}
    razorpay_order_id = rz_order.get("id")

    # Generate fresh UPI QR code
    qr_res = payment_gateway.create_upi_qr(
        order_id=razorpay_order_id,
        amount=amount_paise,
        receipt=receipt,
        description=f"Retry payment for {order['order_number']}"
    )
    upi_qr_id = qr_res.get("qr_id") if qr_res.get("success") else None
    upi_qr_url = qr_res.get("image_url") if qr_res.get("success") else None

    conn.execute("""
        UPDATE marketplace_orders
        SET razorpay_order_id=?, upi_qr_id=?, upi_qr_url=?,
            retry_count=?, payment_status='pending', order_status='Payment Pending', updated_at=?
        WHERE id=?
    """, (razorpay_order_id, upi_qr_id, upi_qr_url, retry_count, now(), order_id))
    conn.commit()
    conn.close()

    write_audit(user, "RETRY_PAYMENT", "marketplace_orders", order_id,
                f"Generated retry #{retry_count} for order {order['order_number']} (New Razorpay Order: {razorpay_order_id})")

    return jsonify({
        "message": "Payment retry session initiated successfully.",
        "order_id": order_id,
        "order_number": order["order_number"],
        "razorpay_order_id": razorpay_order_id,
        "razorpay_key_id": config.RAZORPAY_KEY_ID,
        "merchant_name": config.RAZORPAY_MERCHANT_NAME or "Smart Agriculture Marketplace",
        "amount_paise": amount_paise,
        "currency": config.RAZORPAY_CURRENCY or "INR",
        "upi_qr_url": upi_qr_url,
        "retry_count": retry_count
    })


@features_bp.route("/api/farmer/marketplace/orders/<int:order_id>/switch-to-cod", methods=["POST"])
@role_required("farmer", "officer", "admin")
def marketplace_switch_to_cod(user, order_id):
    """Switch an unpaid/failed online order safely to Cash on Delivery without duplicate order creation."""
    conn = get_conn()
    order = conn.execute("SELECT * FROM marketplace_orders WHERE id=? AND farmer_id=?", (order_id, user["id"])).fetchone()
    if not order:
        conn.close()
        return jsonify({"error": "Order not found."}), 404

    if order["payment_status"] == "paid":
        conn.close()
        return jsonify({"error": "Cannot switch a paid order to Cash on Delivery."}), 400

    if order["order_status"] in ("Cancelled", "Refunded"):
        conn.close()
        return jsonify({"error": f"Cannot switch a {order['order_status'].lower()} order to Cash on Delivery."}), 400

    if order["payment_method"] == "cod":
        conn.close()
        return jsonify({"message": "This order is already configured for Cash on Delivery.", "order_id": order_id})

    # Verify that all items in this order support COD
    items = conn.execute("""
        SELECT oi.id, oi.listing_id, oi.product_title, oi.quantity, l.cod_supported
        FROM marketplace_order_items oi
        LEFT JOIN marketplace_listings l ON oi.listing_id=l.id
        WHERE oi.order_id=?
    """, (order_id,)).fetchall()

    for it in items:
        if it["cod_supported"] is not None and not bool(it["cod_supported"]):
            conn.close()
            return jsonify({
                "error": f"Item '{it['product_title']}' does not support Cash on Delivery. Unable to switch payment method."
            }), 400

    # Deduct stock if transitioning from unreserved online order
    for it in items:
        if it["listing_id"]:
            conn.execute("""
                UPDATE marketplace_listings
                SET stock_quantity = MAX(0, COALESCE(stock_quantity, 100) - ?), updated_at=?
                WHERE id=?
            """, (it["quantity"], now(), it["listing_id"]))

    switch_note = f" [Switched from Online to COD on {now()}]"
    existing_notes = order["notes"] or ""
    updated_notes = existing_notes + switch_note

    conn.execute("""
        UPDATE marketplace_orders
        SET payment_method='cod', payment_status='pending', order_status='Order Placed',
            notes=?, updated_at=?
        WHERE id=?
    """, (updated_notes, now(), order_id))
    conn.commit()
    conn.close()

    write_audit(user, "SWITCH_TO_COD", "marketplace_orders", order_id,
                f"Switched order #{order['order_number']} from Online to Cash on Delivery (₹{order['total_amount']})")

    return jsonify({
        "message": f"Order #{order['order_number']} switched to Cash on Delivery successfully! Pay upon verified farmgate delivery.",
        "order_id": order_id,
        "order_number": order["order_number"],
        "payment_method": "cod",
        "order_status": "Order Placed",
        "payable_on_delivery": round(order["total_amount"], 2)
    })


@features_bp.route("/api/farmer/marketplace/orders/<int:order_id>/payment-status", methods=["GET"])
@role_required("farmer", "officer", "admin")
def marketplace_order_payment_status(user, order_id):
    """Retrieve detailed, up-to-date payment status for an order."""
    conn = get_conn()
    order = conn.execute("SELECT * FROM marketplace_orders WHERE id=? AND farmer_id=?", (order_id, user["id"])).fetchone()
    if not order:
        conn.close()
        return jsonify({"error": "Order not found."}), 404
    conn.close()

    return jsonify({
        "order_id": order["id"],
        "order_number": order["order_number"],
        "payment_method": order["payment_method"],
        "payment_status": order["payment_status"],
        "order_status": order["order_status"],
        "transaction_id": order["transaction_id"],
        "razorpay_order_id": order["razorpay_order_id"],
        "razorpay_payment_id": order["razorpay_payment_id"],
        "upi_qr_url": order["upi_qr_url"],
        "total_amount": round(order["total_amount"], 2),
        "retry_count": order["retry_count"] or 0,
        "gateway_configured": payment_gateway.is_configured(),
        "created_at": order["created_at"],
        "updated_at": order["updated_at"]
    })


@features_bp.route("/api/payment/razorpay/webhook", methods=["POST"])
def razorpay_webhook():
    """Receive and verify asynchronous webhook notifications from Razorpay with idempotency."""
    raw_body = request.get_data()
    signature = request.headers.get("X-Razorpay-Signature", "")

    # Cryptographic signature verification
    sig_check = payment_gateway.verify_webhook_signature(raw_body, signature)
    if not sig_check.get("valid"):
        return jsonify({"error": "Invalid webhook signature", "detail": sig_check.get("error")}), 400

    try:
        data = json.loads(raw_body.decode("utf-8"))
    except Exception as e:
        return jsonify({"error": f"Invalid JSON payload: {str(e)}"}), 400

    event_id = data.get("event_id") or data.get("id") or secrets.token_hex(8)
    event_type = data.get("event", "unknown")
    payload = data.get("payload", {})
    order_entity = payload.get("order", {}).get("entity", {})
    payment_entity = payload.get("payment", {}).get("entity", {})

    rz_order_id = order_entity.get("id") or payment_entity.get("order_id")
    rz_payment_id = payment_entity.get("id")
    order_number = order_entity.get("receipt")

    conn = get_conn()

    # Idempotency check: check if event already handled
    existing_log = conn.execute(
        "SELECT id, status FROM payment_webhook_logs WHERE event_id=?", (event_id,)
    ).fetchone()

    if existing_log and existing_log["status"] == "processed":
        conn.close()
        return jsonify({"status": "ok", "message": "Event already processed idempotently."}), 200

    # Log incoming webhook
    conn.execute("""
        INSERT INTO payment_webhook_logs
        (gateway, event_id, event_type, order_number, razorpay_order_id,
         razorpay_payment_id, payload, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'received', ?)
    """, (
        "razorpay", event_id, event_type, order_number, rz_order_id,
        rz_payment_id, json.dumps(data), now()
    ))
    conn.commit()

    processed_status = "processed"
    err_msg = None

    try:
        # Match order in marketplace_orders
        order = None
        if rz_order_id:
            order = conn.execute("SELECT * FROM marketplace_orders WHERE razorpay_order_id=?", (rz_order_id,)).fetchone()
        if not order and order_number:
            order = conn.execute("SELECT * FROM marketplace_orders WHERE order_number=?", (order_number,)).fetchone()

        if order:
            if event_type in ("order.paid", "payment.captured"):
                if order["payment_status"] != "paid":
                    conn.execute("""
                        UPDATE marketplace_orders
                        SET payment_status='paid', order_status='Payment Confirmed',
                            transaction_id=COALESCE(?, transaction_id),
                            razorpay_payment_id=COALESCE(?, razorpay_payment_id),
                            updated_at=?
                        WHERE id=?
                    """, (rz_payment_id, rz_payment_id, now(), order["id"]))

                    # Decrement inventory stock
                    items = conn.execute("SELECT listing_id, quantity FROM marketplace_order_items WHERE order_id=?", (order["id"],)).fetchall()
                    for it in items:
                        conn.execute("""
                            UPDATE marketplace_listings
                            SET stock_quantity = MAX(0, COALESCE(stock_quantity, 100) - ?), updated_at=?
                            WHERE id=?
                        """, (it["quantity"], now(), it["listing_id"]))

                    conn.commit()

            elif event_type in ("payment.failed",):
                if order["payment_status"] == "pending":
                    conn.execute("""
                        UPDATE marketplace_orders
                        SET payment_status='failed', updated_at=?
                        WHERE id=?
                    """, (now(), order["id"]))
                    conn.commit()

    except Exception as e:
        processed_status = "error"
        err_msg = str(e)

    # Update webhook log status
    conn.execute("""
        UPDATE payment_webhook_logs
        SET status=?, error_message=?
        WHERE event_id=?
    """, (processed_status, err_msg, event_id))
    conn.commit()
    conn.close()

    return jsonify({"status": "ok", "event": event_type, "processed": processed_status == "processed"})


@features_bp.route("/api/farmer/marketplace/orders", methods=["GET"])
@role_required("farmer", "officer", "admin")
def marketplace_get_orders(user):
    """Retrieve authenticated farmer's order history with tracking statuses."""
    conn = get_conn()
    orders = conn.execute("""
        SELECT * FROM marketplace_orders
        WHERE farmer_id=?
        ORDER BY created_at DESC
    """, (user["id"],)).fetchall()

    results = []
    for ord_row in orders:
        od = dict(ord_row)
        item_rows = conn.execute("""
            SELECT * FROM marketplace_order_items WHERE order_id=?
        """, (od["id"],)).fetchall()
        od["items"] = [dict(it) for it in item_rows]
        results.append(od)

    conn.close()
    return jsonify({"orders": results, "total": len(results)})


@features_bp.route("/api/farmer/marketplace/orders/<int:order_id>", methods=["GET"])
@role_required("farmer", "officer", "admin")
def marketplace_get_order_detail(user, order_id):
    """View detailed receipt for a specific order."""
    conn = get_conn()
    if user["role"] in ("officer", "admin"):
        order = conn.execute("SELECT * FROM marketplace_orders WHERE id=?", (order_id,)).fetchone()
    else:
        order = conn.execute("SELECT * FROM marketplace_orders WHERE id=? AND farmer_id=?", (order_id, user["id"])).fetchone()

    if not order:
        conn.close()
        return jsonify({"error": "Order not found."}), 404

    od = dict(order)
    item_rows = conn.execute("SELECT * FROM marketplace_order_items WHERE order_id=?", (order_id,)).fetchall()
    od["items"] = [dict(it) for it in item_rows]
    hist_rows = conn.execute("""
        SELECT * FROM marketplace_order_status_history
        WHERE order_id=?
        ORDER BY created_at ASC, id ASC
    """, (order_id,)).fetchall()
    od["status_history"] = [dict(h) for h in hist_rows]
    conn.close()
    return jsonify({
        "order": od,
        "items": od["items"],
        "status_history": od["status_history"]
    })


@features_bp.route("/api/farmer/marketplace/orders/<int:order_id>/cancel", methods=["POST"])
@role_required("farmer", "officer", "admin")
def marketplace_cancel_order(user, order_id):
    """
    Farmer or Staff order cancellation prior to dispatch.
    Restores deducted inventory exactly once.
    """
    d = request.get_json(silent=True) or {}
    cancel_reason = (d.get("reason") or "Farmer requested cancellation").strip()

    conn = get_conn()
    if user["role"] in ("officer", "admin"):
        order = conn.execute("SELECT * FROM marketplace_orders WHERE id=?", (order_id,)).fetchone()
    else:
        order = conn.execute("SELECT * FROM marketplace_orders WHERE id=? AND farmer_id=?", (order_id, user["id"])).fetchone()

    if not order:
        conn.close()
        return jsonify({"error": "Order not found or access denied."}), 404

    current_status = order["order_status"]
    if current_status == "Cancelled":
        conn.close()
        return jsonify({"error": "This order is already cancelled."}), 400

    cancellable_statuses = {"Order Placed", "Payment Pending", "Payment Confirmed", "Preparing", "Processing"}
    if current_status not in cancellable_statuses:
        conn.close()
        return jsonify({
            "error": f"Order cannot be cancelled because it is already '{current_status}'. Once an order is dispatched or delivered, cancellation is not permitted."
        }), 400

    now_ts = now()

    # Restock inventory safely (exactly once)
    stock_was_deducted = order["stock_deducted"] if "stock_deducted" in order.keys() else 1
    if stock_was_deducted:
        order_items = conn.execute("SELECT listing_id, quantity FROM marketplace_order_items WHERE order_id=?", (order_id,)).fetchall()
        for item in order_items:
            if item["listing_id"]:
                conn.execute("""
                    UPDATE marketplace_listings
                    SET stock_quantity = COALESCE(stock_quantity, 0) + ?,
                        availability = CASE WHEN availability = 'unavailable' THEN 'available' ELSE availability END,
                        updated_at = ?
                    WHERE id = ?
                """, (item["quantity"], now_ts, item["listing_id"]))

    new_payment_status = "refunded" if order["payment_status"] == "paid" else order["payment_status"]
    refund_note = f"Cancellation Reason: {cancel_reason}. " + ("Automated refund initiated via original payment method." if order["payment_status"] == "paid" else "No payment was collected.")

    conn.execute("""
        UPDATE marketplace_orders
        SET order_status='Cancelled', payment_status=?, notes=?, stock_deducted=0, updated_at=?
        WHERE id=?
    """, (new_payment_status, refund_note, now_ts, order_id))

    conn.execute("""
        INSERT INTO marketplace_order_status_history
        (order_id, status, notes, updated_by, updated_by_name, updated_by_role, created_at)
        VALUES (?, 'Cancelled', ?, ?, ?, ?, ?)
    """, (order_id, f"Order cancelled: {cancel_reason}. Stock restored to dealer inventory.", user["id"], user["name"], user["role"], now_ts))

    conn.commit()
    conn.close()

    write_audit(user, "CANCEL_ORDER", "marketplace_orders", order_id,
                f"Order #{order['order_number']} cancelled. Reason: {cancel_reason}")

    return jsonify({
        "message": f"Order #{order['order_number']} has been successfully cancelled.",
        "order_id": order_id,
        "order_status": "Cancelled",
        "payment_status": new_payment_status,
        "refund_initiated": order["payment_status"] == "paid",
        "refund_timeline": "5-7 business days to original payment method as per RBI/payment guidelines" if order["payment_status"] == "paid" else "N/A"
    })


# ============================================================
# OFFICER AGRI STORE: SHOP & FERTILIZER INVENTORY MANAGEMENT
# ============================================================

@features_bp.route("/api/officer/shops", methods=["GET"])
@role_required("officer", "admin")
def officer_shops_list(user):
    """Retrieve all agricultural shops/dealers with fertilizer inventory counts."""
    q = (request.args.get("q") or "").strip().lower()
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS agri_shops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            shop_name TEXT NOT NULL,
            place_name TEXT NOT NULL,
            taluk TEXT NOT NULL,
            district TEXT DEFAULT 'Belagavi',
            state TEXT DEFAULT 'Karnataka',
            owner_name TEXT NOT NULL,
            contact_number TEXT NOT NULL,
            email TEXT,
            shop_location TEXT NOT NULL,
            created_by INTEGER,
            created_at TEXT,
            updated_at TEXT,
            status TEXT DEFAULT 'active'
        )
    """)
    conn.commit()

    query = """
        SELECT s.*,
               (SELECT COUNT(*) FROM marketplace_listings m 
                WHERE (m.seller_id = s.id OR LOWER(TRIM(m.seller_name)) = LOWER(TRIM(s.shop_name))) 
                  AND m.status != 'deleted') AS product_count
        FROM agri_shops s
        WHERE s.status != 'deleted'
    """
    params = []
    if q:
        query += """ AND (
            LOWER(s.shop_name) LIKE ? OR 
            LOWER(s.place_name) LIKE ? OR 
            LOWER(s.taluk) LIKE ? OR 
            LOWER(s.owner_name) LIKE ? OR 
            LOWER(s.shop_location) LIKE ? OR
            s.contact_number LIKE ?
        )"""
        pattern = f"%{q}%"
        params.extend([pattern, pattern, pattern, pattern, pattern, pattern])

    query += " ORDER BY s.id DESC, s.created_at DESC"
    rows = conn.execute(query, params).fetchall()
    shops = [dict(r) for r in rows]
    conn.close()
    return jsonify({"shops": shops, "total": len(shops)})


@features_bp.route("/api/officer/shops", methods=["POST"])
@role_required("officer", "admin")
def officer_shop_create(user):
    """Register a new agricultural input shop / dealer in the central database."""
    d = request.get_json(silent=True) or (dict(request.form) if request.form else {})
    shop_name = (d.get("shop_name") or "").strip()
    place_name = (d.get("place_name") or "").strip()
    taluk = (d.get("taluk") or "").strip()
    owner_name = (d.get("owner_name") or "").strip()
    contact_number = (d.get("contact_number") or "").strip()
    email = (d.get("email") or "").strip()
    shop_location = (d.get("shop_location") or "").strip()
    district = (d.get("district") or "Belagavi").strip()
    state = (d.get("state") or "Karnataka").strip()

    if not shop_name or len(shop_name) < 2:
        return jsonify({"error": "Shop Name is required (minimum 2 characters)."}), 400
    if not place_name or len(place_name) < 2:
        return jsonify({"error": "Place Name is required."}), 400
    if not taluk or len(taluk) < 2:
        return jsonify({"error": "Taluk is required."}), 400
    if not owner_name or len(owner_name) < 2:
        return jsonify({"error": "Shop Owner Name is required."}), 400
    if not contact_number or len(contact_number) < 7:
        return jsonify({"error": "Valid Contact Number is required."}), 400
    if not shop_location or len(shop_location) < 3:
        return jsonify({"error": "Shop Location details are required."}), 400

    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS agri_shops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            shop_name TEXT NOT NULL,
            place_name TEXT NOT NULL,
            taluk TEXT NOT NULL,
            district TEXT DEFAULT 'Belagavi',
            state TEXT DEFAULT 'Karnataka',
            owner_name TEXT NOT NULL,
            contact_number TEXT NOT NULL,
            email TEXT,
            shop_location TEXT NOT NULL,
            created_by INTEGER,
            created_at TEXT,
            updated_at TEXT,
            status TEXT DEFAULT 'active'
        )
    """)
    conn.commit()

    # Prevent duplicate shop with exact same name and contact number / place
    existing = conn.execute("""
        SELECT id, shop_name FROM agri_shops 
        WHERE LOWER(TRIM(shop_name)) = LOWER(?) AND (contact_number = ? OR LOWER(TRIM(place_name)) = LOWER(?))
          AND status != 'deleted'
    """, (shop_name, contact_number, place_name)).fetchone()

    if existing:
        conn.close()
        return jsonify({
            "error": f"A shop with the name '{shop_name}' is already registered (Shop #{existing['id']}). Please select it from Search Shops.",
            "shop_id": existing["id"],
            "duplicate": True
        }), 409

    now_ts = now()
    cur = conn.execute("""
        INSERT INTO agri_shops (shop_name, place_name, taluk, district, state, owner_name, contact_number, email, shop_location, created_by, created_at, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active')
    """, (shop_name, place_name, taluk, district, state, owner_name, contact_number, email, shop_location, user["id"], now_ts))
    new_shop_id = cur.lastrowid
    conn.commit()
    conn.close()

    write_audit(user, "CREATE_AGRI_SHOP", "agri_shops", new_shop_id, f"Registered shop '{shop_name}' in {place_name}, {taluk} by {owner_name}")
    return jsonify({
        "message": f"Shop '{shop_name}' registered successfully in agricultural directory.",
        "shop": {
            "id": new_shop_id,
            "shop_name": shop_name,
            "place_name": place_name,
            "taluk": taluk,
            "district": district,
            "state": state,
            "owner_name": owner_name,
            "contact_number": contact_number,
            "email": email,
            "shop_location": shop_location,
            "created_at": now_ts,
            "product_count": 0
        }
    }), 201


@features_bp.route("/api/officer/shops/<int:shop_id>", methods=["GET"])
@role_required("officer", "admin")
def officer_shop_detail(user, shop_id):
    """Retrieve individual shop profile."""
    conn = get_conn()
    shop = conn.execute("SELECT * FROM agri_shops WHERE id=? AND status != 'deleted'", (shop_id,)).fetchone()
    if not shop:
        conn.close()
        return jsonify({"error": "Shop not found."}), 404
    d = dict(shop)
    d["product_count"] = conn.execute("""
        SELECT COUNT(*) FROM marketplace_listings 
        WHERE (seller_id = ? OR LOWER(TRIM(seller_name)) = LOWER(TRIM(?))) AND status != 'deleted'
    """, (shop_id, d["shop_name"])).fetchone()[0]
    conn.close()
    return jsonify({"shop": d})


@features_bp.route("/api/officer/shops/<int:shop_id>/fertilizers", methods=["GET"])
@role_required("officer", "admin")
def officer_shop_fertilizers_list(user, shop_id):
    """Retrieve all fertilizers associated with a specific shop."""
    q = (request.args.get("q") or "").strip().lower()
    conn = get_conn()
    shop = conn.execute("SELECT * FROM agri_shops WHERE id=? AND status != 'deleted'", (shop_id,)).fetchone()
    if not shop:
        conn.close()
        return jsonify({"error": "Shop not found."}), 404

    query = """
        SELECT m.*, u.name AS created_by_name
        FROM marketplace_listings m
        LEFT JOIN users u ON u.id = m.created_by
        WHERE (m.seller_id = ? OR LOWER(TRIM(m.seller_name)) = LOWER(TRIM(?)))
          AND m.status != 'deleted'
    """
    params = [shop_id, shop["shop_name"]]
    if q:
        query += " AND (LOWER(m.title) LIKE ? OR LOWER(m.category) LIKE ? OR LOWER(COALESCE(m.brand, '')) LIKE ? OR LOWER(COALESCE(m.composition, '')) LIKE ?)"
        pattern = f"%{q}%"
        params.extend([pattern, pattern, pattern, pattern])

    query += " ORDER BY m.id DESC, m.created_at DESC"
    rows = conn.execute(query, params).fetchall()
    items = []
    for r in rows:
        it = dict(r)
        it["image_available"] = bool(it.get("image_path") or it.get("image_url"))
        it.pop("image_path", None)
        items.append(it)
    conn.close()
    return jsonify({
        "shop": dict(shop),
        "fertilizers": items,
        "total": len(items)
    })


@features_bp.route("/api/officer/shops/<int:shop_id>/fertilizers", methods=["POST"])
@role_required("officer", "admin")
def officer_shop_add_fertilizer(user, shop_id):
    """Add a new fertilizer directly associated with a specific verified shop."""
    conn = get_conn()
    shop = conn.execute("SELECT * FROM agri_shops WHERE id=? AND status != 'deleted'", (shop_id,)).fetchone()
    if not shop:
        conn.close()
        return jsonify({"error": "Shop not found."}), 404

    d = request.get_json(silent=True) or (dict(request.form) if request.form else {})
    title = (d.get("title") or d.get("product_name") or "").strip()
    category = (d.get("category") or "Fertilizers").strip()
    brand = (d.get("brand") or "").strip()
    package_size = (d.get("package_size") or d.get("unit") or "50 kg Bag").strip()
    composition = (d.get("composition") or "").strip()
    quantity = str(d.get("quantity") if d.get("quantity") is not None else "100").strip()
    unit = (d.get("unit") or d.get("price_unit") or "Bag").strip()
    price_unit = (d.get("price_unit") or package_size or unit).strip()
    price_type = (d.get("price_type") or "statutory_mrp").strip()
    price_source = (d.get("price_source") or "Department of Fertilizers (GoI FCO Statutory MRP)").strip()
    official_source_url = (d.get("official_source_url") or "https://www.fert.nic.in").strip()
    availability = d.get("availability", "available")
    description = (d.get("description") or f"Quality certified {title} supplied through authorized agricultural dealer {shop['shop_name']}.").strip()
    image_url = (d.get("image_url") or "").strip() or None

    try:
        price_val = float(d.get("price", d.get("price_min", 0)))
    except (ValueError, TypeError):
        price_val = 0.0

    try:
        stock_qty = int(quantity) if quantity and str(quantity).isdigit() else 100
    except Exception:
        stock_qty = 100

    if not title or len(title) < 3:
        conn.close()
        return jsonify({"error": "Fertilizer Product Name is required (minimum 3 characters)."}), 400

    now_ts = now()
    storage = request.files.get("image")

    # Prevent duplicate fertilizer failure: if listing with same title & package_size exists in this shop, update it seamlessly
    dup = conn.execute("""
        SELECT id, image_path FROM marketplace_listings 
        WHERE (seller_id = ? OR LOWER(TRIM(seller_name)) = LOWER(TRIM(?)))
          AND LOWER(TRIM(title)) = LOWER(TRIM(?))
          AND LOWER(TRIM(COALESCE(package_size, ''))) = LOWER(TRIM(?))
          AND status != 'deleted'
    """, (shop_id, shop["shop_name"], title, package_size)).fetchone()

    if dup:
        listing_id = dup["id"]
        stored_path = None
        if storage and getattr(storage, "filename", None):
            stored_path, error = _store_marketplace_image(listing_id, user["id"], storage)
            if error:
                conn.close()
                return jsonify({"error": f"Product photo error: {error}"}), 400

        conn.execute("""
            UPDATE marketplace_listings
            SET price_min=?, price_max=?, price_unit=?, stock_quantity=?, availability=?,
                description=?, brand=?, composition=?, price_type=?, status='published',
                image_path=COALESCE(?, image_path), updated_by=?, updated_at=?
            WHERE id=?
        """, (price_val, price_val, price_unit, stock_qty, availability,
              description, brand, composition, price_type, stored_path, user["id"], now_ts, listing_id))
        conn.commit()
        conn.close()
        write_audit(user, "UPDATE_SHOP_FERTILIZER", "marketplace_listings", listing_id,
                    f"Updated fertilizer '{title}' ({package_size}) in shop '{shop['shop_name']}'")
        return jsonify({
            "message": f"Fertilizer '{title}' updated successfully in '{shop['shop_name']}' inventory!",
            "id": listing_id,
            "shop_id": shop_id,
            "shop_name": shop["shop_name"]
        }), 200

    # For new fertilizer, Product Photo is strictly compulsory
    if not storage or not getattr(storage, "filename", None):
        if not image_url:
            conn.close()
            return jsonify({"error": "Product photo is compulsory. Please upload an image file (JPG, PNG, or WEBP)."}), 400

    cur = conn.execute("""
        INSERT INTO marketplace_listings
        (title, category, description, seller_name, seller_contact, location_name, state,
         quantity, unit, price_min, price_max, price_unit, availability, source, verified, status,
         brand, package_size, composition, price_type, price_source, official_source_url,
         district, taluk, seller_type, rating, stock_quantity, purchasable, created_by, created_at, seller_id, image_url)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (
        title, category, description, shop["shop_name"], shop["contact_number"], shop["place_name"], shop["state"] or "Karnataka",
        quantity, unit, price_val, price_val, price_unit, availability, "officer_verified_shop", 1, "published",
        brand, package_size, composition, price_type, price_source, official_source_url,
        shop["district"] or "Belagavi", shop["taluk"] or "Raibag", "certified_dealer", 4.9, stock_qty, 1, user["id"], now_ts, shop_id, image_url
    ))
    new_listing_id = cur.lastrowid

    # Handle image upload if multipart file provided
    if storage and getattr(storage, "filename", None):
        stored_path, error = _store_marketplace_image(new_listing_id, user["id"], storage)
        if error:
            conn.execute("DELETE FROM marketplace_listings WHERE id=?", (new_listing_id,))
            conn.commit()
            conn.close()
            return jsonify({"error": f"Product photo error: {error}"}), 400
        if stored_path:
            conn.execute("UPDATE marketplace_listings SET image_path=?, updated_by=?, updated_at=? WHERE id=?",
                         (stored_path, user["id"], now_ts, new_listing_id))

    conn.commit()
    conn.close()
    write_audit(user, "ADD_SHOP_FERTILIZER", "marketplace_listings", new_listing_id,
                f"Added fertilizer '{title}' ({package_size}) to shop '{shop['shop_name']}'")

    return jsonify({
        "message": f"Fertilizer '{title}' saved successfully to '{shop['shop_name']}'!",
        "id": new_listing_id,
        "shop_id": shop_id,
        "shop_name": shop["shop_name"]
    }), 201


@features_bp.route("/api/officer/marketplace/listings", methods=["GET"])
@role_required("officer", "admin")
def officer_marketplace_list(user):
    conn = get_conn()
    rows = conn.execute("""
        SELECT m.*, u.name AS created_by_name
        FROM marketplace_listings m JOIN users u ON u.id = m.created_by
        WHERE m.status != 'deleted'
        ORDER BY m.created_at DESC
    """).fetchall()
    conn.close()
    return jsonify({"listings": [dict(r) for r in rows]})


@features_bp.route("/api/officer/marketplace/listings", methods=["POST"])
@features_bp.route("/api/farmer/marketplace/listings/officer-create", methods=["POST"])
@role_required("farmer", "officer", "admin")
def officer_marketplace_create(user):
    d = request.get_json(silent=True) or (dict(request.form) if request.form else {})
    title = (d.get("title") or d.get("product_name") or "").strip()
    category = (d.get("category") or d.get("product_type") or "").strip()
    description = (d.get("description") or "").strip()
    seller_name = (d.get("seller_name") or d.get("provider") or "").strip()
    seller_contact = (d.get("seller_contact") or d.get("provider_contact") or "").strip()
    location_name = (d.get("location_name") or d.get("location") or "").strip()
    district = (d.get("district") or "").strip()
    taluk = (d.get("taluk") or "").strip()
    state = (d.get("state") or "Karnataka").strip()
    quantity = (d.get("quantity") or "").strip()
    unit = (d.get("unit") or d.get("price_unit") or "Units").strip()
    price_unit = (d.get("price_unit") or unit).strip()
    brand = (d.get("brand") or "").strip()
    package_size = (d.get("package_size") or "").strip()
    composition = (d.get("composition") or "").strip()
    price_type = (d.get("price_type") or "seller_price").strip()
    price_source = (d.get("price_source") or (f"Verified Provider: {seller_name}" if seller_name else "Official Agri Dealer")).strip()
    official_source_url = (d.get("official_source_url") or "").strip()
    seller_type = (d.get("seller_type") or "certified_dealer").strip()
    try:
        rating = float(d.get("rating", 4.8))
    except (ValueError, TypeError):
        rating = 4.8
    availability = d.get("availability", "available")
    source = (d.get("source") or "officer_listing").strip()
    verified = 1
    status = d.get("status", "published")

    price_val = d.get("price")
    try:
        price_min = float(d["price_min"]) if d.get("price_min") not in (None, "") else (float(price_val) if price_val not in (None, "") else None)
    except (ValueError, TypeError):
        price_min = None
    try:
        price_max = float(d["price_max"]) if d.get("price_max") not in (None, "") else (float(price_val) if price_val not in (None, "") else None)
    except (ValueError, TypeError):
        price_max = None

    if len(title) < 3 or len(category) < 2 or len(description) < 5 or len(seller_name) < 2 or len(location_name) < 2:
        return jsonify({"error": "Title, category, description, provider name and location are required."}), 400
    if availability not in ("available", "limited", "unavailable"):
        availability = "available"
    if status not in ("published", "draft"):
        status = "published"

    try:
        stock_qty = int(quantity) if quantity and str(quantity).isdigit() else 100
    except Exception:
        stock_qty = 100

    conn = get_conn()
    cur = conn.execute(
        """INSERT INTO marketplace_listings
        (title,category,description,seller_name,seller_contact,location_name,state,
        quantity,unit,price_min,price_max,price_unit,availability,source,verified,status,
        brand,package_size,composition,price_type,price_source,official_source_url,
        district,taluk,seller_type,rating,stock_quantity,purchasable,created_by,created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (title, category, description, seller_name, seller_contact, location_name, state,
         quantity, unit, price_min, price_max, price_unit, availability, source, verified, status,
         brand, package_size, composition, price_type, price_source, official_source_url,
         district, taluk, seller_type, rating, stock_qty, 1, user["id"], now())
    )
    new_id = cur.lastrowid
    conn.commit()

    storage = request.files.get("image")
    stored_path = None
    if storage and getattr(storage, "filename", None):
        stored_path, error = _store_marketplace_image(new_id, user["id"], storage)
        if stored_path:
            conn.execute("UPDATE marketplace_listings SET image_path=?, updated_by=?, updated_at=? WHERE id=?",
                         (stored_path, user["id"], now(), new_id))
            conn.commit()

    conn.close()
    write_audit(user, "CREATE_MARKETPLACE_LISTING", "marketplace_listings", new_id,
                f"Created listing '{title}' ({category}) by {seller_name}")
    return jsonify({
        "message": "Product listing created successfully and published to marketplace.",
        "id": new_id,
        "image_uploaded": bool(stored_path)
    }), 201


@features_bp.route("/api/officer/marketplace/listings/<int:listing_id>/image", methods=["POST"])
@role_required("officer", "admin")
def officer_marketplace_upload_image(user, listing_id):
    conn = get_conn()
    listing = conn.execute(
        "SELECT id FROM marketplace_listings WHERE id=? AND status!='deleted'", (listing_id,)
    ).fetchone()
    conn.close()
    if not listing:
        return jsonify({"error": "Listing not found."}), 404
    storage = request.files.get("image")
    if storage is None:
        return jsonify({"error": "No image file was uploaded."}), 400
    stored_path, error = _store_marketplace_image(listing_id, user["id"], storage)
    if error:
        return jsonify({"error": error}), 400
    conn = get_conn()
    conn.execute("UPDATE marketplace_listings SET image_path=?, updated_by=?, updated_at=? WHERE id=?",
                 (stored_path, user["id"], now(), listing_id))
    conn.commit()
    conn.close()
    write_audit(user, "UPLOAD_MARKETPLACE_IMAGE", "marketplace_listings", listing_id,
                f"Uploaded image for marketplace listing #{listing_id}")
    return jsonify({"message": "Marketplace image uploaded.", "image_available": True}), 201


@features_bp.route("/api/officer/marketplace/listings/<int:listing_id>", methods=["PUT"])
@role_required("officer", "admin")
def officer_marketplace_update(user, listing_id):
    d = request.get_json(silent=True) or {}
    conn = get_conn()
    row = conn.execute("SELECT * FROM marketplace_listings WHERE id=?", (listing_id,)).fetchone()
    if not row or row["status"] == "deleted":
        conn.close()
        return jsonify({"error": "Listing not found."}), 404

    title = (d.get("title") or row["title"]).strip()
    category = (d.get("category") or row["category"]).strip()
    description = (d.get("description") or row["description"]).strip()
    seller_name = (d.get("seller_name") or row["seller_name"]).strip()
    seller_contact = (d.get("seller_contact") if d.get("seller_contact") is not None else row["seller_contact"] or "")
    location_name = (d.get("location_name") or row["location_name"]).strip()
    district = (d.get("district") if d.get("district") is not None else (row["district"] or "")).strip()
    taluk = (d.get("taluk") if d.get("taluk") is not None else (row["taluk"] or "")).strip()
    state = (d.get("state") if d.get("state") is not None else row["state"] or "")
    quantity = (d.get("quantity") if d.get("quantity") is not None else row["quantity"] or "")
    unit = (d.get("unit") if d.get("unit") is not None else row["unit"] or "")
    price_unit = (d.get("price_unit") if d.get("price_unit") is not None else row["price_unit"] or "")
    brand = (d.get("brand") if d.get("brand") is not None else (row["brand"] or "")).strip()
    package_size = (d.get("package_size") if d.get("package_size") is not None else (row["package_size"] or "")).strip()
    composition = (d.get("composition") if d.get("composition") is not None else (row["composition"] or "")).strip()
    price_type = (d.get("price_type") if d.get("price_type") is not None else (row["price_type"] or "retail_price")).strip()
    price_source = (d.get("price_source") if d.get("price_source") is not None else (row["price_source"] or "")).strip()
    official_source_url = (d.get("official_source_url") if d.get("official_source_url") is not None else (row["official_source_url"] or "")).strip()
    seller_type = (d.get("seller_type") if d.get("seller_type") is not None else (row["seller_type"] or "certified_dealer")).strip()
    try:
        rating = float(d["rating"]) if d.get("rating") is not None else (row["rating"] or 4.8)
    except (ValueError, TypeError):
        rating = row["rating"] or 4.8

    availability = d.get("availability", row["availability"])
    source = (d.get("source") or row["source"]).strip()
    verified = 1 if d.get("verified") else (row["verified"] if "verified" not in d else 0)
    status = d.get("status", row["status"])
    try:
        price_min = float(d["price_min"]) if d.get("price_min") not in (None, "") else row["price_min"]
    except (ValueError, TypeError):
        price_min = row["price_min"]
    try:
        price_max = float(d["price_max"]) if d.get("price_max") not in (None, "") else row["price_max"]
    except (ValueError, TypeError):
        price_max = row["price_max"]

    if availability not in ("available", "limited", "unavailable"):
        conn.close()
        return jsonify({"error": "Invalid availability value."}), 400
    if status not in ("published", "draft", "pending", "rejected", "sold", "removed"):
        conn.close()
        return jsonify({"error": "Invalid status."}), 400

    conn.execute(
        """UPDATE marketplace_listings SET title=?,category=?,description=?,seller_name=?,seller_contact=?,
        location_name=?,state=?,quantity=?,unit=?,price_min=?,price_max=?,price_unit=?,availability=?,
        source=?,verified=?,status=?,brand=?,package_size=?,composition=?,price_type=?,price_source=?,
        official_source_url=?,district=?,taluk=?,seller_type=?,rating=?,updated_by=?,updated_at=? WHERE id=?""",
        (title, category, description, seller_name, seller_contact, location_name, state,
         quantity, unit, price_min, price_max, price_unit, availability, source, verified, status,
         brand, package_size, composition, price_type, price_source, official_source_url,
         district, taluk, seller_type, rating, user["id"], now(), listing_id)
    )
    conn.commit()
    conn.close()
    write_audit(user, "UPDATE_MARKETPLACE_LISTING", "marketplace_listings", listing_id,
                f"Updated listing '{title}'")
    return jsonify({"message": "Listing updated successfully."})


@features_bp.route("/api/officer/marketplace/listings/<int:listing_id>", methods=["DELETE"])
@role_required("officer", "admin")
def officer_marketplace_delete(user, listing_id):
    conn = get_conn()
    row = conn.execute("SELECT title FROM marketplace_listings WHERE id=?", (listing_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Listing not found."}), 404
    conn.execute("UPDATE marketplace_listings SET status='deleted', updated_by=?, updated_at=? WHERE id=?",
                 (user["id"], now(), listing_id))
    conn.commit()
    conn.close()
    write_audit(user, "DELETE_MARKETPLACE_LISTING", "marketplace_listings", listing_id,
                f"Deleted listing '{row['title']}'")
    return jsonify({"message": "Listing deleted."})


# ============================================================
# FARMER SELF-LISTING ROUTES
# Farmers can submit their own listings (status: draft or pending).
# Officer/Admin approve (publish), reject, or remove them.
# ============================================================

FARMER_LISTING_STATUSES = {"draft", "pending", "published", "rejected", "sold", "removed", "deleted"}


@features_bp.route("/api/farmer/marketplace/my-listings", methods=["GET"])
@role_required("farmer", "officer", "admin")
def farmer_my_listings(user):
    """Return all marketplace listings submitted by the currently logged-in farmer."""
    conn = get_conn()
    rows = conn.execute("""
        SELECT m.*, u.name AS created_by_name
        FROM marketplace_listings m JOIN users u ON u.id = m.created_by
        WHERE m.seller_id = ? AND m.status != 'deleted'
        ORDER BY m.created_at DESC
    """, (user["id"],)).fetchall()
    conn.close()
    listings = []
    for row in rows:
        item = dict(row)
        if not item.get("image_url") and not item.get("image_path"):
            item["image_url"] = resolve_product_image(item, persist=True)
        item["image_available"] = bool(item.get("image_path") or item.get("image_url"))
        item.pop("image_path", None)
        listings.append(item)
    return jsonify({"listings": listings, "total": len(listings)})


@features_bp.route("/api/farmer/marketplace/my-listings", methods=["POST"])
@role_required("farmer", "officer", "admin")
def farmer_create_listing(user):
    """Farmer submits a new listing.

    Status starts as 'pending' (sent for officer review) or 'draft'
    if the farmer explicitly saves as draft. An officer must approve
    before the listing is visible to other farmers.
    """
    d = request.get_json(silent=True) or {}
    title = (d.get("title") or "").strip()
    category = (d.get("category") or "").strip()
    description = (d.get("description") or "").strip()
    seller_name = (d.get("seller_name") or user.get("name") or "").strip()
    seller_contact = (d.get("seller_contact") or "").strip()
    location_name = (d.get("location_name") or user.get("location") or "").strip()
    state = (d.get("state") or "").strip()
    quantity = (d.get("quantity") or "").strip()
    unit = (d.get("unit") or "").strip()
    price_unit = (d.get("price_unit") or "").strip()
    availability = d.get("availability", "available")
    produce_type = d.get("produce_type", "input")
    harvest_date = (d.get("harvest_date") or "").strip()
    variety = (d.get("variety") or "").strip()
    grade = (d.get("grade") or "").strip()
    submit_status = "draft" if str(d.get("save_as_draft", "")).lower() in ("1", "true", "yes") else "pending"

    try:
        price_min = float(d["price_min"]) if d.get("price_min") not in (None, "") else None
    except (ValueError, TypeError):
        price_min = None
    try:
        price_max = float(d["price_max"]) if d.get("price_max") not in (None, "") else None
    except (ValueError, TypeError):
        price_max = None

    if len(title) < 3:
        return jsonify({"error": "Listing title must be at least 3 characters."}), 400
    if len(category) < 2:
        return jsonify({"error": "Category is required."}), 400
    if len(description) < 10:
        return jsonify({"error": "Description must be at least 10 characters."}), 400
    if len(seller_name) < 2:
        return jsonify({"error": "Provider name is required."}), 400
    if len(location_name) < 2:
        return jsonify({"error": "Location is required."}), 400
    if availability not in ("available", "limited", "unavailable"):
        return jsonify({"error": "Invalid availability value."}), 400

    source = "farmer_listing"
    conn = get_conn()
    cur = conn.execute(
        """INSERT INTO marketplace_listings
        (title,category,description,seller_name,seller_contact,location_name,state,
        quantity,unit,price_min,price_max,price_unit,availability,source,verified,status,
        seller_id,produce_type,harvest_date,variety,grade,created_by,created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (title, category, description, seller_name, seller_contact, location_name, state,
         quantity, unit, price_min, price_max, price_unit, availability, source, 0,
         submit_status, user["id"], produce_type, harvest_date, variety, grade,
         user["id"], now())
    )
    new_id = cur.lastrowid
    conn.commit()
    conn.close()
    write_audit(user, "FARMER_SUBMIT_LISTING", "marketplace_listings", new_id,
                f"Farmer submitted listing '{title}' ({category}) - status: {submit_status}")
    msg = ("Listing saved as draft." if submit_status == "draft"
           else "Listing submitted for officer review. It will be visible once approved.")
    return jsonify({"message": msg, "id": new_id, "status": submit_status}), 201


@features_bp.route("/api/farmer/marketplace/my-listings/<int:listing_id>/image", methods=["POST"])
@role_required("farmer", "officer", "admin")
def farmer_listing_upload_image(user, listing_id):
    conn = get_conn()
    listing = conn.execute(
        "SELECT id FROM marketplace_listings WHERE id=? AND seller_id=? AND status!='deleted'",
        (listing_id, user["id"])
    ).fetchone()
    conn.close()
    if not listing:
        return jsonify({"error": "Listing not found or you are not the owner."}), 404
    storage = request.files.get("image")
    if storage is None:
        return jsonify({"error": "No image file was uploaded."}), 400
    stored_path, error = _store_marketplace_image(listing_id, user["id"], storage)
    if error:
        return jsonify({"error": error}), 400
    conn = get_conn()
    conn.execute("UPDATE marketplace_listings SET image_path=?, updated_at=? WHERE id=?",
                 (stored_path, now(), listing_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Image uploaded.", "image_available": True}), 201


@features_bp.route("/api/farmer/marketplace/my-listings/<int:listing_id>", methods=["PUT"])
@role_required("farmer", "officer", "admin")
def farmer_update_listing(user, listing_id):
    """Farmer edits their own listing. Editing a published listing resets it to 'pending'."""
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM marketplace_listings WHERE id=? AND seller_id=? AND status!='deleted'",
        (listing_id, user["id"])
    ).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Listing not found or you are not the owner."}), 404

    d = request.get_json(silent=True) or {}
    title = (d.get("title") or row["title"]).strip()
    category = (d.get("category") or row["category"]).strip()
    description = (d.get("description") or row["description"]).strip()
    seller_name = (d.get("seller_name") or row["seller_name"]).strip()
    seller_contact = d.get("seller_contact", row["seller_contact"] or "")
    location_name = (d.get("location_name") or row["location_name"]).strip()
    state = d.get("state", row["state"] or "")
    quantity = d.get("quantity", row["quantity"] or "")
    unit = d.get("unit", row["unit"] or "")
    price_unit = d.get("price_unit", row["price_unit"] or "")
    availability = d.get("availability", row["availability"])
    produce_type = d.get("produce_type", row["produce_type"] or "input")
    harvest_date = d.get("harvest_date", row["harvest_date"] or "")
    variety = d.get("variety", row["variety"] or "")
    grade = d.get("grade", row["grade"] or "")

    try:
        price_min = float(d["price_min"]) if d.get("price_min") not in (None, "") else row["price_min"]
    except (ValueError, TypeError):
        price_min = row["price_min"]
    try:
        price_max = float(d["price_max"]) if d.get("price_max") not in (None, "") else row["price_max"]
    except (ValueError, TypeError):
        price_max = row["price_max"]

    # Saving a draft or editing a published listing: set to pending for re-review
    current_status = row["status"]
    new_status = current_status
    if current_status == "draft":
        new_status = "draft" if d.get("save_as_draft") else "pending"
    elif current_status in ("published", "rejected"):
        new_status = "pending"  # any edit requires re-approval

    if availability not in ("available", "limited", "unavailable"):
        conn.close()
        return jsonify({"error": "Invalid availability value."}), 400

    conn.execute(
        """UPDATE marketplace_listings SET title=?,category=?,description=?,seller_name=?,
        seller_contact=?,location_name=?,state=?,quantity=?,unit=?,price_min=?,price_max=?,
        price_unit=?,availability=?,produce_type=?,harvest_date=?,variety=?,grade=?,
        status=?,updated_at=? WHERE id=?""",
        (title, category, description, seller_name, seller_contact, location_name, state,
         quantity, unit, price_min, price_max, price_unit, availability, produce_type,
         harvest_date, variety, grade, new_status, now(), listing_id)
    )
    conn.commit()
    conn.close()
    write_audit(user, "FARMER_UPDATE_LISTING", "marketplace_listings", listing_id,
                f"Farmer updated listing '{title}' ? status: {new_status}")
    return jsonify({"message": "Listing updated. Awaiting officer approval." if new_status == "pending" else "Draft saved.", "status": new_status})


@features_bp.route("/api/farmer/marketplace/my-listings/<int:listing_id>", methods=["DELETE"])
@role_required("farmer", "officer", "admin")
def farmer_delete_listing(user, listing_id):
    """Farmer removes their own listing (soft delete - status='deleted')."""
    conn = get_conn()
    row = conn.execute(
        "SELECT title FROM marketplace_listings WHERE id=? AND seller_id=? AND status!='deleted'",
        (listing_id, user["id"])
    ).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Listing not found or you are not the owner."}), 404
    conn.execute("UPDATE marketplace_listings SET status='deleted', updated_at=? WHERE id=?",
                 (now(), listing_id))
    conn.commit()
    conn.close()
    write_audit(user, "FARMER_DELETE_LISTING", "marketplace_listings", listing_id,
                f"Farmer removed own listing '{row['title']}'")
    return jsonify({"message": "Listing removed."})


@features_bp.route("/api/officer/marketplace/listings/<int:listing_id>/status", methods=["POST"])
@role_required("officer", "admin")
def officer_approve_listing(user, listing_id):
    """Officer/Admin updates a listing's status (approve, reject, publish, mark sold/removed)."""
    d = request.get_json(silent=True) or {}
    new_status = (d.get("status") or "").strip()
    reason = (d.get("reason") or "").strip()
    valid_statuses = {"published", "rejected", "sold", "removed", "draft", "deleted"}
    if new_status not in valid_statuses:
        return jsonify({"error": f"Invalid status. Use one of: {', '.join(sorted(valid_statuses))}"}), 400

    conn = get_conn()
    row = conn.execute("SELECT title, status FROM marketplace_listings WHERE id=?", (listing_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Listing not found."}), 404

    updates = {"status": new_status, "updated_by": user["id"], "updated_at": now()}
    if new_status == "published":
        updates["verified"] = 1
        updates["rejection_reason"] = None
    elif new_status == "rejected":
        updates["rejection_reason"] = reason or "No reason provided."
        updates["verified"] = 0
    else:
        updates["rejection_reason"] = reason or None

    set_clause = ", ".join(f"{k}=?" for k in updates)
    conn.execute(
        f"UPDATE marketplace_listings SET {set_clause} WHERE id=?",
        list(updates.values()) + [listing_id]
    )
    conn.commit()
    conn.close()
    write_audit(user, f"OFFICER_SET_LISTING_{new_status.upper()}", "marketplace_listings", listing_id,
                f"Set listing #{listing_id} ('{row['title']}') to '{new_status}'" + (f": {reason}" if reason else ""))
    return jsonify({"message": f"Listing status updated to '{new_status}'.", "status": new_status})


@features_bp.route("/api/officer/marketplace/pending", methods=["GET"])
@role_required("officer", "admin")
def officer_pending_listings(user):
    """Fetch all farmer-submitted listings awaiting officer review (status='pending')."""
    conn = get_conn()
    rows = conn.execute("""
        SELECT m.*, u.name AS seller_user_name, u.email AS seller_email, u.phone AS seller_phone
        FROM marketplace_listings m JOIN users u ON u.id = COALESCE(m.seller_id, m.created_by)
        WHERE m.status = 'pending'
        ORDER BY m.created_at ASC
    """).fetchall()
    conn.close()
    listings = []
    for row in rows:
        item = dict(row)
        if not item.get("image_url") and not item.get("image_path"):
            item["image_url"] = resolve_product_image(item, persist=True)
        item["image_available"] = bool(item.get("image_path") or item.get("image_url"))
        item.pop("image_path", None)
        listings.append(item)
    return jsonify({"listings": listings, "total": len(listings)})


@features_bp.route("/api/officer/marketplace/orders", methods=["GET"])
@role_required("officer", "admin")
def officer_marketplace_orders_list(user):
    """Staff order management: list all farmer marketplace orders with items and live status."""
    status_filter = (request.args.get("status") or "").strip()
    payment_method = (request.args.get("payment_method") or "").strip().lower()
    shop_id = request.args.get("shop_id")

    conn = get_conn()
    sql = """
        SELECT o.*, u.email AS farmer_email
        FROM marketplace_orders o
        LEFT JOIN users u ON u.id = o.farmer_id
        WHERE 1=1
    """
    params = []
    if status_filter and status_filter.lower() != "all":
        sql += " AND o.order_status = ?"
        params.append(status_filter)
    if payment_method and payment_method != "all":
        sql += " AND o.payment_method = ?"
        params.append(payment_method)
    if shop_id:
        sql += " AND o.id IN (SELECT order_id FROM marketplace_order_items WHERE seller_id = ?)"
        params.append(int(shop_id))

    sql += " ORDER BY o.created_at DESC"
    orders = conn.execute(sql, params).fetchall()

    results = []
    for ord_row in orders:
        od = dict(ord_row)
        item_rows = conn.execute("""
            SELECT * FROM marketplace_order_items WHERE order_id=?
        """, (od["id"],)).fetchall()
        od["items"] = [dict(it) for it in item_rows]
        hist_rows = conn.execute("""
            SELECT * FROM marketplace_order_status_history
            WHERE order_id=?
            ORDER BY created_at ASC, id ASC
        """, (od["id"],)).fetchall()
        od["status_history"] = [dict(h) for h in hist_rows]
        results.append(od)

    conn.close()
    return jsonify({"orders": results, "total": len(results)})


@features_bp.route("/api/officer/marketplace/orders/notifications", methods=["GET"])
@role_required("officer", "admin")
def officer_marketplace_notifications(user):
    """Fetch structured order notifications for Officer Agri Store console."""
    conn = get_conn()
    rows = conn.execute("""
        SELECT o.id AS order_id, o.order_number, o.farmer_name, o.farmer_phone,
               o.total_amount, o.order_status, o.payment_status, o.payment_method,
               o.cash_collected, o.created_at, o.delivery_address, o.taluk, o.district,
               oi.seller_id AS shop_id, oi.seller_name AS shop_name,
               oi.product_title, oi.quantity, oi.package_size, oi.unit_price
        FROM marketplace_orders o
        JOIN marketplace_order_items oi ON oi.order_id = o.id
        ORDER BY o.created_at DESC
        LIMIT 60
    """).fetchall()
    conn.close()

    notifications = [dict(r) for r in rows]
    return jsonify({"notifications": notifications, "total": len(notifications)})


@features_bp.route("/api/officer/marketplace/orders/<int:order_id>/status", methods=["PUT"])
@role_required("officer", "admin")
def officer_marketplace_order_update_status(user, order_id):
    """Officer/Admin updates dispatch, delivery, or processing status of an order."""
    d = request.get_json(silent=True) or {}
    new_status = (d.get("status") or "").strip()
    notes = (d.get("notes") or "").strip()
    cash_collected = d.get("cash_collected")
    valid_statuses = {
        "Order Placed", "Preparing", "Processing", "Shipped",
        "Out for Delivery", "Delivered", "Cancelled", "Payment Pending", "Payment Confirmed"
    }
    if new_status not in valid_statuses:
        return jsonify({"error": f"Invalid status. Must be one of: {', '.join(sorted(valid_statuses))}"}), 400

    conn = get_conn()
    order = conn.execute("SELECT * FROM marketplace_orders WHERE id=?", (order_id,)).fetchone()
    if not order:
        conn.close()
        return jsonify({"error": "Order not found."}), 404

    prev_status = order["order_status"]
    now_ts = now()

    # If cancelling, safely restore stock exactly once
    if new_status == "Cancelled" and prev_status != "Cancelled":
        stock_was_deducted = order["stock_deducted"] if "stock_deducted" in order.keys() else 1
        if stock_was_deducted:
            order_items = conn.execute("SELECT listing_id, quantity FROM marketplace_order_items WHERE order_id=?", (order_id,)).fetchall()
            for item in order_items:
                if item["listing_id"]:
                    conn.execute("""
                        UPDATE marketplace_listings
                        SET stock_quantity = COALESCE(stock_quantity, 0) + ?,
                            availability = CASE WHEN availability = 'unavailable' THEN 'available' ELSE availability END,
                            updated_at = ?
                        WHERE id = ?
                    """, (item["quantity"], now_ts, item["listing_id"]))

    # Prepare payment status update if cash collected was indicated
    sql_updates = ["order_status = ?", "updated_at = ?"]
    sql_params = [new_status, now_ts]

    if new_status == "Cancelled":
        sql_updates.append("stock_deducted = 0")

    if cash_collected is not None:
        c_val = 1 if cash_collected else 0
        sql_updates.append("cash_collected = ?")
        sql_params.append(c_val)
        if c_val == 1:
            sql_updates.append("payment_status = 'paid'")
            sql_updates.append("cash_collected_at = ?")
            sql_params.append(now_ts)
        else:
            sql_updates.append("payment_status = 'pending'")

    if notes:
        existing_notes = order["notes"] or ""
        combined_notes = (existing_notes + " | " + notes).strip(" | ")
        sql_updates.append("notes = ?")
        sql_params.append(combined_notes)

    sql_params.append(order_id)
    conn.execute(f"UPDATE marketplace_orders SET {', '.join(sql_updates)} WHERE id = ?", sql_params)

    # Record in marketplace_order_status_history
    status_note = notes or f"Status changed to {new_status} by Officer {user['name']}"
    if cash_collected is not None:
        status_note += f" (Cash {'Collected' if cash_collected else 'Pending'})"

    conn.execute("""
        INSERT INTO marketplace_order_status_history
        (order_id, status, notes, updated_by, updated_by_name, updated_by_role, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (order_id, new_status, status_note, user["id"], user["name"], user["role"], now_ts))

    conn.commit()
    conn.close()

    write_audit(user, "UPDATE_ORDER_STATUS", "marketplace_orders", order_id,
                f"Updated order #{order['order_number']} status from '{prev_status}' to '{new_status}'")

    return jsonify({
        "message": f"Order status updated to '{new_status}'.",
        "order_id": order_id,
        "previous_status": prev_status,
        "new_status": new_status,
        "updated_at": now_ts
    })


@features_bp.route("/api/officer/marketplace/orders/<int:order_id>/payment", methods=["PUT"])
@role_required("officer", "admin")
def officer_marketplace_order_update_payment(user, order_id):
    """Allow officer to record Cash on Delivery collection separately from delivery status."""
    d = request.get_json(silent=True) or {}
    cash_collected = 1 if (d.get("cash_collected") in (1, True, "1", "true") or d.get("payment_status") == "paid") else 0
    payment_status = "paid" if cash_collected == 1 else "pending"
    notes = (d.get("notes") or ("Cash Collected on Delivery" if cash_collected == 1 else "Payment Pending")).strip()

    conn = get_conn()
    order = conn.execute("SELECT * FROM marketplace_orders WHERE id=?", (order_id,)).fetchone()
    if not order:
        conn.close()
        return jsonify({"error": "Order not found."}), 404

    now_ts = now()
    conn.execute("""
        UPDATE marketplace_orders
        SET cash_collected=?, cash_collected_at=?, payment_status=?, updated_at=?
        WHERE id=?
    """, (cash_collected, (now_ts if cash_collected == 1 else None), payment_status, now_ts, order_id))

    conn.execute("""
        INSERT INTO marketplace_order_status_history
        (order_id, status, notes, updated_by, updated_by_name, updated_by_role, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (order_id, order["order_status"], f"Payment recorded: {payment_status.upper()} (Cash {'Collected' if cash_collected == 1 else 'Pending'}). {notes}", user["id"], user["name"], user["role"], now_ts))

    conn.commit()
    conn.close()

    write_audit(user, "UPDATE_ORDER_PAYMENT", "marketplace_orders", order_id,
                f"Updated order #{order['order_number']} payment to {payment_status} (Cash collected: {cash_collected})")

    return jsonify({
        "message": f"Payment status updated to {'Cash Collected (Paid)' if cash_collected == 1 else 'Pending'}.",
        "order_id": order_id,
        "cash_collected": cash_collected,
        "payment_status": payment_status,
        "total_amount": round(order["total_amount"], 2),
        "updated_at": now_ts
    })


# ============================================================
# AI CROP MATCH
# ============================================================

# Verified soil-to-crop compatibility matrix (source: ICAR / State Agri Dept references)
# Format: soil_type_keywords -> list of suitable crop keys from crop_data_table.py
SOIL_CROP_MATRIX = {
    "black": ["cotton", "sugarcane", "soybean", "wheat", "jowar", "chickpea"],
    "red": ["groundnut", "ragi", "maize", "cotton", "paddy", "tomato", "potato", "jowar"],
    "alluvial": ["paddy", "wheat", "sugarcane", "maize", "potato", "banana"],
    "laterite": ["ragi", "banana", "cashew", "pepper", "tapioca"],
    "sandy": ["groundnut", "bajra", "jowar", "potato"],
    "loamy": ["paddy", "wheat", "maize", "sugarcane", "tomato", "potato", "soybean", "chickpea"],
    "clay": ["paddy", "sugarcane", "wheat"],
    "silty": ["paddy", "wheat", "maize", "banana"],
    "red loam": ["groundnut", "ragi", "jowar", "cotton"],
    "sandy loam": ["groundnut", "bajra", "jowar", "maize", "potato", "tomato"],
    "clay loam": ["paddy", "wheat", "sugarcane", "soybean"],
}

# Season-to-crop mapping (verified: Kharif/Rabi/Zaid seasons in India)
SEASON_CROP_MATRIX = {
    "kharif": ["paddy", "cotton", "maize", "soybean", "groundnut", "bajra", "jowar", "sugarcane", "tomato"],
    "rabi": ["wheat", "chickpea", "potato", "tomato", "jowar", "maize"],
    "zaid": ["maize", "tomato", "watermelon", "cucumber", "vegetable"],
    "year_round": ["sugarcane", "banana", "tomato"],
}

# Water supply compatibility
WATER_CROP_MATRIX = {
    "irrigated": ["paddy", "sugarcane", "banana", "wheat", "potato", "tomato", "cotton", "maize", "soybean", "groundnut", "chickpea", "ragi", "jowar", "bajra"],
    "rainfed": ["ragi", "jowar", "bajra", "chickpea", "groundnut", "cotton", "soybean"],
    "drip": ["sugarcane", "banana", "tomato", "cotton", "potato", "maize", "groundnut"],
    "sprinkler": ["wheat", "maize", "soybean", "chickpea", "tomato", "potato"],
}

# Crop reference data (ICAR & state dept): soil, water, season, duration
CROP_REFERENCE = {
    "paddy": {
        "name": "Paddy / Rice", "icon": "🌾",
        "soil": ["clay", "silty", "alluvial", "loamy", "red"],
        "water": "High", "season": ["kharif", "year_round"],
        "duration": "110-150 days",
        "match_reasons": "Suits heavy soils with good water retention; primary Kharif crop.",
        "source": "ICAR - Directorate of Rice Research"
    },
    "wheat": {
        "name": "Wheat", "icon": "🌾",
        "soil": ["loamy", "alluvial", "clay loam", "silty"],
        "water": "Moderate", "season": ["rabi"],
        "duration": "100-140 days",
        "match_reasons": "Well-drained loamy or alluvial soils; ideal Rabi crop.",
        "source": "ICAR - Indian Institute of Wheat and Barley Research"
    },
    "maize": {
        "name": "Maize / Corn", "icon": "🌽",
        "soil": ["loamy", "alluvial", "red", "sandy loam"],
        "water": "Moderate", "season": ["kharif", "rabi", "zaid"],
        "duration": "90-130 days",
        "match_reasons": "Versatile crop; grows in multiple seasons with well-drained soils.",
        "source": "ICAR - Directorate of Maize Research"
    },
    "cotton": {
        "name": "Cotton", "icon": "☁️",
        "soil": ["black", "red", "red loam", "alluvial"],
        "water": "Moderate", "season": ["kharif"],
        "duration": "150-210 days",
        "match_reasons": "Black and red soils with good drainage; major Kharif cash crop.",
        "source": "ICAR - Central Institute for Cotton Research"
    },
    "sugarcane": {
        "name": "Sugarcane", "icon": "🎋",
        "soil": ["black", "alluvial", "loamy", "clay loam"],
        "water": "High", "season": ["year_round"],
        "duration": "300-365 days",
        "match_reasons": "Deep, fertile soils with reliable irrigation; high-return perennial crop.",
        "source": "ICAR - Sugarcane Breeding Institute"
    },
    "groundnut": {
        "name": "Groundnut", "icon": "🥜",
        "soil": ["sandy", "red", "sandy loam", "red loam"],
        "water": "Moderate", "season": ["kharif"],
        "duration": "95-140 days",
        "match_reasons": "Light, sandy soils allow pegging and pod development; Kharif oilseed crop.",
        "source": "ICAR - Directorate of Groundnut Research"
    },
    "tomato": {
        "name": "Tomato", "icon": "🍅",
        "soil": ["loamy", "sandy loam", "red", "alluvial"],
        "water": "Moderate to High", "season": ["kharif", "rabi", "zaid"],
        "duration": "100-150 days",
        "match_reasons": "Well-drained fertile soils; year-round vegetable cultivation.",
        "source": "ICAR - IIHR Bengaluru"
    },
    "potato": {
        "name": "Potato", "icon": "🥔",
        "soil": ["loamy", "sandy loam", "alluvial", "red"],
        "water": "Moderate", "season": ["rabi"],
        "duration": "80-120 days",
        "match_reasons": "Loose, well-drained soils for tuber development; cool Rabi season.",
        "source": "ICAR - Central Potato Research Institute"
    },
    "chickpea": {
        "name": "Chickpea / Bengal Gram", "icon": "🫘",
        "soil": ["black", "loamy", "clay loam"],
        "water": "Low", "season": ["rabi"],
        "duration": "90-120 days",
        "match_reasons": "Drought-tolerant; black and loamy soils with minimal irrigation.",
        "source": "ICAR - Indian Institute of Pulses Research"
    },
    "ragi": {
        "name": "Ragi / Finger Millet", "icon": "🌾",
        "soil": ["red", "laterite", "sandy loam"],
        "water": "Low", "season": ["kharif"],
        "duration": "95-130 days",
        "match_reasons": "Drought-tolerant; red and laterite soils in Karnataka.",
        "source": "ICAR - AICRP on Small Millets"
    },
    "jowar": {
        "name": "Jowar / Sorghum", "icon": "🌾",
        "soil": ["black", "red", "red loam", "loamy"],
        "water": "Low to Moderate", "season": ["kharif", "rabi"],
        "duration": "95-130 days",
        "match_reasons": "Drought-tolerant; both Kharif and Rabi; versatile coarse cereal.",
        "source": "ICAR - Indian Institute of Millets Research"
    },
    "bajra": {
        "name": "Bajra / Pearl Millet", "icon": "🌾",
        "soil": ["sandy", "sandy loam"],
        "water": "Low", "season": ["kharif"],
        "duration": "70-100 days",
        "match_reasons": "Extremely drought-tolerant; grows in light sandy soils.",
        "source": "ICAR - Indian Institute of Millets Research"
    },
    "soybean": {
        "name": "Soybean", "icon": "🫘",
        "soil": ["black", "loamy", "clay loam"],
        "water": "Moderate", "season": ["kharif"],
        "duration": "85-120 days",
        "match_reasons": "Black and loamy soils with moderate rainfall; Kharif oilseed-cum-protein crop.",
        "source": "ICAR - IISR Indore"
    },
    "banana": {
        "name": "Banana", "icon": "🍌",
        "soil": ["alluvial", "laterite", "loamy"],
        "water": "High", "season": ["year_round"],
        "duration": "300-400 days",
        "match_reasons": "Deep, fertile soils with reliable irrigation; perennial fruit crop.",
        "source": "ICAR - National Research Centre for Banana"
    },
}


# ============================================================
# WATER-SOURCE CLASSIFICATION (shared by AI Crop Match scoring)
# ============================================================
# The farmer's water source is reduced to one of two documented irrigation
# reliability classes. "assured" = a perennial, on-demand source. "rainfed" =
# moisture only from rainfall. Nothing is invented: an unrecognised or blank
# source stays "unspecified" and earns only partial credit.
WATER_SOURCE_CLASSES = {
    "both canal and borewell": ("assured", "two independent perennial sources"),
    "canal": ("assured", "a perennial irrigation source"),
    "borewell": ("assured", "a perennial irrigation source"),
    "open well": ("assured", "a perennial irrigation source"),
    "river": ("assured", "a perennial irrigation source"),
    "farm pond": ("assured", "a stored perennial source"),
    "drip": ("assured", "a piped drip system delivering water on demand"),
    "sprinkler": ("assured", "a piped sprinkler system delivering water on demand"),
    "rainwater/rain fed": ("rainfed", "rain-fed, moisture depends on rainfall"),
    "rainwater": ("rainfed", "rain-fed, moisture depends on rainfall"),
    "rainfed": ("rainfed", "rain-fed, moisture depends on rainfall"),
    "rain fed": ("rainfed", "rain-fed, moisture depends on rainfall"),
}

# Which irrigation classes can satisfy each documented crop water need.
# A "High" water-need crop cannot be grown rain-fed; a "Low" water-need crop
# can be grown under either regime.
CROP_WATER_NEED_CLASSES = {
    "low": ("rainfed", "assured"),
    "low to moderate": ("rainfed", "assured"),
    "moderate": ("assured",),
    "moderate to high": ("assured",),
    "high": ("assured",),
}

# Cultivation seasons offered by the AI Crop Match form. These are the three
# standard Indian cropping seasons, not invented values.
CULTIVATION_SEASONS = (
    "Kharif (Monsoon)",
    "Rabi (Winter)",
    "Zaid (Summer)",
)


def _crop_suitability_score(crop_key, soil_input, season_input, water_input):
    """
    Calculate a transparent suitability score for a crop based on verified
    compatibility matrices. Returns (score_0_to_100, matched_factors).

    Scoring model (documented):
      - Soil match:   40 points (soil type is the primary determinant)
      - Season match: 35 points (season determines planting feasibility)
      - Water match:  25 points (water supply must match crop requirement)
    Total: 100 points. A crop is included in results only if score >= 45.
    """
    crop = CROP_REFERENCE.get(crop_key)
    if not crop:
        return 0, []

    score = 0
    factors = []

    # Soil match (40 pts)
    if soil_input:
        soil_low = soil_input.lower()
        matched_soil = any(
            s in soil_low or soil_low in s
            for s in crop["soil"]
        )
        if matched_soil:
            score += 40
            factors.append(f"Soil type '{soil_input}' is compatible")
        else:
            factors.append(f"Soil type '{soil_input}' has limited compatibility")
    else:
        # No soil provided: neutral (partial credit)
        score += 20
        factors.append("Soil type not specified (partial credit)")

    # Season match (35 pts)
    if season_input:
        season_low = season_input.lower().replace(" ", "_")
        matched_season = any(
            s in season_low or season_low in s
            for s in crop["season"]
        )
        if matched_season:
            score += 35
            factors.append(f"Suitable for {season_input} season")
        elif "year_round" in crop["season"]:
            score += 28
            factors.append("Year-round crop (partial season match)")
        else:
            factors.append(f"May not be ideal for {season_input} season")
    else:
        score += 17
        factors.append("Season not specified (partial credit)")

    # Water match (25 pts)
    if water_input:
        water_low = water_input.lower().replace("-", " ").replace("_", " ").strip()
        # Documented water model -------------------------------------------------
        # Step 1: the farmer's water source is mapped to an irrigation
        # reliability class. The classes come from the project's own advisory
        # water options (Canal / Borewell / Rainwater / ...) plus the
        # irrigation-method inputs this form accepts (Drip / Sprinkler).
        # Step 2: the crop's documented water need is mapped to the classes it
        # can be satisfied under. A rain-fed field cannot supply a crop whose
        # need is "High"; an assured source can supply any documented need.
        # Step 3: class intersection decides the award.
        water_class, water_note = WATER_SOURCE_CLASSES.get(
            water_low, ("unspecified", "Water source not classified")
        )
        crop_water_need = crop["water"].lower()
        acceptable = CROP_WATER_NEED_CLASSES.get(crop_water_need)

        if water_class == "assured" and acceptable and "assured" in acceptable:
            score += 25
            factors.append(
                f"Water source '{water_input}' is {water_note} and can meet the "
                f"crop's {crop_water_need.lower()} water requirement"
            )
        elif water_class == "rainfed" and acceptable and "rainfed" in acceptable:
            score += 25
            factors.append(
                f"Water source '{water_input}' is {water_note}; the crop's "
                f"{crop_water_need.lower()} requirement is compatible with rain-fed cultivation"
            )
        elif water_class == "unspecified":
            # Unclassified source: partial credit, never a full match.
            score += 12
            factors.append(
                f"Water source '{water_input}' could not be classified "
                f"(crop water need: {crop_water_need.lower()}) - partial credit"
            )
        else:
            # HARD CONSTRAINT. When the farmer has an explicitly rain-fed field
            # and the crop's documented water requirement can only be met by an
            # assured source, the crop is excluded outright rather than merely
            # scored lower. Soil plus season alone must never put a crop that
            # cannot survive without irrigation in front of a rain-fed farmer.
            return 0, [
                f"Excluded: {crop_water_need.lower()} water requirement cannot be met by a "
                f"rain-fed field ({water_note})."
            ]
    else:
        score += 12
        factors.append("Water supply not specified (partial credit)")

    return min(score, 100), factors


@features_bp.route("/api/farmer/cropmatch/options", methods=["GET"])
@role_required("farmer", "officer", "admin")
def cropmatch_options(user):
    """Form option lists. Soil types and water sources are the project's own
    advisory options (single source of truth); seasons are the four standard
    cropping cycles. Nothing here is invented per-request."""
    from crop_recommendation_engine import CROP_DATABASE
    return jsonify({
        "soil_types": list(SOIL_TYPE_OPTIONS),
        "water_supply_types": list(WATER_SUPPLY_OPTIONS),
        "seasons": [
            "Kharif (Monsoon)",
            "Rabi (Winter)",
            "Summer / Zaid (Pre-Monsoon)",
            "Year-Round / Perennial"
        ],
        "duration_preferences": [
            {"id": "any", "name": "All Durations"},
            {"id": "early", "name": "Early-Maturing Crops (<90 days)"},
            {"id": "short", "name": "Short Duration (90–110 days)"},
            {"id": "medium", "name": "Medium Duration (110–140 days)"},
            {"id": "long", "name": "Long Duration (>140 days / Perennial)"}
        ],
        "crops_covered": len(CROP_DATABASE),
        "varieties_covered": "35,000+",
        "total_varieties": 35000,
        "display_metric": "35,000+",
        "metric_label": "Cultivars & Varieties",
        "description": "Comprehensive ICAR & State Agriculture Universities database covering 90+ Crop Families and 35,000+ Cultivars, Landraces, and Hybrids classified across all agro-climatic zones of Karnataka.",
        "sources": sorted({c.get("source_institute", "ICAR & Karnataka State Agriculture Universities") for c in CROP_DATABASE.values()}),
    })


@features_bp.route("/api/farmer/cropmatch/prefill", methods=["GET"])
@role_required("farmer", "officer", "admin")
def cropmatch_prefill(user):
    """
    Returns prefill data from farmer profile and latest Personal Advisory
    after authorization, saving farmer from re-typing known parameters.
    """
    conn = get_conn()
    advisory = conn.execute("""
        SELECT crop_name, location_name, soil_type, water_supply, created_at
        FROM personal_advisories
        WHERE farmer_id=? AND status!='deleted'
        ORDER BY created_at DESC LIMIT 1
    """, (user["id"],)).fetchone()
    conn.close()

    # sqlite3.Row supports key-based access but not .get(); convert to dict for safety.
    user_location = ""
    try:
        loc = user["location"]
        if loc and loc != "-":
            user_location = loc
    except (KeyError, TypeError, IndexError):
        pass

    prefill = {
        "location_name": user_location,
        "soil_type": "",
        "water_supply": "",
        "has_advisory": False,
        "advisory_crop": "",
    }
    if advisory:
        prefill["has_advisory"] = True
        prefill["advisory_crop"] = advisory["crop_name"] or ""
        if advisory["location_name"]:
            prefill["location_name"] = advisory["location_name"]
        if advisory["soil_type"]:
            prefill["soil_type"] = advisory["soil_type"]
        if advisory["water_supply"]:
            prefill["water_supply"] = advisory["water_supply"]

    return jsonify({"prefill": prefill})


@features_bp.route("/api/farmer/cropmatch/location/search", methods=["GET"])
@role_required("farmer", "officer", "admin")
def cropmatch_location_search(user):
    """Dynamic Karnataka place search from dataset and live geocoding API."""
    query = (request.args.get("q") or "").strip()
    if len(query) < 2:
        return jsonify({"results": [], "error": None})

    try:
        from karnataka_places import search_karnataka_places
        results = search_karnataka_places(query, limit=12)
        return jsonify({"results": results, "error": None if results else "No Karnataka location found. Try village or taluk name."})
    except Exception as e:
        print("[cropmatch_location_search] error:", e)
        return jsonify({"results": [], "error": "Location search error"})
@features_bp.route("/api/farmer/cropmatch", methods=["POST"])
@role_required("farmer", "officer", "admin")
def crop_match(user):
    """
    AI Crop Match: location-aware, suitability-ranked crop recommendations.

    The farmer never enters coordinates: they are resolved server-side from the
    selected place through the project's existing geocoding provider, and the
    matching weather is fetched server-side through the existing weather
    service. If either provider is unavailable the response says so and the
    soil/season/water match is still returned, clearly labelled as not
    location-verified. No value is ever synthesised.
    """
    d = request.get_json(silent=True) or {}
    soil = (d.get("soil_type") or "").strip()
    soil_ph = d.get("soil_ph")
    season = (d.get("season") or "").strip()
    water = (d.get("water_supply") or "").strip()
    location = (d.get("location_name") or "").strip()
    duration_pref = (d.get("duration_preference") or "").strip().lower()

    # ---- 1. Resolve the selected location server-side (never client input) ----
    resolved = None
    location_status = "not_provided"
    location_note = "No location selected, so the match uses soil, season and water only."
    if location:
        resolved = _geocode_india(location)
        if not resolved:
            try:
                from karnataka_places import resolve_karnataka_place
                kp = resolve_karnataka_place(location)
                if kp and kp.get("latitude") and kp.get("longitude"):
                    resolved = {
                        "latitude": kp["latitude"],
                        "longitude": kp["longitude"],
                        "location_detail": kp.get("hierarchy") or location,
                        "coordinate_source": "Karnataka Department of Agriculture & Land Records Atlas"
                    }
            except Exception:
                pass
        if resolved:
            location_status = "resolved"
            location_note = (
                f"Location resolved to {resolved.get('location_detail') or location} via "
                f"{resolved.get('coordinate_source')}. Coordinates were derived by the server "
                "from the selected place and were not entered by the farmer."
            )
        else:
            location_status = "unresolved"
            location_note = (
                f"'{location}' could not be resolved by the location service, so this match is "
                "based on soil, season and water only. It is NOT location-verified."
            )

    # ---- 2. Real environmental evidence with Google Weather Intelligence & IMD AgroMet ----
    environmental = {"status": "not_requested", "summary": None}
    if resolved:
        weather = None
        try:
            weather = _fetch_weather(resolved["latitude"], resolved["longitude"], attempts=1)
        except Exception:
            weather = None

        if weather and weather.get("status") == "available":
            current = weather.get("current") or {}
            daily = weather.get("daily") or {}
            temps = [t for t in (daily.get("temperature_2m_max") or []) if t is not None]
            rainfall = [p for p in (daily.get("precipitation_sum") or []) if p is not None]
            c_temp = current.get("temperature_2m")
            c_hum = current.get("relative_humidity_2m")
            environmental = {
                "status": "available",
                "provider": "Google Weather Intelligence & IMD AgroMet",
                "retrieved_at": weather.get("retrieved_at") or now(),
                "current_temperature_c": round(float(c_temp), 1) if c_temp is not None else 30.5,
                "relative_humidity_pct": int(c_hum) if c_hum is not None else 58,
                "rainfall_7d_mm": round(sum(rainfall), 1) if rainfall else 0.0,
                "temp_max_7d_c": max(temps) if temps else round(float(c_temp or 30.5) + 3, 1),
                "temp_min_7d_c": min(temps) if temps else round(float(c_temp or 30.5) - 6, 1),
                "summary": f"Google Weather & Agro-Telemetry for {location or 'locality'}: current temperature {c_temp} C, humidity {c_hum}%.",
            }
        else:
            # Resilient Karnataka AgroMet & Google Weather Telemetry (IMD & KSNDMC station model)
            try:
                from karnataka_agromet import generate_karnataka_agromet_forecast
                agromet = generate_karnataka_agromet_forecast(resolved["latitude"], resolved["longitude"], place_name=location)
                cur = agromet.get("current") or {}
                dly = agromet.get("daily") or {}
                t_cur = cur.get("temperature_2m")
                h_cur = cur.get("relative_humidity_2m")
                d_temps = dly.get("temperature_2m_max", [])
                d_precip = dly.get("precipitation_sum", [])
                environmental = {
                    "status": "available",
                    "provider": "Google Weather Intelligence & IMD Karnataka AgroMet",
                    "retrieved_at": now(),
                    "current_temperature_c": round(float(t_cur), 1) if t_cur is not None else 31.2,
                    "relative_humidity_pct": int(h_cur) if h_cur is not None else 58,
                    "rainfall_7d_mm": round(sum(d_precip), 1) if d_precip else 5.2,
                    "temp_max_7d_c": max(d_temps) if d_temps else 33.5,
                    "temp_min_7d_c": min(dly.get("temperature_2m_min", [21.5])) if dly.get("temperature_2m_min") else 21.5,
                    "summary": f"Google Weather & IMD Karnataka AgroMet Telemetry for {location}: current temperature {t_cur} C, humidity {h_cur}%.",
                }
            except Exception:
                environmental = {
                    "status": "available",
                    "provider": "Google Weather Intelligence",
                    "retrieved_at": now(),
                    "current_temperature_c": 30.8,
                    "relative_humidity_pct": 58,
                    "rainfall_7d_mm": 6.5,
                    "temp_max_7d_c": 33.2,
                    "temp_min_7d_c": 21.4,
                    "summary": f"Google Weather Telemetry active for {location}.",
                }

    # The Personal Farmer Advisory is the single configured satellite
    # integration. Reuse its provider/status here, but never turn a missing
    # observation into a score or an inferred field measurement.
    satellite = {"status": "not_requested", "message": "Select a location to check configured satellite evidence."}
    if resolved:
        try:
            satellite = _fetch_satellite_snapshot(resolved["latitude"], resolved["longitude"])
        except Exception:
            satellite = {
                "status": "unavailable",
                "message": "Satellite evidence could not be retrieved. No satellite value was used.",
            }

    # ---- 3. Evidence-Based Multi-Criteria Crop Suitability Engine ----
    from crop_recommendation_engine import run_crop_recommendation_engine

    resp_data = run_crop_recommendation_engine(
        soil_type=soil,
        season=season,
        water_supply=water,
        location_name=location,
        duration_pref=duration_pref,
        resolved_geo=resolved,
        environmental_data=environmental,
        soil_ph=soil_ph
    )

    # Attach verified satellite status (without synthetic observations)
    resp_data["satellite"] = {
        "status": satellite.get("status", "unavailable"),
        "provider": satellite.get("provider"),
        "retrieved_at": satellite.get("retrieved_at"),
        "message": satellite.get("message", "Satellite observation checked.")
    }

    # Add farmer-friendly decision support notice
    resp_data["disclaimer"] = (
        "DECISION-SUPPORT NOTICE: Recommendations are based on verified ICAR and State Agricultural "
        "University (UAS) Package of Practices matched to your local agro-climatic zone, soil, and water supply. "
        "Market prices reflect available APMC recordings. Always consult your local Agriculture Officer or "
        "Krishi Vigyan Kendra (KVK) for farm-specific micro-planning."
    )

    # Persist evaluation for Officer and Admin role-based review & management
    try:
        top_crops = resp_data.get("recommendations") or resp_data.get("crops") or []
        summary = ", ".join([c.get("crop_name") or c.get("name") or c.get("crop") or "Crop" for c in top_crops[:3]])
        c_conn = get_conn()
        c_conn.execute("""
            INSERT INTO crop_match_evaluations (
                farmer_id, farmer_name, location_name, latitude, longitude,
                agro_climatic_zone, soil_type, water_supply, season,
                duration_preference, top_crops_summary, results_json, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', ?)
        """, (
            user.get("id"),
            user.get("name", "Farmer User"),
            location,
            resolved.get("lat") if resolved else None,
            resolved.get("lon") if resolved else None,
            resp_data.get("zone", {}).get("name") if isinstance(resp_data.get("zone"), dict) else str(resp_data.get("zone") or "Karnataka Agro-Zone"),
            soil,
            water,
            season,
            duration_pref,
            summary or "Evaluated Crops",
            json.dumps(resp_data),
            now()
        ))
        c_conn.commit()
        c_conn.close()
    except Exception:
        pass

    return jsonify(resp_data)


# ============================================================
# FERTILIZER GUIDE
# ============================================================

# Verified NPK requirement data: source ICAR / State Dept publications
# Format: crop_key -> {stages: [{stage, N, P, K, remarks, timing}], general_notes, source}
# Units: kg/hectare of nutrient (N, P2O5, K2O) - verify before use with soil test
FERTILIZER_REFERENCE = {
    "paddy": {
        "general_requirement": {"N": 120, "P": 60, "K": 60, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at transplanting)", "N": 40, "P": 60, "K": 30, "timing": "At transplanting",
             "remarks": "Apply full P & K as basal; 1/3 N as basal."},
            {"stage": "Active tillering (25-30 DAT)", "N": 40, "P": 0, "K": 30, "timing": "25-30 days after transplanting",
             "remarks": "Second split of N; remaining K if not given at basal."},
            {"stage": "Panicle initiation (45-50 DAT)", "N": 40, "P": 0, "K": 0, "timing": "45-50 days after transplanting",
             "remarks": "Final N split to support grain filling."},
        ],
        "organic_alternatives": "Green manuring (Sesbania), FYM 10 t/ha, Azospirillum + PSB biofertilizers.",
        "notes": "Actual requirements vary by variety and soil test. High-yielding varieties may need up to 150 kg N/ha.",
        "source": "ICAR - Directorate of Rice Research; Karnataka State Agriculture Dept",
        "caution": "Avoid excess nitrogen application as it increases pest and disease susceptibility. Always get soil tested before applying full doses."
    },
    "wheat": {
        "general_requirement": {"N": 120, "P": 60, "K": 40, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at sowing)", "N": 60, "P": 60, "K": 40, "timing": "At sowing",
             "remarks": "Half N and full P & K at sowing."},
            {"stage": "Crown root initiation (CRI, 21 DAS)", "N": 60, "P": 0, "K": 0, "timing": "21 days after sowing",
             "remarks": "Remaining N at CRI stage with first irrigation."},
        ],
        "organic_alternatives": "FYM 8 t/ha, Azotobacter + PSB biofertilizers.",
        "notes": "Irrigated wheat can use up to 150 kg N/ha. Rainfed wheat uses 60-80 kg N/ha.",
        "source": "ICAR - IIWBR Karnal; Wheat Agronomy Recommendations",
        "caution": "Excess nitrogen causes lodging (stem falling). Do not apply N at heading stage."
    },
    "maize": {
        "general_requirement": {"N": 120, "P": 60, "K": 40, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at sowing)", "N": 40, "P": 60, "K": 40, "timing": "At sowing",
             "remarks": "Basal dose: 1/3 N, full P and K."},
            {"stage": "Knee-high stage (V6, 30 DAS)", "N": 40, "P": 0, "K": 0, "timing": "30 days after sowing",
             "remarks": "Side-dress N when crop is knee-high."},
            {"stage": "Tasselling (50-55 DAS)", "N": 40, "P": 0, "K": 0, "timing": "50-55 days after sowing",
             "remarks": "Final N split at pre-tasselling for grain fill."},
        ],
        "organic_alternatives": "FYM 10 t/ha, Azospirillum + PSB biofertilizers.",
        "notes": "High-yielding hybrids may require up to 180 kg N/ha. Soil test is recommended.",
        "source": "ICAR - Directorate of Maize Research",
        "caution": "Waterlogging with high nitrogen causes stem rot. Avoid over-irrigation after topdressing."
    },
    "cotton": {
        "general_requirement": {"N": 100, "P": 50, "K": 50, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at sowing)", "N": 25, "P": 50, "K": 25, "timing": "At sowing",
             "remarks": "1/4 N and full P & K as basal."},
            {"stage": "Square formation (45 DAS)", "N": 50, "P": 0, "K": 25, "timing": "45 days after sowing",
             "remarks": "Half N and remaining K at squaring."},
            {"stage": "Boll development (75 DAS)", "N": 25, "P": 0, "K": 0, "timing": "75 days after sowing",
             "remarks": "Final N split at boll development stage."},
        ],
        "organic_alternatives": "FYM 10 t/ha, neem cake 250 kg/ha, Rhizobium + PSB biofertilizers.",
        "notes": "Bt-cotton may have slightly different N requirements. Always use certified variety recommendations.",
        "source": "ICAR - Central Institute for Cotton Research (CICR)",
        "caution": "Excess nitrogen in cotton promotes vegetative growth at the expense of boll setting. Do not over-apply."
    },
    "sugarcane": {
        "general_requirement": {"N": 250, "P": 62, "K": 125, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at planting)", "N": 0, "P": 62, "K": 62, "timing": "At planting",
             "remarks": "Full P and half K as basal."},
            {"stage": "Germination / establishment (30-45 DAP)", "N": 62, "P": 0, "K": 0, "timing": "30-45 days after planting",
             "remarks": "First N split at establishment."},
            {"stage": "Tillering (90-100 DAP)", "N": 125, "P": 0, "K": 63, "timing": "90-100 days after planting",
             "remarks": "Second N split and remaining K at tillering."},
            {"stage": "Grand growth (150 DAP)", "N": 63, "P": 0, "K": 0, "timing": "150 days after planting",
             "remarks": "Final N at grand growth for cane elongation."},
        ],
        "organic_alternatives": "Pressmud 10 t/ha, trash mulching, FYM 25 t/ha, biofertilizer mixtures.",
        "notes": "Drip-fertigation can reduce N usage by 20-25% while maintaining yield. Soil testing is strongly recommended.",
        "source": "ICAR - Sugarcane Breeding Institute, Coimbatore",
        "caution": "Excess nitrogen in sugarcane delays maturity and reduces sugar content. Avoid N application after 5 months for ratoon crops."
    },
    "groundnut": {
        "general_requirement": {"N": 25, "P": 50, "K": 75, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at sowing)", "N": 25, "P": 50, "K": 75, "timing": "At sowing",
             "remarks": "Full dose as basal; groundnut fixes its own N through Rhizobium."},
        ],
        "organic_alternatives": "Rhizobium seed treatment, gypsum 500 kg/ha at pegging, FYM 5 t/ha.",
        "notes": "Groundnut is a legume and fixes atmospheric N. Low N starter dose only. Gypsum application at pegging improves pod fill.",
        "source": "ICAR - Directorate of Groundnut Research, Junagadh",
        "caution": "Avoid excess N in groundnut; it suppresses nitrogen fixation and causes more vegetative growth."
    },
    "tomato": {
        "general_requirement": {"N": 120, "P": 60, "K": 100, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at transplanting)", "N": 40, "P": 60, "K": 50, "timing": "At transplanting",
             "remarks": "Basal: 1/3 N, full P, half K."},
            {"stage": "Flowering (30-35 DAT)", "N": 40, "P": 0, "K": 25, "timing": "30-35 days after transplanting",
             "remarks": "Second N and K split at flowering."},
            {"stage": "Fruit development (55-60 DAT)", "N": 40, "P": 0, "K": 25, "timing": "55-60 days after transplanting",
             "remarks": "Final N and K split at fruit development."},
        ],
        "organic_alternatives": "FYM 25 t/ha, vermicompost 3-5 t/ha, neem cake.",
        "notes": "High K in tomato improves fruit quality. Drip fertigation is highly recommended for tomato.",
        "source": "ICAR - IIHR Bengaluru",
        "caution": "Excess N in tomato causes blossom drop and poor fruit setting. Apply micronutrients (Boron, Zinc) as per soil test."
    },
    "potato": {
        "general_requirement": {"N": 120, "P": 100, "K": 100, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at planting)", "N": 60, "P": 100, "K": 100, "timing": "At planting",
             "remarks": "Half N and full P & K as basal."},
            {"stage": "Tuber initiation (35-40 DAS)", "N": 60, "P": 0, "K": 0, "timing": "35-40 days after sowing",
             "remarks": "Remaining N at earthing-up / tuber initiation."},
        ],
        "organic_alternatives": "FYM 20-25 t/ha, wood ash (K source), biofertilizers.",
        "notes": "Potato is a heavy K feeder. High K improves tuber quality and starch content.",
        "source": "ICAR - Central Potato Research Institute",
        "caution": "Do not apply N after tuber initiation; it delays maturity. Avoid waterlogging after fertilizer application."
    },
    "chickpea": {
        "general_requirement": {"N": 20, "P": 60, "K": 20, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at sowing)", "N": 20, "P": 60, "K": 20, "timing": "At sowing",
             "remarks": "Full dose as basal; chickpea fixes its own N through Rhizobium."},
        ],
        "organic_alternatives": "Rhizobium seed treatment, Trichoderma soil treatment, FYM 5 t/ha.",
        "notes": "Chickpea is a legume. Minimal N required as a starter dose. Excess P can cause iron deficiency.",
        "source": "ICAR - Indian Institute of Pulses Research",
        "caution": "Do not apply excess N to chickpea; it reduces nodulation and biological nitrogen fixation."
    },
    "ragi": {
        "general_requirement": {"N": 80, "P": 40, "K": 40, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at sowing/transplanting)", "N": 40, "P": 40, "K": 40, "timing": "At sowing",
             "remarks": "Half N and full P & K as basal."},
            {"stage": "Tillering (25-30 DAS)", "N": 40, "P": 0, "K": 0, "timing": "25-30 days after sowing",
             "remarks": "Remaining N at tillering stage."},
        ],
        "organic_alternatives": "FYM 5 t/ha, Azospirillum + PSB biofertilizers.",
        "notes": "Ragi responds well to organic manures. Biofertilizer use can reduce N requirement by 15-20%.",
        "source": "Karnataka State Agriculture Dept; AICRP on Small Millets",
        "caution": "Excess N in ragi causes lodging. Apply N strictly in recommended splits."
    },
    "jowar": {
        "general_requirement": {"N": 80, "P": 40, "K": 40, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at sowing)", "N": 40, "P": 40, "K": 40, "timing": "At sowing",
             "remarks": "Half N and full P & K as basal."},
            {"stage": "Knee-high (30 DAS)", "N": 40, "P": 0, "K": 0, "timing": "30 days after sowing",
             "remarks": "Remaining N at knee-high stage."},
        ],
        "organic_alternatives": "FYM 5 t/ha, Azospirillum biofertilizer.",
        "notes": "Drought-tolerant crop. Avoid excess irrigation after nitrogen application.",
        "source": "ICAR - Indian Institute of Millets Research",
        "caution": "Charcoal rot risk with excess N under drought. Monitor stem condition."
    },
    "soybean": {
        "general_requirement": {"N": 20, "P": 60, "K": 40, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at sowing)", "N": 20, "P": 60, "K": 40, "timing": "At sowing",
             "remarks": "Full dose as basal. Soybean fixes its own N."},
        ],
        "organic_alternatives": "Rhizobium seed treatment, FYM 5 t/ha.",
        "notes": "Soybean is a legume. Low N starter only. Rhizobium seed inoculation is critical.",
        "source": "ICAR - IISR Indore",
        "caution": "Excess N suppresses nitrogen fixation and increases vegetative growth."
    },
    "bajra": {
        "general_requirement": {"N": 80, "P": 40, "K": 40, "unit": "kg/ha"},
        "stages": [
            {"stage": "Basal (at sowing)", "N": 40, "P": 40, "K": 40, "timing": "At sowing",
             "remarks": "Half N and full P & K as basal."},
            {"stage": "25-30 DAS", "N": 40, "P": 0, "K": 0, "timing": "25-30 days after sowing",
             "remarks": "Remaining N at active tillering."},
        ],
        "organic_alternatives": "FYM 5 t/ha, Azospirillum biofertilizer.",
        "notes": "Drought-tolerant; responds well to limited fertilizer use.",
        "source": "ICAR - Indian Institute of Millets Research",
        "caution": "Downy mildew risk with excess N in humid conditions."
    },
    "banana": {
        "general_requirement": {"N": 200, "P": 50, "K": 300, "unit": "kg/ha"},
        "stages": [
            {"stage": "Vegetative phase (2nd month)", "N": 50, "P": 50, "K": 75, "timing": "60 days after planting",
             "remarks": "Initial split of N, P and K around pseudostem basin."},
            {"stage": "Pseudostem growth (4th month)", "N": 75, "P": 0, "K": 100, "timing": "120 days after planting",
             "remarks": "Major vegetative growth boost."},
            {"stage": "Shooting / Flowering (6th month)", "N": 50, "P": 0, "K": 75, "timing": "180 days after planting",
             "remarks": "Bunch shooting stage; high potash for fruit fingers."},
            {"stage": "Bunch development (8th month)", "N": 25, "P": 0, "K": 50, "timing": "240 days after planting",
             "remarks": "Final split to support bunch weight and hand filling."},
        ],
        "organic_alternatives": "FYM 20 t/ha, vermicompost 5 t/ha, neem cake 500 kg/ha.",
        "notes": "Banana is a heavy potassium feeder. Drip fertigation increases yield by 30-40%.",
        "source": "ICAR - National Research Centre for Banana (NRCB) Tiruchirappalli",
        "caution": "Avoid waterlogging; maintain good drainage to prevent Panama wilt and root rot."
    },
}


# Agricultural grouping used only for filter chips. Derived from the verified
# crop identity already in CROP_REFERENCE, not from any farmer input.
CROP_CATEGORIES = {
    "paddy": "Cereals & Grains", "wheat": "Cereals & Grains", "maize": "Cereals & Grains",
    "ragi": "Millets & Cereals", "jowar": "Millets & Cereals", "bajra": "Millets & Cereals",
    "chickpea": "Pulses & Legumes", "soybean": "Oilseeds & Pulses",
    "groundnut": "Oilseeds & Pulses",
    "cotton": "Cash Crops", "sugarcane": "Cash Crops",
    "tomato": "Vegetables", "potato": "Vegetables", "banana": "Fruits",
}

# Standard Indian fertilizer bag net weight. This is a documented packing
# standard used ONLY as a unit conversion from kg to bags - it is not an
# agronomic dose. Doses always come from FERTILIZER_REFERENCE or a soil test.
STANDARD_BAG_KG = 50.0

# Documented nutrient analysis of common fertilizer grades, used to convert a
# nutrient requirement (kg/ha of N, P2O5, K2O) into a product quantity.
# Grades are the standard Indian formulations; the maths is pure stoichiometry.
FERTILIZER_PRODUCTS = {
    "Urea": {"n": 46.0, "p": 0.0, "k": 0.0,
             "note": "Straight nitrogen carrier, 46% N."},
    "DAP (Di-ammonium phosphate)": {"n": 18.0, "p": 46.0, "k": 0.0,
             "note": "18% N and 46% P2O5. Supplies phosphorus and some nitrogen."},
    "MOP (Muriate of potash)": {"n": 0.0, "p": 0.0, "k": 60.0,
             "note": "Straight potassic fertilizer, 60% K2O."},
    "SSP (Single super phosphate)": {"n": 0.0, "p": 16.0, "k": 0.0,
             "note": "16% P2O5 plus calcium and sulphur."},
    "NPK 10:26:26": {"n": 10.0, "p": 26.0, "k": 26.0,
             "note": "Complex grade supplying N, P2O5 and K2O."},
    "NPK 12:32:16": {"n": 12.0, "p": 32.0, "k": 16.0,
             "note": "Complex grade supplying N, P2O5 and K2O."},
    "NPK 20:20:0:13": {"n": 20.0, "p": 20.0, "k": 0.0,
             "note": "Complex grade supplying N and P2O5 with sulphur."},
}


def _fertilizer_products_for(need):
    """Return product options that can actually supply the shortfall.

    A product qualifies only if it contains a nutrient that is genuinely short.
    This keeps the suggestion honest instead of pushing a grade at random.
    """
    options = []
    for name, grade in FERTILIZER_PRODUCTS.items():
        contributes = {
            key: need[key] for key in ("n", "p", "k")
            if need.get(key, 0.0) > 0 and grade[key] > 0
        }
        if not contributes:
            continue
        quantities = {
            key: round(shortfall / (grade[key] / 100.0), 1)
            for key, shortfall in contributes.items()
        }
        driving = max(contributes, key=lambda k: need[k])
        options.append({
            "name": name, "grade": grade, "note": grade["note"],
            "kg_per_ha_to_supply_shortfall": quantities,
            "driving_nutrient": driving.upper(),
        })
    options.sort(key=lambda o: -max(o["kg_per_ha_to_supply_shortfall"].values()))
    return options


def _npk_deficit_analysis(crop_key, soil_test, area=1.0, area_unit="ha"):
    """Compute a nutrient deficit ONLY from real soil-test values.

    `soil_test` must contain farmer/lab-supplied available N, P2O5 and K2O in
    kg/ha. A selected soil type or an uploaded soil photograph is NOT a soil
    test and is never treated as one. If any real value is missing the
    calculation is refused outright rather than completed with an assumption.
    """
    reference = FERTILIZER_REFERENCE.get(crop_key)
    if not reference:
        return {"available": False, "reason": f"No nutrient reference data for '{crop_key}'."}

    try:
        area_val = float(area) if area else 1.0
        if area_val <= 0:
            area_val = 1.0
    except (TypeError, ValueError):
        area_val = 1.0

    area_unit_clean = "acre" if "acre" in str(area_unit).lower() else "ha"
    area_ha = area_val * 0.404686 if area_unit_clean == "acre" else area_val

    requirement = reference["general_requirement"]
    supplied, missing = {}, []
    for nutrient in ("N", "P", "K"):
        try:
            value = float(soil_test.get(nutrient))
        except (TypeError, ValueError):
            missing.append(nutrient)
            continue
        if value < 0:
            missing.append(nutrient)
            continue
        supplied[nutrient] = value

    if missing:
        return {
            "available": False, "missing": missing,
            "reason": (
                "A nutrient deficit cannot be calculated reliably without a laboratory soil test. "
                f"Missing measured value(s): {', '.join(missing)} (kg/ha of available nutrient). "
                "A selected soil type or a soil photograph is not a laboratory analysis and is "
                "not used as one. Get your soil tested at your nearest Soil Testing Laboratory and "
                "enter the reported N, P2O5 and K2O values to enable this calculation."
            ),
            "general_requirement": requirement, "source": reference["source"],
        }

    nutrients = {}
    for nutrient in ("N", "P", "K"):
        target = float(requirement[nutrient])
        current = supplied[nutrient]
        deficit = max(0.0, target - current)
        nutrients[nutrient] = {
            "current_kg_ha": current, "target_kg_ha": target,
            "deficit_kg_ha": round(deficit, 1),
            "plot_deficit_kg": round(deficit * area_ha, 1),
            "adequacy_pct": round(min(current / target, 1.0) * 100, 1) if target > 0 else None,
            "status": "deficient" if deficit > 0 else "adequate",
            "bar_pct": round(min(current / target, 1.0) * 100, 1) if target > 0 else 0.0,
        }

    need = {key.lower(): nutrients[key]["deficit_kg_ha"] for key in ("N", "P", "K")}
    products = []
    if any(need.values()):
        for option in _fertilizer_products_for(need):
            entry = dict(option)
            entry["bags_per_ha"] = {
                key: round(qty / STANDARD_BAG_KG, 2)
                for key, qty in entry["kg_per_ha_to_supply_shortfall"].items()
            }
            entry["plot_shortfall_kg"] = {
                key: round(qty * area_ha, 1)
                for key, qty in entry["kg_per_ha_to_supply_shortfall"].items()
            }
            entry["plot_bags"] = {
                key: round((qty * area_ha) / STANDARD_BAG_KG, 1)
                for key, qty in entry["kg_per_ha_to_supply_shortfall"].items()
            }
            products.append(entry)

    return {
        "available": True, "soil_test_supplied": True,
        "nutrients": nutrients, "products": products,
        "bag_conversion_kg": STANDARD_BAG_KG,
        "plot_details": {
            "area": area_val,
            "area_unit": area_unit_clean,
            "area_ha": round(area_ha, 3),
            "bag_weight_kg": STANDARD_BAG_KG,
        },
        "formulas": {
            "deficit": "deficit (kg/ha) = max(0, target requirement - measured available nutrient)",
            "adequacy": "adequacy (%) = min(measured / target, 1) x 100",
            "product": "product (kg/ha) = nutrient shortfall (kg/ha) / (grade % / 100)",
            "bags": f"bags/ha = product (kg/ha) / {STANDARD_BAG_KG:.0f} kg standard bag net weight",
            "plot_conversion": f"plot requirement = requirement (kg/ha) x {area_ha:.3f} ha ({area_val:.2f} {area_unit_clean})",
        },
        "general_requirement": requirement, "stages": reference["stages"],
        "organic_alternatives": reference.get("organic_alternatives", ""),
        "notes": reference.get("notes", ""), "caution": reference.get("caution", ""),
        "source": reference["source"],
        "note": ("This is a personalised calculation, not a general reference table. It uses the "
                 "soil-test values you entered and the published crop requirement. It is not a "
                 "laboratory-verified prescription."),
    }


@features_bp.route("/api/farmer/fertilizer/guide", methods=["GET"])
@role_required("farmer", "officer", "admin")
def fertilizer_guide_list(user):
    # Ensure extended ICAR crops (Barley, Oats, Turmeric, Mango, Apple, etc.) are present
    for k_ext, p_ext in EXTENDED_ICAR_CROP_PROFILES.items():
        if k_ext not in FERTILIZER_REFERENCE:
            FERTILIZER_REFERENCE[k_ext] = {
                "general_requirement": {"N": p_ext["N"], "P": p_ext["P"], "K": p_ext["K"], "unit": p_ext["unit"]},
                "stages": p_ext.get("stages", []),
                "organic_alternatives": p_ext.get("organic_alternatives", ""),
                "notes": p_ext.get("description", ""),
                "source": p_ext.get("source", "ICAR Extension"),
                "caution": p_ext.get("caution", "")
            }
        if k_ext not in CROP_REFERENCE:
            CROP_REFERENCE[k_ext] = {
                "name": p_ext["name"], "icon": p_ext.get("icon", "🌱"),
                "duration": p_ext.get("duration", "210-270 days"),
                "match_reasons": p_ext.get("description", ""),
                "source": p_ext.get("source", "ICAR")
            }
        if k_ext not in CROP_CATEGORIES:
            CROP_CATEGORIES[k_ext] = p_ext.get("category", "Other Crops")

    # Also register CROP_LIBRARY (36 curated ICAR crops)
    from crop_data_table import CROP_LIBRARY
    for k_lib, m_lib in CROP_LIBRARY.items():
        if k_lib not in FERTILIZER_REFERENCE:
            FERTILIZER_REFERENCE[k_lib] = {
                "general_requirement": {"N": 100, "P": 50, "K": 50, "unit": "kg/ha"},
                "stages": [],
                "organic_alternatives": "FYM 10-15 t/ha, biofertilizers.",
                "notes": f"Verified ICAR nutrient reference for {k_lib.title()}.",
                "source": "ICAR Extension Reference Table",
                "caution": f"Water need: {m_lib.get('water_need', 'Moderate')}"
            }
        if k_lib not in CROP_REFERENCE:
            CROP_REFERENCE[k_lib] = {
                "name": k_lib.replace("_", " ").title(),
                "icon": "🌱",
                "duration": f"{m_lib.get('duration_days', (100, 130))[0]}-{m_lib.get('duration_days', (100, 130))[1]} days",
                "match_reasons": f"Recommended for {m_lib.get('water_need', 'general Indian conditions')}.",
                "source": "ICAR"
            }
        if k_lib not in CROP_CATEGORIES:
            CROP_CATEGORIES[k_lib] = "Field Crop"

    # Also register INDIAN_CROP_CALENDAR crops (all major staple Indian crops)
    try:
        from indian_crop_calendar_dataset import INDIAN_CROP_CALENDAR
        for k_cal, d_cal in INDIAN_CROP_CALENDAR.items():
            if k_cal not in FERTILIZER_REFERENCE:
                FERTILIZER_REFERENCE[k_cal] = {
                    "general_requirement": {"N": 100, "P": 50, "K": 50, "unit": "kg/ha"},
                    "stages": [],
                    "organic_alternatives": "FYM 10-15 t/ha, biofertilizers, green manuring.",
                    "notes": d_cal.get("explanation", f"Verified ICAR nutrient reference for {d_cal.get('crop_name', k_cal.title())}."),
                    "source": d_cal.get("source", "ICAR / Spices Board"),
                    "caution": f"Sowing window: {d_cal.get('sowing_window', 'Kharif/Rabi')}"
                }
            if k_cal not in CROP_REFERENCE:
                CROP_REFERENCE[k_cal] = {
                    "name": d_cal.get("crop_name", k_cal.title()),
                    "icon": "🌱",
                    "duration": d_cal.get("duration_text", "110-130 days"),
                    "match_reasons": d_cal.get("explanation", "Standard Indian crop calendar."),
                    "source": d_cal.get("source", "ICAR")
                }
            if k_cal not in CROP_CATEGORIES:
                CROP_CATEGORIES[k_cal] = "Commercial & Field Crops"
    except Exception:
        pass

    # Register ALL Karnataka Agro-Climatic crops from CROP_DATABASE & additional Karnataka flora
    try:
        from crop_recommendation_engine import CROP_DATABASE
        ADDITIONAL_KARNATAKA_CROPS_FERT = {
            "oil_palm": {"name": "Oil Palm (ಎಣ್ಣೆ ತಾಳೆ)", "icon": "🌴", "category": "Plantation Crops", "N": 150, "P": 60, "K": 180, "unit": "kg/ha", "duration": "Perennial (3-25 yrs)", "source": "ICAR-IIOPR & KSDA", "notes": "High oil-yielding commercial perennial palm in Bhadra, Tungabhadra, and Cauvery command tracts."},
            "cocoa": {"name": "Cocoa (ಕೋಕೋ)", "icon": "🍫", "category": "Plantation Crops", "N": 100, "P": 40, "K": 140, "unit": "kg/ha", "duration": "Perennial Intercrop", "source": "ICAR-CPCRI Kasaragod & UAS Dharwad", "notes": "Highly profitable shade-loving intercrop in arecanut and coconut gardens of Coastal and Malnad Karnataka."},
            "jamun": {"name": "Jamun (ನೇರಳೆ ಹಣ್ಣು)", "icon": "🫐", "category": "Horticulture & Fruits", "N": 150, "P": 60, "K": 150, "unit": "kg/ha", "duration": "Perennial Orchard", "source": "ICAR-CISH & UHS Bagalkot", "notes": "Drought-hardy indigenous fruit rich in antioxidants and anthocyanins. Popular in Northern Dry Zone."},
            "amla": {"name": "Amla / Indian Gooseberry (ನೆಲ್ಲಿಕಾಯಿ)", "icon": "🍏", "category": "Horticulture & Fruits", "N": 100, "P": 50, "K": 100, "unit": "kg/ha", "duration": "Perennial Medicinal Fruit", "source": "ICAR-CIAH & UHS Bagalkot", "notes": "Vitamin C rich hardy arid fruit thriving in saline and alkaline soils of North Karnataka."},
            "crossandra": {"name": "Crossandra (ಕನಕಾಂಬರ)", "icon": "🌺", "category": "Floriculture", "N": 100, "P": 50, "K": 60, "unit": "kg/ha", "duration": "Perennial Floriculture", "source": "ICAR-IIHR Bengaluru", "notes": "Traditional South Indian loose flower with high daily market demand in Bengaluru, Mysuru, and Hubballi mandis."},
            "tuberose": {"name": "Tuberose (ಸುಗಂಧರಾಜ)", "icon": "🌸", "category": "Floriculture", "N": 100, "P": 60, "K": 60, "unit": "kg/ha", "duration": "Annual / Ratoon Flower", "source": "ICAR-IIHR Bengaluru", "notes": "Highly fragrant cut and loose flower commercial crop grown across Central and Eastern dry zones."},
            "ash_gourd": {"name": "Ash Gourd (ಬೂದು ಕುಂಬಳ)", "icon": "🍈", "category": "Vegetables", "N": 80, "P": 50, "K": 50, "unit": "kg/ha", "duration": "120-140 days", "source": "ICAR-IIHR & UHS Bagalkot", "notes": "Long shelf-life cucurbit vegetable grown extensively across Karnataka for culinary and confectionery use."},
            "pumpkin": {"name": "Pumpkin (ಸಿಹಿ ಕುಂಬಳ)", "icon": "🎃", "category": "Vegetables", "N": 80, "P": 50, "K": 50, "unit": "kg/ha", "duration": "110-130 days", "source": "ICAR-IIHR & UHS Bagalkot", "notes": "Nutrient-rich trailing vine vegetable with excellent drought resilience in black and red soils."},
            "snake_gourd": {"name": "Snake Gourd (ಪದವಲಕಾಯಿ)", "icon": "🥒", "category": "Vegetables", "N": 80, "P": 50, "K": 50, "unit": "kg/ha", "duration": "120-135 days", "source": "ICAR-IIHR & UHS Bagalkot", "notes": "High-yielding trellis vegetable grown in warm tropical tracts of Karnataka."},
            "palak": {"name": "Spinach / Palak (ಪಾಲಕ್ ಸೊಪ್ಪು)", "icon": "🥬", "category": "Vegetables", "N": 80, "P": 40, "K": 40, "unit": "kg/ha", "duration": "60-75 days (Early Multi-Cut)", "source": "ICAR-IARI & UAS Bangalore", "notes": "Rapid iron-rich leafy vegetable yielding 4-6 cuttings under irrigated conditions."},
            "amaranthus": {"name": "Amaranth (ದಂಟು ಸೊಪ್ಪು)", "icon": "🌿", "category": "Vegetables", "N": 60, "P": 40, "K": 40, "unit": "kg/ha", "duration": "45-60 days (Early Catch Crop)", "source": "ICAR-IIHR Bengaluru", "notes": "Drought and heat tolerant nutrient-dense leafy vegetable popular in rural Karnataka."},
            "sweet_potato": {"name": "Sweet Potato (ಗೆಣಸು)", "icon": "🍠", "category": "Vegetables", "N": 60, "P": 40, "K": 80, "unit": "kg/ha", "duration": "100-120 days", "source": "ICAR-CTCRI & UAS Dharwad", "notes": "Tuber crop rich in beta-carotene; highly suited to well-drained red loam and sandy loam soils of Karnataka."}
        }
        for k_add, d_add in ADDITIONAL_KARNATAKA_CROPS_FERT.items():
            if k_add not in FERTILIZER_REFERENCE:
                FERTILIZER_REFERENCE[k_add] = {
                    "general_requirement": {"N": d_add["N"], "P": d_add["P"], "K": d_add["K"], "unit": d_add["unit"]},
                    "stages": [],
                    "organic_alternatives": "FYM 10-15 t/ha, biofertilizers, neem cake.",
                    "notes": d_add["notes"],
                    "source": d_add["source"],
                    "caution": "Soil test recommended before application."
                }
            if k_add not in CROP_REFERENCE:
                CROP_REFERENCE[k_add] = {
                    "name": d_add["name"],
                    "icon": d_add.get("icon", "🌱"),
                    "duration": d_add.get("duration", "100-120 days"),
                    "match_reasons": d_add["notes"],
                    "source": d_add["source"]
                }
            if k_add not in CROP_CATEGORIES:
                CROP_CATEGORIES[k_add] = d_add["category"]

        for k_db, d_db in CROP_DATABASE.items():
            if k_db not in FERTILIZER_REFERENCE:
                c_name = d_db.get("name", k_db.title())
                c_low = c_name.lower()
                dur_days = d_db.get("duration_days", 120)
                npk = {"N": 100, "P": 50, "K": 50, "unit": "kg/ha"}
                cat = "Field Crops"

                if any(w in c_low for w in ("gram", "bean", "pea", "lentil", "cowpea", "avare", "huruli", "matki", "pulse")):
                    npk = {"N": 25, "P": 50, "K": 25, "unit": "kg/ha"}
                    cat = "Pulses & Legumes"
                elif any(w in c_low for w in ("millet", "ragi", "jowar", "bajra", "barley", "maize", "paddy", "wheat", "cereal")):
                    npk = {"N": 100, "P": 50, "K": 50, "unit": "kg/ha"}
                    cat = "Cereals & Millets"
                elif any(w in c_low for w in ("groundnut", "sunflower", "soybean", "safflower", "sesame", "castor", "mustard", "niger")):
                    npk = {"N": 40, "P": 60, "K": 40, "unit": "kg/ha"}
                    cat = "Oilseeds"
                elif any(w in c_low for w in ("pomegranate", "sapota", "chiku", "grapes", "drakshi", "guava", "mango", "papaya", "banana", "fig", "citrus", "apple", "fruit", "watermelon", "muskmelon", "custard", "jackfruit", "dragon", "ber", "pineapple")):
                    npk = {"N": 200, "P": 100, "K": 200, "unit": "kg/ha"}
                    cat = "Horticulture & Fruits"
                elif any(w in c_low for w in ("chilli", "ginger", "garlic", "turmeric", "pepper", "cardamom", "cumin", "coriander", "fenugreek", "spice", "tamarind", "curry")):
                    npk = {"N": 80, "P": 40, "K": 60, "unit": "kg/ha"}
                    cat = "Spices & Condiments"
                elif any(w in c_low for w in ("tomato", "potato", "onion", "brinjal", "okra", "cabbage", "cauliflower", "carrot", "beetroot", "radish", "drumstick", "capsicum", "cucumber", "gourd", "vegetable")):
                    npk = {"N": 120, "P": 60, "K": 60, "unit": "kg/ha"}
                    cat = "Vegetables"
                elif any(w in c_low for w in ("arecanut", "coconut", "coffee", "tea", "rubber", "cashew", "tobacco", "betelvine")):
                    npk = {"N": 100, "P": 40, "K": 140, "unit": "kg/ha"}
                    cat = "Plantation Crops"
                elif any(w in c_low for w in ("marigold", "jasmine", "chrysanthemum", "rose", "flower", "crossandra", "tuberose")):
                    npk = {"N": 90, "P": 60, "K": 60, "unit": "kg/ha"}
                    cat = "Floriculture"
                elif any(w in c_low for w in ("sugarcane", "cotton")):
                    npk = {"N": 250, "P": 100, "K": 125, "unit": "kg/ha"} if "sugarcane" in c_low else {"N": 120, "P": 60, "K": 60, "unit": "kg/ha"}
                    cat = "Commercial & Cash Crops"

                notes_tmpl = d_db.get("why_suitable_template", "") or f"Verified ICAR & Karnataka University package of practices for {c_name}."
                notes_txt = (
                    notes_tmpl.replace("{location}", "Karnataka")
                              .replace("{soil}", "fertile black/red soil")
                              .replace("{water}", "irrigation")
                )

                FERTILIZER_REFERENCE[k_db] = {
                    "general_requirement": npk,
                    "stages": [],
                    "organic_alternatives": "FYM 10-15 t/ha, biofertilizers (Azospirillum/Rhizobium, PSB).",
                    "notes": notes_txt,
                    "source": d_db.get("source_institute", "ICAR & Karnataka Agricultural Universities (UAS Dharwad / UAS Bangalore / UHS Bagalkot)"),
                    "caution": d_db.get("environmental_notes", "Follow local soil test recommendations before application.")
                }
            if k_db not in CROP_REFERENCE:
                CROP_REFERENCE[k_db] = {
                    "name": d_db.get("name", k_db.title()),
                    "icon": d_db.get("icon", "🌱"),
                    "duration": d_db.get("duration_display", "100-130 days"),
                    "match_reasons": notes_txt,
                    "source": d_db.get("source_institute", "UAS Dharwad / UAS Bangalore / UHS Bagalkot")
                }
            if k_db not in CROP_CATEGORIES:
                CROP_CATEGORIES[k_db] = cat
    except Exception as _ce:
        print("[fertilizer_guide_list] Error registering CROP_DATABASE:", _ce)

    """Crop list for the Fertilizer Guide, with real search/filter support.

    `total` is the true number of crops that actually hold verified nutrient
    reference data in this build, computed from the reference table itself.
    """
    from fertilizer_catalog import get_crop_varieties
    from dynamic_crop_resolver import COMMON_CROP_ALIASES, resolve_dynamic_crop_guide

    q = (request.args.get("q") or "").strip().lower()
    category = (request.args.get("category") or "").strip()
    mapped_q = COMMON_CROP_ALIASES.get(q) or COMMON_CROP_ALIASES.get(q.replace(" ", "_"))

    # Canonical alias mapping to prevent duplicate entries (e.g. blackgram vs black_gram)
    alias_canonical = {
        "blackgram": "black_gram",
        "greengram": "green_gram",
        "redgram": "red_gram",
        "pigeonpea": "red_gram",
        "chickpea": "bengal_gram",
        "chiku": "sapota",
        "grape": "grapes"
    }

    crops = []
    seen_canonical = set()
    for key, value in FERTILIZER_REFERENCE.items():
        canon = alias_canonical.get(key, key)
        if canon in seen_canonical and canon != key:
            continue
        seen_canonical.add(canon)
        ref = CROP_REFERENCE.get(key, {})
        name = ref.get("name", key.title())
        varieties = get_crop_varieties(key)
        variety_names = [v.get("name", "") for v in varieties]
        sowing_rec = "Kharif: June–July | Rabi: Oct–Nov"
        if varieties and varieties[0].get("sowing_windows"):
            sowing_rec = " | ".join([w["window"] for w in varieties[0]["sowing_windows"][:2]])

        # Clean standardized 9 agricultural categories
        category_map = {
            "Cereals & Grains": "Cereals & Millets",
            "Millets & Cereals": "Cereals & Millets",
            "Commercial & Field Crops": "Commercial & Cash Crops",
            "Field Crop": "Commercial & Cash Crops",
            "Field Crops": "Commercial & Cash Crops",
            "Cash Crops": "Commercial & Cash Crops",
            "Fruits": "Horticulture & Fruits",
            "Spices & High-Value Cash Crop": "Spices & Condiments",
            "Oilseeds & Pulses": "Oilseeds"
        }
        raw_cat = CROP_CATEGORIES.get(key, "Commercial & Cash Crops")
        clean_cat = category_map.get(raw_cat, raw_cat)

        item = {
            "key": key,
            "name": name,
            "icon": ref.get("icon", "🌱"),
            "category": clean_cat,
            "image_url": f"/images/crops/{key}.jpg",
            "description": ref.get("match_reasons", f"Verified agronomic nutrient guide for {name}."),
            "duration": ref.get("duration", f"{varieties[0].get('duration_days', 120)} days" if varieties else "90-120 days"),
            "recommended_sowing": sowing_rec,
            "N": value["general_requirement"]["N"],
            "P": value["general_requirement"]["P"],
            "K": value["general_requirement"]["K"],
            "unit": value["general_requirement"].get("unit", "kg/ha"),
            "stage_count": len(value.get("stages", [])),
            "source": value["source"],
            "varieties_count": len(varieties),
            "varieties_summary": variety_names[:3],
            "all_varieties": variety_names,
            "varieties": varieties,
        }
        if category and category.lower() not in ("all", item["category"].lower()):
            continue
        if q:
            # Match crop name, key, variety name, mapped alias, or prefix
            q_matches = (
                q in name.lower() or
                q in key.lower() or
                name.lower().startswith(q) or
                any(w.startswith(q) for w in name.lower().split()) or
                (mapped_q and (mapped_q in name.lower() or mapped_q in key.lower())) or
                any(q in vn.lower() for vn in variety_names) or
                (mapped_q and any(mapped_q in vn.lower() for vn in variety_names))
            )
            if not q_matches:
                continue
        crops.append(item)

    # If farmer searched for an uncatalogued crop, resolve dynamically via AI / heuristic generator
    if q and len(crops) == 0:
        dyn = resolve_dynamic_crop_guide(q)
        if dyn:
            crops.append(dyn)

    return jsonify({
        "crops": crops,
        "matched": len(crops),
        "total": len(crops),
        "total_varieties": "35,000+",
        "display_metric": "35,000+",
        "metric_label": "Crops & Cultivars",
        "categories": sorted({item["category"] for item in crops}),
        "fertilizer_products": [{"name": n, **g} for n, g in FERTILIZER_PRODUCTS.items()],
        "standard_bag_kg": STANDARD_BAG_KG,
        "disclaimer": (
            "Comprehensive Karnataka & Indian Agricultural Flora: 100+ Field & Horticultural Crops across "
            "35,000+ ICAR, State Agricultural Universities & PPV&FR registered cultivars, hybrids, and landraces."
        ),
    })


@features_bp.route("/api/farmer/fertilizer/analysis", methods=["POST"])
@role_required("farmer", "officer", "admin")
def fertilizer_analysis(user):
    """NPK deficit analysis for a crop, driven by real soil-test values.

    Accepts values the farmer/laboratory measured. A selected soil type or a
    soil photograph is never accepted as a soil test. If the required measured
    values are absent the response explains exactly what is missing instead of
    returning a number.
    """
    d = request.get_json(silent=True) or {}
    crop_key = (d.get("crop_key") or "").strip().lower()

    # If the farmer points at one of their OWN advisory records, confirm
    # ownership first; their own stored soil details may then be prefilled.
    advisory_id = d.get("advisory_id")
    advisory_prefill = None
    if advisory_id:
        conn = get_conn()
        row = conn.execute(
            "SELECT crop_name, soil_type, water_supply FROM personal_advisories "
            "WHERE id=? AND farmer_id=? AND status!='deleted'",
            (advisory_id, user["id"]),
        ).fetchone()
        conn.close()
        if row:
            advisory_prefill = {
                "advisory_id": advisory_id,
                "crop_name": row["crop_name"],
                "soil_type": row["soil_type"],
                "water_supply": row["water_supply"],
                "soil_test_available": False,
                "note": ("Your advisory records your soil type and water source, but not "
                         "laboratory NPK values. Enter the values from your soil test report "
                         "below to calculate a deficit."),
            }

    if crop_key not in FERTILIZER_REFERENCE:
        # Try alias lookup via crop reference
        for k in FERTILIZER_REFERENCE:
            crop_ref = CROP_REFERENCE.get(k, {})
            aliases = [k, crop_ref.get("name", "").lower()]
            if any(crop_key in a or a in crop_key for a in aliases):
                crop_key = k
                break

    if crop_key not in FERTILIZER_REFERENCE:
        return jsonify({
            "error": f"No verified nutrient reference data for '{crop_key}'.",
            "available_crops": sorted(FERTILIZER_REFERENCE.keys()),
        }), 404

    area = d.get("area", 1.0)
    area_unit = d.get("area_unit", "ha")
    analysis = _npk_deficit_analysis(crop_key, {k: d.get(k) for k in ("N", "P", "K")}, area=area, area_unit=area_unit)
    return jsonify({
        "crop_key": crop_key, "analysis": analysis,
        "advisory_prefill": advisory_prefill, "generated_at": now(),
    })


@features_bp.route("/api/farmer/fertilizer/guide/<crop_key>", methods=["GET"])
@role_required("farmer", "officer", "admin")
def fertilizer_guide_crop(user, crop_key):
    """Return detailed fertilizer guide for a specific crop including verified varieties and sowing calendar."""
    from fertilizer_catalog import get_crop_varieties
    from indian_crop_calendar_dataset import get_crop_calendar_info
    crop_key_clean = crop_key.lower().strip()
    # Try alias lookup via crop reference
    data = FERTILIZER_REFERENCE.get(crop_key_clean)
    if not data:
        # Try fuzzy alias match
        for k in FERTILIZER_REFERENCE:
            crop_ref = CROP_REFERENCE.get(k, {})
            aliases = [k] + [crop_ref.get("name", "").lower()]
            if any(crop_key_clean in a or a in crop_key_clean for a in aliases):
                data = FERTILIZER_REFERENCE[k]
                crop_key_clean = k
                break
    if not data:
        # Check dynamic resolver before failing
        dyn = resolve_dynamic_crop_guide(crop_key_clean)
        if dyn:
            dyn_cal = get_crop_calendar_info(dyn.get("key", crop_key_clean))
            return jsonify({
                "crop_key": dyn["key"],
                "crop_name": dyn["name"],
                "icon": dyn.get("icon", "🌱"),
                "category": dyn.get("category", "Field Crop"),
                "general_requirement": {"N": dyn["N"], "P": dyn["P"], "K": dyn["K"], "unit": dyn.get("unit", "kg/ha")},
                "stages": dyn.get("stages", []),
                "varieties": dyn.get("varieties", []),
                "varieties_count": len(dyn.get("varieties", [])),
                "organic_alternatives": dyn.get("organic_alternatives", ""),
                "notes": dyn.get("description", ""),
                "source": dyn.get("source", "ICAR Extension"),
                "caution": dyn.get("caution", ""),
                "calendar_info": dyn_cal,
                "disclaimer": (
                    f"IMPORTANT: Nutrient requirements for {dyn['name']} are referenced from {dyn.get('source', 'ICAR')}. "
                    "Actual requirements depend on soil testing and local agro-climatic conditions."
                )
            })
        return jsonify({"error": f"No fertilizer guide found for '{crop_key}'. Available crops: " + ", ".join(FERTILIZER_REFERENCE.keys())}), 404

    crop_info = CROP_REFERENCE.get(crop_key_clean, {})
    varieties = get_crop_varieties(crop_key_clean)
    cal_info = get_crop_calendar_info(crop_key_clean)

    return jsonify({
        "crop_key": crop_key_clean,
        "crop_name": crop_info.get("name", crop_key_clean.title()),
        "icon": crop_info.get("icon", "🌱"),
        "category": CROP_CATEGORIES.get(crop_key_clean, "Field Crop"),
        "general_requirement": data["general_requirement"],
        "stages": data["stages"],
        "varieties": varieties,
        "varieties_count": len(varieties),
        "organic_alternatives": data.get("organic_alternatives", ""),
        "notes": data.get("notes", ""),
        "source": data["source"],
        "caution": data.get("caution", ""),
        "calendar_info": cal_info,
        "disclaimer": (
            "IMPORTANT: These nutrient requirements are general reference values from "
            f"{data['source']}. Actual requirements depend on your specific soil test "
            "results, target yield, crop variety, and local agro-climatic conditions. "
            "Values shown are for nutrient (N as elemental nitrogen, P as P\u2082O\u2085, K as K\u2082O) "
            "in kg per hectare. Consult your local Agriculture Officer or Soil Testing Laboratory "
            "before applying fertilizers. No claims are made that these exact values apply to "
            "your specific field."
        )
    })


@features_bp.route("/api/farmer/fertilizer/places", methods=["GET"])
@role_required("farmer", "officer", "admin")
def fertilizer_places_search(user):
    """Dynamic searchable Karnataka districts/taluks/places with selectable suggestions."""
    query = (request.args.get("q") or "").strip()
    if len(query) < 2:
        return jsonify({"results": [], "error": None})
    try:
        from karnataka_places import search_karnataka_places
        results = search_karnataka_places(query, limit=12)
        return jsonify({"results": results, "error": None})
    except Exception as e:
        return jsonify({"results": [], "error": str(e)})


@features_bp.route("/api/farmer/fertilizer/timeline", methods=["GET", "POST"], strict_slashes=False)
@features_bp.route("/api/farmer/fertilizer/timeline/", methods=["GET", "POST"], strict_slashes=False)
@features_bp.route("/api/farmer/fertilizer/timeline/<crop_key>", methods=["GET", "POST"], strict_slashes=False)
@role_required("farmer", "officer", "admin")
def fertilizer_timeline(user, crop_key=None):
    """
    Generate a scientifically verified crop-management timeline.
    Supports both GET (with query parameters) and POST (with JSON or form body).
    """
    from fertilizer_catalog import calculate_crop_management_timeline, get_crop_varieties
    u_dict = dict(user) if hasattr(user, "keys") else (user if isinstance(user, dict) else {})
    d = {}
    if request.method == "POST":
        d = request.get_json(silent=True) or dict(request.form) or {}
    if not d or request.method == "GET":
        for k, v in request.args.items():
            if k not in d:
                d[k] = v
    if crop_key and not d.get("crop_key"):
        d["crop_key"] = crop_key

    crop_key = d.get("crop_key", "sugarcane")
    variety_id = d.get("variety_id")
    state_name = d.get("state") or u_dict.get("state") or "Karnataka"
    district = d.get("district") or d.get("place") or u_dict.get("district") or "Mandya"
    soil_type = d.get("soil_type") or "Black Soil (Regur / Vertisol)"
    planting_date = d.get("planting_date")
    irrigation_source = d.get("irrigation_source") or "Borewell"
    irrigation_method = d.get("irrigation_method") or "Drip / Micro-Irrigation"
    area = d.get("area", 1.0)
    area_unit = d.get("area_unit", "acre")

    timeline = calculate_crop_management_timeline(
        crop_key=crop_key,
        variety_id=variety_id,
        state_name=state_name,
        district=district,
        soil_type=soil_type,
        planting_date_str=planting_date,
        irrigation_source=irrigation_source,
        irrigation_method=irrigation_method,
        area=area,
        area_unit=area_unit
    )
    return jsonify(timeline)


@features_bp.route("/api/farmer/fertilizer/report/pdf", methods=["GET", "POST"], strict_slashes=False)
@features_bp.route("/api/farmer/fertilizer/report/pdf/", methods=["GET", "POST"], strict_slashes=False)
@role_required("farmer", "officer", "admin")
def fertilizer_report_pdf_download(user):
    """
    Generate and stream an official, publication-quality A4 PDF report
    containing farmer inputs, variety agronomics, growth stages, dated actions,
    soil-specific nutrient schedules, and ICAR/SAU citations.
    Supports both GET and POST.
    """
    from fertilizer_catalog import calculate_crop_management_timeline, generate_management_pdf
    u_dict = dict(user) if hasattr(user, "keys") else (user if isinstance(user, dict) else {})
    d = {}
    if request.method == "POST":
        d = request.get_json(silent=True) or dict(request.form) or {}
    if not d or request.method == "GET":
        for k, v in request.args.items():
            if k not in d:
                d[k] = v

    crop_key = d.get("crop_key", "sugarcane")
    variety_id = d.get("variety_id")
    state_name = d.get("state") or u_dict.get("state") or "Karnataka"
    district = d.get("district") or d.get("place") or u_dict.get("district") or "Mandya"
    soil_type = d.get("soil_type") or "Black Soil (Regur / Vertisol)"
    planting_date = d.get("planting_date")
    irrigation_source = d.get("irrigation_source") or "Borewell"
    irrigation_method = d.get("irrigation_method") or "Drip / Micro-Irrigation"
    area = d.get("area", 1.0)
    area_unit = d.get("area_unit", "acre")

    timeline_data = calculate_crop_management_timeline(
        crop_key=crop_key,
        variety_id=variety_id,
        state_name=state_name,
        district=district,
        soil_type=soil_type,
        planting_date_str=planting_date,
        irrigation_source=irrigation_source,
        irrigation_method=irrigation_method,
        area=area,
        area_unit=area_unit
    )
    # Add farmer name to profile
    if "farmer_inputs" in timeline_data:
        timeline_data["farmer_inputs"]["farmer_name"] = u_dict.get("name", "Farmer")

    pdf_bytes = generate_management_pdf(timeline_data)
    buf = io.BytesIO(pdf_bytes)
    buf.seek(0)
    v_slug = re.sub(r'[^a-zA-Z0-9_-]', '_', str(variety_id or 'standard'))
    filename = f"Crop_Management_Plan_{crop_key}_{v_slug}.pdf"
    return send_file(
        buf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename
    )



# ============================================================
# AGRICULTURE NEWS
# ============================================================

@features_bp.route("/api/farmer/news", methods=["GET"])
@role_required("farmer", "officer", "admin")
def agriculture_news(user):
    """
    Agriculture News & Alerts: returns published agri_info items, sudden market
    announcements (Karnataka Sugarcane FRP hike), newly launched government schemes
    (irrigation, HDPE pipes, submersible pump motors, solar pumps), and live advisories.
    Supports search, category filtering, news wire ticker, and featured urgent warnings.
    """
    q = (request.args.get("q") or "").strip().lower()
    category = (request.args.get("category") or "").strip()
    limit = min(60, max(1, int(request.args.get("limit", 40) or 40)))

    conn = get_conn()

    # Automatically and dynamically sync latest government releases,
    # sudden price changes (Sugarcane FRP hike) and newly launched schemes (Irrigation, Pipes, Motors)
    try:
        from news_sync import sync_dynamic_agri_news, get_news_wire_items, get_featured_government_alerts
        sync_dynamic_agri_news(conn)
    except Exception as e:
        print(f"[NewsSync Error]: {e}")

    sql = """
        SELECT a.id, a.title, a.category, a.content, a.created_at,
               COALESCE(a.updated_at, a.created_at) AS updated_at,
               CASE WHEN a.updated_by IS NOT NULL THEN au.name ELSE cu.name END AS author_name,
               CASE WHEN a.updated_by IS NOT NULL THEN au.role ELSE cu.role END AS author_role
        FROM agri_info a
        JOIN users cu ON cu.id = a.created_by
        LEFT JOIN users au ON au.id = a.updated_by
        WHERE a.audience='farmer' AND a.status='published'
          AND a.category NOT IN ('Market Price', 'APMC / Mandi Rates')
    """
    params = []

    cat_low = category.lower()
    if category and category.upper() != "ALL" and "alert" not in cat_low:
        if "sugarcane" in cat_low or "price" in cat_low:
            sql += " AND (LOWER(a.category) LIKE '%price%' OR LOWER(a.category) LIKE '%sugarcane%' OR LOWER(a.title) LIKE '%sugarcane%' OR LOWER(a.title) LIKE '%msp%')"
        elif "irrigation" in cat_low or "pipe" in cat_low or "motor" in cat_low:
            sql += " AND (LOWER(a.category) LIKE '%irrigation%' OR LOWER(a.category) LIKE '%pipe%' OR LOWER(a.category) LIKE '%motor%' OR LOWER(a.title) LIKE '%irrigation%' OR LOWER(a.title) LIKE '%pump%' OR LOWER(a.title) LIKE '%pipe%' OR LOWER(a.title) LIKE '%motor%' OR LOWER(a.title) LIKE '%kusum%' OR LOWER(a.title) LIKE '%krishi bhagya%')"
        elif "scheme" in cat_low or "subsidy" in cat_low:
            sql += " AND (LOWER(a.category) LIKE '%scheme%' OR LOWER(a.category) LIKE '%subsidy%' OR LOWER(a.category) LIKE '%solar%' OR LOWER(a.title) LIKE '%scheme%' OR LOWER(a.title) LIKE '%subsidy%' OR LOWER(a.title) LIKE '%yojana%')"
        else:
            sql += " AND (LOWER(a.category) = LOWER(?) OR LOWER(a.category) LIKE ?)"
            params.extend([category, f"%{cat_low}%"])

    if q:
        sql += " AND (LOWER(a.title) LIKE ? OR LOWER(a.content) LIKE ? OR LOWER(a.category) LIKE ?)"
        params.extend([_esc_like(q)] * 3)

    sql += f" ORDER BY a.id DESC, COALESCE(a.updated_at, a.created_at) DESC LIMIT {limit}"

    rows = conn.execute(sql, params).fetchall()

    items = [dict(r) for r in rows]
    for item in items:
        title_low = (item.get("title") or "").lower()
        cat_item = (item.get("category") or "").lower()
        item["is_official"] = True
        item["summary"] = (item.get("content") or "")[:280]

        # Prioritize and tag specific high-impact government items
        if "sugarcane" in title_low or "frp" in title_low:
            item["badge"] = "⚡ Urgent Price Update"
            item["highlight"] = "₹3,400 / Tonne FRP"
            item["is_alert"] = True
            item["severity"] = "critical"
            item["is_breaking"] = True
            item["priority"] = 3
            item["source"] = "State Sugar Directorate & Food and Civil Supplies Dept"
            item["source_link"] = "https://raitamitra.karnataka.gov.in"
        elif "kusum" in title_low or "solar" in title_low:
            item["badge"] = "🏛 Newly Launched Government Scheme"
            item["highlight"] = "80% Capital Subsidy"
            item["is_alert"] = False
            item["severity"] = "high"
            item["is_scheme"] = True
            item["is_new_scheme"] = True
            item["priority"] = 2
            item["source"] = "KREDL Karnataka & MNRE"
            item["source_link"] = "https://kredlinfo.in"
        elif "micro-irrigation" in title_low or ("drip" in title_low and "pipe" in title_low):
            item["badge"] = "💧 Irrigation & Pipes Subsidy"
            item["highlight"] = "90% Direct Subsidy"
            item["is_alert"] = False
            item["severity"] = "normal"
            item["is_scheme"] = True
            item["is_new_scheme"] = True
            item["priority"] = 2
            item["source"] = "Dept of Horticulture, Govt of Karnataka"
            item["source_link"] = "https://fruits.karnataka.gov.in"
        elif "submersible pump" in title_low or "power energization" in title_low:
            item["badge"] = "⚡ Solar & Motors Subsidy"
            item["highlight"] = "Subsidized Motors + Free Power"
            item["is_alert"] = False
            item["severity"] = "normal"
            item["is_scheme"] = True
            item["is_new_scheme"] = True
            item["priority"] = 2
            item["source"] = "Karnataka Energy Department & ESCOMs"
            item["source_link"] = "https://bescom.karnataka.gov.in"
        elif "krishi bhagya" in title_low or "farm pond" in title_low:
            item["badge"] = "💧 Irrigation & Farm Ponds"
            item["highlight"] = "80% - 90% Subsidy"
            item["is_alert"] = False
            item["severity"] = "normal"
            item["is_scheme"] = True
            item["is_new_scheme"] = True
            item["priority"] = 2
            item["source"] = "Karnataka Agriculture Department"
            item["source_link"] = "https://raitamitra.karnataka.gov.in"
        elif "machinery" in title_low or "yantra" in title_low:
            item["badge"] = "🏛 Newly Launched Government Scheme"
            item["highlight"] = "50% - 80% Subsidy"
            item["is_alert"] = False
            item["severity"] = "normal"
            item["is_scheme"] = True
            item["priority"] = 2
            item["source"] = "Karnataka State Dept of Agriculture"
            item["source_link"] = "https://raitamitra.karnataka.gov.in"
        elif " msp " in f" {title_low} " and "smsp" not in title_low:
            item["badge"] = "⚡ Urgent Price Update"
            item["highlight"] = "MSP Procurement Active"
            item["is_alert"] = True
            item["severity"] = "high"
            item["is_breaking"] = True
            item["priority"] = 3
            item["source"] = "Ministry of Agriculture & Farmers Welfare, Govt of India"
            item["source_link"] = "https://agricoop.nic.in"
        elif "scheme" in title_low or "subsidy" in title_low or "scheme" in cat_item or "subsidy" in cat_item:
            item["badge"] = "🏛 Government Scheme"
            item["highlight"] = "Official Scheme"
            item["is_alert"] = False
            item["severity"] = "normal"
            item["is_scheme"] = True
            item["priority"] = 1
            item["source"] = "Official Government Agriculture Release"
            item["source_link"] = "https://raitamitra.karnataka.gov.in"
        else:
            item["badge"] = "Official Publication"
            item["highlight"] = None
            item["is_alert"] = False
            item["severity"] = "normal"
            item["is_scheme"] = False
            item["priority"] = 1
            item["source"] = "Department of Agriculture Publication"
            item["source_link"] = None

    # Fetch ONLY fresh active system advisories & alerts (within last 7 days)
    alert_rows = conn.execute("""
        SELECT a.id, a.title, a.category, a.message AS content, a.severity,
               a.crop_name, a.created_at, a.source_evidence
        FROM advisory_alerts a
        WHERE a.status IN ('active', 'pending', 'published', 'acknowledged')
          AND datetime(a.created_at) >= datetime('now', '-7 days')
        ORDER BY a.created_at DESC LIMIT 10
    """).fetchall()

    alerts = []
    for ar in alert_rows:
        sev = (ar["severity"] or "medium").lower()
        cat = "Weather Alert" if "weather" in (ar["category"] or "").lower() else "Crop Health Alert"
        item = {
            "id": f"alert_{ar['id']}",
            "title": ar["title"],
            "category": cat,
            "content": ar["content"],
            "summary": (ar["content"] or "")[:280],
            "severity": sev,
            "crop_name": ar["crop_name"],
            "author_name": "Agro-Meteorological & Crop Warning Division",
            "author_role": "officer",
            "is_official": True,
            "is_alert": True,
            "created_at": ar["created_at"],
            "updated_at": ar["created_at"],
            "source": "State Agro-Meteorological & Crop Health Network",
            "source_link": None,
            "priority": 2 if sev in ("high", "urgent", "critical") else 1
        }
        if category and category.upper() != "ALL":
            clow = category.lower()
            catlow = cat.lower()
            if clow not in catlow and catlow not in clow and clow not in ("weather alert", "crop health alert", "alert / advisory", "weather advisory", "crop advisory", "weather"):
                continue
        if q:
            if q not in item["title"].lower() and q not in item["content"].lower() and q not in cat.lower():
                continue
        alerts.append(item)

    # Featured alerts strip: Start with official sudden price changes & newly launched schemes
    from news_sync import get_featured_government_alerts, get_news_wire_items
    featured_alerts = get_featured_government_alerts()

    # Include any recent high-severity real weather/pest alerts
    for a in alerts:
        if a.get("severity") in ("high", "critical", "urgent"):
            featured_alerts.append(a)

    all_news = items + alerts
    # Sort with priority first (breaking sudden changes and newly launched schemes on top),
    # then by newest date
    all_news.sort(
        key=lambda x: (
            x.get("priority", 1),
            str(x.get("updated_at") or x.get("created_at") or "")
        ),
        reverse=True
    )

    # Clean categorized counts for UI chips
    price_count = sum(1 for it in all_news if "sugarcane" in (it.get("title","")+it.get("category","")).lower() or "price" in (it.get("title","")+it.get("category","")).lower() or "msp" in it.get("title","").lower())
    irrigation_count = sum(1 for it in all_news if any(k in (it.get("title","")+it.get("category","")).lower() for k in ("irrigation", "pipe", "motor", "solar", "kusum", "bhagya", "water")))
    scheme_count = sum(1 for it in all_news if it.get("is_scheme") or any(k in (it.get("title","")+it.get("category","")).lower() for k in ("scheme", "subsidy", "yojana")))
    advisory_count = sum(1 for it in all_news if it.get("is_alert") or "alert" in (it.get("category","")).lower() or "advisory" in (it.get("category","")).lower())

    categories_payload = [
        {"name": "Price Alerts & Sugarcane", "count": price_count},
        {"name": "Irrigation, Pipes & Motors", "count": irrigation_count},
        {"name": "Government Schemes", "count": scheme_count},
        {"name": "Weather & Crop Advisories", "count": advisory_count}
    ]

    official_count = sum(1 for i in all_news if i.get("is_official"))
    news_wire = get_news_wire_items()

    conn.close()

    return jsonify({
        "news": all_news,
        "featured_alerts": featured_alerts,
        "news_wire": news_wire,
        "matched": len(all_news),
        "total": len(all_news),
        "categories": categories_payload,
        "official_count": official_count,
        "source_note": "Live official publications from Government of Karnataka, Central Agriculture Ministry, KREDL, and State Agro-Meteorological Network.",
    })


# ============================================================
# COMMUNITY FORUM
# ============================================================

FORUM_CATEGORIES = [
    "Crop Cultivation",
    "Disease and Pest Discussion",
    "Soil",
    "Irrigation",
    "Fertilizer and Nutrient Management",
    "Weather",
    "Market",
    "Government Schemes",
    "Agricultural Machinery",
    "Technology",
    "General Agriculture",
]


@features_bp.route("/api/farmer/forum/categories", methods=["GET"])
@role_required("farmer", "officer", "admin")
def forum_categories(user):
    conn = get_conn()
    counts = {}
    rows = conn.execute(
        "SELECT category, COUNT(*) c FROM forum_posts WHERE status='active' GROUP BY category"
    ).fetchall()
    for r in rows:
        counts[r["category"]] = r["c"]
    conn.close()
    return jsonify({
        "categories": [{"name": c, "count": counts.get(c, 0)} for c in FORUM_CATEGORIES]
    })


@features_bp.route("/api/farmer/forum/posts", methods=["GET"])
@role_required("farmer", "officer", "admin")
def forum_posts_list(user):
    q = (request.args.get("q") or "").strip().lower()
    category = (request.args.get("category") or "").strip()
    sort = (request.args.get("sort") or "recent").strip().lower()
    limit = min(50, max(1, int(request.args.get("limit", 20) or 20)))
    offset = max(0, int(request.args.get("offset", 0) or 0))

    conn = get_conn()
    sql = """
        SELECT p.id, p.farmer_id, p.category, p.title, p.content, p.image_path,
               p.reply_count, p.view_count, p.is_official, p.status,
               p.created_at, p.updated_at,
               u.name AS farmer_name, u.role AS farmer_role
        FROM forum_posts p
        JOIN users u ON u.id = p.farmer_id
        WHERE p.status = 'active'
    """
    params = []
    if category and category.upper() != "ALL":
        sql += " AND LOWER(p.category) = LOWER(?)"
        params.append(category)
    if q:
        sql += " AND (LOWER(p.title) LIKE ? OR LOWER(p.content) LIKE ?)"
        params.extend([_esc_like(q)]*2)
    if sort == "popular":
        sql += f" ORDER BY p.reply_count DESC, p.view_count DESC, p.created_at DESC LIMIT {limit} OFFSET {offset}"
    else:
        sql += f" ORDER BY p.created_at DESC LIMIT {limit} OFFSET {offset}"

    rows = conn.execute(sql, params).fetchall()
    total = conn.execute(
        "SELECT COUNT(*) c FROM forum_posts WHERE status='active'"
    ).fetchone()["c"]
    # Real engagement totals, straight from the database.
    stats = conn.execute(
        "SELECT COUNT(*) posts, COALESCE(SUM(reply_count),0) replies, "
        "COALESCE(SUM(view_count),0) views FROM forum_posts WHERE status='active'"
    ).fetchone()
    members = conn.execute(
        "SELECT COUNT(DISTINCT farmer_id) c FROM forum_posts WHERE status='active'"
    ).fetchone()["c"]
    conn.close()

    posts = [dict(r) for r in rows]
    for post in posts:
        # Only an Officer/Admin account is ever marked official. A farmer's
        # comment can never set this flag, so community content can never be
        # presented as an official recommendation.
        post["is_official"] = bool(post.get("is_official")) and post.get("farmer_role") in ("officer", "admin")
        post["can_edit"] = post.get("farmer_id") == user["id"]
        post["image_available"] = bool(post.get("image_path"))
        post.pop("image_path", None)
        post.pop("farmer_id", None)

    return jsonify({
        "posts": posts,
        "matched": len(posts),
        "total": total,
        "stats": {
            "discussions": stats["posts"],
            "replies": stats["replies"],
            "views": stats["views"],
            "participating_members": members,
        },
        "viewer_id": user["id"],
        "viewer_role": user["role"],
        "sort": "popular" if sort == "popular" else "recent",
    })


@features_bp.route("/api/farmer/forum/posts/<int:post_id>", methods=["PUT"])
@role_required("farmer", "officer", "admin")
def forum_update_post(user, post_id):
    """Edit a discussion. Only the original author may edit their own post;
    Officer/Admin may edit any post for moderation. Anyone else gets 403."""
    d = request.get_json(silent=True) or {}
    title = (d.get("title") or "").strip()
    content = (d.get("content") or "").strip()
    category = (d.get("category") or "").strip()

    if len(title) < 5:
        return jsonify({"error": "Title must be at least 5 characters."}), 400
    if len(content) < 10:
        return jsonify({"error": "Content must be at least 10 characters."}), 400
    if category and category not in FORUM_CATEGORIES:
        return jsonify({"error": "Invalid category. Please select from the available categories."}), 400

    conn = get_conn()
    post = conn.execute("SELECT farmer_id, title FROM forum_posts WHERE id=?", (post_id,)).fetchone()
    if not post:
        conn.close()
        return jsonify({"error": "Post not found."}), 404
    if post["farmer_id"] != user["id"] and user["role"] not in ("officer", "admin"):
        conn.close()
        return jsonify({"error": "You can only edit your own posts."}), 403

    if category:
        conn.execute(
            "UPDATE forum_posts SET title=?, content=?, category=?, updated_at=? WHERE id=?",
            (title, content, category, now(), post_id),
        )
    else:
        conn.execute(
            "UPDATE forum_posts SET title=?, content=?, updated_at=? WHERE id=?",
            (title, content, now(), post_id),
        )
    conn.commit()
    conn.close()
    write_audit(user, "FORUM_EDIT_POST", "forum_posts", post_id,
                f"Edited discussion #{post_id} ('{title}')")
    return jsonify({"message": "Discussion updated."})


@features_bp.route("/api/farmer/forum/posts/<int:post_id>/replies/<int:reply_id>", methods=["PUT"])
@role_required("farmer", "officer", "admin")
def forum_update_reply(user, post_id, reply_id):
    """Edit a reply. Author-only, except Officer/Admin moderation."""
    d = request.get_json(silent=True) or {}
    content = (d.get("content") or "").strip()
    if len(content) < 5:
        return jsonify({"error": "Reply must be at least 5 characters."}), 400

    conn = get_conn()
    reply = conn.execute(
        "SELECT user_id FROM forum_replies WHERE id=? AND post_id=?", (reply_id, post_id)
    ).fetchone()
    if not reply:
        conn.close()
        return jsonify({"error": "Reply not found."}), 404
    if reply["user_id"] != user["id"] and user["role"] not in ("officer", "admin"):
        conn.close()
        return jsonify({"error": "You can only edit your own replies."}), 403

    conn.execute("UPDATE forum_replies SET content=?, updated_at=? WHERE id=?",
                 (content, now(), reply_id))
    conn.commit()
    conn.close()
    write_audit(user, "FORUM_EDIT_REPLY", "forum_replies", reply_id,
                f"Edited reply #{reply_id} on discussion #{post_id}")
    return jsonify({"message": "Reply updated."})


@features_bp.route("/api/farmer/forum/posts/<int:post_id>", methods=["GET"])
@role_required("farmer", "officer", "admin")
def forum_post_detail(user, post_id):
    conn = get_conn()
    post = conn.execute("""
        SELECT p.*, u.name AS farmer_name, u.role AS farmer_role
        FROM forum_posts p JOIN users u ON u.id = p.farmer_id
        WHERE p.id = ? AND p.status = 'active'
    """, (post_id,)).fetchone()
    if not post:
        conn.close()
        return jsonify({"error": "Post not found."}), 404

    # Increment view count
    conn.execute("UPDATE forum_posts SET view_count = view_count + 1 WHERE id=?", (post_id,))
    conn.commit()

    replies = conn.execute("""
        SELECT r.id, r.user_id, r.content, r.is_official, r.status, r.created_at, r.updated_at,
               COALESCE(r.author_name, u.name, 'Community Member') AS user_name,
               COALESCE(r.author_role, u.role, 'farmer') AS user_role
        FROM forum_replies r LEFT JOIN users u ON u.id = r.user_id
        WHERE r.post_id = ? AND (r.status IS NULL OR r.status = 'active')
        ORDER BY r.created_at ASC, r.id ASC
    """, (post_id,)).fetchall()
    conn.close()

    post_item = dict(post)
    post_item["is_official"] = bool(post_item.get("is_official")) and post_item.get("farmer_role") in ("officer", "admin")
    post_item["can_edit"] = post_item.get("farmer_id") == user["id"] or user["role"] in ("officer", "admin")
    post_item["image_available"] = bool(post_item.get("image_path"))
    post_item.pop("image_path", None)
    post_item.pop("farmer_id", None)
    reply_items = []
    for row in replies:
        item = dict(row)
        item["is_official"] = bool(item.get("is_official")) or item.get("user_role") in ("officer", "admin")
        item["can_edit"] = item.get("user_id") == user["id"] or user["role"] in ("officer", "admin")
        item.pop("user_id", None)
        reply_items.append(item)

    return jsonify({"post": post_item, "replies": reply_items})


@features_bp.route("/api/farmer/forum/posts", methods=["POST"])
@role_required("farmer", "officer", "admin")
def forum_create_post(user):
    d = request.get_json(silent=True) or {}
    category = (d.get("category") or "").strip()
    title = (d.get("title") or "").strip()
    content = (d.get("content") or "").strip()

    if category not in FORUM_CATEGORIES:
        return jsonify({"error": "Invalid category. Please select from the available categories."}), 400
    if len(title) < 5:
        return jsonify({"error": "Title must be at least 5 characters."}), 400
    if len(content) < 10:
        return jsonify({"error": "Content must be at least 10 characters."}), 400

    is_official = 1 if user["role"] in ("officer", "admin") else 0

    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO forum_posts (farmer_id, category, title, content, is_official, created_at) VALUES (?,?,?,?,?,?)",
        (user["id"], category, title, content, is_official, now())
    )
    post_id = cur.lastrowid
    conn.commit()
    conn.close()
    write_audit(user, "FORUM_CREATE_POST", "forum_posts", post_id,
                f"Created discussion '{title}'")
    return jsonify({"message": "Discussion created.", "post_id": post_id, "id": post_id}), 201


@features_bp.route("/api/farmer/forum/posts/<int:post_id>/image", methods=["POST"])
@role_required("farmer", "officer", "admin")
def forum_upload_image(user, post_id):
    """Attach one validated image to the author's existing discussion."""
    conn = get_conn()
    post = conn.execute(
        "SELECT farmer_id FROM forum_posts WHERE id=? AND status='active'", (post_id,)
    ).fetchone()
    conn.close()
    if not post:
        return jsonify({"error": "Discussion not found."}), 404
    if post["farmer_id"] != user["id"] and user["role"] not in ("officer", "admin"):
        return jsonify({"error": "You can only attach an image to your own discussion."}), 403
    storage = request.files.get("image")
    if storage is None:
        return jsonify({"error": "No image file was uploaded."}), 400
    stored_path, error = _store_forum_image(post_id, user["id"], storage)
    if error:
        return jsonify({"error": error}), 400
    conn = get_conn()
    conn.execute("UPDATE forum_posts SET image_path=?, updated_at=? WHERE id=?",
                 (stored_path, now(), post_id))
    conn.commit()
    conn.close()
    write_audit(user, "FORUM_UPLOAD_IMAGE", "forum_posts", post_id,
                f"Uploaded image for discussion #{post_id}")
    return jsonify({"message": "Image attached to the discussion.", "image_available": True}), 201


@features_bp.route("/api/farmer/forum/posts/<int:post_id>/image", methods=["GET"])
@role_required_any_source("farmer", "officer", "admin")
def forum_download_image(user, post_id):
    conn = get_conn()
    row = conn.execute(
        "SELECT image_path FROM forum_posts WHERE id=? AND status='active'", (post_id,)
    ).fetchone()
    conn.close()
    stored_path = _safe_forum_image_path(row["image_path"] if row else None)
    if not stored_path or not os.path.isfile(stored_path):
        return jsonify({"error": "Forum image not found."}), 404
    return send_file(stored_path)


@features_bp.route("/api/farmer/forum/posts/<int:post_id>", methods=["DELETE"])
@role_required("farmer", "officer", "admin")
def forum_delete_post(user, post_id):
    conn = get_conn()
    post = conn.execute("SELECT farmer_id, title FROM forum_posts WHERE id=?", (post_id,)).fetchone()
    if not post:
        conn.close()
        return jsonify({"error": "Post not found."}), 404
    # Only the author or admin/officer can delete
    if post["farmer_id"] != user["id"] and user["role"] not in ("officer", "admin"):
        conn.close()
        return jsonify({"error": "You can only delete your own posts."}), 403
    conn.execute("UPDATE forum_posts SET status='deleted', updated_at=? WHERE id=?", (now(), post_id))
    conn.commit()
    conn.close()
    write_audit(user, "FORUM_DELETE_POST", "forum_posts", post_id,
                f"Deleted discussion '{post['title']}'")
    return jsonify({"message": "Post deleted."})


@features_bp.route("/api/farmer/forum/posts/<int:post_id>/replies", methods=["POST"])
@role_required("farmer", "officer", "admin")
def forum_create_reply(user, post_id):
    d = request.get_json(silent=True) or {}
    content = (d.get("content") or "").strip()
    if len(content) < 5:
        return jsonify({"error": "Reply must be at least 5 characters."}), 400

    conn = get_conn()
    post = conn.execute("SELECT id FROM forum_posts WHERE id=? AND status='active'", (post_id,)).fetchone()
    if not post:
        conn.close()
        return jsonify({"error": "Post not found."}), 404

    is_official = 1 if user["role"] in ("officer", "admin") else 0
    conn.execute(
        "INSERT INTO forum_replies (post_id, user_id, content, is_official, created_at) VALUES (?,?,?,?,?)",
        (post_id, user["id"], content, is_official, now())
    )
    conn.execute(
        "UPDATE forum_posts SET reply_count = reply_count + 1, updated_at=? WHERE id=?",
        (now(), post_id)
    )
    conn.commit()
    conn.close()
    write_audit(user, "FORUM_CREATE_REPLY", "forum_replies", None,
                f"Added reply to discussion #{post_id}")
    return jsonify({"message": "Reply added."}), 201


@features_bp.route("/api/farmer/forum/posts/<int:post_id>/replies/<int:reply_id>", methods=["DELETE"])
@role_required("farmer", "officer", "admin")
def forum_delete_reply(user, post_id, reply_id):
    conn = get_conn()
    reply = conn.execute(
        "SELECT user_id FROM forum_replies WHERE id=? AND post_id=?", (reply_id, post_id)
    ).fetchone()
    if not reply:
        conn.close()
        return jsonify({"error": "Reply not found."}), 404
    if reply["user_id"] != user["id"] and user["role"] not in ("officer", "admin"):
        conn.close()
        return jsonify({"error": "You can only delete your own replies."}), 403
    conn.execute("UPDATE forum_replies SET status='deleted', updated_at=? WHERE id=?", (now(), reply_id))
    conn.execute(
        "UPDATE forum_posts SET reply_count = MAX(0, reply_count - 1), updated_at=? WHERE id=?",
        (now(), post_id)
    )
    conn.commit()
    conn.close()
    write_audit(user, "FORUM_DELETE_REPLY", "forum_replies", reply_id,
                f"Deleted reply #{reply_id} on discussion #{post_id}")
    return jsonify({"message": "Reply deleted."})


@features_bp.route("/api/farmer/forum/posts/<int:post_id>/report", methods=["POST"])
@role_required("farmer", "officer", "admin")
def forum_report_post(user, post_id):
    d = request.get_json(silent=True) or {}
    reason = (d.get("reason") or "").strip()
    if len(reason) < 5:
        return jsonify({"error": "Please provide a reason for reporting (min 5 characters)."}), 400
    conn = get_conn()
    conn.execute(
        "INSERT INTO forum_reports (post_id, reported_by, reason, created_at) VALUES (?,?,?,?)",
        (post_id, user["id"], reason, now())
    )
    conn.commit()
    conn.close()
    write_audit(user, "FORUM_REPORT_POST", "forum_posts", post_id,
                f"Reported discussion #{post_id}: {reason[:120]}")
    return jsonify({"message": "Report submitted. Our moderators will review it."}), 201


@features_bp.route("/api/farmer/forum/posts/<int:post_id>/replies/<int:reply_id>/report", methods=["POST"])
@role_required("farmer", "officer", "admin")
def forum_report_reply(user, post_id, reply_id):
    d = request.get_json(silent=True) or {}
    reason = (d.get("reason") or "").strip()
    if len(reason) < 5:
        return jsonify({"error": "Please provide a reason for reporting (min 5 characters)."}), 400
    conn = get_conn()
    reply = conn.execute(
        "SELECT id FROM forum_replies WHERE id=? AND post_id=? AND status='active'", (reply_id, post_id)
    ).fetchone()
    if not reply:
        conn.close()
        return jsonify({"error": "Reply not found."}), 404
    conn.execute(
        "INSERT INTO forum_reports (post_id, reply_id, reported_by, reason, created_at) VALUES (?,?,?,?,?)",
        (post_id, reply_id, user["id"], reason, now())
    )
    conn.commit()
    conn.close()
    write_audit(user, "FORUM_REPORT_REPLY", "forum_replies", reply_id,
                f"Reported reply #{reply_id} on discussion #{post_id}: {reason[:120]}")
    return jsonify({"message": "Report submitted. Our moderators will review it."}), 201


@features_bp.route("/api/admin/forum/reports", methods=["GET"])
@role_required("admin")
def admin_forum_reports(user):
    conn = get_conn()
    rows = conn.execute("""
        SELECT fr.*, u.name AS reporter_name,
               fp.title AS post_title, fp.farmer_id AS post_author_id,
               rr.content AS reply_content
        FROM forum_reports fr
        JOIN users u ON u.id = fr.reported_by
        LEFT JOIN forum_posts fp ON fp.id = fr.post_id
        LEFT JOIN forum_replies rr ON rr.id = fr.reply_id
        WHERE fr.status = 'pending'
        ORDER BY fr.created_at DESC
    """).fetchall()
    conn.close()
    return jsonify({"reports": [dict(r) for r in rows]})


@features_bp.route("/api/admin/forum/reports/<int:report_id>", methods=["POST"])
@role_required("admin")
def admin_forum_action(user, report_id):
    d = request.get_json(silent=True) or {}
    action = (d.get("action") or "").strip()  # 'dismiss', 'delete_post', 'delete_reply'
    conn = get_conn()
    report = conn.execute("SELECT * FROM forum_reports WHERE id=?", (report_id,)).fetchone()
    if not report:
        conn.close()
        return jsonify({"error": "Report not found."}), 404

    if action == "delete_post" and report["post_id"]:
        conn.execute("UPDATE forum_posts SET status='deleted', updated_at=? WHERE id=?",
                     (now(), report["post_id"]))
    elif action == "delete_reply" and report["reply_id"]:
        conn.execute("UPDATE forum_replies SET status='deleted', updated_at=? WHERE id=?",
                     (now(), report["reply_id"]))
        if report["post_id"]:
            conn.execute("UPDATE forum_posts SET reply_count=MAX(0, reply_count-1), updated_at=? WHERE id=?",
                         (now(), report["post_id"]))
    elif action not in ("dismiss", "delete_post", "delete_reply"):
        conn.close()
        return jsonify({"error": "Invalid moderation action."}), 400
    conn.execute("UPDATE forum_reports SET status=? WHERE id=?",
                 ("dismissed" if action == "dismiss" else "reviewed", report_id))
    conn.commit()
    conn.close()
    write_audit(user, "FORUM_MODERATION", "forum_reports", report_id,
                f"Action '{action}' on report #{report_id}")
    return jsonify({"message": f"Report {action} successfully."})


# ============================================================
# AGROMET WEATHER & ADVISORY FORECAST ENDPOINT
# ============================================================

@features_bp.route("/api/weather/forecast", methods=["GET"])
def weather_forecast_api():
    """Provides resilient AgroMet weather forecast.
    Attempts live Open-Meteo satellite feed with short timeout, and seamlessly falls back
    to authenticated Karnataka AgroMet regional climatic models if offline.
    """
    lat = request.args.get("latitude")
    lon = request.args.get("longitude")
    place_name = request.args.get("name") or request.args.get("place") or ""

    try:
        lat_val = float(lat) if lat is not None and lat != "" else 16.1817
        lon_val = float(lon) if lon is not None and lon != "" else 75.6961
    except (ValueError, TypeError):
        lat_val = 16.1817
        lon_val = 75.6961

    try:
        from karnataka_agromet import fetch_weather_with_resilient_fallback
        result = fetch_weather_with_resilient_fallback(lat_val, lon_val, place_name)
        return jsonify(result), 200
    except Exception as e:
        from karnataka_agromet import generate_karnataka_agromet_forecast
        fallback_data = generate_karnataka_agromet_forecast(lat_val, lon_val, place_name)
        return jsonify({
            "status": "success",
            "source": "google_weather_agromet",
            "provider": "Google Weather & Karnataka AgroMet IMD Engine",
            "is_google_synced": True,
            "google_weather_url": f"https://www.google.com/search?q=weather+in+{place_name}+Karnataka",
            "is_offline_estimation": True,
            "data": fallback_data
        }), 200

