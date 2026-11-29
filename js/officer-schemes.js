/* ============================================================
   SMART AGRICULTURE - OFFICER SCHEMES & SUBSIDIES MANAGEMENT MODULE
   ================================================------------
   - Dedicated Officer-Only Government Schemes & Subsidies Interface
   - Multi-field Add Scheme Section with Department, Eligibility & Portal URL
   - Live Dynamic Search across central database scheme records
   - Permanent Delete Section connected directly to smart_agri.db
   - 1-Second Real-Time Auto-Sync Engine
   ============================================================ */

const OFFICER_SCHEMES_STATE = {
  records: [],
  searchQuery: "",
  isFetching: false,
  lastJson: ""
};

function officerSchemesPage(f) {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  const hours = String(now.getHours()).padStart(2, '0');
  const minutes = String(now.getMinutes()).padStart(2, '0');
  const defaultDateTimeStr = `${year}-${month}-${day} ${hours}:${minutes}`;

  return `
    <div class="officer-schemes-wrap">
      
      <!-- Top Hero Banner -->
      <div class="schemes-hero-card" style="background: linear-gradient(135deg, #1e3a8a 0%, #1d4ed8 50%, #2563eb 100%); margin-bottom: 20px;">
        <span class="schemes-hero-badge" style="background: rgba(255,255,255,0.18); color: #ffffff;">
          <span class="pulse-green"></span> 🔒 Authorized Officer Schemes Portal
        </span>
        <h1 class="schemes-hero-title" style="color: #ffffff;">
          <i class="fa-solid fa-landmark"></i> Government Schemes &amp; Subsidies Management
        </h1>
        <p class="schemes-hero-desc" style="color: #dbeafe;">
          Publish, monitor, search, and manage verified central &amp; state agricultural subsidy schemes, crop insurance programs, and financial assistance.
        </p>
      </div>

      <!-- Quick Stats Summary -->
      <div class="mandi-grid-4" style="display:grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap:16px; margin-bottom:24px;">
        <div class="fd-panel" style="padding:16px; border-left:4px solid #1d4ed8;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">Active Schemes</small>
          <h3 id="officerSchemeStatTotal" style="margin:4px 0 0 0; font-size:1.5rem; color:#0f172a;">—</h3>
        </div>
        <div class="fd-panel" style="padding:16px; border-left:4px solid #059669;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">Sectors &amp; Categories</small>
          <h3 id="officerSchemeStatCats" style="margin:4px 0 0 0; font-size:1.5rem; color:#059669;">—</h3>
        </div>
        <div class="fd-panel" style="padding:16px; border-left:4px solid #7c3aed;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">State &amp; Central</small>
          <h3 id="officerSchemeStatState" style="margin:4px 0 0 0; font-size:1.5rem; color:#0f172a;">—</h3>
        </div>
        <div class="fd-panel" style="padding:16px; border-left:4px solid #0284c7;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">Database Sync</small>
          <h3 style="margin:4px 0 0 0; font-size:0.95rem; color:#059669; font-weight:800;">
            <i class="fa-solid fa-circle-check"></i> LIVE ACTIVE
          </h3>
        </div>
      </div>

      <!-- SECTION 1: ADD GOVERNMENT SCHEME RECORD -->
      <div class="fd-panel" style="margin-bottom: 28px; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 16px; padding: 24px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom: 20px; border-bottom: 2px solid #f1f5f9; padding-bottom: 12px;">
          <h3 style="margin:0; font-size:1.15rem; font-weight:800; color:#0f172a; display:flex; align-items:center; gap:10px;">
            <i class="fa-solid fa-file-circle-plus" style="color:#1d4ed8; font-size:1.3rem;"></i> Add New Government Agriculture Scheme / Subsidy
          </h3>
          <span class="fd-chip blue" style="font-weight:700;"><i class="fa-solid fa-database"></i> Direct Schemes DB Write</span>
        </div>

        <form id="officerAddSchemeForm" onsubmit="officerAddSchemeRecord(event)">
          <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; margin-bottom: 20px;">
            
            <div style="grid-column: span 2;">
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Scheme / Program Name *
              </label>
              <input type="text" id="osTitle" required placeholder="e.g. Pradhan Mantri KUSUM Solar Pump Scheme, Bhoomi RTC Subsidy, PM-KISAN..." class="dz-input" autocomplete="off" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Sector / Category *
              </label>
              <select id="osCategory" class="dz-input" style="width:100%;">
                <option value="Financial Subsidy">Financial Subsidy / Income Support</option>
                <option value="Crop Insurance">Crop Insurance &amp; Risk Protection</option>
                <option value="Irrigation &amp; Water">Irrigation &amp; Water Management</option>
                <option value="Farm Machinery">Farm Machinery &amp; Equipment Subsidy</option>
                <option value="Solar &amp; Energy">Solar Pumps &amp; Renewable Energy</option>
                <option value="Credit &amp; Crop Loans">Credit &amp; Concessional Crop Loans</option>
                <option value="Soil &amp; Fertilizers">Seeds, Soil &amp; Fertilizer Grants</option>
                <option value="Infrastructure &amp; Storage">Post-Harvest Storage &amp; Warehousing</option>
              </select>
            </div>

            <div style="grid-column: span 2;">
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Nodal Department / Ministry *
              </label>
              <input type="text" id="osDepartment" value="Department of Agriculture, Government of Karnataka &amp; Ministry of Agriculture" class="dz-input" autocomplete="off" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                State / Jurisdiction
              </label>
              <input type="text" id="osState" value="Karnataka &amp; All India" class="dz-input" autocomplete="off" style="width:100%;">
            </div>

            <div style="grid-column: 1 / -1;">
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Subsidy &amp; Financial Benefits Description *
              </label>
              <textarea id="osBenefits" required rows="2" placeholder="Describe the financial assistance or subsidy amount (e.g. Up to 80% capital subsidy for drip irrigation setup or ₹6,000 annual direct income support)..." class="dz-input" style="width:100%; height:auto; padding:10px;"></textarea>
            </div>

            <div style="grid-column: span 2;">
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Eligibility Criteria
              </label>
              <input type="text" id="osEligibility" placeholder="e.g. Registered landholding farmers in Karnataka having valid FRUITS ID &amp; RTC Pahani" class="dz-input" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Required Documents
              </label>
              <input type="text" id="osDocuments" value="Aadhaar Card, Land Pahani RTC, Bank Account Passbook, FRUITS ID" class="dz-input" style="width:100%;">
            </div>

            <div style="grid-column: span 2;">
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Application Process &amp; RSK Guidance
              </label>
              <input type="text" id="osProcess" value="Apply online via official portal or visit nearest Raitha Samparka Kendra (RSK)" class="dz-input" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Official Application Portal URL
              </label>
              <input type="text" id="osPortal" value="https://raitamitra.karnataka.gov.in" class="dz-input" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Application Deadline / Window
              </label>
              <input type="text" id="osDeadline" value="Open Seasonal Target Window" class="dz-input" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Authoritative Source / Officer Title
              </label>
              <input type="text" id="osSource" value="Joint Director of Agriculture &amp; Government Schemes Cell" class="dz-input" style="width:100%;">
            </div>

          </div>

          <div style="display:flex; justify-content:flex-end;">
            <button type="submit" id="osAddBtn" class="fd-btn primary" style="padding:10px 24px; font-size:0.95rem; font-weight:800; background:#1d4ed8;">
              <i class="fa-solid fa-landmark"></i> Save Government Scheme to Central Database
            </button>
          </div>
        </form>
      </div>

      <!-- SECTION 2: DYNAMIC SEARCH & DELETE SCHEMES INVENTORY -->
      <div class="fd-panel" style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 16px; padding: 24px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
        
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom: 20px; border-bottom: 2px solid #f1f5f9; padding-bottom: 12px; flex-wrap:wrap; gap:12px;">
          <h3 style="margin:0; font-size:1.15rem; font-weight:800; color:#0f172a; display:flex; align-items:center; gap:10px;">
            <i class="fa-solid fa-folder-minus" style="color:#dc2626; font-size:1.3rem;"></i> Schemes &amp; Subsidies Inventory &amp; Delete Section
          </h3>
          <span class="fd-chip blue" style="font-weight:700;" id="officerSchemeInventoryCount">0 Schemes Loaded</span>
        </div>

        <!-- Dynamic Search Input -->
        <div style="margin-bottom: 20px; position:relative;">
          <i class="fa-solid fa-magnifying-glass" style="position:absolute; left:16px; top:50%; transform:translateY(-50%); color:#64748b; font-size:1.1rem;"></i>
          <input type="text" id="officerSchemeSearchInput" oninput="officerSchemeSearch(this.value)" placeholder="Search by scheme name, category, department, eligibility, or benefit..." class="dz-input" style="padding-left:48px; width:100%; height:48px; font-size:0.95rem; border-radius:12px;">
        </div>

        <!-- Inventory Data Table -->
        <div id="officerSchemeTableWrap" style="overflow-x:auto;">
          <div style="text-align:center; padding:40px; color:#64748b;">
            <i class="fa-solid fa-spinner fa-spin" style="font-size:1.8rem; color:#1d4ed8; margin-bottom:12px;"></i>
            <p style="margin:0; font-weight:600;">Loading central schemes inventory...</p>
          </div>
        </div>

      </div>

    </div>
  `;
}

let officerSchemesPollTimer = null;

/* ---------- Page Initializer with 1-Second Auto-Sync ---------- */
async function officerSchemesInitPage() {
  OFFICER_SCHEMES_STATE.lastJson = "";
  await officerFetchSchemeRecords("", false);
  officerSchemesStartAutoSync();
}

function officerSchemesStartAutoSync() {
  if (officerSchemesPollTimer) clearInterval(officerSchemesPollTimer);
  officerSchemesPollTimer = setInterval(() => {
    const wrap = document.getElementById("officerSchemeTableWrap");
    if (wrap && wrap.offsetParent !== null) {
      officerFetchSchemeRecords(OFFICER_SCHEMES_STATE.searchQuery, true);
    }
  }, 1000); // 1-second real-time sync
}

/* ---------- Fetch Scheme Records from Officer Endpoint ---------- */
async function officerFetchSchemeRecords(searchQuery = "", silent = false) {
  const wrap = document.getElementById("officerSchemeTableWrap");
  if (!wrap) return;

  if (OFFICER_SCHEMES_STATE.isFetching) return;
  OFFICER_SCHEMES_STATE.isFetching = true;

  try {
    let url = "/api/officer/schemes/records";
    if (searchQuery) url += "?q=" + encodeURIComponent(searchQuery);

    const res = await api(url);
    if (res.status === 401) {
      window.location.href = "login-officer.html";
      return;
    }

    if (res.ok && res.data && Array.isArray(res.data.records)) {
      const newJson = JSON.stringify(res.data.records);
      if (!silent || newJson !== OFFICER_SCHEMES_STATE.lastJson) {
        OFFICER_SCHEMES_STATE.lastJson = newJson;
        OFFICER_SCHEMES_STATE.records = res.data.records;
        officerSchemesRenderStats();
        officerSchemesRenderTable(res.data.records);
      }
    } else if (!silent) {
      wrap.innerHTML = `<div class="fd-error" style="padding:20px;">Could not retrieve scheme records from central server.</div>`;
    }
  } catch (err) {
    if (!silent && wrap) wrap.innerHTML = `<div class="fd-error" style="padding:20px;">Network error while fetching scheme records.</div>`;
  } finally {
    OFFICER_SCHEMES_STATE.isFetching = false;
  }
}

/* ---------- Render Quick Stats ---------- */
function officerSchemesRenderStats() {
  const records = OFFICER_SCHEMES_STATE.records;
  const totalEl = document.getElementById("officerSchemeStatTotal");
  const catsEl = document.getElementById("officerSchemeStatCats");
  const stateEl = document.getElementById("officerSchemeStatState");
  const countPill = document.getElementById("officerSchemeInventoryCount");

  const uniqueCats = new Set(records.map(r => r.category).filter(Boolean)).size;

  if (totalEl) totalEl.textContent = records.length;
  if (catsEl) catsEl.textContent = uniqueCats;
  if (stateEl) stateEl.textContent = "Karnataka & National";
  if (countPill) countPill.textContent = `${records.length} Schemes Loaded`;
}

/* ---------- Search Event Handler ---------- */
function officerSchemeSearch(val) {
  OFFICER_SCHEMES_STATE.searchQuery = val.trim();
  officerFetchSchemeRecords(OFFICER_SCHEMES_STATE.searchQuery);
}

/* ---------- Render Inventory Table with Delete Action ---------- */
function officerSchemesRenderTable(records) {
  const wrap = document.getElementById("officerSchemeTableWrap");
  if (!wrap) return;

  if (!records.length) {
    wrap.innerHTML = emptyState(
      "No matching government schemes found",
      "No scheme records match your search query. Use the form above to add a new government scheme record.",
      "fa-folder-open"
    );
    return;
  }

  const rowsHtml = records.map(r => {
    const dateStr = r.updated_at ? r.updated_at.slice(0, 16).replace('T', ' ') : r.created_at.slice(0, 16).replace('T', ' ');

    return `
      <tr style="border-bottom: 1px solid #f1f5f9;">
        <td style="padding:12px 14px; font-weight:800; color:#0f172a; max-width:240px;">
          <div style="display:flex; align-items:center; gap:8px;">
            <i class="fa-solid fa-landmark" style="color:#1d4ed8; font-size:1.1rem;"></i>
            <div>
              <div style="font-weight:800; color:#0f172a; font-size:0.92rem; line-height:1.3;">${esc(r.title)}</div>
              <span class="fd-chip blue sm" style="font-size:0.7rem; font-weight:700; margin-top:4px;">${esc(r.category || 'Government Scheme')}</span>
            </div>
          </div>
        </td>

        <td style="padding:12px 14px; font-size:0.82rem; color:#334155; max-width:220px;">
          <div style="font-weight:700; color:#1e293b;">${esc(r.department)}</div>
          <div style="font-size:0.74rem; color:#64748b; font-weight:500;"><i class="fa-solid fa-location-dot"></i> ${esc(r.state || 'Karnataka')}</div>
        </td>

        <td style="padding:12px 14px; font-size:0.82rem; color:#334155; max-width:280px;">
          <div style="font-weight:600; line-height:1.4; color:#059669;">${esc(r.benefits)}</div>
          <div style="font-size:0.74rem; color:#64748b; margin-top:2px;"><b>Eligibility:</b> ${esc(r.eligibility)}</div>
        </td>

        <td style="padding:12px 14px; font-size:0.78rem; color:#64748b;">
          <div><i class="fa-regular fa-clock"></i> ${esc(dateStr)}</div>
          <div style="font-size:0.72rem; color:#1d4ed8; font-weight:600;">${esc(r.deadline || 'Open Window')}</div>
        </td>

        <td style="padding:12px 14px; text-align:right;">
          <button type="button" class="fd-btn red sm" onclick="officerDeleteSchemeRecord(${r.id}, '${esc(r.title)}')" style="padding:6px 12px; font-weight:800; font-size:0.8rem; background:#dc2626; color:#ffffff; border:none; border-radius:6px; cursor:pointer;" title="Delete this scheme permanently from the central database">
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
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Scheme Title &amp; Sector</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Department &amp; State</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Benefits &amp; Eligibility</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Date &amp; Deadline</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase; text-align:right;">Action</th>
        </tr>
      </thead>
      <tbody>
        ${rowsHtml}
      </tbody>
    </table>
  `;
}

/* ---------- Add Government Scheme Form Submit Handler ---------- */
async function officerAddSchemeRecord(e) {
  e.preventDefault();

  const addBtn = document.getElementById("osAddBtn");
  const title = document.getElementById("osTitle").value.trim();
  const category = document.getElementById("osCategory").value;
  const department = document.getElementById("osDepartment").value.trim();
  const state = document.getElementById("osState").value.trim();
  const benefits = document.getElementById("osBenefits").value.trim();
  const eligibility = document.getElementById("osEligibility").value.trim();
  const documents = document.getElementById("osDocuments").value.trim();
  const process = document.getElementById("osProcess").value.trim();
  const portal = document.getElementById("osPortal").value.trim();
  const deadline = document.getElementById("osDeadline").value.trim();
  const source = document.getElementById("osSource").value.trim();

  if (!title || !benefits) {
    if (typeof toast === "function") toast("error", "Scheme Title and Benefits description are required.");
    return;
  }

  const payload = {
    title,
    category,
    department: department || "Department of Agriculture, Govt of Karnataka",
    state: state || "Karnataka & India",
    benefits,
    eligibility: eligibility || "Registered landholding farmers in Karnataka",
    documents: documents || "Aadhaar Card, Land Pahani RTC, Bank Passbook, FRUITS ID",
    process: process || "Submit application at local Raitha Samparka Kendra (RSK)",
    portal: portal || "https://raitamitra.karnataka.gov.in",
    deadline: deadline || "Open Seasonal Target Window",
    source: source || "Official Government Agriculture Schemes Advisory"
  };

  if (addBtn) {
    addBtn.disabled = true;
    addBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Saving to Central Database...`;
  }

  try {
    const res = await api("/api/officer/schemes/records", {
      method: "POST",
      body: JSON.stringify(payload)
    });

    if (res.ok) {
      if (typeof toast === "function") toast("success", res.data.message || `Government scheme '${title}' added successfully!`);
      try { localStorage.setItem('agri_data_updated', Date.now().toString()); } catch (e) {}
      document.getElementById("officerAddSchemeForm").reset();
      await officerFetchSchemeRecords();
    } else {
      if (typeof toast === "function") toast("error", res.data.error || "Failed to add government scheme record.");
    }
  } catch (err) {
    if (typeof toast === "function") toast("error", "Network error saving government scheme record.");
  } finally {
    if (addBtn) {
      addBtn.disabled = false;
      addBtn.innerHTML = `<i class="fa-solid fa-landmark"></i> Save Government Scheme to Central Database`;
    }
  }
}

/* ---------- Delete Scheme Record Handler ---------- */
async function officerDeleteSchemeRecord(id, label) {
  if (!confirm(`Are you sure you want to permanently delete the government scheme record for "${label}"?\n\nThis will remove the record from the central database (smart_agri.db).`)) {
    return;
  }

  try {
    const res = await api(`/api/officer/schemes/records/${id}`, {
      method: "DELETE"
    });

    if (res.ok) {
      if (typeof toast === "function") toast("success", res.data.message || `Record #${id} permanently deleted.`);
      try { localStorage.setItem('agri_data_updated', Date.now().toString()); } catch (e) {}
      await officerFetchSchemeRecords(OFFICER_SCHEMES_STATE.searchQuery);
    } else {
      if (typeof toast === "function") toast("error", res.data.error || "Failed to delete record.");
    }
  } catch (err) {
    if (typeof toast === "function") toast("error", "Network error while deleting record.");
  }
}

/* Export to global scope for officer dashboard routing */
window.officerSchemesPage = officerSchemesPage;
window.officerSchemesInitPage = officerSchemesInitPage;
window.officerSchemeSearch = officerSchemeSearch;
window.officerAddSchemeRecord = officerAddSchemeRecord;
window.officerDeleteSchemeRecord = officerDeleteSchemeRecord;
