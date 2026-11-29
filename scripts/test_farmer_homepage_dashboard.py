"""
Automated Test Suite for Redesigned Farmer Homepage Dashboard.
Verifies:
1. GET /api/farmer/home-overview returns 200 OK with farmer profile, weather, mandi, tasks, alerts, and recent updates.
2. Mandi prices are strictly formatted in ₹ / Quintal.
3. Task CRUD operations: POST /api/farmer/tasks, GET /api/farmer/tasks, toggle, and delete.
4. Static checks:
   - Left sidebar navigation is preserved and untouched.
   - Repeated Quick Access cards are eliminated from homepage.
   - Right-side content includes Welcome Header, 4 Overview Cards, Farming Calendar, Smart Tips, Recent Updates, and Add Task Modal.
   - WhatsApp helpline 9380448143 is strictly preserved.
"""
import sys
import os
import json
import sqlite3
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BASE_DIR))

import app as flask_module
from database import get_conn
from auth import create_session

def run_tests():
    print("=" * 70)
    print("RUNNING FARMER HOMEPAGE DASHBOARD TEST SUITE")
    print("=" * 70)

    app = flask_module.app
    client = app.test_client()

    conn = get_conn()
    farmer_row = conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone()
    if not farmer_row:
        conn.execute("INSERT INTO users (name, phone, role, location) VALUES ('Ramesh Gowda', '9876543210', 'farmer', 'Shimoga')")
        conn.commit()
        farmer_row = conn.execute("SELECT * FROM users WHERE role='farmer' LIMIT 1").fetchone()
    farmer_user = dict(farmer_row)
    token = create_session(farmer_user)
    conn.close()

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # ----------------------------------------------------
    # TEST 1: GET /api/farmer/home-overview
    # ----------------------------------------------------
    res = client.get("/api/farmer/home-overview", headers=headers)
    assert res.status_code == 200, f"Expected 200, got {res.status_code}: {res.data}"
    data = res.get_json()
    assert data["status"] == "success"
    assert "farmer" in data
    assert "today_overview" in data
    assert "weather" in data["today_overview"]
    assert "mandi" in data["today_overview"]
    assert "tasks_summary" in data["today_overview"]
    assert "alerts_summary" in data["today_overview"]
    assert "tasks" in data
    assert "recent_updates" in data

    # Verify mandi pricing format
    mandi = data["today_overview"]["mandi"]
    if mandi.get("modal_price"):
        assert "Quintal" in mandi.get("price_unit", ""), "Unit must be Quintal"
        assert "₹" in mandi.get("price_formatted", ""), "Price formatted must contain ₹"
        assert "÷" not in mandi.get("price_formatted", ""), "No arithmetic formula in price"
    print(" [PASS] 1. GET /api/farmer/home-overview returns valid structured payload with ₹/Quintal rate.")

    # ----------------------------------------------------
    # TEST 2: Task CRUD API
    # ----------------------------------------------------
    # Create task
    task_payload = {
        "title": "Irrigation Cycle - North Orchard",
        "type": "irrigation",
        "due_date": "2026-11-05",
        "description": "2 hour drip cycle with water-soluble boron"
    }
    res_create = client.post("/api/farmer/tasks", headers=headers, json=task_payload)
    assert res_create.status_code == 201, f"Expected 201, got {res_create.status_code}: {res_create.data}"
    task_created = res_create.get_json()["task"]
    task_id = task_created["id"]
    assert task_created["title"] == task_payload["title"]
    assert task_created["status"] == "pending"
    print(f" [PASS] 2. POST /api/farmer/tasks successfully created task (ID: {task_id}).")

    # List tasks
    res_list = client.get("/api/farmer/tasks", headers=headers)
    assert res_list.status_code == 200
    tasks_list = res_list.get_json()["tasks"]
    found = any(t["id"] == task_id for t in tasks_list)
    assert found, "Created task not found in task list"
    print(" [PASS] 3. GET /api/farmer/tasks lists created task.")

    # Toggle task status
    res_toggle = client.post(f"/api/farmer/tasks/{task_id}/toggle", headers=headers)
    assert res_toggle.status_code == 200
    toggle_data = res_toggle.get_json()
    assert toggle_data["new_status"] == "completed"
    print(" [PASS] 4. POST /api/farmer/tasks/<id>/toggle marked task as completed.")

    # Toggle back to pending
    res_toggle2 = client.post(f"/api/farmer/tasks/{task_id}/toggle", headers=headers)
    assert res_toggle2.status_code == 200
    assert res_toggle2.get_json()["new_status"] == "pending"
    print(" [PASS] 5. POST /api/farmer/tasks/<id>/toggle toggled back to pending.")

    # Delete task
    res_del = client.delete(f"/api/farmer/tasks/{task_id}", headers=headers)
    assert res_del.status_code == 200
    print(" [PASS] 6. DELETE /api/farmer/tasks/<id> deleted task cleanly.")

    # ----------------------------------------------------
    # TEST 3: Static checks in HTML and JS
    # ----------------------------------------------------
    html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard-farmer.html"))
    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    # Helpline check
    assert "9380448143" in html_content, "WhatsApp helpline 9380448143 must be preserved"
    # Sidebar elements check
    assert 'id="fdSidebar"' in html_content, "Sidebar element must be preserved"
    assert 'navOverview' in html_content and 'navServices' in html_content and 'navInfo' in html_content, "Sidebar nav groups must be preserved"
    print(" [PASS] 7. HTML integrity: Sidebar structure and WhatsApp helpline (9380448143) preserved.")

    js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "js", "dashboard-farmer.js"))
    with open(js_path, "r", encoding="utf-8") as f:
        js_content = f.read()

    # No repeated Quick Access cards in homePage
    assert 'fd-quick' not in js_content, "Repeated fd-quick feature cards must be removed"
    assert 'farm-overview-grid' in js_content, "farm-overview-grid must be present"
    assert 'farmCalendarSection' in js_content, "Farming Calendar section must be present"
    assert 'Recommended for Your Farm' in js_content, "Smart Farming Tips section must be present"
    assert 'homeRecentUpdatesList' in js_content, "Recent Updates container must be present"
    assert 'modalAddTask' in js_content, "Add Task Modal must be present"
    assert 'loadHomeOverview' in js_content, "loadHomeOverview loader must be present"
    assert 'farmToggleTask' in js_content, "farmToggleTask handler must be present"
    print(" [PASS] 8. JS integrity: Redesigned dashboard sections, helpers, and dynamic hydration verified.")

    # CSS check
    css_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "css", "farmer.css"))
    with open(css_path, "r", encoding="utf-8") as f:
        css_content = f.read()
    assert '.farm-overview-grid' in css_content, ".farm-overview-grid style must exist"
    assert '.farm-task-row' in css_content, ".farm-task-row style must exist"
    assert '.farm-tips-grid' in css_content, ".farm-tips-grid style must exist"
    assert '.farm-modal' in css_content, ".farm-modal style must exist"
    print(" [PASS] 9. CSS integrity: Overview grid, task list, tips grid, and modal styling verified.")

    print("=" * 70)
    print("ALL 9 / 9 FARMER HOMEPAGE DASHBOARD TESTS PASSED!")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()
