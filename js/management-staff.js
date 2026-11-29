/* ==============================================================================
   SMART AGRICULTURE - UNIVERSAL ROLE-BASED MANAGEMENT & AUDIT SYSTEM
   ==============================================================================
   Provides complete management interfaces for Officer and Administrator roles
   across all 11 farmer-facing modules and subtopics:
     1. AI Crop Match & Crop Recommendations (cropmatch)
     2. APMC / Mandi Market Prices (mandi)
     3. Direct Marketplace (marketplace)
     4. Government Schemes & Subsidies (schemes)
     5. Weather & Agro Alerts (weather)
     6. Agriculture News & Bulletins (news)
     7. Crop Disease Detection Scans (disease)
     8. Personal Farmer Advisory (advisory)
     9. Community Farmer Inquiries & Discussions (community_farmer)
    10. Fertilizer & Nutrient Guide (fertilizer)
    11. Community Forum Discussions (forum)

   Features:
   - Consistent Farmer Interface layout & styling (ag-panel, fd-tablewrap, fd-table, fd-btn)
   - Real database queries via /api/management/<module>/records
   - Dynamic Serial Numbering (S.No) arranged in reverse-chronological order (newest first)
     and recalculated dynamically upon filtering, searching, or mutating records.
   - Dedicated Reply workflow with full conversation history and real Officer/Admin identity.
   - Dedicated Edit workflow with validation and audit trail logging.
   - Dedicated View Details inspection modal.
   - Soft-delete and Admin-only single click restoration.
   - Automated real-time polling to ensure incoming farmer submissions appear automatically.
   ============================================================================== */

(function () {
  'use strict';

  let _mgmtPollTimer = null;

  const esc = (s) => {
    const el = document.createElement("div");
    el.textContent = s == null ? "" : String(s);
    return el.innerHTML;
  };

  const fmtDate = (s) => {
    if (!s) return "—";
    return String(s).replace("T", " ").slice(0, 19);
  };

  const toast = (type, msg) => {
    if (typeof window.toast === "function") {
      window.toast(type, msg);
    } else {
      const t = document.getElementById("toast");
      if (t) {
        t.className = "toast show " + type;
        t.innerHTML = '<i class="fa-solid ' + (type === "success" ? "fa-circle-check" : "fa-circle-exclamation") + '"></i> ' + esc(msg);
        setTimeout(() => t.className = "toast", 3500);
      } else {
        alert(msg);
      }
    }
  };

  // Module configuration dictionary
  const MODULE_CONFIG = {
    community_farmer: {
      name: "Community Farmer Discussions",
      short: "Community Farmer",
      icon: "fa-users-line",
      color: "#1b5e20",
      desc: "Direct two-way agricultural inquiries between farmers, agriculture officers, and administrative staff.",
      itemLabel: "Conversation",
      columns: [
        { label: "Conversation ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Farmer Name", render: r => `<b>${esc(r.farmer_name)}</b><br><small style="color:var(--muted,#64748b)"><i class="fa-solid fa-phone"></i> ${esc(r.farmer_phone)}</small>` },
        { label: "Question", render: r => `<b style="color:var(--text,#0f172a)">${esc(r.subject)}</b><br><small style="color:#475569;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;line-height:1.35;max-width:320px">${esc(r.question || r.subject)}</small>` },
        { label: "Crop", render: r => `<b style="color:#1b5e20"><i class="fa-solid fa-leaf"></i> ${esc(r.crop_name || 'All Crops')}</b>` },
        { label: "Location", render: r => `<span><i class="fa-solid fa-location-dot" style="color:#64748b"></i> ${esc(r.location_name || 'Karnataka')}</span>` },
        { label: "Submitted Date and Time", render: r => `<small style="font-weight:600;white-space:nowrap">${fmtDate(r.created_at)}</small>` }
      ]
    },
    mandi: {
      name: "APMC / Mandi Market Prices",
      short: "Mandi Rates",
      icon: "fa-chart-line",
      color: "#e65100",
      desc: "Live verified market prices, daily APMC modal rates, varieties, and trading arrivals across Karnataka yards.",
      itemLabel: "Commodity",
      columns: [
        { label: "ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Commodity & Variety", render: r => `<b>${esc(r.commodity)}</b><br><small style="color:var(--muted,#64748b)">${esc(r.variety)}</small>` },
        { label: "APMC Market Yard", render: r => `<span>${esc(r.mandi)}</span><br><small style="color:var(--muted,#64748b)">${esc(r.district)}, ${esc(r.state)}</small>` },
        { label: "Verified Modal Price", render: r => `<b style="color:#2e7d32;font-size:0.95rem">${esc(r.modal_price)}</b>` },
        { label: "Min / Max Range", render: r => `<small>${esc(r.min_price)} &mdash; ${esc(r.max_price)}</small>` },
        { label: "Recorded Date", render: r => `<small>${fmtDate(r.created_at)}</small>` }
      ]
    },
    schemes: {
      name: "Government Schemes & Subsidies",
      short: "Govt Schemes",
      icon: "fa-landmark",
      color: "#1565c0",
      desc: "State & central agricultural subsidy programs, eligibility criteria, and financial benefit guidelines.",
      itemLabel: "Scheme",
      columns: [
        { label: "ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Scheme Title", render: r => `<b>${esc(r.title)}</b><br><small style="color:var(--muted,#64748b)">${esc(r.category)}</small>` },
        { label: "Department", render: r => `<span>${esc(r.department)}</span>` },
        { label: "Benefits & Subsidy", render: r => `<small style="display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${esc(r.benefits)}</small>` },
        { label: "Eligibility Criteria", render: r => `<small>${esc(r.eligibility)}</small>` },
        { label: "Recorded Date", render: r => `<small>${fmtDate(r.created_at)}</small>` }
      ]
    },
    marketplace: {
      name: "Agri Store Listings",
      short: "Agri Store",
      icon: "fa-store",
      color: "#2e7d32",
      desc: "Producer and certified input dealer listings, produce batches, direct prices, and delivery locations.",
      itemLabel: "Product Listing",
      columns: [
        { label: "ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Product Listing", render: r => `<b>${esc(r.title)}</b><br><small style="color:var(--muted,#64748b)">${esc(r.category)} &bull; ${esc(r.brand)}</small>` },
        { label: "Seller / Provider", render: r => `<span>${esc(r.seller_name)}</span><br><small style="color:var(--muted,#64748b)">${esc(r.seller_contact)}</small>` },
        { label: "Location", render: r => `<span>${esc(r.location_name)}</span><br><small style="color:var(--muted,#64748b)">${esc(r.district)}</small>` },
        { label: "Price & Availability", render: r => `<b style="color:#2e7d32">${esc(r.price_display)}</b><br><small class="ag-status-pill ${r.availability === 'available' ? 'in-progress' : 'danger'}">${esc(r.availability)}</small>` },
        { label: "Updated", render: r => `<small>${fmtDate(r.created_at)}</small>` }
      ]
    },
    cropmatch: {
      name: "Crop Advisor & Recommendations",
      short: "Crop Advisor",
      icon: "fa-wand-magic-sparkles",
      color: "#6a1b9a",
      desc: "Agro-climatic suitability analysis, soil, season, and verified ICAR/UAS crop recommendation evaluations.",
      itemLabel: "Crop Match Evaluation",
      columns: [
        { label: "ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Farmer / Location", render: r => `<b>${esc(r.farmer_name)}</b><br><small style="color:var(--muted,#64748b)"><i class="fa-solid fa-location-dot"></i> ${esc(r.location_name)}</small>` },
        { label: "Agro-Climatic Zone", render: r => `<span>${esc(r.agro_climatic_zone)}</span>` },
        { label: "Soil & Water", render: r => `<small>Soil: <b>${esc(r.soil_type)}</b><br>Water: <b>${esc(r.water_supply)}</b></small>` },
        { label: "Season / Duration", render: r => `<small>${esc(r.season)} &bull; ${esc(r.duration_preference)}</small>` },
        { label: "Top Recommended Crops", render: r => `<b style="color:#6a1b9a">${esc(r.top_crops_summary)}</b>` },
        { label: "Evaluated At", render: r => `<small>${fmtDate(r.created_at)}</small>` }
      ]
    },
    weather: {
      name: "Weather & Agro-Meteorological Alerts",
      short: "Weather Alerts",
      icon: "fa-cloud-sun-rain",
      color: "#0277bd",
      desc: "District agricultural advisories, rainfall forecasts, pest risk alerts, and weather advisories.",
      itemLabel: "Alert Notice",
      columns: [
        { label: "ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Alert Title", render: r => `<b>${esc(r.title)}</b><br><small style="color:var(--muted,#64748b)">${esc(r.category)}</small>` },
        { label: "Severity", render: r => `<span class="ag-status-pill ${r.severity === 'high' || r.severity === 'warning' ? 'danger' : 'watch'}">${esc(r.severity)}</span>` },
        { label: "Target Crop", render: r => `<span>${esc(r.crop_name)}</span>` },
        { label: "Advisory Message", render: r => `<small style="display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${esc(r.message)}</small>` },
        { label: "Expected Date", render: r => `<small>${esc(r.expected_date)}</small>` }
      ]
    },
    news: {
      name: "Agriculture News & Updates",
      short: "Agri News",
      icon: "fa-newspaper",
      color: "#37474f",
      desc: "Departmental announcements, procurement updates, seasonal advisories, and farming bulletins.",
      itemLabel: "News Bulletin",
      columns: [
        { label: "ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Bulletin Title", render: r => `<b>${esc(r.title)}</b>` },
        { label: "Category", render: r => `<span class="badge ${r.category}">${esc(r.category)}</span>` },
        { label: "Summary", render: r => `<small style="display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${esc(r.summary)}</small>` },
        { label: "Published Date", render: r => `<small>${fmtDate(r.created_at)}</small>` }
      ]
    },
    disease: {
      name: "Crop Disease Detection Scans",
      short: "Disease Scans",
      icon: "fa-camera",
      color: "#c62828",
      desc: "Leaf image diagnostic scans, AI confidence scores, detected disease conditions, and treatment recommendations.",
      itemLabel: "Disease Scan",
      columns: [
        { label: "ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Farmer / Location", render: r => `<b>${esc(r.farmer_name)}</b><br><small style="color:var(--muted,#64748b)">${esc(r.farmer_location)} &bull; ${esc(r.farmer_phone)}</small>` },
        { label: "Crop Sample", render: r => `<b>${esc(r.crop)}</b>` },
        { label: "Condition Detected", render: r => `<b style="color:#c62828">${esc(r.condition)}</b>` },
        { label: "Confidence", render: r => `<span class="ag-status-pill success">${esc(r.confidence)}</span>` },
        { label: "Diagnostic Notes", render: r => `<small style="display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${esc(r.symptoms)}</small>` },
        { label: "Scan Date", render: r => `<small>${fmtDate(r.created_at)}</small>` }
      ]
    },
    advisory: {
      name: "Personal Advisory",
      short: "Personal Advisory",
      icon: "fa-clipboard-check",
      color: "#0f766e",
      desc: "Tailored crop field requests, soil-water snapshots, stage-specific scientific advice, and officer guidance.",
      itemLabel: "Advisory Request",
      columns: [
        { label: "ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Farmer Name", render: r => `<b>${esc(r.farmer_name)}</b><br><small style="color:var(--muted,#64748b)">${esc(r.farmer_phone)}</small>` },
        { label: "Crop & Stage", render: r => `<b>${esc(r.crop_name)}</b><br><small style="color:var(--muted,#64748b)">${esc(r.crop_stage)}</small>` },
        { label: "Location", render: r => `<span>${esc(r.location_name)}</span>` },
        { label: "Soil & Water", render: r => `<small>${esc(r.soil_type)} &bull; ${esc(r.water_supply)}</small>` },
        { label: "Workflow Stage", render: r => `<span class="ag-status-pill in-progress">${esc(r.workflow_status)}</span>` },
        { label: "Created Date", render: r => `<small>${fmtDate(r.created_at)}</small>` },
        {
          label: "Officer Alert",
          render: r => {
            const hasAlert = r.latest_alert_title || r.has_officer_alert;
            return `
              <div style="display:flex;flex-direction:column;gap:4px;min-width:130px">
                ${hasAlert ? `
                  <span class="fd-chip red sm" style="font-size:0.75rem;padding:2px 7px;display:inline-flex;align-items:center;gap:4px" title="${esc(r.latest_alert_message || '')}">
                    <i class="fa-solid fa-bullhorn"></i> ${esc(r.latest_alert_title || 'Alert Active')}
                  </span>
                  <small style="color:#b91c1c;font-weight:600;font-size:0.72rem;line-height:1.2;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${esc(r.latest_alert_message || '')}</small>
                ` : `
                  <span style="font-size:0.75rem;color:var(--muted,#64748b)">No alert sent</span>
                `}
                <button type="button" class="fd-btn ${hasAlert ? 'ghost' : 'primary'} sm" style="padding:4px 8px;font-size:0.75rem;display:inline-flex;align-items:center;gap:4px" onclick="window.openStaffSendAlertModal(${r.id}, '${esc(r.farmer_name || 'Farmer')}', '${esc(r.crop_name || 'Crop')}')">
                  <i class="fa-solid fa-bell"></i> ${hasAlert ? 'Update Alert' : 'Send Alert'}
                </button>
              </div>
            `;
          }
        }
      ]
    },
    fertilizer: {
      name: "Fertilizer & Nutrient Guides",
      short: "Fertilizer Guide",
      icon: "fa-flask-vial",
      color: "#00838f",
      desc: "Crop-specific NPK dosage schedules, basal vs top-dressing timing, organic alternatives, and safety warnings.",
      itemLabel: "Nutrient Guide",
      columns: [
        { label: "ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Guide / Crop Title", render: r => `<b>${esc(r.title)}</b>` },
        { label: "Category", render: r => `<span class="badge Soil">${esc(r.category)}</span>` },
        { label: "Dosage Guidelines", render: r => `<small style="display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${esc(r.guidelines)}</small>` },
        { label: "Recorded Date", render: r => `<small>${fmtDate(r.created_at)}</small>` }
      ]
    },
    forum: {
      name: "Community Forum Discussions",
      short: "Community Forum",
      icon: "fa-comments",
      color: "#558b2f",
      desc: "Farmer-to-farmer peer discussion topics, pest problem threads, organic techniques, and community questions.",
      itemLabel: "Forum Topic",
      columns: [
        { label: "ID", render: r => `<b>#${esc(r.id)}</b>` },
        { label: "Discussion Topic", render: r => `<b>${esc(r.title)}</b><br><small style="color:var(--muted,#64748b)">${esc(r.category)}</small>` },
        { label: "Author", render: r => `<span>${esc(r.author_name)}</span>` },
        { label: "Content Excerpt", render: r => `<small style="display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${esc(r.content)}</small>` },
        { label: "Replies", render: r => `<b>${r.reply_count || 0} replies</b>` },
        { label: "Created Date", render: r => `<small>${fmtDate(r.created_at)}</small>` }
      ]
    }
  };
  MODULE_CONFIG.personal_advisory = MODULE_CONFIG.advisory;
  MODULE_CONFIG.community_forum = {
    name: "Farmer Community & Advisory Forum",
    short: "Community & Advisory Forum",
    icon: "fa-users-line",
    color: "#1b5e20",
    desc: "Direct two-way agricultural inquiries between farmers, agriculture officers, and administrative staff, plus community discussions.",
    itemLabel: "Conversation",
    columns: MODULE_CONFIG.community_farmer.columns
  };

  // State store for loaded module views
  const staffState = {
    currentModule: null,
    currentRole: null,
    records: [],
    filter: "all",
    q: "",
    activeTab: "records"
  };

  /**
   * Primary entry point for rendering the management interface for any module
   */
  window.renderStaffManagementModule = function (moduleId, role) {
    const cfg = MODULE_CONFIG[moduleId] || {
      name: moduleId.toUpperCase(),
      short: moduleId,
      icon: "fa-layer-group",
      color: "#2e7d32",
      desc: "Universal management section.",
      itemLabel: "Record",
      columns: [{ label: "ID", field: "id" }]
    };

    staffState.currentModule = moduleId;
    staffState.currentRole = role || (window.user && window.user.role) || "officer";
    staffState.filter = staffState.currentRole === "admin" ? "all" : "active";
    staffState.q = "";
    staffState.activeTab = "records";

    const host = document.getElementById("moduleView");
    if (!host) return;

    // Clear any previous poll timer
    if (_mgmtPollTimer) {
      clearInterval(_mgmtPollTimer);
      _mgmtPollTimer = null;
    }

    // Build Farmer-Consistent Page Header & Layout
    host.innerHTML = `
      <div class="staff-mgmt-page" style="margin-bottom:28px">
        <!-- Top breadcrumb / navigation bar -->
        <div style="margin-bottom:18px;display:flex;align-items:center;justify-content:space-between;background:var(--surface,#fff);padding:14px 20px;border-radius:12px;border:1px solid var(--line,#e2e8f0);box-shadow:var(--sh-sm,0 2px 4px rgba(0,0,0,0.05))">
          <button class="btn-primary" onclick="closeFeatureView()" style="background:#37474f;padding:9px 16px;font-size:.85rem;cursor:pointer;border:none;border-radius:8px;color:#fff;display:inline-flex;align-items:center;gap:8px">
            <i class="fa-solid fa-arrow-left"></i> Back to Quick Access Grid
          </button>
          <div style="display:flex;align-items:center;gap:10px">
            <span class="role-chip ${staffState.currentRole}">${staffState.currentRole.toUpperCase()} MANAGEMENT</span>
            <span style="font-weight:700;color:var(--t1,#0f172a);font-size:1.05rem;display:inline-flex;align-items:center;gap:8px">
              <i class="fa-solid ${cfg.icon}" style="color:${cfg.color}"></i> ${esc(cfg.name)}
            </span>
          </div>
        </div>

        <!-- Hero Header matching Farmer Interface design -->
        <div class="ag-panel" style="margin-bottom:20px;background:linear-gradient(135deg,#ffffff 0%,#f8faf8 100%);border-left:5px solid ${cfg.color}">
          <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:20px;flex-wrap:wrap">
            <div style="display:flex;align-items:center;gap:16px">
              <div style="width:54px;height:54px;border-radius:14px;background:${cfg.color};color:#fff;display:grid;place-items:center;font-size:1.6rem;box-shadow:0 8px 18px rgba(0,0,0,0.12)">
                <i class="fa-solid ${cfg.icon}"></i>
              </div>
              <div>
                <h2 style="margin:0 0 4px 0;font-size:1.35rem;font-weight:800;color:var(--text,#17371f)">${esc(cfg.name)} Management</h2>
                <p style="margin:0;font-size:.88rem;color:var(--muted,#64748b)">${esc(cfg.desc)}</p>
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:8px">
              <button class="fd-btn ghost sm" onclick="window.refreshStaffMgmtData()" style="padding:8px 14px;font-size:0.82rem">
                <i class="fa-solid fa-arrows-rotate"></i> Refresh Records
              </button>
              ${staffState.currentRole === "admin" ? `
                <button class="fd-btn primary sm" onclick="window.switchStaffMgmtTab('audit')" style="background:#7e57c2;padding:8px 14px;font-size:0.82rem">
                  <i class="fa-solid fa-clock-rotate-left"></i> Module Audit Trail
                </button>
              ` : `
                <button class="fd-btn ghost sm" onclick="window.switchStaffMgmtTab('audit')" style="padding:8px 14px;font-size:0.82rem">
                  <i class="fa-solid fa-clock-rotate-left"></i> Audit History
                </button>
              `}
            </div>
          </div>
        </div>

        <!-- Tab Navigation Bar -->
        <div style="display:flex;gap:8px;margin-bottom:16px;border-bottom:2px solid var(--line,#e2e8f0);padding-bottom:10px;flex-wrap:wrap">
          <button id="tabBtnRecords" class="fd-btn primary sm" onclick="window.switchStaffMgmtTab('records')" style="border-radius:20px;padding:8px 18px;font-weight:700">
            <i class="fa-solid fa-table-list"></i> Managed Database Records (<span id="mgmtRecordCount">0</span>)
          </button>
          <button id="tabBtnAudit" class="fd-btn ghost sm" onclick="window.switchStaffMgmtTab('audit')" style="border-radius:20px;padding:8px 18px">
            <i class="fa-solid fa-history"></i> Audit Trail History
          </button>
          ${getOperationalTabHtml(moduleId, staffState.currentRole)}
        </div>

        <!-- TAB 1: Managed Database Records -->
        <div id="staffMgmtTabRecords">
          <!-- Filter Controls Panel -->
          <div class="ag-panel" style="margin-bottom:16px;padding:14px 18px">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap">
              <div style="display:flex;align-items:center;gap:12px;flex:1;min-width:280px">
                <div class="input-wrapper" style="width:100%;max-width:380px;position:relative">
                  <i class="fa-solid fa-magnifying-glass" style="position:absolute;left:12px;top:50%;transform:translateY(-50%);color:var(--muted,#64748b)"></i>
                  <input type="text" id="mgmtSearchInput" class="ag-input" placeholder="Search ${esc(cfg.short)} records..." style="padding-left:36px;width:100%" oninput="window.handleStaffMgmtSearch(this.value)">
                </div>
              </div>

              <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
                <label style="font-size:0.84rem;font-weight:600;color:var(--muted,#64748b)">Status Filter:</label>
                <select id="mgmtStatusFilter" class="ag-input" style="padding:6px 12px;font-size:0.84rem;width:auto" onchange="window.handleStaffMgmtFilter(this.value)">
                  ${staffState.currentRole === "admin" ? `
                    <option value="all" selected>All Records (Active & Deleted)</option>
                    <option value="active">Active Only (Visible to Farmers)</option>
                    <option value="deleted">Deleted Only (Soft-Deleted)</option>
                  ` : `
                    <option value="active" selected>Active Records (Visible to Farmers)</option>
                    <option value="all">All Records</option>
                    <option value="deleted">Deleted Records</option>
                  `}
                </select>
                <button type="button" class="fd-btn primary sm" onclick="window.switchStaffMgmtTab('workspace')" style="padding:7px 14px;font-size:0.82rem;font-weight:700;display:inline-flex;align-items:center;gap:6px" title="Open workspace form to add a new record to this module">
                  <i class="fa-solid fa-plus"></i> Add New ${esc(cfg.itemLabel || 'Record')}
                </button>
              </div>
            </div>
          </div>

          <!-- Main Management Table Container -->
          <div class="ag-panel">
            <div class="ag-panel-title" style="margin-bottom:12px">
              <i class="fa-solid fa-database" style="color:${cfg.color}"></i>
              <div>
                <h3 style="margin:0;font-size:1.05rem;font-weight:800">Verified ${esc(cfg.short)} Management Table</h3>
                <small style="color:var(--muted,#64748b)">Questions and records sorted in reverse-chronological order with dynamic serial numbering.</small>
              </div>
            </div>

            <div id="mgmtTableContainer">
              <div style="text-align:center;padding:40px;color:var(--muted,#64748b)">
                <i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:${cfg.color};margin-bottom:12px"></i>
                <p>Loading verified records from central database...</p>
              </div>
            </div>
          </div>
        </div>

        <!-- TAB 2: Audit History -->
        <div id="staffMgmtTabAudit" style="display:none">
          <div class="ag-panel">
            <div class="ag-panel-title" style="margin-bottom:14px">
              <i class="fa-solid fa-clock-rotate-left" style="color:#7e57c2"></i>
              <div>
                <h3 style="margin:0;font-size:1.05rem;font-weight:800">Module Audit Log &mdash; ${esc(cfg.name)}</h3>
                <small style="color:var(--muted,#64748b)">Chronological history of who added, updated, replied, deleted, or restored information with exact timestamps.</small>
              </div>
            </div>
            <div id="mgmtAuditContainer">
              <div style="text-align:center;padding:30px;color:var(--muted,#64748b)">
                <i class="fa-solid fa-spinner fa-spin"></i> Loading audit log...
              </div>
            </div>
          </div>
        </div>

        <!-- TAB 3: Operational Workspace (Optional per module) -->
        <div id="staffMgmtTabWorkspace" style="display:none">
          <div id="mgmtWorkspaceContainer"></div>
        </div>

      </div>

      <!-- Detail Inspection Modal Container -->
      <div id="staffDetailModalContainer"></div>
      <!-- Reply Modal Container -->
      <div id="staffReplyModalContainer"></div>
      <!-- Reply Modal Container (Community Forum) -->
      <div id="staffForumReplyModalContainer"></div>
      <!-- Edit Modal Container -->
      <div id="staffEditModalContainer"></div>
    `;

    host.style.display = "block";
    host.scrollIntoView({ behavior: "smooth", block: "start" });

    // Fetch initial data
    loadStaffManagementRecords();

    // Start auto-poll timer (polls every 10 seconds to detect new farmer submissions)
    _mgmtPollTimer = setInterval(() => {
      if (!document.querySelector('#staffDetailModal, #staffReplyModal, #staffForumReplyModal, #staffEditModal')) {
        loadStaffManagementRecords(true);
      }
    }, 10000);
  };

  function getOperationalTabHtml(moduleId, role) {
    if (["marketplace", "community_farmer", "community_forum", "schemes", "mandi", "cropmatch", "advisory", "personal_advisory"].includes(moduleId)) {
      return `
        <button id="tabBtnWorkspace" class="fd-btn ghost sm" onclick="window.switchStaffMgmtTab('workspace')" style="border-radius:20px;padding:8px 18px">
          <i class="fa-solid fa-sliders"></i> Module Operations &amp; Workspace
        </button>
      `;
    }
    return "";
  }

  window.switchStaffMgmtTab = function (tab) {
    staffState.activeTab = tab;
    const tabRec = document.getElementById("staffMgmtTabRecords");
    const tabAud = document.getElementById("staffMgmtTabAudit");
    const tabWork = document.getElementById("staffMgmtTabWorkspace");
    const btnRec = document.getElementById("tabBtnRecords");
    const btnAud = document.getElementById("tabBtnAudit");
    const btnWork = document.getElementById("tabBtnWorkspace");

    if (tabRec) tabRec.style.display = tab === "records" ? "block" : "none";
    if (tabAud) tabAud.style.display = tab === "audit" ? "block" : "none";
    if (tabWork) tabWork.style.display = tab === "workspace" ? "block" : "none";

    if (btnRec) btnRec.className = tab === "records" ? "fd-btn primary sm" : "fd-btn ghost sm";
    if (btnAud) btnAud.className = tab === "audit" ? "fd-btn primary sm" : "fd-btn ghost sm";
    if (btnWork) btnWork.className = tab === "workspace" ? "fd-btn primary sm" : "fd-btn ghost sm";

    if (tab === "audit") {
      loadStaffModuleAudit();
    } else if (tab === "workspace") {
      loadStaffModuleWorkspace();
    }
  };

  window.handleStaffMgmtSearch = function (q) {
    staffState.q = q.trim();
    renderRecordsTable();
  };

  window.handleStaffMgmtFilter = function (filterVal) {
    staffState.filter = filterVal;
    loadStaffManagementRecords();
  };

  window.refreshStaffMgmtData = function () {
    loadStaffManagementRecords();
  };

  /**
   * Fetch records from the backend management endpoint
   */
  async function loadStaffManagementRecords(silent = false) {
    const mod = staffState.currentModule;
    const host = document.getElementById("mgmtTableContainer");
    if (!host) return;

    if (!silent) {
      host.innerHTML = `
        <div style="text-align:center;padding:40px;color:var(--muted,#64748b)">
          <i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;margin-bottom:12px"></i>
          <p>Loading verified records from central database...</p>
        </div>
      `;
    }

    try {
      const url = `/api/management/${mod}/records?status=${encodeURIComponent(staffState.filter)}`;
      const res = await api(url);

      if (!res.ok) {
        if (!silent) {
          host.innerHTML = `
            <div class="fd-error" style="margin:20px 0">
              <i class="fa-solid fa-triangle-exclamation"></i>
              <div>
                <b>Failed to load management records</b>
                <p style="margin:4px 0 0 0">${esc(res.data && res.data.error ? res.data.error : "API request failed.")}</p>
              </div>
            </div>
          `;
        }
        return;
      }

      staffState.records = res.data.records || [];
      const countEl = document.getElementById("mgmtRecordCount");
      if (countEl) countEl.textContent = staffState.records.length;

      renderRecordsTable();
    } catch (e) {
      if (!silent) {
        host.innerHTML = `
          <div class="fd-error">
            <i class="fa-solid fa-triangle-exclamation"></i>
            <div><b>Network error:</b> ${esc(e.message)}</div>
          </div>
        `;
      }
    }
  }

  /**
   * Render the records table with dynamic S.No numbering and role actions
   */
  function renderRecordsTable() {
    const host = document.getElementById("mgmtTableContainer");
    if (!host) return;

    const mod = staffState.currentModule;
    const cfg = MODULE_CONFIG[mod] || {};
    const role = staffState.currentRole;
    let rows = staffState.records;

    // Apply text search query
    if (staffState.q) {
      const q = staffState.q.toLowerCase();
      rows = rows.filter(r => JSON.stringify(r).toLowerCase().includes(q));
    }

    if (!rows.length) {
      host.innerHTML = `
        <div style="text-align:center;padding:44px 20px;background:#fbfdfa;border-radius:12px;border:1px dashed var(--line,#cbd5e1)">
          <div style="width:52px;height:52px;margin:0 auto 12px auto;border-radius:50%;background:#e8f5e9;color:#2e7d32;display:grid;place-items:center;font-size:1.4rem">
            <i class="fa-solid fa-check"></i>
          </div>
          <h4 style="margin:0 0 6px 0;font-size:1.05rem;color:var(--text,#17371f)">No matching records found</h4>
          <p style="margin:0;font-size:0.86rem;color:var(--muted,#64748b)">
            ${staffState.q ? `No items matched "${esc(staffState.q)}"` : `No ${esc(cfg.short)} records present for filter '${esc(staffState.filter)}'.`}
          </p>
        </div>
      `;
      return;
    }

    // Build Table Header - Serial Number (S.No) is ALWAYS the first column
    let theadCols = `<th style="width:55px;text-align:center">S.No</th>`;
    (cfg.columns || []).forEach(col => {
      theadCols += `<th ${col.style ? `style="${col.style}"` : ''}>${esc(col.label)}</th>`;
    });

    // Dedicated Reply columns
    if (mod === "community_farmer") {
      theadCols += `
        <th>Status</th>
        <th style="min-width:140px;text-align:center">Reply to Question or Content</th>
      `;
    } else if (mod === "forum") {
      theadCols += `
        <th>Status</th>
        <th style="min-width:190px;text-align:center">Reply to Farmer’s Question / Discussion</th>
      `;
    } else {
      theadCols += `<th>Status</th>`;
    }

    // Add Role-Governed Management Columns
    if (role === "admin") {
      theadCols += `
        <th>Deleted By</th>
        <th>Deleted Date &amp; Time</th>
        <th style="min-width:190px;text-align:right">Management Actions</th>
      `;
    } else {
      // Officer role
      theadCols += `
        <th>Audit Info</th>
        <th style="min-width:170px;text-align:right">Management Actions</th>
      `;
    }

    // Build Table Rows with DYNAMIC SERIAL NUMBER (recalculated on every filter/search)
    const tbodyRows = rows.map((r, idx) => {
      const sNo = idx + 1;
      const isDeleted = r.status === "deleted";
      let colsHtml = '';

      (cfg.columns || []).forEach(col => {
        if (col.render) {
          colsHtml += `<td>${col.render(r)}</td>`;
        } else if (col.field) {
          colsHtml += `<td>${esc(r[col.field])}</td>`;
        } else {
          colsHtml += `<td>&mdash;</td>`;
        }
      });

      // Status pill
      let statusPill = '';
      if (isDeleted) {
        statusPill = `<span class="ag-status-pill danger" style="background:#fee2e2;color:#b91c1c"><i class="fa-solid fa-circle-xmark"></i> Deleted</span>`;
      } else {
        const s = (r.status || 'open').toLowerCase();
        if (s === 'open') {
          statusPill = `<span class="ag-status-pill" style="background:#fee2e2;color:#991b1b;border:1px solid #fecaca"><i class="fa-solid fa-circle-dot"></i> Open</span>`;
        } else if (s === 'in_progress') {
          statusPill = `<span class="ag-status-pill in-progress" style="background:#fef3c7;color:#92400e;border:1px solid #fde68a"><i class="fa-solid fa-spinner fa-spin"></i> In Progress</span>`;
        } else if (s === 'answered') {
          statusPill = `<span class="ag-status-pill success" style="background:#e0f2fe;color:#075985;border:1px solid #bae6fd"><i class="fa-solid fa-reply"></i> Answered</span>`;
        } else if (s === 'resolved' || s === 'published' || s === 'completed' || s === 'active') {
          statusPill = `<span class="ag-status-pill success" style="background:#dcfce7;color:#15803d;border:1px solid #bbf7d0"><i class="fa-solid fa-circle-check"></i> ${esc(r.status || 'Active')}</span>`;
        } else {
          statusPill = `<span class="ag-status-pill" style="background:#f1f5f9;color:#475569">${esc(r.status)}</span>`;
        }
      }

      // Dedicated Reply cell
      let replyCellHtml = '';
      if (mod === "community_farmer") {
        replyCellHtml = `
          <td style="text-align:center">
            ${!isDeleted ? `
              <button class="fd-btn primary sm" onclick="window.staffMgmtOpenReply('community_farmer', ${r.id})" title="Reply to Question or Content" style="padding:5px 12px;font-size:0.78rem;font-weight:600;background:#1b5e20;display:inline-flex;align-items:center;gap:6px">
                <i class="fa-solid fa-reply"></i> Reply
              </button>
            ` : `<span style="color:var(--muted,#94a3b8);font-size:0.8rem">&mdash;</span>`}
          </td>
        `;
      } else if (mod === "forum") {
        replyCellHtml = `
          <td style="text-align:center">
            ${!isDeleted ? `
              <button class="fd-btn primary sm" onclick="window.staffMgmtOpenForumReply(${r.id})" title="Reply to Farmer’s Question / Discussion" style="padding:5px 12px;font-size:0.78rem;font-weight:600;background:#2e7d32;display:inline-flex;align-items:center;gap:6px">
                <i class="fa-solid fa-reply"></i> Reply
              </button>
            ` : `<span style="color:var(--muted,#94a3b8);font-size:0.8rem">&mdash;</span>`}
          </td>
        `;
      }

      const viewDetailsBtn = `
        <button class="fd-btn ghost sm" onclick="window.staffMgmtViewDetails('${mod}', ${r.id})" title="View complete database record" style="padding:4px 9px;font-size:0.75rem">
          <i class="fa-solid fa-eye"></i> Details
        </button>
      `;

      const editBtn = !isDeleted ? `
        <button class="fd-btn ghost sm" onclick="window.staffMgmtOpenEdit('${mod}', ${r.id})" title="Edit information fields" style="padding:4px 9px;font-size:0.75rem">
          <i class="fa-solid fa-pen-to-square"></i> Edit
        </button>
      ` : '';

      const deleteBtn = !isDeleted ? `
        <button class="fd-btn ghost sm danger" onclick="window.staffMgmtDelete('${mod}', ${r.id})" title="Delete information (soft-delete)" style="padding:4px 9px;font-size:0.75rem">
          <i class="fa-solid fa-trash"></i> Delete
        </button>
      ` : '';

      // Role specific columns
      if (role === "admin") {
        const deletedByText = r.deleted_by_name
          ? `<b>${esc(r.deleted_by_name)}</b><br><small style="color:var(--muted,#64748b)">(${esc(r.deleted_by_role || 'staff')})</small>`
          : `<span style="color:var(--muted,#94a3b8)">&mdash;</span>`;
        const deletedAtText = r.deleted_at
          ? `<small style="color:#b91c1c;font-weight:600">${fmtDate(r.deleted_at)}</small>`
          : `<span style="color:var(--muted,#94a3b8)">&mdash;</span>`;

        const restoreBtn = isDeleted ? `
          <button class="fd-btn primary sm" onclick="window.staffMgmtRestore('${mod}', ${r.id})" title="Restore to active status" style="background:#1565c0;padding:4px 9px;font-size:0.75rem">
            <i class="fa-solid fa-rotate-left"></i> Restore
          </button>
        ` : '';

        const actionsHtml = `
          <div style="display:flex;align-items:center;justify-content:flex-end;gap:5px;flex-wrap:wrap">
            ${viewDetailsBtn}
            ${editBtn}
            ${deleteBtn}
            ${restoreBtn}
          </div>
        `;

        return `
          <tr style="${isDeleted ? 'background:#fef2f2;opacity:0.92;' : ''}">
            <td style="text-align:center;font-weight:700;color:#1e293b">${sNo}</td>
            ${colsHtml}
            <td>${statusPill}</td>
            ${replyCellHtml}
            <td>${deletedByText}</td>
            <td>${deletedAtText}</td>
            <td style="text-align:right">${actionsHtml}</td>
          </tr>
        `;
      } else {
        // Officer role
        const auditInfo = isDeleted
          ? `<small style="color:#b91c1c;font-weight:600"><i class="fa-solid fa-ban"></i> Removed by ${esc(r.deleted_by_name || 'Staff')}</small>`
          : `<small style="color:var(--muted,#64748b)">Verified record</small>`;

        const actionsHtml = `
          <div style="display:flex;align-items:center;justify-content:flex-end;gap:5px;flex-wrap:wrap">
            ${viewDetailsBtn}
            ${editBtn}
            ${deleteBtn}
          </div>
        `;

        return `
          <tr style="${isDeleted ? 'background:#fef2f2;' : ''}">
            <td style="text-align:center;font-weight:700;color:#1e293b">${sNo}</td>
            ${colsHtml}
            <td>${statusPill}</td>
            ${replyCellHtml}
            <td>${auditInfo}</td>
            <td style="text-align:right">${actionsHtml}</td>
          </tr>
        `;
      }
    }).join("");

    host.innerHTML = `
      <div class="fd-tablewrap">
        <table class="fd-table">
          <thead>
            <tr>${theadCols}</tr>
          </thead>
          <tbody>
            ${tbodyRows}
          </tbody>
        </table>
      </div>
      <div style="margin-top:12px;display:flex;align-items:center;justify-content:space-between;font-size:0.8rem;color:var(--muted,#64748b);flex-wrap:wrap;gap:8px">
        <span>Showing <b>${rows.length}</b> records (Numbered 1 to ${rows.length} in reverse-chronological order)</span>
        <span><i class="fa-solid fa-shield-halved" style="color:#2e7d32"></i> Central Database Synchronized &bull; Live Polling Active</span>
      </div>
    `;
  }

  /**
   * View full details of a specific record in an interactive modal
   */
  window.staffMgmtViewDetails = async function (mod, id) {
    const modalHost = document.getElementById("staffDetailModalContainer");
    if (!modalHost) return;

    modalHost.innerHTML = `
      <div class="ag-modal" id="staffDetailModal" style="display:flex">
        <div class="ag-modal-dialog" style="max-width:760px">
          <header>
            <h2><i class="fa-solid fa-circle-info" style="color:#2e7d32"></i> Loading Record Details...</h2>
            <button class="ag-modal-close" onclick="window.closeStaffDetailModal()">&times;</button>
          </header>
          <div class="ag-modal-content" style="text-align:center;padding:40px">
            <i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;margin-bottom:12px"></i>
            <p>Fetching complete database record and audit metadata...</p>
          </div>
        </div>
      </div>
    `;

    try {
      const res = await api(`/api/management/${mod}/record/${id}`);
      if (!res.ok) {
        modalHost.querySelector(".ag-modal-content").innerHTML = `
          <div class="fd-error">
            <i class="fa-solid fa-triangle-exclamation"></i>
            <div><b>Failed to load record details:</b> ${esc(res.data.error || "Record could not be retrieved.")}</div>
          </div>
        `;
        return;
      }

      const rec = res.data.record || {};
      const cfg = MODULE_CONFIG[mod] || {};
      const isDeleted = rec.status === "deleted";

      // Build key-value fields list
      let fieldsHtml = '';
      const skipFields = ["results_json", "results_parsed", "raw_content", "messages", "guidance_records", "advisory_report_json", "advisory_report_parsed"];

      for (const [k, v] of Object.entries(rec)) {
        if (skipFields.includes(k) || v === null || typeof v === "object") continue;
        const label = k.replace(/_/g, " ").replace(/\b\w/g, l => l.toUpperCase());
        fieldsHtml += `
          <div style="background:#f8faf8;padding:9px 13px;border-radius:8px;border:1px solid #eef2ee">
            <small style="color:var(--muted,#64748b);font-size:0.75rem;text-transform:uppercase;font-weight:700">${esc(label)}</small>
            <div style="font-size:0.9rem;font-weight:600;color:var(--text,#17371f);margin-top:2px;word-break:break-word">${esc(String(v))}</div>
          </div>
        `;
      }

      // Special deeply nested presentations
      let deepSectionHtml = '';

      // 1. Crop Match results presentation
      if (mod === "cropmatch" && rec.results_parsed) {
        const p = rec.results_parsed;
        const recs = p.recommendations || p.crops || [];
        deepSectionHtml += `
          <div style="margin-top:16px;background:#f3e8ff;padding:14px;border-radius:10px;border:1px solid #e9d5ff">
            <h4 style="margin:0 0 10px 0;color:#6b21a8;font-size:0.95rem"><i class="fa-solid fa-seedling"></i> Recommended Crops Ranking</h4>
            <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:10px">
              ${recs.map((c, idx) => `
                <div style="background:#fff;padding:10px;border-radius:8px;border:1px solid #d8b4fe">
                  <span style="background:#6b21a8;color:#fff;font-size:0.7rem;font-weight:800;padding:2px 6px;border-radius:4px">#${idx + 1}</span>
                  <b style="color:#1e1b4b;margin-left:6px">${esc(c.crop_name || c.crop || c.name || 'Crop')}</b>
                  <div style="margin-top:4px;font-size:0.8rem;color:#4b5563">Suitability: <b>${esc(c.suitability_score || c.score || 'High')}</b></div>
                  ${c.expected_yield ? `<div style="font-size:0.75rem;color:#6b7280">Yield: ${esc(c.expected_yield)}</div>` : ''}
                </div>
              `).join('')}
            </div>
          </div>
        `;
      }

      // 2. Disease Scan Presentation
      if (mod === "disease") {
        deepSectionHtml += `
          <div style="margin-top:16px;background:#fef2f2;padding:14px;border-radius:10px;border:1px solid #fecaca">
            <h4 style="margin:0 0 8px 0;color:#991b1b;font-size:0.95rem"><i class="fa-solid fa-microscope"></i> Diagnostic Verification Details</h4>
            <p style="margin:0 0 6px 0;font-size:0.86rem;color:#7f1d1d">Crop: <b>${esc(rec.crop)}</b> &bull; Condition: <b>${esc(rec.condition)}</b> &bull; Confidence: <b>${esc(rec.confidence)}</b></p>
            <p style="margin:0;font-size:0.82rem;color:#4b5563">${esc(rec.symptoms || rec.reason || "Diagnostic inspection recorded.")}</p>
          </div>
        `;
      }

      // 3. Community Farmer messages presentation
      if (mod === "community_farmer" && rec.messages && rec.messages.length) {
        deepSectionHtml += `
          <div style="margin-top:16px;background:#f0fdf4;padding:14px;border-radius:10px;border:1px solid #bbf7d0">
            <h4 style="margin:0 0 10px 0;color:#166534;font-size:0.95rem"><i class="fa-solid fa-comments"></i> Conversation Transcript (${rec.messages.length} messages)</h4>
            <div style="max-height:240px;overflow-y:auto;display:flex;flex-direction:column;gap:8px">
              ${rec.messages.map(m => `
                <div style="background:#fff;padding:10px 14px;border-radius:8px;border:1px solid #e2e8f0">
                  <div style="display:flex;justify-content:space-between;margin-bottom:4px;flex-wrap:wrap;gap:4px">
                    <span class="role-chip ${m.sender_role}">${m.sender_role.toUpperCase()}</span>
                    <b style="font-size:0.84rem;color:#1e293b">${esc(m.sender_name)}</b>
                    <small style="color:var(--muted,#94a3b8)">${fmtDate(m.created_at)}</small>
                  </div>
                  <div style="font-size:0.88rem;color:#334155;white-space:pre-wrap;line-height:1.4">${esc(m.message_text)}</div>
                </div>
              `).join('')}
            </div>
          </div>
        `;
      }

      // Audit status box
      const auditBoxHtml = isDeleted ? `
        <div style="margin-top:16px;background:#fee2e2;border:1px solid #f87171;border-radius:10px;padding:14px">
          <div style="display:flex;align-items:center;gap:10px;color:#991b1b;font-weight:800;font-size:0.95rem">
            <i class="fa-solid fa-triangle-exclamation"></i> Soft-Deleted Record
          </div>
          <div style="margin-top:6px;font-size:0.84rem;color:#7f1d1d">
            <div>Deleted by: <b>${esc(rec.deleted_by_name || 'Staff User')}</b> (${esc(rec.deleted_by_role || 'Staff')})</div>
            <div>Deleted at: <b>${fmtDate(rec.deleted_at)}</b></div>
            <div>Reason: <i>"${esc(rec.deletion_reason || 'Removed from active farmer view')}"</i></div>
          </div>
        </div>
      ` : `
        <div style="margin-top:16px;background:#f0fdf4;border:1px solid #86efac;border-radius:10px;padding:12px 14px;display:flex;align-items:center;justify-content:space-between">
          <div style="color:#166534;font-size:0.85rem;font-weight:700">
            <i class="fa-solid fa-circle-check"></i> Active &amp; Published in Farmer View
          </div>
          <small style="color:#15803d">Created: ${fmtDate(rec.created_at)}</small>
        </div>
      `;

      modalHost.innerHTML = `
        <div class="ag-modal" id="staffDetailModal" style="display:flex">
          <div class="ag-modal-dialog" style="max-width:780px">
            <header>
              <div style="display:flex;align-items:center;gap:10px">
                <div style="width:36px;height:36px;border-radius:8px;background:${cfg.color};color:#fff;display:grid;place-items:center">
                  <i class="fa-solid ${cfg.icon}"></i>
                </div>
                <div>
                  <h2 style="font-size:1.15rem;margin:0">${esc(cfg.name)} Record #${rec.id}</h2>
                  <small style="color:var(--muted,#64748b)">Detailed central database inspection</small>
                </div>
              </div>
              <button class="ag-modal-close" onclick="window.closeStaffDetailModal()">&times;</button>
            </header>
            <div class="ag-modal-content" style="max-height:75vh;overflow-y:auto">
              <!-- Field attributes grid -->
              <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px">
                ${fieldsHtml}
              </div>

              ${deepSectionHtml}
              ${auditBoxHtml}

              <!-- Action Footer -->
              <div style="margin-top:20px;padding-top:14px;border-top:1px solid var(--line,#e2e8f0);display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px">
                <button class="fd-btn ghost" onclick="window.closeStaffDetailModal()">Close Inspection</button>
                <div style="display:flex;gap:8px">
                  ${mod === "community_farmer" && !isDeleted ? `
                    <button class="fd-btn primary" onclick="window.closeStaffDetailModal(); window.staffMgmtOpenReply('community_farmer', ${rec.id});" style="background:#1b5e20">
                      <i class="fa-solid fa-reply"></i> Reply to Question
                    </button>
                  ` : ''}
                  ${!isDeleted ? `
                    <button class="fd-btn ghost" onclick="window.closeStaffDetailModal(); window.staffMgmtOpenEdit('${mod}', ${rec.id});">
                      <i class="fa-solid fa-pen-to-square"></i> Edit
                    </button>
                  ` : ''}
                  ${staffState.currentRole === "admin" && isDeleted ? `
                    <button class="fd-btn primary" onclick="window.closeStaffDetailModal(); window.staffMgmtRestore('${mod}', ${rec.id});" style="background:#1565c0">
                      <i class="fa-solid fa-rotate-left"></i> Restore This Record
                    </button>
                  ` : ''}
                  ${!isDeleted ? `
                    <button class="fd-btn ghost danger" onclick="window.closeStaffDetailModal(); window.staffMgmtDelete('${mod}', ${rec.id});">
                      <i class="fa-solid fa-trash"></i> Delete This Record
                    </button>
                  ` : ''}
                </div>
              </div>
            </div>
          </div>
        </div>
      `;
    } catch (e) {
      modalHost.querySelector(".ag-modal-content").innerHTML = `
        <div class="fd-error">
          <i class="fa-solid fa-triangle-exclamation"></i>
          <div><b>Error:</b> ${esc(e.message)}</div>
        </div>
      `;
    }
  };

  window.closeStaffDetailModal = function () {
    const modalHost = document.getElementById("staffDetailModalContainer");
    if (modalHost) modalHost.innerHTML = "";
  };

  /**
   * ==============================================================================
   * OFFICER SEND ALERT TO FARMER WORKFLOW
   * ==============================================================================
   */
  window.openStaffSendAlertModal = function(advisoryId, farmerName, cropName) {
    const modalHost = document.getElementById("staffDetailModalContainer");
    if (!modalHost) return;
    modalHost.innerHTML = `
      <div class="ag-modal" id="staffSendAlertModal" style="display:flex;position:fixed;inset:0;background:rgba(15,23,42,0.65);backdrop-filter:blur(4px);z-index:99999;align-items:center;justify-content:center;padding:16px">
        <div class="ag-modal-dialog" style="max-width:540px;width:100%;border-radius:14px;background:#ffffff;box-shadow:0 20px 40px rgba(0,0,0,0.25);overflow:hidden">
          <div style="background:linear-gradient(135deg,#dc2626,#991b1b);color:#ffffff;padding:16px 20px;display:flex;justify-content:space-between;align-items:center">
            <div style="display:flex;align-items:center;gap:10px">
              <i class="fa-solid fa-bullhorn" style="font-size:1.3rem"></i>
              <div>
                <h3 style="margin:0;font-size:1.05rem;font-weight:800;color:#ffffff">Send Alert to Farmer</h3>
                <small style="opacity:0.9;color:#fecaca">Direct priority advisory notification to farmer dashboard</small>
              </div>
            </div>
            <button type="button" onclick="window.closeStaffDetailModal()" style="background:transparent;border:none;color:#ffffff;font-size:1.3rem;cursor:pointer">&times;</button>
          </div>
          <form id="officerSendAlertForm" onsubmit="window.submitStaffOfficerAlert(event, ${advisoryId})" style="padding:20px">
            <div style="background:#fef2f2;border:1px solid #fecaca;border-radius:8px;padding:10px 14px;margin-bottom:14px;font-size:0.84rem">
              <span style="color:#991b1b"><b>Recipient:</b> ${esc(farmerName)} &bull; <b>Crop:</b> ${esc(cropName)} (Advisory #${advisoryId})</span>
            </div>

            <div style="margin-bottom:12px">
              <label style="display:block;font-size:0.82rem;font-weight:700;color:#334155;margin-bottom:4px">Alert Severity *</label>
              <select id="oaAlertSeverity" class="ag-input" style="width:100%;padding:8px 12px;border:1px solid #cbd5e1;border-radius:6px">
                <option value="urgent" selected>🔴 URGENT — Critical intervention required</option>
                <option value="high">🟠 HIGH — Weather / pest watch</option>
                <option value="watch">🟡 WATCH — Preventive guidance</option>
                <option value="info">🔵 INFO — General advisory notice</option>
              </select>
            </div>

            <div style="margin-bottom:12px">
              <label style="display:block;font-size:0.82rem;font-weight:700;color:#334155;margin-bottom:4px">Quick Alert Preset</label>
              <select id="oaAlertPreset" class="ag-input" style="width:100%;padding:8px 12px;border:1px solid #cbd5e1;border-radius:6px" onchange="window.applyOfficerAlertPreset(this.value)">
                <option value="">-- Choose a preset or type custom below --</option>
                <option value="weather">🌧️ Heavy Rainfall Warning & Drainage Alert</option>
                <option value="pest">🐛 Pest / Disease Outbreak Warning</option>
                <option value="heat">☀️ Extreme Temperature / Heatwave Protection</option>
                <option value="irrigation">💧 Immediate Irrigation Schedule Change</option>
                <option value="fertilizer">🧪 Top-Dressing Fertilizer Application Advisory</option>
              </select>
            </div>

            <div style="margin-bottom:12px">
              <label style="display:block;font-size:0.82rem;font-weight:700;color:#334155;margin-bottom:4px">Alert Title *</label>
              <input type="text" id="oaAlertTitle" class="ag-input" required placeholder="e.g. Heavy Rainfall Forecast: Clear Drainage Trenches" style="width:100%;padding:8px 12px;border:1px solid #cbd5e1;border-radius:6px" />
            </div>

            <div style="margin-bottom:16px">
              <label style="display:block;font-size:0.82rem;font-weight:700;color:#334155;margin-bottom:4px">Detailed Alert Message & Instructions *</label>
              <textarea id="oaAlertMessage" class="ag-input" rows="4" required placeholder="Provide clear, actionable steps for the farmer..." style="width:100%;padding:8px 12px;border:1px solid #cbd5e1;border-radius:6px;resize:vertical"></textarea>
            </div>

            <div id="oaAlertStatusMsg" style="margin-bottom:12px;display:none"></div>

            <div style="display:flex;justify-content:flex-end;gap:10px">
              <button type="button" class="fd-btn ghost sm" onclick="window.closeStaffDetailModal()">Cancel</button>
              <button type="submit" id="btnSubmitOfficerAlert" class="fd-btn primary sm" style="background:#dc2626;border-color:#dc2626;display:inline-flex;align-items:center;gap:6px">
                <i class="fa-solid fa-paper-plane"></i> Send Alert to Farmer
              </button>
            </div>
          </form>
        </div>
      </div>
    `;
  };

  window.applyOfficerAlertPreset = function(preset) {
    const titleInput = document.getElementById("oaAlertTitle");
    const msgInput = document.getElementById("oaAlertMessage");
    if (!titleInput || !msgInput) return;
    if (preset === "weather") {
      titleInput.value = "Heavy Rainfall Forecast: Clear Field Drainage Immediately";
      msgInput.value = "Meteorological forecast predicts heavy rainfall in your taluk over the next 48 hours. Ensure field drainage channels are cleared to prevent water stagnation and root aeration loss.";
    } else if (preset === "pest") {
      titleInput.value = "Pest Infestation Warning in Your District";
      msgInput.value = "Field surveillance indicates heightened pest pressure (stem borer / spodoptera) in neighboring plots. Inspect under-leaves immediately and apply recommended bio-pesticide if threshold exceeded.";
    } else if (preset === "heat") {
      titleInput.value = "Heatwave & High Evaporation Alert";
      msgInput.value = "High daytime temperatures expected. Apply light evening irrigation and ensure soil mulching to conserve root zone moisture.";
    } else if (preset === "irrigation") {
      titleInput.value = "Critical Crop Stage: Maintain Irrigation Interval";
      msgInput.value = "Crop has reached moisture-sensitive developmental phase. Adhere strictly to the recommended irrigation schedule to avoid yield reduction.";
    } else if (preset === "fertilizer") {
      titleInput.value = "Optimal Top-Dressing Nutrient Application Window";
      msgInput.value = "Weather conditions are optimal for secondary nutrient / top-dressing application. Apply dosage as per schedule during low-wind morning hours.";
    }
  };

  window.submitStaffOfficerAlert = async function(e, advisoryId) {
    e.preventDefault();
    const btn = document.getElementById("btnSubmitOfficerAlert");
    const statusBox = document.getElementById("oaAlertStatusMsg");
    const title = document.getElementById("oaAlertTitle").value.trim();
    const message = document.getElementById("oaAlertMessage").value.trim();
    const severity = document.getElementById("oaAlertSeverity").value;

    if (!title || !message) {
      alert("Please provide both alert title and message.");
      return;
    }

    if (btn) { btn.disabled = true; btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Sending...'; }
    if (statusBox) statusBox.style.display = "none";

    try {
      const res = await api(`/api/officer/advisories/${advisoryId}/send-alert`, {
        method: "POST",
        body: JSON.stringify({ title, message, severity, category: "officer_alert" })
      });

      if (!res.ok) {
        if (statusBox) {
          statusBox.style.display = "block";
          statusBox.innerHTML = `<span style="color:#dc2626;font-size:0.84rem;font-weight:600"><i class="fa-solid fa-circle-exclamation"></i> ${esc(res.data?.error || 'Failed to send alert')}</span>`;
        }
        if (btn) { btn.disabled = false; btn.innerHTML = '<i class="fa-solid fa-paper-plane"></i> Send Alert to Farmer'; }
        return;
      }

      if (typeof showAlert === "function") showAlert("success", "Alert sent successfully! Visible immediately on farmer's dashboard.");
      else alert("Alert sent successfully to farmer!");

      window.closeStaffDetailModal();
      if (typeof loadStaffManagementRecords === "function") {
        loadStaffManagementRecords(true);
      }
    } catch (err) {
      alert("Error sending alert: " + err.message);
      if (btn) { btn.disabled = false; btn.innerHTML = '<i class="fa-solid fa-paper-plane"></i> Send Alert to Farmer'; }
    }
  };


  /**
   * ==============================================================================
   * DEDICATED REPLY WORKFLOW FOR COMMUNITY FARMER
   * ==============================================================================
   */
  window.staffMgmtOpenReply = async function (mod, id) {
    const modalHost = document.getElementById("staffReplyModalContainer");
    if (!modalHost) return;

    modalHost.innerHTML = `
      <div class="ag-modal" id="staffReplyModal" style="display:flex">
        <div class="ag-modal-dialog" style="max-width:820px">
          <header>
            <h2><i class="fa-solid fa-reply" style="color:#1b5e20"></i> Loading Question Thread...</h2>
            <button class="ag-modal-close" onclick="window.closeStaffReplyModal()">&times;</button>
          </header>
          <div class="ag-modal-content" style="text-align:center;padding:40px">
            <i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#1b5e20;margin-bottom:12px"></i>
            <p>Fetching farmer question and complete conversation thread...</p>
          </div>
        </div>
      </div>
    `;

    try {
      const res = await api(`/api/management/community_farmer/record/${id}`);
      if (!res.ok) {
        modalHost.querySelector(".ag-modal-content").innerHTML = `
          <div class="fd-error">
            <i class="fa-solid fa-triangle-exclamation"></i>
            <div><b>Failed to load conversation:</b> ${esc(res.data.error || "Unable to fetch thread.")}</div>
          </div>
        `;
        return;
      }

      const rec = res.data.record || {};
      const messages = rec.messages || [];
      const user = (typeof getSessionUser === "function" ? getSessionUser() : null) || window.user || { name: "Staff Member", role: staffState.currentRole };

      // Render Dedicated Reply Workspace
      modalHost.innerHTML = `
        <div class="ag-modal" id="staffReplyModal" style="display:flex">
          <div class="ag-modal-dialog" style="max-width:840px">
            <header>
              <div style="display:flex;align-items:center;gap:12px">
                <div style="width:38px;height:38px;border-radius:10px;background:#1b5e20;color:#fff;display:grid;place-items:center;font-size:1.1rem">
                  <i class="fa-solid fa-reply"></i>
                </div>
                <div>
                  <h2 style="font-size:1.2rem;margin:0">Reply to Farmer Inquiry #${rec.id}</h2>
                  <small style="color:var(--muted,#64748b)">Farmer: <b>${esc(rec.farmer_name)}</b> &bull; Crop: <b>${esc(rec.crop_name || 'All Crops')}</b> &bull; ${esc(rec.farming_location || rec.location_name || 'Karnataka')}</small>
                </div>
              </div>
              <button class="ag-modal-close" onclick="window.closeStaffReplyModal()">&times;</button>
            </header>
            <div class="ag-modal-content" style="max-height:80vh;overflow-y:auto;padding:20px">
              
              <!-- Original Question Card -->
              <div style="background:#f0fdf4;border:2px solid #86efac;border-radius:12px;padding:16px;margin-bottom:18px">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:6px;flex-wrap:wrap;gap:8px">
                  <div style="display:flex;align-items:center;gap:8px">
                    <span class="role-chip farmer"><i class="fa-solid fa-wheat-awn"></i> Farmer Question</span>
                    <span style="font-weight:700;color:#166534;font-size:0.88rem">${esc(rec.farmer_name)}</span>
                  </div>
                  <small style="color:#15803d;font-weight:600"><i class="fa-regular fa-clock"></i> Submitted: ${fmtDate(rec.created_at)}</small>
                </div>
                <h3 style="margin:6px 0 8px 0;font-size:1.05rem;color:#14532d">${esc(rec.subject)}</h3>
                <div style="font-size:0.92rem;color:#1e293b;line-height:1.5;background:#ffffff;padding:12px 14px;border-radius:8px;border:1px solid #bbf7d0">
                  ${esc(messages.length > 0 ? messages[0].message_text : (rec.question || rec.subject))}
                </div>
              </div>

              <!-- Complete Conversation History Section -->
              <div style="margin-bottom:20px">
                <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
                  <h4 style="margin:0;font-size:0.95rem;font-weight:800;color:#334155">
                    <i class="fa-solid fa-comments" style="color:#1b5e20"></i> Conversation History (${messages.length} messages)
                  </h4>
                  <small style="color:var(--muted,#64748b)">Chronological order &bull; Official records preserved</small>
                </div>

                <div id="staffReplyHistory" style="display:flex;flex-direction:column;gap:10px;max-height:280px;overflow-y:auto;padding-right:6px">
                  ${messages.map(m => `
                    <div style="background:#fff;border:1px solid ${m.sender_role === 'farmer' ? '#cbd5e1' : '#86efac'};border-left:4px solid ${m.sender_role === 'farmer' ? '#3b82f6' : (m.sender_role === 'officer' ? '#1b5e20' : '#7e57c2')};border-radius:10px;padding:12px 16px">
                      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;flex-wrap:wrap;gap:6px">
                        <div style="display:flex;align-items:center;gap:8px">
                          <span class="role-chip ${m.sender_role}">${m.sender_role.toUpperCase()}</span>
                          <b style="font-size:0.86rem;color:#0f172a">${esc(m.sender_name)}</b>
                        </div>
                        <small style="color:var(--muted,#64748b);font-weight:600">${fmtDate(m.created_at)}</small>
                      </div>
                      <div style="font-size:0.9rem;color:#334155;white-space:pre-wrap;line-height:1.45">${esc(m.message_text)}</div>
                    </div>
                  `).join('')}
                </div>
              </div>

              <!-- Reply Input Composer Panel -->
              <div style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:12px;padding:16px">
                <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;flex-wrap:wrap;gap:8px">
                  <div style="display:flex;align-items:center;gap:8px">
                    <span class="role-chip ${user.role}"><i class="fa-solid fa-user-check"></i> Responding as ${user.role.toUpperCase()}</span>
                    <b style="font-size:0.9rem;color:#0f172a">${esc(user.name)}</b>
                  </div>
                  <div style="display:flex;align-items:center;gap:6px">
                    <label style="font-size:0.8rem;font-weight:700;color:#475569">Set Status:</label>
                    <select id="staffReplyStatusSelect" class="ag-input" style="padding:4px 8px;font-size:0.8rem">
                      <option value="answered" ${rec.status === 'answered' ? 'selected' : ''}>Officer Answered</option>
                      <option value="in_progress" ${rec.status === 'in_progress' ? 'selected' : ''}>In Progress</option>
                      <option value="waiting_for_farmer" ${rec.status === 'waiting_for_farmer' ? 'selected' : ''}>Waiting for Farmer</option>
                      <option value="resolved" ${rec.status === 'resolved' ? 'selected' : ''}>Mark Resolved</option>
                      <option value="closed" ${rec.status === 'closed' ? 'selected' : ''}>Close Question</option>
                    </select>
                  </div>
                </div>

                <div class="input-wrapper" style="margin-bottom:12px">
                  <textarea id="staffReplyMessageInput" class="ag-input" rows="4" placeholder="Type your clear agricultural guidance and response for ${esc(rec.farmer_name)}..." style="width:100%;font-size:0.92rem;line-height:1.45;padding:12px;border:1px solid #94a3b8;border-radius:8px" required minlength="3"></textarea>
                </div>

                <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px">
                  <small style="color:var(--muted,#64748b)"><i class="fa-solid fa-shield-halved"></i> Response is persistently recorded under your authenticated identity.</small>
                  <div style="display:flex;gap:8px">
                    <button class="fd-btn ghost" onclick="window.closeStaffReplyModal()">Cancel</button>
                    <button class="fd-btn primary" id="staffReplySubmitBtn" onclick="window.staffMgmtSubmitReply(${rec.id})" style="background:#1b5e20;padding:9px 20px;font-weight:700">
                      <i class="fa-solid fa-paper-plane"></i> Send Reply
                    </button>
                  </div>
                </div>
              </div>

            </div>
          </div>
        </div>
      `;

      // Auto-focus reply input
      setTimeout(() => {
        const inp = document.getElementById("staffReplyMessageInput");
        if (inp) inp.focus();
      }, 100);

    } catch (e) {
      modalHost.querySelector(".ag-modal-content").innerHTML = `
        <div class="fd-error">
          <i class="fa-solid fa-triangle-exclamation"></i>
          <div><b>Error:</b> ${esc(e.message)}</div>
        </div>
      `;
    }
  };

  window.closeStaffReplyModal = function () {
    const modalHost = document.getElementById("staffReplyModalContainer");
    if (modalHost) modalHost.innerHTML = "";
  };

  /**
   * Submit reply to conversation thread
   */
  window.staffMgmtSubmitReply = async function (convId) {
    const textInp = document.getElementById("staffReplyMessageInput");
    const statusSel = document.getElementById("staffReplyStatusSelect");
    const btn = document.getElementById("staffReplySubmitBtn");
    if (!textInp) return;

    const messageText = textInp.value.trim();
    if (!messageText || messageText.length < 2) {
      toast("error", "Please write a reply message (minimum 2 characters).");
      textInp.focus();
      return;
    }

    const newStatus = statusSel ? statusSel.value : "answered";
    if (btn) {
      btn.disabled = true;
      btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Sending Reply...`;
    }

    try {
      const res = await api(`/api/management/community_farmer/record/${convId}/reply`, {
        method: "POST",
        body: JSON.stringify({
          message: messageText,
          status: newStatus
        })
      });

      if (!res.ok) {
        toast("error", res.data.error || "Failed to post reply.");
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = `<i class="fa-solid fa-paper-plane"></i> Send Reply`;
        }
        return;
      }

      toast("success", "Official reply successfully sent to the farmer!");
      textInp.value = "";

      // Append new reply message to the history in place
      const historyBox = document.getElementById("staffReplyHistory");
      if (historyBox && res.data.reply) {
        const rep = res.data.reply;
        const msgDiv = document.createElement("div");
        msgDiv.style = `background:#fff;border:1px solid #86efac;border-left:4px solid #1b5e20;border-radius:10px;padding:12px 16px;animation:fadeIn 0.3s ease;`;
        msgDiv.innerHTML = `
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;flex-wrap:wrap;gap:6px">
            <div style="display:flex;align-items:center;gap:8px">
              <span class="role-chip ${rep.sender_role}">${rep.sender_role.toUpperCase()}</span>
              <b style="font-size:0.86rem;color:#0f172a">${esc(rep.sender_name)}</b>
            </div>
            <small style="color:var(--muted,#64748b);font-weight:600">${fmtDate(rep.created_at)}</small>
          </div>
          <div style="font-size:0.9rem;color:#334155;white-space:pre-wrap;line-height:1.45">${esc(rep.message_text)}</div>
        `;
        historyBox.appendChild(msgDiv);
        historyBox.scrollTop = historyBox.scrollHeight;
      }

      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-paper-plane"></i> Send Another Reply`;
      }

      // Refresh management table in background
      loadStaffManagementRecords(true);

    } catch (e) {
      toast("error", "Network error posting reply: " + e.message);
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-paper-plane"></i> Send Reply`;
      }
    }
  };

  /**
   * ==============================================================================
   * DEDICATED REPLY WORKFLOW FOR COMMUNITY FORUM DISCUSSIONS
   * ==============================================================================
   */
  window.staffMgmtOpenForumReply = async function (id) {
    const modalHost = document.getElementById("staffForumReplyModalContainer") || document.getElementById("staffReplyModalContainer");
    if (!modalHost) return;

    modalHost.innerHTML = `
      <div class="ag-modal" id="staffForumReplyModal" style="display:flex">
        <div class="ag-modal-dialog" style="max-width:860px">
          <header>
            <h2><i class="fa-solid fa-comments" style="color:#2e7d32"></i> Loading Forum Discussion Thread...</h2>
            <button class="ag-modal-close" onclick="window.closeStaffForumReplyModal()">&times;</button>
          </header>
          <div class="ag-modal-content" style="text-align:center;padding:40px">
            <i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;margin-bottom:12px"></i>
            <p>Fetching discussion question, farmer details, and complete conversation history...</p>
          </div>
        </div>
      </div>
    `;

    try {
      const res = await api(`/api/management/forum/record/${id}`);
      if (!res.ok) {
        modalHost.querySelector(".ag-modal-content").innerHTML = `
          <div class="fd-error">
            <i class="fa-solid fa-triangle-exclamation"></i>
            <div><b>Failed to load discussion:</b> ${esc(res.data.error || "Unable to fetch discussion thread.")}</div>
          </div>
        `;
        return;
      }

      const rec = res.data.record || {};
      const replies = rec.replies || [];
      const user = (typeof getSessionUser === "function" ? getSessionUser() : null) || window.user || { name: "Staff Member", role: staffState.currentRole };

      // Render Dedicated Forum Reply Workspace
      modalHost.innerHTML = `
        <div class="ag-modal" id="staffForumReplyModal" style="display:flex">
          <div class="ag-modal-dialog" style="max-width:880px">
            <header>
              <div style="display:flex;align-items:center;gap:12px">
                <div style="width:40px;height:40px;border-radius:10px;background:#2e7d32;color:#fff;display:grid;place-items:center;font-size:1.15rem">
                  <i class="fa-solid fa-comments"></i>
                </div>
                <div>
                  <h2 style="font-size:1.2rem;margin:0">Reply to Farmer’s Discussion #${rec.id}</h2>
                  <small style="color:var(--muted,#64748b)">Topic: <b>${esc(rec.title)}</b> &bull; Category: <span class="badge" style="background:#e8f5e9;color:#2e7d32;font-size:0.75rem">${esc(rec.category)}</span></small>
                </div>
              </div>
              <button class="ag-modal-close" onclick="window.closeStaffForumReplyModal()">&times;</button>
            </header>
            <div class="ag-modal-content" style="max-height:80vh;overflow-y:auto;padding:20px">

              <!-- Farmer & Discussion Information Card -->
              <div style="background:#f8faf8;border:1px solid #d1fae5;border-radius:12px;padding:16px;margin-bottom:18px">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px;flex-wrap:wrap;gap:8px">
                  <div style="display:flex;align-items:center;gap:8px">
                    <span class="role-chip ${rec.author_role || 'farmer'}"><i class="fa-solid fa-user"></i> ${(rec.author_role || 'farmer').toUpperCase()}</span>
                    <b style="font-size:0.95rem;color:#1e293b">${esc(rec.author_name || 'Community Member')}</b>
                  </div>
                  <small style="color:#15803d;font-weight:600"><i class="fa-regular fa-clock"></i> Submitted: ${fmtDate(rec.created_at)}</small>
                </div>

                <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(200px, 1fr));gap:10px;font-size:0.84rem;color:#475569;margin-bottom:12px;background:#fff;padding:10px 14px;border-radius:8px;border:1px solid #e2e8f0">
                  <div><i class="fa-solid fa-phone" style="color:#16a34a"></i> Phone: <b>${esc(rec.author_phone || 'Member Profile')}</b></div>
                  <div><i class="fa-solid fa-location-dot" style="color:#16a34a"></i> Location: <b>${esc(rec.author_location || 'Karnataka, India')}</b></div>
                  <div><i class="fa-solid fa-envelope" style="color:#16a34a"></i> Email: <b>${esc(rec.author_email || '—')}</b></div>
                  <div><i class="fa-solid fa-comments" style="color:#16a34a"></i> Replies Count: <b>${rec.reply_count || replies.length}</b></div>
                </div>

                <!-- Selected Question / Discussion Content -->
                <div style="border-left:4px solid #2e7d32;padding-left:14px">
                  <h3 style="margin:0 0 6px 0;font-size:1.05rem;color:#14532d">${esc(rec.title)}</h3>
                  <div style="font-size:0.92rem;color:#1e293b;line-height:1.55;background:#ffffff;padding:12px 14px;border-radius:8px;border:1px solid #bbf7d0;white-space:pre-wrap">${esc(rec.content)}</div>
                </div>
              </div>

              <!-- Complete Conversation History Section -->
              <div style="margin-bottom:20px">
                <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
                  <h4 style="margin:0;font-size:0.95rem;font-weight:800;color:#334155">
                    <i class="fa-solid fa-comments" style="color:#2e7d32"></i> Complete Discussion History (${replies.length} replies)
                  </h4>
                  <small style="color:var(--muted,#64748b)">Chronological order &bull; Official records preserved</small>
                </div>

                <div id="staffForumReplyHistory" style="display:flex;flex-direction:column;gap:10px;max-height:280px;overflow-y:auto;padding-right:6px">
                  ${replies.length === 0 ? `
                    <div style="text-align:center;padding:24px;background:#f8fafc;border-radius:8px;border:1px dashed #cbd5e1;color:var(--muted,#64748b);font-size:0.86rem">
                      <i class="fa-solid fa-comment-dots" style="font-size:1.4rem;margin-bottom:6px;display:block;color:#94a3b8"></i>
                      No replies posted in this discussion yet. Be the first to provide agricultural guidance.
                    </div>
                  ` : replies.map(r => `
                    <div style="background:#fff;border:1px solid ${(r.is_official || ['officer','admin'].includes(r.user_role)) ? '#86efac' : '#cbd5e1'};border-left:4px solid ${(r.is_official || ['officer','admin'].includes(r.user_role)) ? '#2e7d32' : '#3b82f6'};border-radius:10px;padding:12px 16px">
                      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;flex-wrap:wrap;gap:6px">
                        <div style="display:flex;align-items:center;gap:8px">
                          <span class="role-chip ${r.user_role || 'farmer'}">${(r.user_role || 'farmer').toUpperCase()}</span>
                          <b style="font-size:0.86rem;color:#0f172a">${esc(r.user_name || 'Community Member')}</b>
                          ${(r.is_official || ['officer','admin'].includes(r.user_role)) ? `
                            <span class="ag-officer-badge" style="background:#e8f5e9;color:#1b5e20;border:1px solid #a5d6a7;padding:2px 8px;border-radius:12px;font-size:0.72rem;font-weight:700">
                              <i class="fa-solid fa-shield-halved"></i> Official Guidance
                            </span>
                          ` : ''}
                        </div>
                        <small style="color:var(--muted,#64748b);font-weight:600">${fmtDate(r.created_at)}</small>
                      </div>
                      <div style="font-size:0.9rem;color:#334155;white-space:pre-wrap;line-height:1.45">${esc(r.content)}</div>
                    </div>
                  `).join('')}
                </div>
              </div>

              <!-- Reply Input Composer Panel -->
              <div style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:12px;padding:16px">
                <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;flex-wrap:wrap;gap:8px">
                  <div style="display:flex;align-items:center;gap:8px">
                    <span class="role-chip ${user.role}"><i class="fa-solid fa-user-check"></i> Responding as ${user.role.toUpperCase()}</span>
                    <b style="font-size:0.9rem;color:#0f172a">${esc(user.name)}</b>
                  </div>
                  <span class="ag-officer-badge" style="background:#e8f5e9;color:#1b5e20;border:1px solid #a5d6a7;padding:3px 10px;border-radius:12px;font-size:0.75rem;font-weight:700">
                    <i class="fa-solid fa-certificate"></i> Official Government Agriculture Advisory
                  </span>
                </div>

                <div class="input-wrapper" style="margin-bottom:12px">
                  <textarea id="staffForumReplyMessageInput" class="ag-input" rows="4" placeholder="Type your clear agricultural guidance, scientific recommendation, or response for ${esc(rec.author_name || 'the farmer')}..." style="width:100%;font-size:0.92rem;line-height:1.45;padding:12px;border:1px solid #94a3b8;border-radius:8px" required minlength="3"></textarea>
                </div>

                <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px">
                  <small style="color:var(--muted,#64748b)"><i class="fa-solid fa-shield-halved"></i> Response is persistently recorded in the central database under your authenticated identity.</small>
                  <div style="display:flex;gap:8px">
                    <button class="fd-btn ghost" onclick="window.closeStaffForumReplyModal()">Cancel</button>
                    <button class="fd-btn primary" id="staffForumReplySubmitBtn" onclick="window.staffMgmtSubmitForumReply(${rec.id})" style="background:#2e7d32;padding:9px 22px;font-weight:700">
                      <i class="fa-solid fa-paper-plane"></i> Send Reply
                    </button>
                  </div>
                </div>
              </div>

            </div>
          </div>
        </div>
      `;

      setTimeout(() => {
        const inp = document.getElementById("staffForumReplyMessageInput");
        if (inp) inp.focus();
      }, 100);

    } catch (e) {
      modalHost.querySelector(".ag-modal-content").innerHTML = `
        <div class="fd-error">
          <i class="fa-solid fa-triangle-exclamation"></i>
          <div><b>Error:</b> ${esc(e.message)}</div>
        </div>
      `;
    }
  };

  window.closeStaffForumReplyModal = function () {
    const modalHost = document.getElementById("staffForumReplyModalContainer") || document.getElementById("staffReplyModalContainer");
    if (modalHost) modalHost.innerHTML = "";
  };

  /**
   * Submit reply to forum discussion
   */
  window.staffMgmtSubmitForumReply = async function (postId) {
    const textInp = document.getElementById("staffForumReplyMessageInput");
    const btn = document.getElementById("staffForumReplySubmitBtn");
    if (!textInp) return;

    const messageText = textInp.value.trim();
    if (!messageText || messageText.length < 3) {
      toast("error", "Please write a reply message (minimum 3 characters).");
      textInp.focus();
      return;
    }

    if (btn) {
      btn.disabled = true;
      btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Sending Reply...`;
    }

    try {
      const res = await api(`/api/management/forum/record/${postId}/reply`, {
        method: "POST",
        body: JSON.stringify({
          message: messageText
        })
      });

      if (!res.ok) {
        toast("error", res.data.error || "Failed to post reply.");
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = `<i class="fa-solid fa-paper-plane"></i> Send Reply`;
        }
        return;
      }

      toast("success", "Official reply successfully saved and published to the discussion!");
      textInp.value = "";

      // Append new reply message to the history in place
      const historyBox = document.getElementById("staffForumReplyHistory");
      if (historyBox && res.data.reply) {
        const rep = res.data.reply;
        // If there was an empty placeholder, remove it
        if (historyBox.children.length === 1 && historyBox.innerText.includes("No replies posted")) {
          historyBox.innerHTML = "";
        }
        const msgDiv = document.createElement("div");
        msgDiv.style = `background:#fff;border:1px solid #86efac;border-left:4px solid #2e7d32;border-radius:10px;padding:12px 16px;animation:fadeIn 0.3s ease;`;
        msgDiv.innerHTML = `
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;flex-wrap:wrap;gap:6px">
            <div style="display:flex;align-items:center;gap:8px">
              <span class="role-chip ${rep.user_role || rep.author_role || 'officer'}">${(rep.user_role || rep.author_role || 'officer').toUpperCase()}</span>
              <b style="font-size:0.86rem;color:#0f172a">${esc(rep.user_name || rep.author_name)}</b>
              <span class="ag-officer-badge" style="background:#e8f5e9;color:#1b5e20;border:1px solid #a5d6a7;padding:2px 8px;border-radius:12px;font-size:0.72rem;font-weight:700">
                <i class="fa-solid fa-shield-halved"></i> Official Guidance
              </span>
            </div>
            <small style="color:var(--muted,#64748b);font-weight:600">${fmtDate(rep.created_at)}</small>
          </div>
          <div style="font-size:0.9rem;color:#334155;white-space:pre-wrap;line-height:1.45">${esc(rep.content)}</div>
        `;
        historyBox.appendChild(msgDiv);
        historyBox.scrollTop = historyBox.scrollHeight;
      }

      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-paper-plane"></i> Send Reply`;
      }

      // Refresh management table in background
      loadStaffManagementRecords(true);

    } catch (e) {
      toast("error", "Network error posting reply: " + e.message);
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-paper-plane"></i> Send Reply`;
      }
    }
  };

  /**
   * ==============================================================================
   * DEDICATED EDIT WORKFLOW (FOR AUTHORIZED STAFF)
   * ==============================================================================
   */
  window.staffMgmtOpenEdit = async function (mod, id) {
    const modalHost = document.getElementById("staffEditModalContainer");
    if (!modalHost) return;

    modalHost.innerHTML = `
      <div class="ag-modal" id="staffEditModal" style="display:flex">
        <div class="ag-modal-dialog" style="max-width:720px">
          <header>
            <h2><i class="fa-solid fa-pen-to-square" style="color:#2e7d32"></i> Loading Record For Editing...</h2>
            <button class="ag-modal-close" onclick="window.closeStaffEditModal()">&times;</button>
          </header>
          <div class="ag-modal-content" style="text-align:center;padding:40px">
            <i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;margin-bottom:12px"></i>
            <p>Fetching existing record values...</p>
          </div>
        </div>
      </div>
    `;

    try {
      const res = await api(`/api/management/${mod}/record/${id}`);
      if (!res.ok) {
        modalHost.querySelector(".ag-modal-content").innerHTML = `
          <div class="fd-error">
            <i class="fa-solid fa-triangle-exclamation"></i>
            <div><b>Failed to load record for editing:</b> ${esc(res.data.error || "Unable to fetch record.")}</div>
          </div>
        `;
        return;
      }

      const rec = res.data.record || {};
      const cfg = MODULE_CONFIG[mod] || {};

      // Build Form Inputs per module
      let formFieldsHtml = '';

      if (mod === "community_farmer") {
        formFieldsHtml = `
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Question Status *</span>
              <select id="editField_status" class="ag-input" style="width:100%;margin-top:4px">
                <option value="open" ${rec.status === 'open' ? 'selected' : ''}>Open Question</option>
                <option value="in_progress" ${rec.status === 'in_progress' ? 'selected' : ''}>In Progress</option>
                <option value="answered" ${rec.status === 'answered' ? 'selected' : ''}>Officer Answered</option>
                <option value="waiting_for_farmer" ${rec.status === 'waiting_for_farmer' ? 'selected' : ''}>Waiting for Farmer</option>
                <option value="resolved" ${rec.status === 'resolved' ? 'selected' : ''}>Resolved</option>
                <option value="closed" ${rec.status === 'closed' ? 'selected' : ''}>Closed</option>
              </select>
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Priority Level *</span>
              <select id="editField_priority" class="ag-input" style="width:100%;margin-top:4px">
                <option value="low" ${rec.priority === 'low' ? 'selected' : ''}>Low</option>
                <option value="normal" ${rec.priority === 'normal' || !rec.priority ? 'selected' : ''}>Normal</option>
                <option value="high" ${rec.priority === 'high' ? 'selected' : ''}>High Priority</option>
                <option value="urgent" ${rec.priority === 'urgent' ? 'selected' : ''}>Urgent / Critical</option>
              </select>
            </label>
          </div>
          <div style="margin-top:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Category *</span>
              <select id="editField_category" class="ag-input" style="width:100%;margin-top:4px">
                <option value="Crop Health & Pest Issues" ${rec.category === 'Crop Health & Pest Issues' ? 'selected' : ''}>Crop Health & Pest Issues</option>
                <option value="Fertilizer & Soil Management" ${rec.category === 'Fertilizer & Soil Management' ? 'selected' : ''}>Fertilizer & Soil Management</option>
                <option value="Weather Impact & Risk" ${rec.category === 'Weather Impact & Risk' ? 'selected' : ''}>Weather Impact & Risk</option>
                <option value="Government Schemes & Subsidies" ${rec.category === 'Government Schemes & Subsidies' ? 'selected' : ''}>Government Schemes & Subsidies</option>
                <option value="Mandi & Pricing Advice" ${rec.category === 'Mandi & Pricing Advice' ? 'selected' : ''}>Mandi & Pricing Advice</option>
                <option value="Irrigation & Water Planning" ${rec.category === 'Irrigation & Water Planning' ? 'selected' : ''}>Irrigation & Water Planning</option>
                <option value="Seed & Variety Selection" ${rec.category === 'Seed & Variety Selection' ? 'selected' : ''}>Seed & Variety Selection</option>
                <option value="General Farming Practice" ${rec.category === 'General Farming Practice' ? 'selected' : ''}>General Farming Practice</option>
              </select>
            </label>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Crop Name</span>
              <input type="text" id="editField_crop_name" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.crop_name || '')}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Farming Location / Village</span>
              <input type="text" id="editField_farming_location" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.farming_location || rec.location_name || '')}">
            </label>
          </div>
          <div style="margin-top:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Subject / Title *</span>
              <input type="text" id="editField_subject" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.subject || '')}" required minlength="3">
            </label>
          </div>
        `;
      } else if (mod === "mandi") {
        formFieldsHtml = `
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Commodity Name *</span>
              <input type="text" id="editField_commodity" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.commodity || '')}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Variety / Grade</span>
              <input type="text" id="editField_variety" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.variety || '')}">
            </label>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">APMC Mandi Yard *</span>
              <input type="text" id="editField_mandi" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.mandi || '')}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">District</span>
              <input type="text" id="editField_district" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.district || '')}">
            </label>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-top:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Verified Modal Price *</span>
              <input type="text" id="editField_modal_price" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.modal_price || '')}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Min Price</span>
              <input type="text" id="editField_min_price" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.min_price || '')}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Max Price</span>
              <input type="text" id="editField_max_price" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.max_price || '')}">
            </label>
          </div>
        `;
      } else if (mod === "schemes") {
        formFieldsHtml = `
          <label style="display:block;margin-bottom:12px">
            <span style="font-size:0.8rem;font-weight:700">Scheme Title *</span>
            <input type="text" id="editField_title" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.title || '')}" required>
          </label>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Category</span>
              <input type="text" id="editField_category" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.category || '')}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Department</span>
              <input type="text" id="editField_department" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.department || '')}">
            </label>
          </div>
          <label style="display:block;margin-bottom:12px">
            <span style="font-size:0.8rem;font-weight:700">Benefits & Subsidy</span>
            <textarea id="editField_benefits" class="ag-input" rows="3" style="width:100%;margin-top:4px">${esc(rec.benefits || '')}</textarea>
          </label>
          <label style="display:block">
            <span style="font-size:0.8rem;font-weight:700">Eligibility Criteria</span>
            <textarea id="editField_eligibility" class="ag-input" rows="2" style="width:100%;margin-top:4px">${esc(rec.eligibility || '')}</textarea>
          </label>
        `;
      } else if (mod === "marketplace") {
        formFieldsHtml = `
          <label style="display:block;margin-bottom:12px">
            <span style="font-size:0.8rem;font-weight:700">Listing Title *</span>
            <input type="text" id="editField_title" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.title || '')}" required>
          </label>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Category</span>
              <input type="text" id="editField_category" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.category || '')}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Brand / Provider</span>
              <input type="text" id="editField_brand" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.brand || '')}">
            </label>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-bottom:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Min Price (₹)</span>
              <input type="number" step="any" id="editField_price_min" class="ag-input" style="width:100%;margin-top:4px" value="${rec.price_min != null ? rec.price_min : ''}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Max Price (₹)</span>
              <input type="number" step="any" id="editField_price_max" class="ag-input" style="width:100%;margin-top:4px" value="${rec.price_max != null ? rec.price_max : ''}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Availability</span>
              <select id="editField_availability" class="ag-input" style="width:100%;margin-top:4px">
                <option value="available" ${rec.availability === 'available' ? 'selected' : ''}>In Stock</option>
                <option value="limited" ${rec.availability === 'limited' ? 'selected' : ''}>Limited Stock</option>
                <option value="unavailable" ${rec.availability === 'unavailable' ? 'selected' : ''}>Out of Stock</option>
              </select>
            </label>
          </div>
          <label style="display:block">
            <span style="font-size:0.8rem;font-weight:700">Description</span>
            <textarea id="editField_description" class="ag-input" rows="3" style="width:100%;margin-top:4px">${esc(rec.description || '')}</textarea>
          </label>
        `;
      } else if (mod === "advisory" || mod === "personal_advisory") {
        formFieldsHtml = `
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Crop Name *</span>
              <input type="text" id="editField_crop_name" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.crop_name || '')}" required>
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Crop Stage *</span>
              <input type="text" id="editField_crop_stage" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.crop_stage || '')}" required>
            </label>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Soil Type</span>
              <input type="text" id="editField_soil_type" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.soil_type || '')}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Water Supply / Irrigation</span>
              <input type="text" id="editField_water_supply" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.water_supply || '')}">
            </label>
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px">
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Farming Location / Village</span>
              <input type="text" id="editField_location_name" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.location_name || '')}">
            </label>
            <label style="display:block">
              <span style="font-size:0.8rem;font-weight:700">Workflow / Review Status *</span>
              <select id="editField_workflow_status" class="ag-input" style="width:100%;margin-top:4px">
                <option value="advisory_generated" ${rec.workflow_status === 'advisory_generated' ? 'selected' : ''}>Advisory Generated</option>
                <option value="officer_assistance_requested" ${rec.workflow_status === 'officer_assistance_requested' ? 'selected' : ''}>Officer Assistance Requested</option>
                <option value="officer_responded" ${rec.workflow_status === 'officer_responded' ? 'selected' : ''}>Officer Responded</option>
                <option value="resolved" ${rec.workflow_status === 'resolved' ? 'selected' : ''}>Resolved</option>
              </select>
            </label>
          </div>
        `;
      } else {
        // Generic editor for other modules
        formFieldsHtml = `
          <label style="display:block;margin-bottom:12px">
            <span style="font-size:0.8rem;font-weight:700">Record Title / Identifier *</span>
            <input type="text" id="editField_title" class="ag-input" style="width:100%;margin-top:4px" value="${esc(rec.title || rec.subject || rec.crop || rec.crop_name || '')}" required>
          </label>
          <label style="display:block">
            <span style="font-size:0.8rem;font-weight:700">Content / Guidelines / Message</span>
            <textarea id="editField_content" class="ag-input" rows="4" style="width:100%;margin-top:4px">${esc(rec.content || rec.message || rec.symptoms || rec.top_crops_summary || rec.raw_content || '')}</textarea>
          </label>
        `;
      }

      modalHost.innerHTML = `
        <div class="ag-modal" id="staffEditModal" style="display:flex">
          <div class="ag-modal-dialog" style="max-width:740px">
            <header>
              <div style="display:flex;align-items:center;gap:10px">
                <div style="width:36px;height:36px;border-radius:8px;background:${cfg.color};color:#fff;display:grid;place-items:center">
                  <i class="fa-solid fa-pen-to-square"></i>
                </div>
                <div>
                  <h2 style="font-size:1.15rem;margin:0">Edit ${esc(cfg.name)} Record #${rec.id}</h2>
                  <small style="color:var(--muted,#64748b)">Update record values with central database audit tracking</small>
                </div>
              </div>
              <button class="ag-modal-close" onclick="window.closeStaffEditModal()">&times;</button>
            </header>
            <div class="ag-modal-content" style="padding:20px">
              <form id="staffEditForm" onsubmit="event.preventDefault(); window.staffMgmtSubmitEdit('${mod}', ${rec.id});">
                ${formFieldsHtml}
                <div style="margin-top:20px;padding-top:14px;border-top:1px solid var(--line,#e2e8f0);display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px">
                  <small style="color:var(--muted,#64748b)"><i class="fa-solid fa-clock"></i> Changes are audited with your identity and exact timestamp.</small>
                  <div style="display:flex;gap:8px">
                    <button type="button" class="fd-btn ghost" onclick="window.closeStaffEditModal()">Cancel</button>
                    <button type="submit" class="fd-btn primary" id="staffEditSaveBtn" style="background:${cfg.color}">
                      <i class="fa-solid fa-floppy-disk"></i> Save Changes
                    </button>
                  </div>
                </div>
              </form>
            </div>
          </div>
        </div>
      `;

    } catch (e) {
      modalHost.querySelector(".ag-modal-content").innerHTML = `
        <div class="fd-error">
          <i class="fa-solid fa-triangle-exclamation"></i>
          <div><b>Error:</b> ${esc(e.message)}</div>
        </div>
      `;
    }
  };

  window.closeStaffEditModal = function () {
    const modalHost = document.getElementById("staffEditModalContainer");
    if (modalHost) modalHost.innerHTML = "";
  };

  /**
   * Submit edited record values to backend PUT endpoint
   */
  window.staffMgmtSubmitEdit = async function (mod, id) {
    const btn = document.getElementById("staffEditSaveBtn");
    const payload = {};

    // Collect all inputs starting with editField_
    document.querySelectorAll("[id^='editField_']").forEach(inp => {
      const fieldKey = inp.id.replace("editField_", "");
      payload[fieldKey] = inp.value;
    });

    if (btn) {
      btn.disabled = true;
      btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Saving...`;
    }

    try {
      const res = await api(`/api/management/${mod}/record/${id}`, {
        method: "PUT",
        body: JSON.stringify(payload)
      });

      if (!res.ok) {
        toast("error", res.data.error || "Failed to update record.");
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = `<i class="fa-solid fa-floppy-disk"></i> Save Changes`;
        }
        return;
      }

      toast("success", res.data.message || "Record successfully updated!");
      try { localStorage.setItem('agri_data_updated', Date.now().toString()); } catch (e) {}
      window.closeStaffEditModal();

      // Refresh management table immediately
      loadStaffManagementRecords();

    } catch (e) {
      toast("error", "Network error updating record: " + e.message);
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-floppy-disk"></i> Save Changes`;
      }
    }
  };

  /**
   * Delete a record (Soft-delete with audit logging)
   */
  window.staffMgmtDelete = async function (mod, id) {
    const reason = window.prompt("Reason for deleting this record? (Recorded in audit trail):", "Authorized administrative removal");
    if (reason === null) return; // User cancelled prompt

    try {
      const res = await api(`/api/management/${mod}/record/${id}`, {
        method: "DELETE",
        body: JSON.stringify({ reason: reason.trim() || "Authorized removal by staff" })
      });

      if (!res.ok) {
        toast("error", res.data.error || "Failed to delete record.");
        return;
      }

      toast("success", res.data.message || "Record soft-deleted and removed from active farmer views.");
      try { localStorage.setItem('agri_data_updated', Date.now().toString()); } catch (e) {}
      loadStaffManagementRecords();
    } catch (e) {
      toast("error", "Network error during delete: " + e.message);
    }
  };

  /**
   * Restore a soft-deleted record (Admin only)
   */
  window.staffMgmtRestore = async function (mod, id) {
    if (!window.confirm(`Restore ${mod} record #${id} back to active status? It will immediately reappear in Farmer and Officer views.`)) {
      return;
    }

    try {
      const res = await api(`/api/management/${mod}/record/${id}/restore`, {
        method: "POST"
      });

      if (!res.ok) {
        toast("error", res.data.error || "Failed to restore record.");
        return;
      }

      toast("success", res.data.message || "Record successfully restored to active status.");
      try { localStorage.setItem('agri_data_updated', Date.now().toString()); } catch (e) {}
      loadStaffManagementRecords();
    } catch (e) {
      toast("error", "Network error during restore: " + e.message);
    }
  };

  /**
   * Fetch and display module audit trail
   */
  async function loadStaffModuleAudit() {
    const mod = staffState.currentModule;
    const host = document.getElementById("mgmtAuditContainer");
    if (!host) return;

    host.innerHTML = `
      <div style="text-align:center;padding:30px;color:var(--muted,#64748b)">
        <i class="fa-solid fa-spinner fa-spin" style="font-size:1.6rem;color:#7e57c2;margin-bottom:10px"></i>
        <p>Fetching chronological audit trail from central database...</p>
      </div>
    `;

    try {
      const res = await api(`/api/management/${mod}/audit`);
      if (!res.ok) {
        host.innerHTML = `
          <div class="fd-error">
            <i class="fa-solid fa-triangle-exclamation"></i>
            <div>Failed to load audit history: ${esc(res.data.error || "Audit query failed.")}</div>
          </div>
        `;
        return;
      }

      const logs = res.data.audit_logs || [];
      if (!logs.length) {
        host.innerHTML = `
          <div style="text-align:center;padding:36px;color:var(--muted,#64748b)">
            <i class="fa-solid fa-clipboard-check" style="font-size:2rem;color:#94a3b8;margin-bottom:8px"></i>
            <p>No modification, reply, or deletion audit records logged yet for this module.</p>
          </div>
        `;
        return;
      }

      host.innerHTML = `
        <div class="fd-tablewrap">
          <table class="fd-table">
            <thead>
              <tr>
                <th style="width:160px">Date &amp; Time</th>
                <th>Staff User</th>
                <th>Role</th>
                <th>Action</th>
                <th>Target Record</th>
                <th>Details &amp; Reason</th>
              </tr>
            </thead>
            <tbody>
              ${logs.map(l => `
                <tr>
                  <td style="white-space:nowrap;font-weight:600">${fmtDate(l.timestamp)}</td>
                  <td><b>${esc(l.user_name)}</b></td>
                  <td><span class="role-chip ${l.user_role}">${esc(l.user_role)}</span></td>
                  <td>
                    <span class="ag-status-pill ${l.action === 'DELETE' ? 'danger' : (l.action === 'RESTORE' || l.action === 'COMMUNITY_REPLY' ? 'success' : 'in-progress')}">
                      ${esc(l.action)}
                    </span>
                  </td>
                  <td><b>#${esc(l.entity_id || '—')}</b></td>
                  <td><small>${esc(l.details || '—')}</small></td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>
      `;
    } catch (e) {
      host.innerHTML = `<div class="fd-error">Error loading audit logs: ${esc(e.message)}</div>`;
    }
  }

  /**
   * Load module-specific operational workspace
   */
  function loadStaffModuleWorkspace() {
    const mod = staffState.currentModule;
    const role = staffState.currentRole;
    const host = document.getElementById("mgmtWorkspaceContainer");
    if (!host) return;

    if (mod === "marketplace") {
      if (typeof window.renderOfficerAgriStore === "function") {
        window.renderOfficerAgriStore(role);
      } else if (typeof window.staffMarketplacePage === "function") {
        host.innerHTML = window.staffMarketplacePage();
        if (typeof window.initStaffMarketplace === "function") window.initStaffMarketplace();
      }
    } else if (mod === "community_farmer" || mod === "community_forum") {
      if (typeof window.staffCommunityFarmerPage === "function") {
        host.innerHTML = window.staffCommunityFarmerPage(role);
        if (typeof window.initStaffCommunityFarmer === "function") window.initStaffCommunityFarmer(role);
      }
    } else if (mod === "schemes") {
      if (typeof window.officerSchemesPage === "function" && role === "officer") {
        host.innerHTML = window.officerSchemesPage({ name: "Government Schemes", color: "#1565c0", icon: "fa-landmark" });
        if (typeof window.officerSchemesInitPage === "function") window.officerSchemesInitPage();
      } else if (typeof window.schemesPage === "function") {
        host.innerHTML = window.schemesPage({ name: "Government Schemes", color: "#1565c0", icon: "fa-landmark" });
        if (typeof window.initSchemesModule === "function") window.initSchemesModule();
      }
    } else if (mod === "mandi") {
      if (typeof window.officerMandiPage === "function" && role === "officer") {
        host.innerHTML = window.officerMandiPage({ name: "APMC / Mandi Rates", color: "#e65100", icon: "fa-chart-line" });
        if (typeof window.officerMandiInitPage === "function") window.officerMandiInitPage();
      } else if (typeof window.mandiPage === "function") {
        host.innerHTML = window.mandiPage({ name: "APMC / Mandi Rates", color: "#e65100", icon: "fa-chart-line" });
        if (typeof window.mandiInitPage === "function") window.mandiInitPage();
      }
    } else if (mod === "advisory" || mod === "personal_advisory") {
      if (typeof window.officerAdvisoryPage === "function" && role === "officer") {
        host.innerHTML = window.officerAdvisoryPage({ name: "Personal Advisory", color: "#0f766e", icon: "fa-clipboard-check" });
        if (typeof window.officerAdvisoryInitPage === "function") window.officerAdvisoryInitPage();
      } else if (typeof window.adminAdvisoryPage === "function" && role === "admin") {
        host.innerHTML = window.adminAdvisoryPage({ name: "Personal Advisory", color: "#0f766e", icon: "fa-clipboard-check" });
        if (typeof window.adminAdvisoryInitPage === "function") window.adminAdvisoryInitPage();
      } else {
        host.innerHTML = `
          <div class="ag-panel">
            <h4>Personal Advisory Operational Review</h4>
            <p style="color:var(--muted,#64748b)">Detailed agronomic guidance workspace active.</p>
          </div>
        `;
      }
    } else if (mod === "cropmatch") {
      if (typeof window.cropMatchPage === "function") {
        host.innerHTML = window.cropMatchPage();
        if (typeof window.maybeInitCropMatch === "function") window.maybeInitCropMatch("cropmatch");
      }
    } else {
      host.innerHTML = `
        <div class="ag-panel">
          <p style="color:var(--muted,#64748b)">Interactive workspace active. Use the Managed Database Records tab to view, inspect, delete, and restore items.</p>
        </div>
      `;
    }
  }

})();
