"""
Smart Agriculture - Central Database Layer (SQLite)
====================================================
Tables:
  users      - farmer / officer / admin accounts (hashed passwords)
  sessions   - login tokens
  agri_info  - agricultural information (audience: farmer | internal)
  audit_log  - WHO added/updated WHAT and exact DATE/TIME

Access rules enforced here:
  - Farmers may only read agri_info where audience='farmer' AND status='published'
  - Internal/audit/credential data is never returned to farmers
"""
import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_agri.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        role        TEXT NOT NULL CHECK (role IN ('farmer','officer','admin')),
        name        TEXT NOT NULL,
        email       TEXT NOT NULL UNIQUE,
        phone       TEXT,
        location    TEXT,
        password    TEXT NOT NULL,
        approved    INTEGER NOT NULL DEFAULT 1,
        created_at  TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS sessions (
        token       TEXT PRIMARY KEY,
        user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        role        TEXT NOT NULL,
        created_at  TEXT NOT NULL,
        expires_at  TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS agri_info (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        title       TEXT NOT NULL,
        category    TEXT NOT NULL,
        content     TEXT NOT NULL,
        audience    TEXT NOT NULL DEFAULT 'farmer' CHECK (audience IN ('farmer','internal')),
        status      TEXT NOT NULL DEFAULT 'published' CHECK (status IN ('published','draft','deleted')),
        created_by  INTEGER NOT NULL REFERENCES users(id),
        updated_by  INTEGER REFERENCES users(id),
        created_at  TEXT NOT NULL,
        updated_at  TEXT
    );

    CREATE TABLE IF NOT EXISTS audit_log (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id     INTEGER NOT NULL,
        user_name   TEXT NOT NULL,
        user_role   TEXT NOT NULL,
        action      TEXT NOT NULL,
        entity      TEXT NOT NULL,
        entity_id   INTEGER,
        details     TEXT,
        timestamp   TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS disease_scans (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        filename    TEXT,
        mime_type   TEXT,
        image_size  INTEGER,
        status      TEXT NOT NULL,
        crop        TEXT,
        condition   TEXT,
        confidence  REAL,
        symptoms    TEXT,
        engines     TEXT,
        reference   TEXT,
        reason      TEXT,
        created_at  TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_disease_scans_user ON disease_scans(user_id, created_at DESC);

    -- Personal Farmer Advisory foundation.  Advisory content is deliberately
    -- kept separate from the shared agri_info notice board: every record is
    -- owned by one farmer and preserves the data snapshot that informed it.
    CREATE TABLE IF NOT EXISTS personal_advisories (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        farmer_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        crop_name           TEXT NOT NULL,
        crop_stage          TEXT,
        planting_date       TEXT,
        crop_start_date     TEXT,
        advisory_type       TEXT NOT NULL DEFAULT 'new_crop',
        soil_type           TEXT,
        water_supply        TEXT,
        plant_variety       TEXT,
        land_area           REAL,
        land_area_unit      TEXT,
        irrigation_method   TEXT,
        reported_crop_stage TEXT,
        water_availability  TEXT,
        farmer_question     TEXT,
        workflow_status     TEXT NOT NULL DEFAULT 'advisory_generated',
        advisory_report_json TEXT NOT NULL DEFAULT '{}',
        location_name       TEXT NOT NULL,
        location_detail     TEXT,
        latitude            REAL,
        longitude           REAL,
        input_notes         TEXT,
        status              TEXT NOT NULL DEFAULT 'ready_for_review'
                            CHECK (status IN ('awaiting_location','ready_for_review','deleted')),
        report_version      TEXT NOT NULL DEFAULT 'foundation-v1',
        weather_snapshot    TEXT NOT NULL DEFAULT '{}',
        satellite_snapshot  TEXT NOT NULL DEFAULT '{}',
        generated_at        TEXT,
        created_at          TEXT NOT NULL,
        updated_at          TEXT,
        deleted_at          TEXT,
        deleted_by          INTEGER REFERENCES users(id)
    );
    CREATE INDEX IF NOT EXISTS idx_personal_advisories_farmer
        ON personal_advisories(farmer_id, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_personal_advisories_status
        ON personal_advisories(status, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_personal_advisories_crop
        ON personal_advisories(crop_name);
    CREATE INDEX IF NOT EXISTS idx_personal_advisories_loc
        ON personal_advisories(location_name);
    CREATE INDEX IF NOT EXISTS idx_personal_advisories_dates
        ON personal_advisories(crop_start_date, created_at DESC);

    -- Soil images: stored files linked to one advisory request.
    -- No analysis is claimed; images are evidence for future processing.
    CREATE TABLE IF NOT EXISTS advisory_soil_images (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        advisory_id         INTEGER NOT NULL REFERENCES personal_advisories(id) ON DELETE CASCADE,
        farmer_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        slot                INTEGER NOT NULL CHECK (slot IN (1,2)),
        filename            TEXT NOT NULL,
        stored_path         TEXT NOT NULL,
        mime_type           TEXT,
        file_size           INTEGER,
        created_at          TEXT NOT NULL,
        UNIQUE (advisory_id, slot)
    );
    CREATE INDEX IF NOT EXISTS idx_soil_images_advisory
        ON advisory_soil_images(advisory_id, slot);

    -- Weather refresh history: the original snapshot stored on the advisory is
    -- never overwritten. Each later refresh is appended here so the farmer and
    -- officer can see what information was available at each point in time.
    CREATE TABLE IF NOT EXISTS advisory_weather_updates (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        advisory_id         INTEGER NOT NULL REFERENCES personal_advisories(id) ON DELETE CASCADE,
        requested_by        INTEGER REFERENCES users(id),
        provider            TEXT,
        weather_snapshot    TEXT NOT NULL DEFAULT '{}',
        created_at          TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_weather_updates_advisory
        ON advisory_weather_updates(advisory_id, created_at DESC);

    -- Officer guidance is a separate, auditable layer.  A delete is a
    -- persistent status transition rather than a client-side hide so the
    -- Admin audit can retain who performed it and when.
    CREATE TABLE IF NOT EXISTS officer_advisory_guidance (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        advisory_id         INTEGER NOT NULL REFERENCES personal_advisories(id) ON DELETE CASCADE,
        farmer_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        officer_id          INTEGER NOT NULL REFERENCES users(id),
        guidance_type       TEXT NOT NULL,
        content             TEXT NOT NULL,
        status              TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','deleted')),
        created_at          TEXT NOT NULL,
        updated_at          TEXT,
        deleted_at          TEXT,
        deleted_by          INTEGER REFERENCES users(id)
    );
    CREATE INDEX IF NOT EXISTS idx_officer_guidance_farmer
        ON officer_advisory_guidance(farmer_id, status, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_officer_guidance_advisory
        ON officer_advisory_guidance(advisory_id, status, created_at DESC);

    CREATE TABLE IF NOT EXISTS advisory_followups (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        advisory_id         INTEGER NOT NULL REFERENCES personal_advisories(id) ON DELETE CASCADE,
        farmer_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        farmer_message      TEXT NOT NULL,
        system_response     TEXT NOT NULL,
        source_evidence     TEXT NOT NULL DEFAULT '{}',
        created_at          TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_advisory_followups_advisory
        ON advisory_followups(advisory_id, created_at ASC);

    CREATE TABLE IF NOT EXISTS advisory_activity_log (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        advisory_id         INTEGER,
        guidance_id         INTEGER,
        farmer_id           INTEGER,
        actor_id            INTEGER NOT NULL,
        actor_name          TEXT NOT NULL,
        actor_role          TEXT NOT NULL,
        action              TEXT NOT NULL,
        details             TEXT,
        created_at          TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_advisory_activity_advisory
        ON advisory_activity_log(advisory_id, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_advisory_activity_farmer
        ON advisory_activity_log(farmer_id, created_at DESC);

    -- Automatic, traceable alerts for upcoming activities, weather-sensitive
    -- warnings, and environmental-risk monitoring.
    CREATE TABLE IF NOT EXISTS advisory_alerts (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        advisory_id         INTEGER NOT NULL REFERENCES personal_advisories(id) ON DELETE CASCADE,
        farmer_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        event_type          TEXT NOT NULL,
        category            TEXT NOT NULL,
        severity            TEXT NOT NULL CHECK (severity IN ('info','watch','high','urgent')),
        title               TEXT NOT NULL,
        message             TEXT NOT NULL,
        crop_name           TEXT NOT NULL,
        activity_type       TEXT,
        expected_date       TEXT,
        days_until          INTEGER,
        status              TEXT NOT NULL DEFAULT 'generated' CHECK (status IN ('generated','displayed','acknowledged','resolved','dismissed','deleted')),
        source_evidence     TEXT NOT NULL DEFAULT '{}',
        dedup_key           TEXT NOT NULL,
        created_at          TEXT NOT NULL,
        updated_at          TEXT,
        acknowledged_at     TEXT,
        resolved_at         TEXT,
        feedback_outcome    TEXT,
        feedback_notes      TEXT,
        feedback_at         TEXT,
        UNIQUE(advisory_id, dedup_key)
    );
    CREATE INDEX IF NOT EXISTS idx_advisory_alerts_farmer
        ON advisory_alerts(farmer_id, status, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_advisory_alerts_advisory
        ON advisory_alerts(advisory_id, status, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_advisory_alerts_status
        ON advisory_alerts(status, created_at DESC);

    -- Centralized Advisory Datasets (ICAR, FAO-56, Kaggle, UPAg, IMD)
    CREATE TABLE IF NOT EXISTS advisory_datasets (
        id                      INTEGER PRIMARY KEY AUTOINCREMENT,
        dataset_key             TEXT UNIQUE NOT NULL,
        name                    TEXT NOT NULL,
        category                TEXT NOT NULL,
        provider                TEXT NOT NULL,
        version                 TEXT NOT NULL,
        publication_date        TEXT,
        geographic_coverage     TEXT NOT NULL,
        file_path               TEXT,
        record_count            INTEGER NOT NULL DEFAULT 0,
        columns_json            TEXT NOT NULL DEFAULT '[]',
        status                  TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active', 'review_pending', 'archived', 'draft')),
        validation_summary_json TEXT NOT NULL DEFAULT '{}',
        imported_by             INTEGER REFERENCES users(id),
        created_at              TEXT NOT NULL,
        updated_at              TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_advisory_datasets_cat ON advisory_datasets(category, status);

    -- Scheduled Crop Activities & Farmer Task Tracker
    CREATE TABLE IF NOT EXISTS advisory_tasks (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        advisory_id         INTEGER NOT NULL REFERENCES personal_advisories(id) ON DELETE CASCADE,
        farmer_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        stage_name          TEXT NOT NULL,
        activity_type       TEXT NOT NULL,
        title               TEXT NOT NULL,
        description         TEXT NOT NULL,
        due_date            TEXT NOT NULL,
        water_liters        REAL,
        fertilizer_dosage   TEXT,
        status              TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'completed', 'skipped', 'delayed')),
        completed_at        TEXT,
        notes               TEXT,
        created_at          TEXT NOT NULL,
        updated_at          TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_advisory_tasks_adv ON advisory_tasks(advisory_id, due_date ASC);
    CREATE INDEX IF NOT EXISTS idx_advisory_tasks_farmer ON advisory_tasks(farmer_id, status, due_date ASC);

    -- Advisory Calculation & Quality Logs (Admin monitoring without farmer PII)
    CREATE TABLE IF NOT EXISTS advisory_calculation_logs (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        advisory_id         INTEGER,
        crop_name           TEXT NOT NULL,
        state               TEXT,
        district            TEXT,
        calculation_status  TEXT NOT NULL CHECK(calculation_status IN ('success', 'partial_fallback', 'failed')),
        fao56_applied       INTEGER NOT NULL DEFAULT 1,
        weather_applied     INTEGER NOT NULL DEFAULT 1,
        missing_inputs_json TEXT NOT NULL DEFAULT '[]',
        error_message       TEXT,
        duration_ms         REAL,
        created_at          TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_calc_logs_status ON advisory_calculation_logs(calculation_status, created_at DESC);

    -- ===== DIRECT MARKETPLACE =====
    -- Listings managed by Officers/Admin; farmers can browse only.
    -- Farmer-created listings (where enabled) go through officer approval.
    CREATE TABLE IF NOT EXISTS marketplace_listings (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        title           TEXT NOT NULL,
        category        TEXT NOT NULL,
        description     TEXT NOT NULL,
        seller_name     TEXT NOT NULL,
        seller_contact  TEXT,
        location_name   TEXT NOT NULL,
        state           TEXT,
        quantity        TEXT,
        unit            TEXT,
        price_min       REAL,
        price_max       REAL,
        price_unit      TEXT,
        availability    TEXT NOT NULL DEFAULT 'available' CHECK (availability IN ('available','limited','unavailable')),
        image_path      TEXT,
        source          TEXT NOT NULL DEFAULT 'officer_listing',
        verified        INTEGER NOT NULL DEFAULT 0,
        status          TEXT NOT NULL DEFAULT 'published' CHECK (status IN ('published','draft','deleted')),
        created_by      INTEGER NOT NULL REFERENCES users(id),
        updated_by      INTEGER REFERENCES users(id),
        created_at      TEXT NOT NULL,
        updated_at      TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_marketplace_status ON marketplace_listings(status, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_marketplace_category ON marketplace_listings(category, status);

    -- ===== COMMUNITY FORUM =====
    CREATE TABLE IF NOT EXISTS forum_posts (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        farmer_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        category        TEXT NOT NULL,
        title           TEXT NOT NULL,
        content         TEXT NOT NULL,
        image_path      TEXT,
        status          TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','deleted','flagged')),
        reply_count     INTEGER NOT NULL DEFAULT 0,
        view_count      INTEGER NOT NULL DEFAULT 0,
        is_official     INTEGER NOT NULL DEFAULT 0,
        created_at      TEXT NOT NULL,
        updated_at      TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_forum_posts_status ON forum_posts(status, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_forum_posts_farmer ON forum_posts(farmer_id, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_forum_posts_category ON forum_posts(category, status);

    CREATE TABLE IF NOT EXISTS forum_replies (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id         INTEGER NOT NULL REFERENCES forum_posts(id) ON DELETE CASCADE,
        user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        author_name     TEXT,
        author_role     TEXT,
        content         TEXT NOT NULL,
        is_official     INTEGER NOT NULL DEFAULT 0,
        status          TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','deleted')),
        created_at      TEXT NOT NULL,
        updated_at      TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_forum_replies_post ON forum_replies(post_id, created_at ASC);

    CREATE TABLE IF NOT EXISTS forum_reports (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id         INTEGER REFERENCES forum_posts(id) ON DELETE CASCADE,
        reply_id        INTEGER REFERENCES forum_replies(id) ON DELETE CASCADE,
        reported_by     INTEGER NOT NULL REFERENCES users(id),
        reason          TEXT NOT NULL,
        status          TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','reviewed','dismissed')),
        created_at      TEXT NOT NULL
    );
    """)

    # Seed the primary Admin account (credentials: admin@smartagri.com / admin123)
    if not c.execute("SELECT 1 FROM users WHERE role='admin' LIMIT 1").fetchone():
        c.execute(
            "INSERT INTO users (role,name,email,phone,location,password,approved,created_at) VALUES (?,?,?,?,?,?,?,?)",
            ("admin", "System Admin", "admin@smartagri.com", "9380448143", "-",
             generate_password_hash("admin123"), 1, now()))
    # Seed one approved demo Officer (officer@agri.gov.in / officer123)
    if not c.execute("SELECT 1 FROM users WHERE role='officer' LIMIT 1").fetchone():
        c.execute(
            "INSERT INTO users (role,name,email,phone,location,password,approved,created_at) VALUES (?,?,?,?,?,?,?,?)",
            ("officer", "Demo Officer", "officer@agri.gov.in", "9380448143", "-",
             generate_password_hash("officer123"), 1, now()))

        # Ensure all official helpline/support/officer phone numbers are synchronized to 9380448143
    c.execute("UPDATE users SET phone='9380448143' WHERE email IN ('officer@agri.gov.in', 'admin@smartagri.com') OR phone IN ('9000000001', '9000000002')")

    # Seed initial official APMC Mandi price records if agri_info has no market items
    if not c.execute("SELECT 1 FROM agri_info WHERE category IN ('Market Price', 'APMC / Mandi Rates') LIMIT 1").fetchone():
        admin_row = c.execute("SELECT id FROM users WHERE role='admin' LIMIT 1").fetchone()
        admin_id = admin_row[0] if admin_row else 1
        seeds = [
            ("Wheat (Lokwan) Rates - Rajkot APMC Mandi", "Market Price",
             "Commodity: Wheat | Variety: Lokwan Grade-A | Mandi: Rajkot APMC Yard | District: Rajkot | State: Gujarat | Min Price: ₹2250/Quintal | Max Price: ₹2600/Quintal | Modal Price: ₹2480/Quintal | Arrival: 450 Quintals"),
            ("Cotton (Shankar-6) Rates - Amreli APMC Mandi", "Market Price",
             "Commodity: Cotton | Variety: Shankar-6 | Mandi: Amreli APMC Yard | District: Amreli | State: Gujarat | Min Price: ₹6800/Quintal | Max Price: ₹7550/Quintal | Modal Price: ₹7200/Quintal | Arrival: 620 Quintals"),
            ("Onion (Red) Rates - Mahuva APMC Mandi", "Market Price",
             "Commodity: Onion | Variety: Red Local | Mandi: Mahuva APMC Yard | District: Bhavnagar | State: Gujarat | Min Price: ₹625/Quintal | Max Price: ₹3925/Quintal | Modal Price: ₹2275.00/Quintal | Google Price: ₹22.75/kg | Arrival: 890 Quintals"),
            ("Tomato (Hybrid) Rates - Ahmedabad APMC Mandi", "Market Price",
             "Commodity: Tomato | Variety: Hybrid Grade-1 | Mandi: Ahmedabad APMC Yard | District: Ahmedabad | State: Gujarat | Min Price: ₹1800/Quintal | Max Price: ₹2400/Quintal | Modal Price: ₹2150/Quintal | Arrival: 310 Quintals"),
            ("Groundnut (Bold) Rates - Junagadh APMC Mandi", "Market Price",
             "Commodity: Groundnut / Peanut | Variety: Bold 24-No | Mandi: Junagadh APMC Yard | District: Junagadh | State: Gujarat | Min Price: ₹5900/Quintal | Max Price: ₹6650/Quintal | Modal Price: ₹6350/Quintal | Arrival: 540 Quintals"),
            ("Paddy / Rice (Basmati) Rates - Karnal APMC Mandi", "Market Price",
             "Commodity: Rice / Paddy | Variety: 1509 Basmati | Mandi: Karnal APMC Yard | District: Karnal | State: Haryana | Min Price: ₹3400/Quintal | Max Price: ₹3950/Quintal | Modal Price: ₹3700/Quintal | Arrival: 720 Quintals")
        ]
        for t, cat, cont in seeds:
            c.execute(
                "INSERT INTO agri_info (title,category,content,audience,status,created_by,created_at) VALUES (?,?,?,?,?,?,?)",
                (t, cat, cont, "farmer", "published", admin_id, now()))


    # ---- Advisory inputs and workflow (additive, idempotent) ----
    _v2_existing = [r[1] for r in c.execute("PRAGMA table_info(personal_advisories)").fetchall()]
    for _v2_name, _v2_ddl in [
        ("advisory_type", "TEXT NOT NULL DEFAULT 'new_crop'"),
        ("crop_start_date", "TEXT"),
        ("soil_type", "TEXT"),
        ("water_supply", "TEXT"),
        ("plant_variety", "TEXT"),
        ("land_area", "REAL"),
        ("land_area_unit", "TEXT"),
        ("irrigation_method", "TEXT"),
        ("reported_crop_stage", "TEXT"),
        ("water_availability", "TEXT"),
        ("farmer_question", "TEXT"),
        ("workflow_status", "TEXT NOT NULL DEFAULT 'advisory_generated'"),
        ("advisory_report_json", "TEXT NOT NULL DEFAULT '{}'"),
        ("state", "TEXT DEFAULT 'Karnataka'"),
        ("district", "TEXT"),
        ("village", "TEXT"),
        ("officer_review_status", "TEXT DEFAULT 'pending_review'"),
        ("officer_review_notes", "TEXT"),
        ("reviewed_by", "INTEGER REFERENCES users(id)"),
        ("reviewed_at", "TEXT"),
    ]:
        if _v2_name not in _v2_existing:
            c.execute(f"ALTER TABLE personal_advisories ADD COLUMN {_v2_name} {_v2_ddl}")
    c.execute(
        "UPDATE personal_advisories SET workflow_status='advisory_generated' "
        "WHERE workflow_status='ai_advisory_generated'"
    )

    # ---- Advisory tasks schema additions (additive, idempotent) ----
    _task_existing = [r[1] for r in c.execute("PRAGMA table_info(advisory_tasks)").fetchall()]
    for _t_name, _t_ddl in [
        ("title", "TEXT"),
        ("activity_type", "TEXT"),
        ("due_date", "TEXT"),
        ("water_liters", "REAL"),
        ("fertilizer_dosage", "TEXT"),
        ("description", "TEXT"),
        ("notes", "TEXT"),
        ("updated_at", "TEXT"),
    ]:
        if _t_name not in _task_existing:
            c.execute(f"ALTER TABLE advisory_tasks ADD COLUMN {_t_name} {_t_ddl}")
    c.execute("UPDATE advisory_tasks SET title = task_title WHERE title IS NULL AND task_title IS NOT NULL")
    c.execute("UPDATE advisory_tasks SET due_date = target_date WHERE due_date IS NULL AND target_date IS NOT NULL")
    c.execute("UPDATE advisory_tasks SET activity_type = task_type WHERE activity_type IS NULL AND task_type IS NOT NULL")

    # ---- Marketplace v2 schema additions (additive, idempotent) ----
    # Allow farmer self-listing: seller_id links to the submitting user,
    # produce_type distinguishes farm produce from agricultural inputs,
    # harvest_date / variety / grade are produce-specific optional fields.
    # rejection_reason lets the officer explain why a pending listing was rejected.
    _mp_existing = [r[1] for r in c.execute("PRAGMA table_info(marketplace_listings)").fetchall()]
    for _mp_name, _mp_ddl in [
        ("seller_id", "INTEGER REFERENCES users(id)"),
        ("produce_type", "TEXT DEFAULT 'input'"),
        ("harvest_date", "TEXT"),
        ("variety", "TEXT"),
        ("grade", "TEXT"),
        ("rejection_reason", "TEXT"),
        ("brand", "TEXT"),
        ("package_size", "TEXT"),
        ("composition", "TEXT"),
        ("price_type", "TEXT DEFAULT 'retail_price'"),
        ("price_source", "TEXT"),
        ("official_source_url", "TEXT"),
        ("district", "TEXT"),
        ("taluk", "TEXT"),
        ("latitude", "REAL"),
        ("longitude", "REAL"),
        ("seller_type", "TEXT DEFAULT 'certified_dealer'"),
        ("rating", "REAL DEFAULT 4.8"),
        ("purchasable", "INTEGER DEFAULT 1"),
        ("cod_supported", "INTEGER DEFAULT 1"),
        ("gst_rate", "REAL DEFAULT 5.0"),
        ("delivery_charge", "REAL DEFAULT 0.0"),
        ("stock_quantity", "INTEGER DEFAULT 100"),
        ("image_url", "TEXT"),
    ]:
        if _mp_name not in _mp_existing:
            c.execute(f"ALTER TABLE marketplace_listings ADD COLUMN {_mp_name} {_mp_ddl}")

    # Purchase requests / direct orders table for farmer inquiries
    c.executescript("""
    CREATE TABLE IF NOT EXISTS marketplace_purchase_requests (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        listing_id      INTEGER NOT NULL REFERENCES marketplace_listings(id) ON DELETE CASCADE,
        farmer_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        farmer_name     TEXT NOT NULL,
        farmer_phone    TEXT NOT NULL,
        quantity        REAL NOT NULL DEFAULT 1,
        quantity_unit   TEXT NOT NULL DEFAULT 'Bags',
        package_size    TEXT,
        unit_price      REAL NOT NULL,
        total_price     REAL NOT NULL,
        delivery_pref   TEXT NOT NULL DEFAULT 'pickup' CHECK (delivery_pref IN ('pickup','delivery','flexible')),
        delivery_address TEXT,
        notes           TEXT,
        status          TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','contacted','completed','cancelled')),
        created_at      TEXT NOT NULL,
        updated_at      TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_mp_requests_farmer ON marketplace_purchase_requests(farmer_id, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_mp_requests_listing ON marketplace_purchase_requests(listing_id, created_at DESC);

    -- ===== E-CART & ORDER MANAGEMENT =====
    CREATE TABLE IF NOT EXISTS marketplace_cart_items (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        farmer_id       INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        listing_id      INTEGER NOT NULL REFERENCES marketplace_listings(id) ON DELETE CASCADE,
        quantity        INTEGER NOT NULL DEFAULT 1,
        created_at      TEXT NOT NULL,
        updated_at      TEXT NOT NULL,
        UNIQUE(farmer_id, listing_id)
    );
    CREATE INDEX IF NOT EXISTS idx_mp_cart_farmer ON marketplace_cart_items(farmer_id);

    CREATE TABLE IF NOT EXISTS marketplace_orders (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number        TEXT NOT NULL UNIQUE,
        farmer_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        farmer_name         TEXT NOT NULL,
        farmer_phone        TEXT NOT NULL,
        delivery_address    TEXT NOT NULL,
        taluk               TEXT,
        district            TEXT,
        state               TEXT,
        pincode             TEXT NOT NULL,
        delivery_pref       TEXT NOT NULL DEFAULT 'delivery',
        subtotal            REAL NOT NULL,
        delivery_charge     REAL NOT NULL DEFAULT 0.0,
        tax_amount          REAL NOT NULL DEFAULT 0.0,
        total_amount        REAL NOT NULL,
        payment_method      TEXT NOT NULL CHECK (payment_method IN ('cod','online')),
        payment_status      TEXT NOT NULL DEFAULT 'pending' CHECK (payment_status IN ('pending','paid','failed','refunded')),
        order_status        TEXT NOT NULL DEFAULT 'Order Placed' CHECK (order_status IN ('Order Placed','Payment Pending','Payment Confirmed','Preparing','Processing','Shipped','Out for Delivery','Delivered','Cancelled')),
        transaction_id      TEXT,
        razorpay_order_id   TEXT,
        razorpay_payment_id TEXT,
        notes               TEXT,
        created_at          TEXT NOT NULL,
        updated_at          TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_mp_orders_farmer ON marketplace_orders(farmer_id, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_mp_orders_status ON marketplace_orders(order_status, created_at DESC);

    CREATE TABLE IF NOT EXISTS marketplace_order_items (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id            INTEGER NOT NULL REFERENCES marketplace_orders(id) ON DELETE CASCADE,
        listing_id          INTEGER NOT NULL REFERENCES marketplace_listings(id),
        product_title       TEXT NOT NULL,
        category            TEXT NOT NULL,
        brand               TEXT,
        package_size        TEXT,
        seller_id           INTEGER,
        seller_name         TEXT NOT NULL,
        seller_contact      TEXT,
        seller_location     TEXT,
        unit_price          REAL NOT NULL,
        quantity            INTEGER NOT NULL DEFAULT 1,
        quantity_unit       TEXT NOT NULL DEFAULT 'Bags',
        tax_rate            REAL NOT NULL DEFAULT 0.0,
        tax_amount          REAL NOT NULL DEFAULT 0.0,
        subtotal            REAL NOT NULL,
        source_price_timestamp TEXT,
        created_at          TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_mp_order_items_order ON marketplace_order_items(order_id);

    CREATE TABLE IF NOT EXISTS marketplace_order_status_history (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id            INTEGER NOT NULL REFERENCES marketplace_orders(id) ON DELETE CASCADE,
        status              TEXT NOT NULL,
        notes               TEXT,
        updated_by          INTEGER REFERENCES users(id),
        updated_by_name     TEXT,
        updated_by_role     TEXT,
        created_at          TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_order_status_hist ON marketplace_order_status_history(order_id, created_at ASC);
    """)

    # ---- Advisory alerts feedback schema additions (additive, idempotent) ----
    _al_existing = [r[1] for r in c.execute("PRAGMA table_info(advisory_alerts)").fetchall()]
    for _al_name, _al_ddl in [
        ("feedback_outcome", "TEXT"),
        ("feedback_notes", "TEXT"),
        ("feedback_at", "TEXT"),
    ]:
        if _al_name not in _al_existing:
            c.execute(f"ALTER TABLE advisory_alerts ADD COLUMN {_al_name} {_al_ddl}")

    # ===== COMMUNITY FARMER COMMUNICATION MODULE =====
    c.executescript("""
    CREATE TABLE IF NOT EXISTS community_conversations (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        farmer_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        assigned_officer_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
        subject             TEXT NOT NULL,
        category            TEXT NOT NULL DEFAULT 'Crop Health & Diseases',
        crop_name           TEXT,
        farming_location    TEXT,
        advisory_id         INTEGER REFERENCES personal_advisories(id) ON DELETE SET NULL,
        status              TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','in_progress','answered','waiting_for_farmer','resolved','closed','deleted')),
        priority            TEXT NOT NULL DEFAULT 'normal' CHECK (priority IN ('low','normal','high','urgent')),
        last_message_at     TEXT NOT NULL,
        farmer_unread       INTEGER NOT NULL DEFAULT 0,
        staff_unread        INTEGER NOT NULL DEFAULT 1,
        created_at          TEXT NOT NULL,
        updated_at          TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_comm_conv_farmer ON community_conversations(farmer_id, last_message_at DESC);
    CREATE INDEX IF NOT EXISTS idx_comm_conv_status ON community_conversations(status, last_message_at DESC);
    CREATE INDEX IF NOT EXISTS idx_comm_conv_officer ON community_conversations(assigned_officer_id, last_message_at DESC);

    CREATE TABLE IF NOT EXISTS community_messages (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id     INTEGER NOT NULL REFERENCES community_conversations(id) ON DELETE CASCADE,
        sender_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        sender_role         TEXT NOT NULL CHECK (sender_role IN ('farmer','officer','admin')),
        sender_name         TEXT NOT NULL,
        message_text        TEXT NOT NULL,
        image_path          TEXT,
        document_name       TEXT,
        created_at          TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_comm_msg_conv ON community_messages(conversation_id, created_at ASC);

    CREATE TABLE IF NOT EXISTS community_feedback (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id     INTEGER NOT NULL REFERENCES community_conversations(id) ON DELETE CASCADE,
        farmer_id           INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        officer_id          INTEGER REFERENCES users(id) ON DELETE SET NULL,
        rating              INTEGER NOT NULL CHECK (rating >= 1 AND rating <= 5),
        feedback_text       TEXT,
        created_at          TEXT NOT NULL,
        UNIQUE(conversation_id, farmer_id)
    );
    CREATE INDEX IF NOT EXISTS idx_comm_feedback_conv ON community_feedback(conversation_id);
    """)

    # ===== CROP MATCH EVALUATIONS (PERSISTENT ADVISORY RUNS) =====
    c.executescript("""
    CREATE TABLE IF NOT EXISTS crop_match_evaluations (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        farmer_id           INTEGER REFERENCES users(id) ON DELETE SET NULL,
        farmer_name         TEXT,
        location_name       TEXT NOT NULL,
        latitude            REAL,
        longitude           REAL,
        agro_climatic_zone  TEXT,
        soil_type           TEXT,
        water_supply        TEXT,
        season              TEXT,
        duration_preference TEXT,
        top_crops_summary   TEXT,
        results_json        TEXT NOT NULL DEFAULT '{}',
        status              TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','deleted')),
        created_at          TEXT NOT NULL,
        deleted_at          TEXT,
        deleted_by          INTEGER REFERENCES users(id),
        deleted_by_name     TEXT,
        deleted_by_role     TEXT,
        deletion_reason     TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_crop_match_eval_status ON crop_match_evaluations(status, created_at DESC);

    -- ===== DPDP ACT & PRIVACY REQUESTS =====
    CREATE TABLE IF NOT EXISTS privacy_requests (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        ticket_number   TEXT NOT NULL UNIQUE,
        user_id         INTEGER REFERENCES users(id) ON DELETE SET NULL,
        user_email      TEXT NOT NULL,
        user_name       TEXT,
        request_type    TEXT NOT NULL CHECK (request_type IN ('access_summary','correction','erasure','consent_withdrawal')),
        details         TEXT,
        status          TEXT NOT NULL DEFAULT 'received' CHECK (status IN ('received','in_review','completed','rejected')),
        resolution_notes TEXT,
        created_at      TEXT NOT NULL,
        resolved_at     TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_privacy_req_user ON privacy_requests(user_id, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_privacy_req_status ON privacy_requests(status, created_at DESC);

    -- ===== CONSUMER & PRIVACY GRIEVANCE TICKETS =====
    CREATE TABLE IF NOT EXISTS grievance_tickets (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        ticket_number   TEXT NOT NULL UNIQUE,
        user_id         INTEGER REFERENCES users(id) ON DELETE SET NULL,
        complainant_name TEXT NOT NULL,
        complainant_email TEXT NOT NULL,
        complainant_phone TEXT,
        category        TEXT NOT NULL CHECK (category IN ('privacy_dpdp','marketplace_order','refund_cancellation','content_moderation','advisory_accuracy','accessibility','other')),
        subject         TEXT NOT NULL,
        description     TEXT NOT NULL,
        status          TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','acknowledged','under_investigation','resolved','closed')),
        resolution_notes TEXT,
        acknowledged_at TEXT,
        created_at      TEXT NOT NULL,
        updated_at      TEXT
    );
    CREATE INDEX IF NOT EXISTS idx_grievance_status ON grievance_tickets(status, created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_grievance_email ON grievance_tickets(complainant_email);

    -- ===== CONSENT AUDIT LOG (DPDP ACT SECTION 6 COMPLIANCE) =====
    CREATE TABLE IF NOT EXISTS consent_audit_log (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id         INTEGER REFERENCES users(id) ON DELETE SET NULL,
        user_identifier TEXT,
        consent_type    TEXT NOT NULL,
        consent_version TEXT NOT NULL,
        action          TEXT NOT NULL CHECK (action IN ('granted','withdrawn','updated','rejected')),
        ip_address      TEXT,
        user_agent      TEXT,
        timestamp       TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_consent_audit_user ON consent_audit_log(user_id, timestamp DESC);
    CREATE INDEX IF NOT EXISTS idx_consent_audit_type ON consent_audit_log(consent_type, timestamp DESC);

    -- ===== PAYMENT GATEWAY WEBHOOK & AUDIT LOGS =====
    CREATE TABLE IF NOT EXISTS payment_webhook_logs (
        id                  INTEGER PRIMARY KEY AUTOINCREMENT,
        gateway             TEXT NOT NULL DEFAULT 'razorpay',
        event_id            TEXT UNIQUE,
        event_type          TEXT NOT NULL,
        order_number        TEXT,
        razorpay_order_id   TEXT,
        razorpay_payment_id TEXT,
        payload             TEXT,
        status              TEXT NOT NULL DEFAULT 'processed',
        error_message       TEXT,
        created_at          TEXT NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_webhook_event ON payment_webhook_logs(event_id);
    CREATE INDEX IF NOT EXISTS idx_webhook_order ON payment_webhook_logs(razorpay_order_id);
    """)

    # Marketplace orders columns migration check (idempotent ALTER TABLE)
    _order_cols = [
        ("razorpay_signature", "TEXT"),
        ("upi_qr_id", "TEXT"),
        ("upi_qr_url", "TEXT"),
        ("retry_count", "INTEGER DEFAULT 0"),
        ("cancelled_reason", "TEXT"),
        ("refund_id", "TEXT"),
        ("refund_amount", "REAL"),
        ("refund_status", "TEXT"),
        ("stock_deducted", "INTEGER DEFAULT 1"),
        ("cash_collected", "INTEGER DEFAULT 0"),
        ("cash_collected_at", "TEXT")
    ]
    try:
        _existing_order_cols = [r[1] for r in c.execute("PRAGMA table_info(marketplace_orders)").fetchall()]
        for _col_name, _col_type in _order_cols:
            if _col_name not in _existing_order_cols:
                c.execute(f"ALTER TABLE marketplace_orders ADD COLUMN {_col_name} {_col_type}")
    except Exception:
        pass

    # Universal soft-delete & audit columns check (idempotent ALTER TABLE)
    _audit_cols = [
        ("deleted_at", "TEXT"),
        ("deleted_by", "INTEGER REFERENCES users(id)"),
        ("deleted_by_name", "TEXT"),
        ("deleted_by_role", "TEXT"),
        ("deletion_reason", "TEXT")
    ]
    for _tbl in ["agri_info", "marketplace_listings", "disease_scans", "personal_advisories", "community_conversations", "advisory_alerts"]:
        try:
            _tbl_cols = [r[1] for r in c.execute(f"PRAGMA table_info({_tbl})").fetchall()]
            for _cname, _cddl in _audit_cols:
                if _cname not in _tbl_cols:
                    c.execute(f"ALTER TABLE {_tbl} ADD COLUMN {_cname} {_cddl}")
        except Exception:
            pass

    conn.commit()
    conn.close()


# ---------------- Audit trail ----------------
def write_audit(user, action, entity, entity_id=None, details=None):
    """Every authorized Officer/Admin change is recorded here."""
    conn = get_conn()
    conn.execute(
        "INSERT INTO audit_log (user_id,user_name,user_role,action,entity,entity_id,details,timestamp) VALUES (?,?,?,?,?,?,?,?)",
        (user["id"], user["name"], user["role"], action, entity, entity_id, details, now()))
    conn.commit()
    conn.close()


def verify_password(plain, hashed):
    if not hashed or not plain:
        return False
    if str(hashed).startswith("$2b$") or str(hashed).startswith("$2a$"):
        import bcrypt
        try:
            return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
        except Exception:
            return False
    return check_password_hash(hashed, plain)
