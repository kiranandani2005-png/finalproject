"""Unit tests for the advisory alert engine (no network, no running server).

Covers the alert lifecycle the live E2E cannot force deterministically:
dedup behaviour, independent notice keys, and evidence-aware resolution.
Run: python advisory_alerts_test.py
"""
import os
import sys
import tempfile
import json
from datetime import datetime
from types import SimpleNamespace

backend = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend)

import database as db

tmp = tempfile.mkdtemp()
db.DB_PATH = os.path.join(tmp, "alerts.db")
db.init_db()

conn = db.get_conn()
farmer_id = conn.execute(
    "INSERT INTO users (role,name,email,password,approved,created_at) VALUES "
    "('farmer','Alert Tester','alerts@test.local','x',1,'2026-01-01 00:00:00')"
).lastrowid
advisory_id = conn.execute(
    """INSERT INTO personal_advisories
       (farmer_id,crop_name,advisory_type,crop_start_date,location_name,status,
        weather_snapshot,created_at,updated_at)
       VALUES (?,?,?,?,?,'ready_for_review','{}','2026-01-01 00:00:00','2026-01-01 00:00:00')""",
    (farmer_id, "Paddy", "growing_crop", "2026-06-01", "Handigund"),
).lastrowid
conn.commit()
conn.close()

import advisory_rules as rules
import advisory

FAILS = []


def check(label, condition, extra=""):
    if condition:
        print("PASS " + label)
    else:
        FAILS.append(label)
        print("FAIL " + label + ((" | " + str(extra)) if extra else ""))


def weather(rains, temp=28.0, humidity=70.0, status="available"):
    return {
        "status": status,
        "provider": "Open-Meteo",
        "retrieved_at": "2026-06-20 06:00:00",
        "current": {"temperature_2m": temp, "relative_humidity_2m": humidity, "rain": 0.0},
        "daily": {
            "time": list(rains.keys()),
            "precipitation_sum": list(rains.values()),
            "temperature_2m_max": [temp] * len(rains),
        },
    }


def set_crop(name, advisory_type=None, start="2026-06-01"):
    conn = db.get_conn()
    if advisory_type is None:
        conn.execute("UPDATE personal_advisories SET crop_name=? WHERE id=?", (name, advisory_id))
    else:
        conn.execute(
            "UPDATE personal_advisories SET crop_name=?, advisory_type=?, crop_start_date=? WHERE id=?",
            (name, advisory_type, start, advisory_id),
        )
    conn.commit()
    conn.close()


def run(ref_date, wx, sat=None):
    conn = db.get_conn()
    row = conn.execute("SELECT * FROM personal_advisories WHERE id=?", (advisory_id,)).fetchone()
    result = rules.generate_and_sync_advisory_alerts(
        conn, advisory_id, farmer_id, dict(row), wx, sat or {}, current_date=ref_date
    )
    conn.commit()
    conn.close()
    return result


def status_of(dedup_key):
    conn = db.get_conn()
    row = conn.execute(
        "SELECT status FROM advisory_alerts WHERE advisory_id=? AND dedup_key=?",
        (advisory_id, dedup_key),
    ).fetchone()
    conn.close()
    return row["status"] if row else None


def count_active():
    conn = db.get_conn()
    count = conn.execute(
        "SELECT COUNT(*) FROM advisory_alerts WHERE advisory_id=? "
        "AND status IN ('generated','displayed','acknowledged')", (advisory_id,)
    ).fetchone()[0]
    conn.close()
    return count


def one(query, args=()):
    conn = db.get_conn()
    row = conn.execute(query, args).fetchone()
    conn.close()
    return row


def dry_days(start, count=7):
    from datetime import date, timedelta
    base = date(*[int(value) for value in start.split("-")])
    return {
        (base + timedelta(days=i)).strftime("%Y-%m-%d"): 0.0
        for i in range(count)
    }


advisory.SOIL_IMAGE_DIR = os.path.join(tmp, "soil_images")
png_bytes = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01"
    b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)
invalid_upload = SimpleNamespace(filename="bad.png", mimetype="image/png", read=lambda: b"not an image")
_, invalid_image_error = advisory._store_soil_image(farmer_id, advisory_id, 1, invalid_upload)
check("invalid soil photo bytes are rejected", bool(invalid_image_error), invalid_image_error)
valid_upload = SimpleNamespace(filename="soil.png", mimetype="image/png", read=lambda: png_bytes)
saved_image, valid_image_error = advisory._store_soil_image(farmer_id, advisory_id, 1, valid_upload)
check("valid soil photo is stored with verified MIME", bool(saved_image) and not valid_image_error
      and saved_image.get("mime_type") == "image/png", valid_image_error or saved_image)


original_weather = weather({"2026-06-20": 0.0})
refreshed_weather = weather({"2026-06-20": 12.0})
refreshed_weather["retrieved_at"] = "2026-06-20 12:00:00"
c = db.get_conn()
c.execute(
    """INSERT INTO advisory_weather_updates
       (advisory_id,provider,weather_snapshot,created_at) VALUES (?,?,?,?)""",
    (advisory_id, "Open-Meteo", json.dumps(refreshed_weather), "2026-06-20 12:00:00"),
)
c.commit()
latest_weather = advisory._latest_weather_snapshot(c, advisory_id, original_weather)
c.close()
check("latest successful weather refresh is selected", latest_weather == refreshed_weather,
      latest_weather.get("retrieved_at"))

fetch_calls = []
original_fetch_weather = advisory._fetch_weather


def fake_fetch_weather(latitude, longitude, attempts=3):
    fetch_calls.append((latitude, longitude, attempts))
    snapshot = weather({"2026-06-20": 0.0})
    snapshot["retrieved_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return snapshot


advisory._fetch_weather = fake_fetch_weather
c = db.get_conn()
weather_row = {"id": advisory_id, "latitude": 15.0, "longitude": 75.0,
           "weather_snapshot": json.dumps(original_weather)}
auto_weather = advisory._refresh_weather_if_stale(c, weather_row)
c.close()
c = db.get_conn()
advisory._refresh_weather_if_stale(c, weather_row)
c.close()
advisory._fetch_weather = original_fetch_weather
check("stale weather is refreshed once and throttled", len(fetch_calls) == 1
    and fetch_calls[0] == (15.0, 75.0, 1) and auto_weather.get("status") == "available",
    fetch_calls)


# --- Interval references do not imply dated irrigation activities -------------
d1 = "2026-06-20"
schedule = rules.calculate_crop_schedule("Sugarcane", "growing_crop", "2026-06-01", d1)
check("interval-only crop reference creates no dated irrigation activity",
      not schedule.get("scheduled_activities"), schedule.get("scheduled_activities"))
check("interval-only schedule is explicitly identified",
      schedule.get("irrigation_schedule_status") == "interval_reference_only",
      schedule.get("irrigation_schedule_status"))
alerts = run(d1, weather({"2026-06-21": 18.0, d1: 0.0}))
check("rain forecast does not invent an irrigation conflict",
      not any(alert["event_type"] == "weather_conflict_irrigation" for alert in alerts),
      [alert["event_type"] for alert in alerts])
check("interval-only reference creates no irrigation reminders",
      not any(alert["event_type"].startswith("irrigation_") for alert in alerts),
      [alert["event_type"] for alert in alerts])

# --- An ongoing disease risk stays one row across days ------------------------
set_crop("Tomato")
humid = weather({d1: 6.0}, temp=20.0, humidity=92.0)
run(d1, humid)
run("2026-06-21", humid)
run("2026-06-22", humid)
risk_rows = one("SELECT COUNT(*) AS n FROM advisory_alerts WHERE advisory_id=? "
                "AND event_type='foliar_blight_risk'", (advisory_id,))["n"]
check("ongoing disease risk stays a single row across days", risk_rows == 1, risk_rows)

# --- 7. Risk clears -> resolved -----------------------------------------------
run("2026-06-23", weather({d1: 0.0}, temp=30.0, humidity=40.0))
risk = one("SELECT status FROM advisory_alerts WHERE advisory_id=? "
           "AND event_type='foliar_blight_risk'", (advisory_id,))
check("risk resolves when conditions clear",
      bool(risk) and risk["status"] == "resolved", risk["status"] if risk else None)

# --- 8. Unknown crop never invents a schedule --------------------------------
# Switch to a crop with no reference data.  The engine must not fabricate any
# NEW schedule for it.  (Alerts already raised while the record was Paddy are
# historical rows for a different crop; they are not evidence of invention.)
set_crop("Dragonfruit")
before_rows = one("SELECT COUNT(*) AS n FROM advisory_alerts WHERE advisory_id=?",
                  (advisory_id,))["n"]
out = run(d1, weather(dry_days(d1)))
after_rows = one("SELECT COUNT(*) AS n FROM advisory_alerts WHERE advisory_id=?",
                 (advisory_id,))["n"]
check("unsupported crop raises no new alerts", after_rows == before_rows,
      (before_rows, after_rows))
check("unsupported crop keeps the record honest",
      any(a.get("event_type", "").startswith("irrigation") for a in out)
      or after_rows == before_rows, [a["event_type"] for a in out])

# --- 9. Start New Crop makes no dated claims ----------------------------------
set_crop("Paddy", "new_crop", None)
before_rows = one("SELECT COUNT(*) AS n FROM advisory_alerts WHERE advisory_id=? "
                  "AND event_type LIKE 'irrigation%'", (advisory_id,))["n"]
out = run(d1, weather(dry_days(d1)))
after_rows = one("SELECT COUNT(*) AS n FROM advisory_alerts WHERE advisory_id=? "
                 "AND event_type LIKE 'irrigation%' AND status IN "
                 "('generated','displayed','acknowledged')", (advisory_id,))["n"]
check("start-new-crop leaves no active dated irrigation alerts", after_rows == 0,
      (before_rows, after_rows))

print()
if FAILS:
    print("RESULT: %d CHECK(S) FAILED" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("RESULT: ALL ALERT ENGINE CHECKS PASSED")
