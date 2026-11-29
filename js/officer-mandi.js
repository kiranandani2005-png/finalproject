/* ============================================================
   SMART AGRICULTURE - OFFICER MARKET PRICE MANAGEMENT MODULE
   ================================================------------
   - Dedicated Officer-Only Market Price Management Interface
   - Multi-field Add Market Price Section with Dynamic Seasonal Support
   - Live Dynamic Search across central database records
   - Permanent Delete Section connected directly to smart_agri.db
   - Automatic sync with read-only Farmer Interface (Newest records first)
   ============================================================ */

const OFFICER_MANDI_STATE = {
  records: [],
  filteredRecords: [],
  searchQuery: "",
  isFetching: false
};

function officerMandiPage(f) {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  const hours = String(now.getHours()).padStart(2, '0');
  const minutes = String(now.getMinutes()).padStart(2, '0');
  const defaultDateTimeStr = `${year}-${month}-${day} ${hours}:${minutes}`;

  return `
    <div class="officer-mandi-wrap">
      
      <!-- Top Hero Banner -->
      <div class="schemes-hero-card" style="background: linear-gradient(135deg, #064e3b 0%, #047857 50%, #0d9488 100%); margin-bottom: 20px;">
        <span class="schemes-hero-badge" style="background: rgba(255,255,255,0.18); color: #ffffff;">
          <span class="pulse-green"></span> 🔒 Authorized Officer Access Portal
        </span>
        <h1 class="schemes-hero-title" style="color: #ffffff;">
          <i class="fa-solid fa-chart-line"></i> APMC / Mandi Market Price Management
        </h1>
        <p class="schemes-hero-desc" style="color: #e2e8f0;">
          Add, monitor, search, and manage verified APMC market prices. All changes are saved to the central database and reflected immediately to farmers.
        </p>
      </div>

      <!-- Quick Stats Summary -->
      <div class="mandi-grid-4" style="display:grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap:16px; margin-bottom:24px;">
        <div class="fd-panel" style="padding:16px; border-left:4px solid #059669;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">Central Records</small>
          <h3 id="officerStatTotal" style="margin:4px 0 0 0; font-size:1.5rem; color:#0f172a;">—</h3>
        </div>
        <div class="fd-panel" style="padding:16px; border-left:4px solid #0284c7;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">APMC Markets</small>
          <h3 id="officerStatMarkets" style="margin:4px 0 0 0; font-size:1.5rem; color:#0f172a;">—</h3>
        </div>
        <div class="fd-panel" style="padding:16px; border-left:4px solid #7c3aed;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">Commodities</small>
          <h3 id="officerStatCommodities" style="margin:4px 0 0 0; font-size:1.5rem; color:#0f172a;">—</h3>
        </div>
        <div class="fd-panel" style="padding:16px; border-left:4px solid #d97706;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">Database Sync</small>
          <h3 style="margin:4px 0 0 0; font-size:0.95rem; color:#059669; font-weight:800;">
            <i class="fa-solid fa-circle-check"></i> LIVE ACTIVE
          </h3>
        </div>
      </div>

      <!-- SECTION 1: ADD MARKET PRICE RECORD -->
      <div class="fd-panel" style="margin-bottom: 28px; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 16px; padding: 24px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom: 20px; border-bottom: 2px solid #f1f5f9; padding-bottom: 12px;">
          <h3 style="margin:0; font-size:1.15rem; font-weight:800; color:#0f172a; display:flex; align-items:center; gap:10px;">
            <i class="fa-solid fa-circle-plus" style="color:#059669; font-size:1.3rem;"></i> Add New Market Price Information
          </h3>
          <span class="fd-chip green" style="font-weight:700;"><i class="fa-solid fa-database"></i> Direct DB Write</span>
        </div>

        <form id="officerAddMandiForm" onsubmit="officerAddMandiRate(event)">
          <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; margin-bottom: 20px;">
            
            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Crop / Commodity Name *
              </label>
              <input type="text" id="omCommodity" required placeholder="e.g. Wheat, Tomato, Paddy, Cotton, Maize..." class="dz-input" autocomplete="off" list="omCommodityList" style="width:100%;">
              <datalist id="omCommodityList">
                <option value="Wheat"></option>
                <option value="Paddy / Rice"></option>
                <option value="Tomato"></option>
                <option value="Potato"></option>
                <option value="Cotton"></option>
                <option value="Maize (Corn)"></option>
                <option value="Groundnut"></option>
                <option value="Chili / Pepper"></option>
                <option value="Onion"></option>
                <option value="Mango"></option>
                <option value="Sugarcane"></option>
              </datalist>
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                APMC Market Location *
              </label>
              <input type="text" id="omMandi" required placeholder="e.g. Kolar APMC Yard, Rajkot APMC Yard, Bangalore..." class="dz-input" autocomplete="off" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                District &amp; State
              </label>
              <input type="text" id="omDistrictState" placeholder="e.g. Kolar, Karnataka" value="Karnataka" class="dz-input" autocomplete="off" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Variety &amp; Grade
              </label>
              <input type="text" id="omVariety" placeholder="e.g. Hybrid Grade-A, Lokwan, Super Fine..." value="Standard Grade-A" class="dz-input" autocomplete="off" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Modal Price (Current Price in ₹) *
              </label>
              <input type="number" id="omModalPrice" step="0.01" required placeholder="e.g. 2450.00" class="dz-input" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Minimum Price (Min ₹)
              </label>
              <input type="number" id="omMinPrice" step="0.01" placeholder="Auto-calculated if blank" class="dz-input" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Maximum Price (Max ₹)
              </label>
              <input type="number" id="omMaxPrice" step="0.01" placeholder="Auto-calculated if blank" class="dz-input" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Trading Unit
              </label>
              <select id="omUnit" class="dz-input" style="width:100%;">
                <option value="Quintal (100 Kg)">Quintal (100 Kg)</option>
                <option value="₹/Quintal">₹/Quintal</option>
                <option value="Kg">Kg</option>
                <option value="Ton">Ton</option>
                <option value="Box (15 Kg)">Box (15 Kg)</option>
              </select>
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Seasonal Information (Dynamic)
              </label>
              <select id="omSeason" class="dz-input" style="width:100%;">
                <option value="All-Season Crop">All-Season Crop</option>
                <option value="Kharif / Summer Season">Kharif / Summer Season</option>
                <option value="Rabi / Winter Season">Rabi / Winter Season</option>
                <option value="Zaid / Off-Season">Zaid / Off-Season</option>
                <option value="Perennial Crop">Perennial Crop</option>
              </select>
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Market Arrival Volume
              </label>
              <input type="text" id="omArrival" placeholder="e.g. 520 Quintals" value="520 Quintals" class="dz-input" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                System Date &amp; Timestamp
              </label>
              <input type="text" id="omDateTime" value="${defaultDateTimeStr}" class="dz-input" style="width:100%;" readonly title="Automatically assigned from real system date and time">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Authoritative Source / Notes
              </label>
              <input type="text" id="omSource" value="Official APMC Market Yard Inspector &amp; Agmarknet" class="dz-input" style="width:100%;">
            </div>

          </div>

          <div style="display:flex; justify-content:flex-end;">
            <button type="submit" id="omAddBtn" class="fd-btn primary" style="padding:10px 24px; font-size:0.95rem; font-weight:800; background:#059669;">
              <i class="fa-solid fa-cloud-arrow-up"></i> Save Market Price Record to Central Database
            </button>
          </div>
        </form>
      </div>

      <!-- SECTION 2: DYNAMIC SEARCH & DELETE MARKET PRICE INVENTORY -->
      <div class="fd-panel" style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 16px; padding: 24px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
        
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom: 20px; border-bottom: 2px solid #f1f5f9; padding-bottom: 12px; flex-wrap:wrap; gap:12px;">
          <h3 style="margin:0; font-size:1.15rem; font-weight:800; color:#0f172a; display:flex; align-items:center; gap:10px;">
            <i class="fa-solid fa-trash-can-arrow-up" style="color:#dc2626; font-size:1.3rem;"></i> Dynamic Market Price Inventory &amp; Delete Section
          </h3>
          <span class="fd-chip red" style="font-weight:700;" id="officerInventoryCount">0 Records Loaded</span>
        </div>

        <!-- Dynamic Search Input -->
        <div style="margin-bottom: 20px; position:relative;">
          <i class="fa-solid fa-magnifying-glass" style="position:absolute; left:16px; top:50%; transform:translateY(-50%); color:#64748b; font-size:1.1rem;"></i>
          <input type="text" id="officerMandiSearchInput" oninput="officerMandiSearch(this.value)" placeholder="Search by crop, commodity, market, variety, district, or season..." class="dz-input" style="padding-left:48px; width:100%; height:48px; font-size:0.95rem; border-radius:12px;">
        </div>

        <!-- Inventory Data Table -->
        <div id="officerMandiTableWrap" style="overflow-x:auto;">
          <div style="text-align:center; padding:40px; color:#64748b;">
            <i class="fa-solid fa-spinner fa-spin" style="font-size:1.8rem; color:#059669; margin-bottom:12px;"></i>
            <p style="margin:0; font-weight:600;">Loading central market price inventory...</p>
          </div>
        </div>

      </div>

    </div>
  `;
}

let officerMandiPollTimer = null;

/* ---------- Page Initializer with 1-Second Auto-Sync ---------- */
async function officerMandiInitPage() {
  OFFICER_MANDI_STATE.lastJson = "";
  await officerFetchMandiRates("", false);
  officerMandiStartAutoSync();
}

function officerMandiStartAutoSync() {
  if (officerMandiPollTimer) clearInterval(officerMandiPollTimer);
  officerMandiPollTimer = setInterval(() => {
    const wrap = document.getElementById("officerMandiTableWrap");
    if (wrap && wrap.offsetParent !== null) {
      officerFetchMandiRates(OFFICER_MANDI_STATE.searchQuery, true);
    }
  }, 1000); // 1-second real-time sync
}

/* ---------- Fetch Market Rates from Officer Endpoint ---------- */
async function officerFetchMandiRates(searchQuery = "", silent = false) {
  const wrap = document.getElementById("officerMandiTableWrap");
  if (!wrap) return;

  if (OFFICER_MANDI_STATE.isFetching) return;
  OFFICER_MANDI_STATE.isFetching = true;

  try {
    let url = "/api/officer/mandi/rates";
    if (searchQuery) url += "?q=" + encodeURIComponent(searchQuery);

    const res = await api(url);
    if (res.status === 401) {
      window.location.href = "login-officer.html";
      return;
    }

    if (res.ok && res.data && Array.isArray(res.data.records)) {
      const newJson = JSON.stringify(res.data.records);
      if (!silent || newJson !== OFFICER_MANDI_STATE.lastJson) {
        OFFICER_MANDI_STATE.lastJson = newJson;
        OFFICER_MANDI_STATE.records = res.data.records;
        officerMandiRenderStats();
        officerMandiRenderTable(res.data.records);
      }
    } else if (!silent) {
      wrap.innerHTML = `<div class="fd-error" style="padding:20px;">Could not retrieve market price inventory from central server.</div>`;
    }
  } catch (err) {
    if (!silent && wrap) wrap.innerHTML = `<div class="fd-error" style="padding:20px;">Network error while fetching market price inventory.</div>`;
  } finally {
    OFFICER_MANDI_STATE.isFetching = false;
  }
}

/* ---------- Render Quick Stats ---------- */
function officerMandiRenderStats() {
  const records = OFFICER_MANDI_STATE.records;
  const totalEl = document.getElementById("officerStatTotal");
  const marketsEl = document.getElementById("officerStatMarkets");
  const commEl = document.getElementById("officerStatCommodities");
  const countPill = document.getElementById("officerInventoryCount");

  const uniqueMarkets = new Set(records.map(r => r.mandi).filter(Boolean)).size;
  const uniqueComm = new Set(records.map(r => r.commodity).filter(Boolean)).size;

  if (totalEl) totalEl.textContent = records.length;
  if (marketsEl) marketsEl.textContent = uniqueMarkets;
  if (commEl) commEl.textContent = uniqueComm;
  if (countPill) countPill.textContent = `${records.length} Records Loaded`;
}

/* ---------- Search Event Handler ---------- */
function officerMandiSearch(val) {
  OFFICER_MANDI_STATE.searchQuery = val.trim();
  officerFetchMandiRates(OFFICER_MANDI_STATE.searchQuery);
}

/* ---------- Render Inventory Table with Delete Action ---------- */
function officerMandiRenderTable(records) {
  const wrap = document.getElementById("officerMandiTableWrap");
  if (!wrap) return;

  if (!records.length) {
    wrap.innerHTML = emptyState(
      "No matching market price records found",
      "No APMC records match your search criteria. Try adding a new record using the form above.",
      "fa-folder-open"
    );
    return;
  }

  const rowsHtml = records.map(r => {
    const minP = r.min_price ? `₹${r.min_price.toLocaleString('en-IN')}` : "—";
    const maxP = r.max_price ? `₹${r.max_price.toLocaleString('en-IN')}` : "—";
    const modalP = r.modal_price ? `₹${r.modal_price.toLocaleString('en-IN')}` : "—";
    const dateStr = r.updated_at ? r.updated_at.slice(0, 16).replace('T', ' ') : r.created_at.slice(0, 16).replace('T', ' ');

    return `
      <tr style="border-bottom: 1px solid #f1f5f9;">
        <td style="padding:12px 14px; font-weight:800; color:#0f172a;">
          <div style="display:flex; align-items:center; gap:8px;">
            <i class="fa-solid fa-wheat-awn" style="color:#059669; font-size:1.1rem;"></i>
            <div>
              <div style="font-weight:800; color:#0f172a; font-size:0.92rem;">${esc(r.commodity)}</div>
              <div style="font-size:0.75rem; color:#64748b; font-weight:600;">${esc(r.variety || 'Standard')} • <span style="color:#0284c7;">${esc(r.season || 'All-Season')}</span></div>
            </div>
          </div>
        </td>

        <td style="padding:12px 14px; font-size:0.84rem; color:#1e293b; font-weight:700;">
          <div><i class="fa-solid fa-building-columns" style="color:#1565c0;"></i> <b>${esc(r.mandi)}</b></div>
          <div style="font-size:0.75rem; color:#64748b; font-weight:500;">${esc(r.district || '')}, ${esc(r.state || '')}</div>
        </td>

        <td style="padding:12px 14px;">
          <b style="font-size:0.95rem; color:#0f172a;">${modalP}</b>
          <div style="font-size:0.75rem; color:#0d9488; font-weight:700;">${esc(r.unit || 'Quintal')}</div>
        </td>

        <td style="padding:12px 14px; font-size:0.82rem;">
          <span style="color:#c62828; font-weight:800;">${minP}</span> <span style="color:#94a3b8;">-</span> <span style="color:#2e7d32; font-weight:800;">${maxP}</span>
          <div style="font-size:0.72rem; color:#64748b;">Arrival: ${esc(r.arrival || 'N/A')}</div>
        </td>

        <td style="padding:12px 14px; font-size:0.78rem; color:#64748b;">
          <div><i class="fa-regular fa-clock"></i> ${esc(dateStr)}</div>
          <div style="font-size:0.72rem; color:#059669; font-weight:600;">${esc(r.source)}</div>
        </td>

        <td style="padding:12px 14px; text-align:right;">
          <button type="button" class="fd-btn red sm" onclick="officerDeleteMandiRecord(${r.id}, '${esc(r.commodity)} - ${esc(r.mandi)}')" style="padding:6px 12px; font-weight:800; font-size:0.8rem; background:#dc2626; color:#ffffff; border:none; border-radius:6px; cursor:pointer;" title="Delete this record permanently from the backend database">
            <i class="fa-solid fa-trash"></i> Delete Entry
          </button>
        </td>
      </tr>
    `;
  }).join("");

  wrap.innerHTML = `
    <table class="fd-table" style="width:100%; border-collapse:collapse;">
      <thead>
        <tr style="background:#f8fafc; border-bottom:2px solid #e2e8f0; text-align:left;">
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Crop &amp; Variety</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">APMC Market &amp; Location</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Modal Price</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Min - Max Range</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Date &amp; Source</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase; text-align:right;">Action</th>
        </tr>
      </thead>
      <tbody>
        ${rowsHtml}
      </tbody>
    </table>
  `;
}

/* ---------- Add Market Rate Form Submit Handler ---------- */
async function officerAddMandiRate(e) {
  e.preventDefault();

  const addBtn = document.getElementById("omAddBtn");
  const commodity = document.getElementById("omCommodity").value.trim();
  const mandi = document.getElementById("omMandi").value.trim();
  const location = document.getElementById("omDistrictState").value.trim();
  const variety = document.getElementById("omVariety").value.trim();
  const modalPrice = parseFloat(document.getElementById("omModalPrice").value);
  const minPrice = parseFloat(document.getElementById("omMinPrice").value) || Math.round(modalPrice * 0.92);
  const maxPrice = parseFloat(document.getElementById("omMaxPrice").value) || Math.round(modalPrice * 1.08);
  const unit = document.getElementById("omUnit").value;
  const season = document.getElementById("omSeason").value;
  const arrival = document.getElementById("omArrival").value.trim();
  const source = document.getElementById("omSource").value.trim();

  if (!commodity || !mandi || !modalPrice) {
    if (typeof toast === "function") toast("error", "Crop name, APMC Market location, and Modal Price are required.");
    return;
  }

  const parts = location.split(",");
  const district = parts[0] ? parts[0].trim() : "Karnataka";
  const state = parts[1] ? parts[1].trim() : "Karnataka";

  const payload = {
    commodity,
    mandi,
    district,
    state,
    variety: variety || "Standard Grade-A",
    modal_price: modalPrice,
    min_price: minPrice,
    max_price: maxPrice,
    unit,
    season,
    arrival: arrival || "500 Quintals",
    source: source || "Official APMC Market Yard Inspector Board"
  };

  if (addBtn) {
    addBtn.disabled = true;
    addBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Saving to Central Database...`;
  }

  try {
    const res = await api("/api/officer/mandi/rates", {
      method: "POST",
      body: JSON.stringify(payload)
    });

    if (res.ok) {
      if (typeof toast === "function") toast("success", res.data.message || `Market price for '${commodity}' added successfully!`);
      document.getElementById("officerAddMandiForm").reset();
      
      // Reset timestamp field to current live time
      const now = new Date();
      const defaultDateTimeStr = `${now.getFullYear()}-${String(now.getMonth()+1).padStart(2,'0')}-${String(now.getDate()).padStart(2,'0')} ${String(now.getHours()).padStart(2,'0')}:${String(now.getMinutes()).padStart(2,'0')}`;
      const dtInput = document.getElementById("omDateTime");
      if (dtInput) dtInput.value = defaultDateTimeStr;

      await officerFetchMandiRates();
    } else {
      if (typeof toast === "function") toast("error", res.data.error || "Failed to add market price record.");
    }
  } catch (err) {
    if (typeof toast === "function") toast("error", "Network error saving market price record.");
  } finally {
    if (addBtn) {
      addBtn.disabled = false;
      addBtn.innerHTML = `<i class="fa-solid fa-cloud-arrow-up"></i> Save Market Price Record to Central Database`;
    }
  }
}

/* ---------- Delete Market Rate Handler ---------- */
async function officerDeleteMandiRecord(id, label) {
  if (!confirm(`Are you sure you want to permanently delete the market price record for "${label}"?\n\nThis will remove the record from the central database (smart_agri.db) and automatically update the Farmer Interface.`)) {
    return;
  }

  try {
    const res = await api(`/api/officer/mandi/rates/${id}`, {
      method: "DELETE"
    });

    if (res.ok) {
      if (typeof toast === "function") toast("success", res.data.message || `Record #${id} permanently deleted.`);
      await officerFetchMandiRates(OFFICER_MANDI_STATE.searchQuery);
    } else {
      if (typeof toast === "function") toast("error", res.data.error || "Failed to delete record.");
    }
  } catch (err) {
    if (typeof toast === "function") toast("error", "Network error while deleting record.");
  }
}

/* Export to global scope for officer dashboard routing */
window.officerMandiPage = officerMandiPage;
window.officerMandiInitPage = officerMandiInitPage;
window.officerMandiSearch = officerMandiSearch;
window.officerAddMandiRate = officerAddMandiRate;
window.officerDeleteMandiRecord = officerDeleteMandiRecord;
