/* ============================================================
   SMART AGRICULTURE - OFFICER DISEASE DETECTOR MANAGEMENT MODULE
   ================================================------------
   - Dedicated Officer-Only Crop Disease & Pathology Management Interface
   - Multi-field Add Disease Advisory Section with Remedies & Dosage
   - Live Dynamic Search across central database pathology records
   - Permanent Delete Section connected directly to smart_agri.db
   - 1-Second Real-Time Auto-Sync Engine
   ============================================================ */

const OFFICER_DISEASE_STATE = {
  records: [],
  searchQuery: "",
  isFetching: false,
  lastJson: ""
};

function officerDiseasePage(f) {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  const hours = String(now.getHours()).padStart(2, '0');
  const minutes = String(now.getMinutes()).padStart(2, '0');
  const defaultDateTimeStr = `${year}-${month}-${day} ${hours}:${minutes}`;

  return `
    <div class="officer-disease-wrap">
      
      <!-- Top Hero Banner -->
      <div class="schemes-hero-card" style="background: linear-gradient(135deg, #881337 0%, #be123c 50%, #e11d48 100%); margin-bottom: 20px;">
        <span class="schemes-hero-badge" style="background: rgba(255,255,255,0.18); color: #ffffff;">
          <span class="pulse-green"></span> 🔒 Authorized Officer Pathology Portal
        </span>
        <h1 class="schemes-hero-title" style="color: #ffffff;">
          <i class="fa-solid fa-virus-slash"></i> Crop Disease &amp; Pathology Management
        </h1>
        <p class="schemes-hero-desc" style="color: #ffe4e6;">
          Publish, monitor, search, and manage verified crop pathology diagnostics, disease advisories, chemical dosages, and organic remedies.
        </p>
      </div>

      <!-- Quick Stats Summary -->
      <div class="mandi-grid-4" style="display:grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap:16px; margin-bottom:24px;">
        <div class="fd-panel" style="padding:16px; border-left:4px solid #be123c;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">Disease Advisories</small>
          <h3 id="officerDiseaseStatTotal" style="margin:4px 0 0 0; font-size:1.5rem; color:#0f172a;">—</h3>
        </div>
        <div class="fd-panel" style="padding:16px; border-left:4px solid #dc2626;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">High Risk Cases</small>
          <h3 id="officerDiseaseStatHighRisk" style="margin:4px 0 0 0; font-size:1.5rem; color:#dc2626;">—</h3>
        </div>
        <div class="fd-panel" style="padding:16px; border-left:4px solid #059669;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">Crops Monitored</small>
          <h3 id="officerDiseaseStatCrops" style="margin:4px 0 0 0; font-size:1.5rem; color:#0f172a;">—</h3>
        </div>
        <div class="fd-panel" style="padding:16px; border-left:4px solid #0284c7;">
          <small style="color:#64748b; font-weight:700; text-transform:uppercase;">Database Sync</small>
          <h3 style="margin:4px 0 0 0; font-size:0.95rem; color:#059669; font-weight:800;">
            <i class="fa-solid fa-circle-check"></i> LIVE ACTIVE
          </h3>
        </div>
      </div>

      <!-- SECTION 1: ADD CROP DISEASE ADVISORY RECORD -->
      <div class="fd-panel" style="margin-bottom: 28px; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 16px; padding: 24px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom: 20px; border-bottom: 2px solid #f1f5f9; padding-bottom: 12px;">
          <h3 style="margin:0; font-size:1.15rem; font-weight:800; color:#0f172a; display:flex; align-items:center; gap:10px;">
            <i class="fa-solid fa-file-circle-plus" style="color:#be123c; font-size:1.3rem;"></i> Add New Crop Disease Advisory Record
          </h3>
          <span class="fd-chip red" style="font-weight:700; background:#ffe4e6; color:#be123c;"><i class="fa-solid fa-database"></i> Direct Pathology DB Write</span>
        </div>

        <form id="officerAddDiseaseForm" onsubmit="officerAddDiseaseRecord(event)">
          <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px; margin-bottom: 20px;">
            
            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Crop / Plant Name *
              </label>
              <input type="text" id="odCrop" required placeholder="e.g. Tomato, Potato, Rice, Cotton, Maize, Mango..." class="dz-input" autocomplete="off" list="odCropList" style="width:100%;">
              <datalist id="odCropList">
                <option value="Tomato"></option>
                <option value="Potato"></option>
                <option value="Rice / Paddy"></option>
                <option value="Corn (Maize)"></option>
                <option value="Cotton"></option>
                <option value="Apple"></option>
                <option value="Grape"></option>
                <option value="Mango"></option>
                <option value="Pepper / Chili"></option>
                <option value="Groundnut"></option>
              </datalist>
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Disease / Pathology Name *
              </label>
              <input type="text" id="odDisease" required placeholder="e.g. Early Blight, Late Blight, Leaf Spot, Rust, Healthy Advisory..." class="dz-input" autocomplete="off" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Risk &amp; Severity Level *
              </label>
              <select id="odSeverity" class="dz-input" style="width:100%;">
                <option value="High Risk / Critical">High Risk / Critical Alert</option>
                <option value="Moderate Risk">Moderate Risk</option>
                <option value="Low Risk / Watch">Low Risk / Watch</option>
                <option value="Preventive Advisory">Preventive Health Advisory</option>
              </select>
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Affected Region / District
              </label>
              <input type="text" id="odRegion" value="Kolar, Karnataka" class="dz-input" autocomplete="off" style="width:100%;">
            </div>

            <div style="grid-column: 1 / -1;">
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Symptoms &amp; Field Identification *
              </label>
              <textarea id="odSymptoms" required rows="2" placeholder="Describe visual symptoms on leaves, stems, or fruits (e.g. Dark brown concentric spots, yellowing margins)..." class="dz-input" style="width:100%; height:auto; padding:10px;"></textarea>
            </div>

            <div style="grid-column: span 2;">
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Chemical Treatment &amp; Fungicide Dosage
              </label>
              <input type="text" id="odChemical" placeholder="e.g. Spray Mancozeb 75% WP @ 2.5g/L water or Copper Oxychloride 3g/L" class="dz-input" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Organic Remedy &amp; Bio-Control
              </label>
              <input type="text" id="odOrganic" placeholder="e.g. Neem oil 5ml/L + soap solution or Trichoderma viride" class="dz-input" style="width:100%;">
            </div>

            <div style="grid-column: span 2;">
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Cultural &amp; Preventive Management Practices
              </label>
              <input type="text" id="odCultural" placeholder="e.g. Remove infected debris, avoid overhead irrigation, practice crop rotation" class="dz-input" style="width:100%;">
            </div>

            <div>
              <label style="font-weight:700; font-size:0.85rem; color:#334155; display:block; margin-bottom:6px;">
                Authoritative Source / Officer Title
              </label>
              <input type="text" id="odSource" value="Department of Agriculture Crop Protection Officer" class="dz-input" style="width:100%;">
            </div>

          </div>

          <div style="display:flex; justify-content:flex-end;">
            <button type="submit" id="odAddBtn" class="fd-btn primary" style="padding:10px 24px; font-size:0.95rem; font-weight:800; background:#be123c;">
              <i class="fa-solid fa-shield-virus"></i> Save Disease Advisory to Central Database
            </button>
          </div>
        </form>
      </div>

      <!-- SECTION 2: DYNAMIC SEARCH & DELETE DISEASE INVENTORY -->
      <div class="fd-panel" style="background: #ffffff; border: 1px solid #e2e8f0; border-radius: 16px; padding: 24px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);">
        
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom: 20px; border-bottom: 2px solid #f1f5f9; padding-bottom: 12px; flex-wrap:wrap; gap:12px;">
          <h3 style="margin:0; font-size:1.15rem; font-weight:800; color:#0f172a; display:flex; align-items:center; gap:10px;">
            <i class="fa-solid fa-folder-minus" style="color:#dc2626; font-size:1.3rem;"></i> Disease Advisory Inventory &amp; Delete Section
          </h3>
          <span class="fd-chip red" style="font-weight:700;" id="officerDiseaseInventoryCount">0 Records Loaded</span>
        </div>

        <!-- Dynamic Search Input -->
        <div style="margin-bottom: 20px; position:relative;">
          <i class="fa-solid fa-magnifying-glass" style="position:absolute; left:16px; top:50%; transform:translateY(-50%); color:#64748b; font-size:1.1rem;"></i>
          <input type="text" id="officerDiseaseSearchInput" oninput="officerDiseaseSearch(this.value)" placeholder="Search by crop, disease name, risk level, symptoms, or remedies..." class="dz-input" style="padding-left:48px; width:100%; height:48px; font-size:0.95rem; border-radius:12px;">
        </div>

        <!-- Inventory Data Table -->
        <div id="officerDiseaseTableWrap" style="overflow-x:auto;">
          <div style="text-align:center; padding:40px; color:#64748b;">
            <i class="fa-solid fa-spinner fa-spin" style="font-size:1.8rem; color:#be123c; margin-bottom:12px;"></i>
            <p style="margin:0; font-weight:600;">Loading central disease advisory inventory...</p>
          </div>
        </div>

      </div>

    </div>
  `;
}

let officerDiseasePollTimer = null;

/* ---------- Page Initializer with 1-Second Auto-Sync ---------- */
async function officerDiseaseInitPage() {
  OFFICER_DISEASE_STATE.lastJson = "";
  await officerFetchDiseaseRecords("", false);
  officerDiseaseStartAutoSync();
}

function officerDiseaseStartAutoSync() {
  if (officerDiseasePollTimer) clearInterval(officerDiseasePollTimer);
  officerDiseasePollTimer = setInterval(() => {
    const wrap = document.getElementById("officerDiseaseTableWrap");
    if (wrap && wrap.offsetParent !== null) {
      officerFetchDiseaseRecords(OFFICER_DISEASE_STATE.searchQuery, true);
    }
  }, 1000); // 1-second real-time sync
}

/* ---------- Fetch Disease Records from Officer Endpoint ---------- */
async function officerFetchDiseaseRecords(searchQuery = "", silent = false) {
  const wrap = document.getElementById("officerDiseaseTableWrap");
  if (!wrap) return;

  if (OFFICER_DISEASE_STATE.isFetching) return;
  OFFICER_DISEASE_STATE.isFetching = true;

  try {
    let url = "/api/officer/disease/records";
    if (searchQuery) url += "?q=" + encodeURIComponent(searchQuery);

    const res = await api(url);
    if (res.status === 401) {
      window.location.href = "login-officer.html";
      return;
    }

    if (res.ok && res.data && Array.isArray(res.data.records)) {
      const newJson = JSON.stringify(res.data.records);
      if (!silent || newJson !== OFFICER_DISEASE_STATE.lastJson) {
        OFFICER_DISEASE_STATE.lastJson = newJson;
        OFFICER_DISEASE_STATE.records = res.data.records;
        officerDiseaseRenderStats();
        officerDiseaseRenderTable(res.data.records);
      }
    } else if (!silent) {
      wrap.innerHTML = `<div class="fd-error" style="padding:20px;">Could not retrieve disease records from central server.</div>`;
    }
  } catch (err) {
    if (!silent && wrap) wrap.innerHTML = `<div class="fd-error" style="padding:20px;">Network error while fetching disease records.</div>`;
  } finally {
    OFFICER_DISEASE_STATE.isFetching = false;
  }
}

/* ---------- Render Quick Stats ---------- */
function officerDiseaseRenderStats() {
  const records = OFFICER_DISEASE_STATE.records;
  const totalEl = document.getElementById("officerDiseaseStatTotal");
  const highRiskEl = document.getElementById("officerDiseaseStatHighRisk");
  const cropsEl = document.getElementById("officerDiseaseStatCrops");
  const countPill = document.getElementById("officerDiseaseInventoryCount");

  const highRiskCount = records.filter(r => (r.severity || "").toLowerCase().includes("high")).length;
  const uniqueCrops = new Set(records.map(r => r.crop).filter(Boolean)).size;

  if (totalEl) totalEl.textContent = records.length;
  if (highRiskEl) highRiskEl.textContent = highRiskCount;
  if (cropsEl) cropsEl.textContent = uniqueCrops;
  if (countPill) countPill.textContent = `${records.length} Advisories Loaded`;
}

/* ---------- Search Event Handler ---------- */
function officerDiseaseSearch(val) {
  OFFICER_DISEASE_STATE.searchQuery = val.trim();
  officerFetchDiseaseRecords(OFFICER_DISEASE_STATE.searchQuery);
}

/* ---------- Render Inventory Table with Delete Action ---------- */
function officerDiseaseRenderTable(records) {
  const wrap = document.getElementById("officerDiseaseTableWrap");
  if (!wrap) return;

  if (!records.length) {
    wrap.innerHTML = emptyState(
      "No matching crop disease advisories found",
      "No disease advisory records match your search query. Use the form above to add a new advisory record.",
      "fa-folder-open"
    );
    return;
  }

  const rowsHtml = records.map(r => {
    const isHigh = (r.severity || "").toLowerCase().includes("high");
    const sevBadge = isHigh
      ? `<span class="fd-chip red sm" style="font-weight:800; background:#ffe4e6; color:#be123c;"><i class="fa-solid fa-triangle-exclamation"></i> ${esc(r.severity)}</span>`
      : `<span class="fd-chip blue sm" style="font-weight:800;">${esc(r.severity || 'Moderate Risk')}</span>`;

    const dateStr = r.updated_at ? r.updated_at.slice(0, 16).replace('T', ' ') : r.created_at.slice(0, 16).replace('T', ' ');

    return `
      <tr style="border-bottom: 1px solid #f1f5f9;">
        <td style="padding:12px 14px; font-weight:800; color:#0f172a;">
          <div style="display:flex; align-items:center; gap:8px;">
            <i class="fa-solid fa-bug" style="color:#be123c; font-size:1.1rem;"></i>
            <div>
              <div style="font-weight:800; color:#0f172a; font-size:0.92rem;">${esc(r.crop)}</div>
              <div style="font-size:0.78rem; color:#be123c; font-weight:700;">${esc(r.disease)}</div>
            </div>
          </div>
        </td>

        <td style="padding:12px 14px;">
          <div>${sevBadge}</div>
          <div style="font-size:0.75rem; color:#64748b; font-weight:600; margin-top:4px;"><i class="fa-solid fa-location-dot"></i> ${esc(r.region || 'Karnataka')}</div>
        </td>

        <td style="padding:12px 14px; font-size:0.82rem; color:#334155; max-width:260px;">
          <div style="font-weight:600; line-height:1.4;">${esc(r.symptoms)}</div>
        </td>

        <td style="padding:12px 14px; font-size:0.8rem; max-width:260px;">
          <div style="color:#059669; font-weight:700;"><b>Chem:</b> ${esc(r.chemical_treatment || 'Standard Fungicide')}</div>
          <div style="color:#0284c7; font-weight:600; margin-top:2px;"><b>Org:</b> ${esc(r.organic_remedy || 'Neem oil spray')}</div>
        </td>

        <td style="padding:12px 14px; font-size:0.78rem; color:#64748b;">
          <div><i class="fa-regular fa-clock"></i> ${esc(dateStr)}</div>
          <div style="font-size:0.72rem; color:#be123c; font-weight:600;">${esc(r.source)}</div>
        </td>

        <td style="padding:12px 14px; text-align:right;">
          <button type="button" class="fd-btn red sm" onclick="officerDeleteDiseaseRecord(${r.id}, '${esc(r.crop)} - ${esc(r.disease)}')" style="padding:6px 12px; font-weight:800; font-size:0.8rem; background:#dc2626; color:#ffffff; border:none; border-radius:6px; cursor:pointer;" title="Delete this disease advisory permanently from the database">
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
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Crop &amp; Disease</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Risk &amp; Region</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Symptoms Description</th>
          <th style="padding:10px 14px; font-size:0.82rem; color:#475569; font-weight:800; text-transform:uppercase;">Chemical &amp; Organic Treatment</th>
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

/* ---------- Add Disease Advisory Form Submit Handler ---------- */
async function officerAddDiseaseRecord(e) {
  e.preventDefault();

  const addBtn = document.getElementById("odAddBtn");
  const crop = document.getElementById("odCrop").value.trim();
  const disease = document.getElementById("odDisease").value.trim();
  const severity = document.getElementById("odSeverity").value;
  const region = document.getElementById("odRegion").value.trim();
  const symptoms = document.getElementById("odSymptoms").value.trim();
  const chemicalTreatment = document.getElementById("odChemical").value.trim();
  const organicRemedy = document.getElementById("odOrganic").value.trim();
  const culturalPractice = document.getElementById("odCultural").value.trim();
  const source = document.getElementById("odSource").value.trim();

  if (!crop || !disease || !symptoms) {
    if (typeof toast === "function") toast("error", "Crop name, Disease name, and Symptoms description are required.");
    return;
  }

  const payload = {
    crop,
    disease,
    severity,
    region: region || "Karnataka",
    symptoms,
    chemical_treatment: chemicalTreatment || "Recommended fungicide spray as per standard dosage",
    organic_remedy: organicRemedy || "Neem oil application 5ml/L",
    cultural_practice: culturalPractice || "Proper field sanitation and crop rotation",
    source: source || "Department of Agriculture Crop Pathology Cell"
  };

  if (addBtn) {
    addBtn.disabled = true;
    addBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Saving to Central Database...`;
  }

  try {
    const res = await api("/api/officer/disease/records", {
      method: "POST",
      body: JSON.stringify(payload)
    });

    if (res.ok) {
      if (typeof toast === "function") toast("success", res.data.message || `Disease advisory for '${crop} - ${disease}' added successfully!`);
      document.getElementById("officerAddDiseaseForm").reset();
      await officerFetchDiseaseRecords();
    } else {
      if (typeof toast === "function") toast("error", res.data.error || "Failed to add disease advisory record.");
    }
  } catch (err) {
    if (typeof toast === "function") toast("error", "Network error saving disease advisory record.");
  } finally {
    if (addBtn) {
      addBtn.disabled = false;
      addBtn.innerHTML = `<i class="fa-solid fa-shield-virus"></i> Save Disease Advisory to Central Database`;
    }
  }
}

/* ---------- Delete Disease Record Handler ---------- */
async function officerDeleteDiseaseRecord(id, label) {
  if (!confirm(`Are you sure you want to permanently delete the crop disease advisory record for "${label}"?\n\nThis will remove the record from the central database (smart_agri.db).`)) {
    return;
  }

  try {
    const res = await api(`/api/officer/disease/records/${id}`, {
      method: "DELETE"
    });

    if (res.ok) {
      if (typeof toast === "function") toast("success", res.data.message || `Record #${id} permanently deleted.`);
      await officerFetchDiseaseRecords(OFFICER_DISEASE_STATE.searchQuery);
    } else {
      if (typeof toast === "function") toast("error", res.data.error || "Failed to delete record.");
    }
  } catch (err) {
    if (typeof toast === "function") toast("error", "Network error while deleting record.");
  }
}

/* Export to global scope for officer dashboard routing */
window.officerDiseasePage = officerDiseasePage;
window.officerDiseaseInitPage = officerDiseaseInitPage;
window.officerDiseaseSearch = officerDiseaseSearch;
window.officerAddDiseaseRecord = officerAddDiseaseRecord;
window.officerDeleteDiseaseRecord = officerDeleteDiseaseRecord;
