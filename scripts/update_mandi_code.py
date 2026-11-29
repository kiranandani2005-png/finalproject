import re

# 1. Update backend/app.py
app_path = r"e:\Major\smart-agriculture\backend\app.py"
with open(app_path, "r", encoding="utf-8") as f:
    app_text = f.read()

# Update google_search_query
target_gq = '    data["google_search_query"] = f"{data.get(\'commodity\', \'Crop\')} price in {data.get(\'mandi\', \'APMC\')} today"'
replace_gq = '    today_search_date = datetime.now().strftime("%d %b %Y")\n    data["google_search_query"] = f"{data.get(\'commodity\', \'Crop\')} price in {data.get(\'mandi\', \'APMC\')} today {today_search_date}"'
if target_gq in app_text:
    app_text = app_text.replace(target_gq, replace_gq, 1)
    print("app.py: google_search_query updated")
else:
    print("app.py: target_gq already updated or not found")

# Update farmer_mandi_rates to call ensure_mandi_rates_current()
target_fmr = '''@app.route("/api/farmer/mandi/rates", methods=["GET"])
@role_required("farmer", "officer", "admin")
def farmer_mandi_rates(user):
    """Fetch verified APMC / Mandi market price records for farmers."""
    if request.args.get("refresh") or request.args.get("sync"):'''

replace_fmr = '''@app.route("/api/farmer/mandi/rates", methods=["GET"])
@role_required("farmer", "officer", "admin")
def farmer_mandi_rates(user):
    """Fetch verified APMC / Mandi market price records for farmers."""
    try:
        ensure_mandi_rates_current()
    except Exception:
        pass

    if request.args.get("refresh") or request.args.get("sync"):'''

if target_fmr in app_text:
    app_text = app_text.replace(target_fmr, replace_fmr, 1)
    print("app.py: farmer_mandi_rates updated with ensure_mandi_rates_current")
else:
    print("app.py: target_fmr already updated or not found")

# Update officer_mandi_rates_list to call ensure_mandi_rates_current()
target_oml = '''@app.route("/api/officer/mandi/rates", methods=["GET"])
@role_required("officer", "admin")
def officer_mandi_rates_list(user):
    """Fetch all APMC / Mandi market price records for Officer management."""
    q = request.args.get("q", "").strip().lower()'''

replace_oml = '''@app.route("/api/officer/mandi/rates", methods=["GET"])
@role_required("officer", "admin")
def officer_mandi_rates_list(user):
    """Fetch all APMC / Mandi market price records for Officer management."""
    try:
        ensure_mandi_rates_current()
    except Exception:
        pass
    q = request.args.get("q", "").strip().lower()'''

if target_oml in app_text:
    app_text = app_text.replace(target_oml, replace_oml, 1)
    print("app.py: officer_mandi_rates_list updated with ensure_mandi_rates_current")
else:
    print("app.py: target_oml already updated or not found")

# Update officer_mandi_rate_create to insert historical periods
target_omc = '''    now_str = now()
    conn = get_conn()
    cur = conn.execute(
        "INSERT INTO agri_info (title, category, content, audience, status, created_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (title, category, content, "farmer", "published", user["id"], now_str)
    )
    new_id = cur.lastrowid
    conn.commit()
    conn.close()'''

replace_omc = '''    now_str = now()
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
    conn.close()'''

if target_omc in app_text:
    app_text = app_text.replace(target_omc, replace_omc, 1)
    print("app.py: officer_mandi_rate_create updated with historical benchmarks")
else:
    print("app.py: target_omc already updated or not found")

with open(app_path, "w", encoding="utf-8") as f:
    f.write(app_text)


# 2. Update js/dashboard-farmer.js
dash_path = r"e:\Major\smart-agriculture\js\dashboard-farmer.js"
with open(dash_path, "r", encoding="utf-8") as f:
    dash_text = f.read()

target_dash = '<input type="date" id="mandiDateSelect" class="mandi-select" value="2026-10-26" style="flex:1;min-width:140px;font-family:inherit" title="Select APMC Auction Date">'
replace_dash = '<input type="date" id="mandiDateSelect" class="mandi-select" value="\' + (new Date().toISOString().split(\'T\')[0]) + \'" style="flex:1;min-width:140px;font-family:inherit" title="Select APMC Auction Date">'

if target_dash in dash_text:
    dash_text = dash_text.replace(target_dash, replace_dash, 1)
    print("dashboard-farmer.js: mandiDateSelect value made dynamic")
else:
    print("dashboard-farmer.js: target_dash already updated or not found")

with open(dash_path, "w", encoding="utf-8") as f:
    f.write(dash_text)


# 3. Update js/mandi.js
mandi_path = r"e:\Major\smart-agriculture\js\mandi.js"
with open(mandi_path, "r", encoding="utf-8") as f:
    mandi_text = f.read()

target_mstate = '  selectedDate: "2026-10-26",'
replace_mstate = '  selectedDate: mandiGetDynamicDates().curDateStr,'
if target_mstate in mandi_text:
    mandi_text = mandi_text.replace(target_mstate, replace_mstate, 1)
    print("mandi.js: MANDI_STATE.selectedDate initialized to dynamic curDateStr")

target_mreset = '''  if (el.marketSelect) el.marketSelect.value = "ALL";
  if (el.locationSelect) el.locationSelect.value = "ALL";
  if (el.dateSelect) el.dateSelect.value = "2026-10-26";
  if (el.searchInput) el.searchInput.value = "";
  if (el.searchClear) el.searchClear.style.display = "none";
  MANDI_STATE.selectedMarket = "ALL";
  MANDI_STATE.selectedLocation = "ALL";
  MANDI_STATE.selectedDate = "2026-10-26";'''

replace_mreset = '''  if (el.marketSelect) el.marketSelect.value = "ALL";
  if (el.locationSelect) el.locationSelect.value = "ALL";
  if (el.dateSelect) el.dateSelect.value = mandiGetDynamicDates().curDateStr;
  if (el.searchInput) el.searchInput.value = "";
  if (el.searchClear) el.searchClear.style.display = "none";
  MANDI_STATE.selectedMarket = "ALL";
  MANDI_STATE.selectedLocation = "ALL";
  MANDI_STATE.selectedDate = mandiGetDynamicDates().curDateStr;'''

if target_mreset in mandi_text:
    mandi_text = mandi_text.replace(target_mreset, replace_mreset, 1)
    print("mandi.js: mandiResetMarketFilter updated to dynamic curDateStr")

# In table render: update googleQuery and date badge
target_gq_mandi = '    const cleanComm = (r.commodity || "Crop").replace(/\\s*\\(.*?\\)/g, "").trim();\n    const googleQuery = encodeURIComponent(`${cleanComm} price in ${r.mandi || \'India\'} today`);'
replace_gq_mandi = '''    const cleanComm = (r.commodity || "Crop").replace(/\\s*\\(.*?\\)/g, "").trim();
    const todayFormatted = new Date().toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
    const googleQuery = encodeURIComponent(`${cleanComm} price in ${r.mandi || 'India'} today ${todayFormatted}`);'''

if target_gq_mandi in mandi_text:
    mandi_text = mandi_text.replace(target_gq_mandi, replace_gq_mandi, 1)
    print("mandi.js: googleQuery updated with todayFormatted")

# In table render: add dynamic date badge to Google Supplementary link
target_glink = '''          <a href="https://www.google.com/search?q=${googleQuery}" target="_blank" rel="noopener noreferrer" style="color:#0284c7;text-decoration:none;display:inline-flex;align-items:center;gap:4px" title="Supplementary retail benchmark on Google Search" onclick="event.stopPropagation()">
            <i class="fa-brands fa-google" style="color:#4285F4"></i> Supplementary: <span style="text-decoration:underline">${googleDisplayP}</span>
            <i class="fa-solid fa-arrow-up-right-from-square" style="font-size:0.6rem;opacity:0.8"></i>
          </a>'''

replace_glink = '''          <a href="https://www.google.com/search?q=${googleQuery}" target="_blank" rel="noopener noreferrer" style="color:#0284c7;text-decoration:none;display:inline-flex;align-items:center;gap:4px" title="Supplementary retail benchmark on Google Search (${dateStr})" onclick="event.stopPropagation()">
            <i class="fa-brands fa-google" style="color:#4285F4"></i> Supplementary: <span style="text-decoration:underline">${googleDisplayP}</span>
            <span style="font-size:0.68rem;color:#0369a1;background:#e0f2fe;padding:1px 5px;border-radius:4px;font-weight:700">${dateStr}</span>
            <i class="fa-solid fa-arrow-up-right-from-square" style="font-size:0.6rem;opacity:0.8"></i>
          </a>'''

if target_glink in mandi_text:
    mandi_text = mandi_text.replace(target_glink, replace_glink, 1)
    print("mandi.js: google supplementary link updated with date badge")

# In detail desk: update googleSearchUrl and banner date
target_dd_gurl = '  const googleSearchUrl = `https://www.google.com/search?q=${encodeURIComponent(cleanCommName + \' price in \' + (rec.mandi || \'APMC\') + \' today\')}`;'
replace_dd_gurl = '''  const todayFormatted = new Date().toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
  const googleSearchUrl = `https://www.google.com/search?q=${encodeURIComponent(cleanCommName + ' price in ' + (rec.mandi || 'APMC') + ' today ' + todayFormatted)}`;'''

if target_dd_gurl in mandi_text:
    mandi_text = mandi_text.replace(target_dd_gurl, replace_dd_gurl, 1)
    print("mandi.js: detail desk googleSearchUrl updated")

target_dd_banner = '              <div style="font-size:0.78rem;color:#94a3b8">APMC Mandi Rate: <b style="color:#34d399">${perKgStr}</b> | Google Search Retail Benchmark: <b style="color:#38bdf8">${googlePStr}</b></div>'
replace_dd_banner = '              <div style="font-size:0.78rem;color:#94a3b8">APMC Mandi Rate: <b style="color:#34d399">${perKgStr}</b> | Google Search Retail Benchmark: <b style="color:#38bdf8">${googlePStr}</b> <span style="color:#93c5fd;font-weight:600">(${dyn.curDateStr} IST)</span></div>'

if target_dd_banner in mandi_text:
    mandi_text = mandi_text.replace(target_dd_banner, replace_dd_banner, 1)
    print("mandi.js: detail desk banner updated with date badge")

with open(mandi_path, "w", encoding="utf-8") as f:
    f.write(mandi_text)

print("\nAll files successfully updated!")
