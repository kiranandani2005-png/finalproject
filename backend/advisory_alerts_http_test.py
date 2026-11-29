"""End-to-end HTTP test for the alert engine (needs a running server).

Verifies the persistent advisory_alerts records are reachable by each role,
that the farmer can acknowledge, that dedup holds across repeated reads, and
that role/cross-farmer boundaries hold.

Run: python advisory_alerts_http_test.py
"""
import random
import sys

import requests

base = "http://localhost:5000"
FAILS = []


def check(label, condition, extra=""):
    if condition:
        print("PASS " + label, flush=True)
    else:
        FAILS.append(label)
        print("FAIL " + label + ((" | " + str(extra)) if extra else ""), flush=True)


def login(role, email, password):
    r = requests.post(base + "/api/login", json={"role": role, "email": email, "password": password},
                      timeout=20)
    return r.json().get("token")


email = "alert" + str(random.randint(100000, 999999)) + "@x.com"
requests.post(base + "/api/register", json={"role": "farmer", "name": "Alert E2E", "phone": "9876501111",
                                            "email": email, "password": "pass123",
                                            "location": "Handigund, Belagavi"}, timeout=20)
ft = login("farmer", email, "pass123")
ot = login("officer", "officer@agri.gov.in", "officer123")
at = login("admin", "admin@smartagri.com", "admin123")
check("tokens obtained", bool(ft and ot and at), (bool(ft), bool(ot), bool(at)))
if not ft:
    sys.exit(1)

fh = {"Authorization": "Bearer " + ft}
oh = {"Authorization": "Bearer " + ot}
ah = {"Authorization": "Bearer " + at}

loc = requests.get(base + "/api/farmer/advisory-location/search", params={"q": "Handigund"},
                   headers=fh, timeout=25).json().get("results", [])
coords = loc[0] if loc else {}
start = "2026-08-01"

created = []
for crop in ("Paddy", "Tomato", "Sugarcane"):
    r = requests.post(base + "/api/farmer/advisories", headers=fh, timeout=60, json={
        "crop_name": crop, "advisory_type": "growing_crop", "crop_start_date": start,
        "location_name": coords.get("name", "Handigund"),
        "location_detail": coords.get("location_detail", ""),
        "soil_type": "Black Soil (Regur)", "water_supply": "Borewell",
        "latitude": coords.get("latitude"), "longitude": coords.get("longitude"),
        "notes": "Alert lifecycle verification",
    })
    aid = (r.json().get("advisory") or {}).get("id")
    if aid:
        created.append(aid)
    check("created growing advisory for " + crop, r.status_code == 201 and bool(aid), r.status_code)
check("at least one advisory created", bool(created), created)

# --- Alerts are reachable by the farmer ---------------------------------------
r = requests.get(base + "/api/farmer/advisory-alerts", headers=fh, timeout=30)
farmer_alerts = r.json().get("alerts", []) if r.ok else []
check("farmer alert list returns 200", r.ok, r.status_code)
check("farmer actually has alerts to see", len(farmer_alerts) > 0, len(farmer_alerts))
check("farmer alert list is well formed",
      bool(farmer_alerts) and all(a.get("dedup_key") and a.get("severity") and a.get("status")
                                  for a in farmer_alerts), farmer_alerts[:1])
check("alerts carry traceability evidence",
      all(isinstance(a.get("source_evidence"), dict) for a in farmer_alerts),
      [a.get("source_evidence") for a in farmer_alerts[:1]])
check("alerts have a valid lifecycle status",
      all(a["status"] in ("generated", "displayed", "acknowledged", "resolved") for a in farmer_alerts),
      sorted({a["status"] for a in farmer_alerts}))

# --- Officer and admin can see them ------------------------------------------
r = requests.get(base + "/api/officer/advisory-alerts", headers=oh, timeout=30)
o_alerts = r.json().get("alerts", []) if r.ok else []
check("officer alert list returns 200", r.ok, r.status_code)
check("officer sees the active alerts", len(o_alerts) >= len(farmer_alerts),
      (len(o_alerts), len(farmer_alerts)))
check("officer alert rows identify the farmer",
      all("farmer_name" in a for a in o_alerts), o_alerts[:1])

r = requests.get(base + "/api/admin/advisory-alerts", headers=ah, timeout=30)
a_payload = r.json() if r.ok else {}
check("admin alert list returns 200", r.ok, r.status_code)
check("admin sees status counts", isinstance(a_payload.get("status_counts"), dict),
      a_payload.get("status_counts"))

# --- Role boundaries -----------------------------------------------------------
check("farmer blocked from officer alerts",
      requests.get(base + "/api/officer/advisory-alerts", headers=fh, timeout=20).status_code == 403)
check("officer blocked from admin alerts",
      requests.get(base + "/api/admin/advisory-alerts", headers=oh, timeout=20).status_code == 403)
check("farmer blocked from admin alerts",
      requests.get(base + "/api/admin/advisory-alerts", headers=fh, timeout=20).status_code == 403)
probe = farmer_alerts[0]["id"] if farmer_alerts else 1
check("officer cannot acknowledge a farmer alert",
      requests.post(base + "/api/farmer/advisory-alerts/%d/acknowledge" % probe,
                    headers=oh, timeout=20).status_code == 403)

# --- Per-advisory endpoint, dedup, acknowledgement, isolation ----------------
if created:
    aid = created[0]
    first = requests.get(base + "/api/farmer/advisories/%d/alerts" % aid, headers=fh, timeout=30).json()
    n1 = len(first.get("alerts", []))
    for _ in range(3):
        requests.get(base + "/api/farmer/advisory-board", headers=fh, timeout=40)
        requests.get(base + "/api/farmer/advisories/%d/alerts" % aid, headers=fh, timeout=30)
    again = requests.get(base + "/api/farmer/advisories/%d/alerts" % aid, headers=fh, timeout=30).json()
    n2 = len(again.get("alerts", []))
    check("repeated reads do not duplicate alerts", n1 == n2, (n1, n2))
    keys = [a["dedup_key"] for a in again.get("alerts", [])]
    check("dedup keys are unique within an advisory", len(keys) == len(set(keys)), keys)

    target = next((a for a in again.get("alerts", []) if a["status"] != "acknowledged"), None)
    if target:
        r = requests.post(base + "/api/farmer/advisory-alerts/%d/acknowledge" % target["id"],
                          headers=fh, timeout=25)
        check("farmer acknowledge returns 200", r.ok, r.status_code)
        after = requests.get(base + "/api/farmer/advisories/%d/alerts" % aid, headers=fh, timeout=30).json()
        match = next((a for a in after.get("alerts", []) if a["id"] == target["id"]), None)
        check("acknowledged status is persisted", bool(match) and match["status"] == "acknowledged",
              match["status"] if match else None)
        check("acknowledged_at is recorded", bool(match and match.get("acknowledged_at")),
              match.get("acknowledged_at") if match else None)
    else:
        check("an alert was available to acknowledge", False, "no active alert")

email2 = "alert2" + str(random.randint(100000, 999999)) + "@x.com"
requests.post(base + "/api/register", json={"role": "farmer", "name": "Other Farmer", "phone": "9876502222",
                                            "email": email2, "password": "pass123",
                                            "location": "Handigund, Belagavi"}, timeout=20)
ft2 = login("farmer", email2, "pass123")
if ft2:
    fh2 = {"Authorization": "Bearer " + ft2}
    other = requests.get(base + "/api/farmer/advisory-alerts", headers=fh2, timeout=30).json().get("alerts", [])
    check("a new farmer sees no other farmer's alerts", other == [], other[:1])
    if created:
        blocked = requests.get(base + "/api/farmer/advisories/%d/alerts" % created[0], headers=fh2, timeout=20)
        check("a farmer cannot read another farmer's advisory alerts", blocked.status_code == 404,
              blocked.status_code)

print()
if FAILS:
    print("RESULT: %d CHECK(S) FAILED" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("RESULT: ALL ALERT HTTP CHECKS PASSED")
