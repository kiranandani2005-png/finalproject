/* Personal Farmer Advisory UI v2: two modes, persistent records only. */
(function () {
  const paEsc = (value) => {
    const node = document.createElement("div");
    node.textContent = value == null ? "" : String(value);
    return node.innerHTML;
  };
  const paFmt = (value) => value ? String(value).replace("T", " ").slice(0, 16) : "—";
  const paState = {
    mode: "new_crop",
    options: { advisory_types: ["new_crop", "growing_crop"], soil_types: [], water_supply_types: [] },
    location: null,
    soilFiles: { 1: null, 2: null },
    uploadedSoilImages: [],
    locTimer: null,
    searchTimer: null,
    refreshTimer: null,
    detailId: null,
    refreshing: false,
    lastAdvisoryId: null,
    history: { q: "", type: "", status: "", page: 1, pageSize: 10, total: 0, pages: 1, summary: null, hasQuery: false },
  };
  const paModeLabel = (mode) => mode === "growing_crop" ? "Already Growing Crop" : "Start New Crop";
  const paWorkflowLabel = (status) => ({
    new: "Submitted",
    advisory_generated: "Advisory Generated",
    ai_advisory_generated: "Advisory Generated",
    officer_assistance_requested: "Officer Assistance Requested",
    officer_responded: "Officer Responded",
    resolved: "Completed",
  }[status] || status || "Advisory Generated");
  const paWorkflowChip = (status) => ({
    new: "grey",
    advisory_generated: "blue",
    ai_advisory_generated: "blue",
    officer_assistance_requested: "amber",
    officer_responded: "teal",
    resolved: "green",
  }[status] || "blue");
  window.__paState = paState;
  window.__paModeLabel = paModeLabel;
  window.__paWorkflowLabel = paWorkflowLabel;
  window.__paWorkflowChip = paWorkflowChip;
  window.__paEsc = paEsc;
  window.__paFmt = paFmt;
})();

/* Page skeleton part A: header + mode cards + board host. */
(function () {
  window.personalAdvisoryPage = function (feature) {
    return `
      <div class="fd-ph"><div class="ic" style="background:${feature.color}"><i class="fa-solid ${feature.icon}"></i></div>
        <div><h2>Personal Farmer Advisory</h2><p>Choose your crop situation, save the request, and track verified advisories.</p></div>
      </div>
      <div id="paMain">
        <div class="fd-panel pa-modes" style="margin-bottom:18px">
          <div class="fd-panel-h"><div class="ic" style="background:#dcfce7;color:#15803d"><i class="fa-solid fa-seedling"></i></div><h3>How is your crop placed?</h3></div>
          <div class="pa-mode-grid">
            <button type="button" id="paModeNew" class="pa-mode-card active" onclick="personalAdvisorySetMode('new_crop')">
              <span class="pa-mode-ic" style="background:#dcfce7;color:#15803d"><i class="fa-solid fa-sprout"></i></span>
              <span class="pa-mode-tx"><b>Start New Crop</b><small>Planning a fresh sowing with soil, water and location details.</small></span>
              <span class="pa-mode-tick"><i class="fa-solid fa-circle-check"></i></span>
            </button>
            <button type="button" id="paModeGrowing" class="pa-mode-card" onclick="personalAdvisorySetMode('growing_crop')">
              <span class="pa-mode-ic" style="background:#e0f2fe;color:#0369a1"><i class="fa-solid fa-wheat-awn"></i></span>
              <span class="pa-mode-tx"><b>Already Growing Crop</b><small>Crop is in the field — adds the crop start date.</small></span>
              <span class="pa-mode-tick"><i class="fa-solid fa-circle-check"></i></span>
            </button>
          </div>
        </div>
        <div class="fd-panel" style="margin-bottom:18px;border-left:4px solid #0f766e">
          <div class="fd-panel-h"><div class="ic" style="background:#ccfbf1;color:#0f766e"><i class="fa-solid fa-bullhorn"></i></div><div><h3>Current Advisory Board</h3><small id="paFarmerName" style="color:#64748b"></small></div></div>
          <div id="paBoard"><p style="color:#64748b">Loading your advisory board…</p></div>
        </div>
        ` + window.__paFormHtml + window.__paHistoryHtml + `
      </div>
      <div id="paDetail" style="display:none"></div>`;
  };
})();

/* Page skeleton part B: compact form (no stage/planting/lat/lon fields). */
(function () {
  window.__paFormHtml = `
        <div class="fd-panel pa-form-panel" style="margin-bottom:18px">
          <div class="fd-panel-h"><div class="ic" style="background:#e0f2fe;color:#0369a1"><i class="fa-solid fa-file-pen"></i></div><div><h3 id="paFormTitle">Personal Farmer Advisory Request</h3><p style="margin:2px 0 0;color:#64748b;font-size:.82rem">Scientifically verified advisory using ICAR regional crop calendar, FAO-56 crop water requirements, and live weather.</p></div></div>
          <form id="paForm" class="pa-form" autocomplete="off">
            <div class="pa-field"><label for="paCrop">Crop name *</label><input id="paCrop" class="dz-input" required minlength="2" placeholder="e.g. Paddy, Wheat, Maize, Cotton, Tomato" list="paCropOptions"><datalist id="paCropOptions"></datalist></div>
            <div class="pa-field"><label for="paVariety">Crop Variety / Hybrid (Optional)</label><input id="paVariety" class="dz-input" placeholder="e.g. BPT 5204, Jaya, Hybrid 900M"></div>
            <div class="pa-field" id="paStartDateWrap" style="display:none"><label for="paStartDate">Actual Sowing / Planting Date *</label><input id="paStartDate" class="dz-input" type="date"><small class="pa-hint">Past or current date when crop was planted in your field.</small></div>
            
            <div class="pa-field"><label for="paState">State *</label>
              <select id="paState" class="dz-input">
                <option value="Karnataka" selected>Karnataka</option>
                <option value="Tamil Nadu">Tamil Nadu</option>
                <option value="Andhra Pradesh">Andhra Pradesh</option>
                <option value="Telangana">Telangana</option>
                <option value="Maharashtra">Maharashtra</option>
                <option value="Punjab">Punjab</option>
                <option value="Haryana">Haryana</option>
                <option value="Uttar Pradesh">Uttar Pradesh</option>
                <option value="Madhya Pradesh">Madhya Pradesh</option>
                <option value="Gujarat">Gujarat</option>
                <option value="Rajasthan">Rajasthan</option>
                <option value="Bihar">Bihar</option>
                <option value="West Bengal">West Bengal</option>
                <option value="Kerala">Kerala</option>
                <option value="Odisha">Odisha</option>
              </select>
            </div>
            <div class="pa-field"><label for="paDistrict">District (Optional / Auto-filled)</label><input id="paDistrict" class="dz-input" placeholder="e.g. Belagavi, Dharwad, Mysuru"></div>
            <div class="pa-field"><label for="paVillage">Village / Taluk (Optional)</label><input id="paVillage" class="dz-input" placeholder="e.g. Gokak, Chikkodi, Bailhongal"></div>
            <div class="pa-field pa-span2"><label for="paLocation">Farming Location / Village Search *</label>
              <input id="paLocation" class="dz-input" required minlength="2" placeholder="Search Karnataka village, taluk, district, or city…" autocomplete="off">
              <div id="paLocResults" class="pa-suggest" style="display:none"></div>
              <small class="pa-hint" id="paLocHint">Pick a result — coordinates resolve automatically.</small>
            </div>

            <div class="pa-field"><label for="paSoil">Soil type * <small style="font-weight:400;color:#64748b">(Verified classification)</small></label>
              <select id="paSoil" class="dz-input" required>
                <option value="">Select soil type…</option>
              </select>
            </div>
            <div class="pa-field"><label for="paIrrigationMethod">Irrigation Method *</label>
              <select id="paIrrigationMethod" class="dz-input" required>
                <option value="Drip">Drip Irrigation (90% Efficiency)</option>
                <option value="Sprinkler">Sprinkler Irrigation (75% Efficiency)</option>
                <option value="Furrow">Furrow Irrigation (60% Efficiency)</option>
                <option value="Flood / basin" selected>Flood / Basin (50% Efficiency)</option>
                <option value="Rain-fed">Rain-fed (No artificial irrigation)</option>
              </select>
            </div>
            <div class="pa-field"><label for="paLandArea">Land Area *</label><input id="paLandArea" type="number" step="0.1" min="0.1" max="10000" value="1.0" class="dz-input" required></div>
            <div class="pa-field"><label for="paLandAreaUnit">Area Unit *</label>
              <select id="paLandAreaUnit" class="dz-input">
                <option value="acres" selected>Acres</option>
                <option value="hectares">Hectares</option>
              </select>
            </div>

            <div class="pa-field pa-span2"><label>Water supply sources <small style="font-weight:400;color:#64748b">(Select all that apply)</small></label>
              <div id="paWaterChecks" class="pa-water-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:6px;margin-top:4px">
              </div>
            </div>
            <div class="pa-field pa-span2"><label>Soil photos (optional, stored only — no analysis claimed)</label>
              <div class="pa-soil-grid">
                <div class="pa-soil-slot"><div class="pa-soil-prev" id="paSoilPrev1"><i class="fa-solid fa-mountain-sun"></i><span>Soil Photo 1</span></div>
                  <div class="pa-soil-btns"><button type="button" class="fd-btn ghost sm" onclick="document.getElementById('paSoilFile1').click()"><i class="fa-solid fa-upload"></i> Upload</button><button type="button" class="fd-btn ghost sm danger" id="paSoilRemove1" style="display:none" onclick="personalAdvisorySoilRemove(1)">Remove</button></div>
                  <input type="file" id="paSoilFile1" accept="image/jpeg,image/png,image/webp" style="display:none"></div>
                <div class="pa-soil-slot"><div class="pa-soil-prev" id="paSoilPrev2"><i class="fa-solid fa-mountain-sun"></i><span>Soil Photo 2</span></div>
                  <div class="pa-soil-btns"><button type="button" class="fd-btn ghost sm" onclick="document.getElementById('paSoilFile2').click()"><i class="fa-solid fa-upload"></i> Upload</button><button type="button" class="fd-btn ghost sm danger" id="paSoilRemove2" style="display:none" onclick="personalAdvisorySoilRemove(2)">Remove</button></div>
                  <input type="file" id="paSoilFile2" accept="image/jpeg,image/png,image/webp" style="display:none"></div>
              </div>
            </div>
            <div class="pa-field pa-span2"><label for="paNotes">Specific Questions / Advisory Requirements</label><textarea id="paNotes" class="dz-input" rows="2" placeholder="Specific questions, pest/weed observations, previous crop, or specific advice needed from the agricultural officer"></textarea></div>
            <div class="pa-actions pa-span2"><button class="fd-btn primary" type="submit"><i class="fa-solid fa-calculator"></i> Generate Scientific Crop Advisory</button><small id="paSubmitNote" style="color:#64748b"></small></div>
          </form>
        </div>`;
  window.__paHistoryHtml = `
        <div class="fd-panel" id="paHistorySection">
          <div class="fd-panel-h">
            <div class="ic" style="background:#f1f5f9;color:#334155"><i class="fa-solid fa-clock-rotate-left"></i></div>
            <div>
              <h3>Advisory History</h3>
              <p style="margin:2px 0 0;color:#64748b;font-size:.82rem">Stored crop advisory requests for your farm, with real-time lifecycle tracking and officer guidance.</p>
            </div>
          </div>
          <div id="paHistorySummary" class="pa-history-summary" hidden></div>
          <div class="pa-history-bar">
            <div class="pa-search-wrap">
              <i class="fa-solid fa-magnifying-glass"></i>
              <input id="paHistorySearch" class="dz-input" placeholder="Search crop, location, soil, water supply, ID, status…" autocomplete="off">
              <button type="button" id="paHistorySearchClear" class="pa-search-clear" title="Clear search" style="display:none"><i class="fa-solid fa-xmark"></i></button>
            </div>
            <div class="pa-history-filters">
              <select id="paHistoryType" class="dz-input pa-history-filter" aria-label="Filter by advisory type">
                <option value="">All Crop Types</option>
                <option value="new_crop">Start New Crop</option>
                <option value="growing_crop">Already Growing Crop</option>
              </select>
              <select id="paHistoryStatus" class="dz-input pa-history-filter" aria-label="Filter by status">
                <option value="">All Statuses</option>
                <option value="active">Active Advisories</option>
                <option value="new">Submitted</option>
                <option value="advisory_generated">Advisory Generated</option>
                <option value="officer_assistance_requested">Officer Assistance Requested</option>
                <option value="officer_responded">Officer Responded</option>
                <option value="resolved">Completed</option>
              </select>
              <button type="button" id="paHistoryResetBtn" class="fd-btn ghost sm pa-filter-reset" title="Reset all filters" style="display:none" onclick="personalAdvisoryResetHistorySearch()">
                <i class="fa-solid fa-rotate-left"></i> Reset
              </button>
            </div>
          </div>
          <div id="paHistory" class="fd-tablewrap"><p style="color:#64748b">Loading saved advisory history…</p></div>
          <div id="paHistoryPager" class="pa-history-pager" hidden></div>
        </div>`;
  const paToken = () => {
    try { return sessionStorage.getItem("sa_token") || ""; } catch (e) { return ""; }
  };
  const paImgUrl = (base, id, slot) => `${base}/${id}/soil-image/${slot}?token=${encodeURIComponent(paToken())}`;
  window.__paToken = paToken;
  window.__paImgUrl = paImgUrl;
  const paChip = (status) => {
    const map = { completed: "grey", current: "blue", upcoming: "green", requires_attention: "red", delayed: "amber" };
    return map[status] || "grey";
  };
  window.__paChip = paChip;
  window.__paWorkflowChip = window.__paWorkflowChip || function (status) {
    return ({
      new: "grey", advisory_generated: "blue", ai_advisory_generated: "blue",
      officer_assistance_requested: "amber", officer_responded: "teal", resolved: "green",
    }[status] || "blue");
  };
  window.personalAdvisorySetMode = function (mode) {
    const paState = window.__paState;
    paState.mode = mode === "growing_crop" ? "growing_crop" : "new_crop";
    const wrap = document.getElementById("paStartDateWrap");
    if (wrap) wrap.style.display = paState.mode === "growing_crop" ? "" : "none";
    const start = document.getElementById("paStartDate");
    if (start && paState.mode !== "growing_crop") start.value = "";
    const title = document.getElementById("paFormTitle");
    if (title) title.textContent = "Request an Advisory — " + window.__paModeLabel(paState.mode);
    const cardNew = document.getElementById("paModeNew");
    const cardGrowing = document.getElementById("paModeGrowing");
    if (cardNew) cardNew.classList.toggle("active", paState.mode === "new_crop");
    if (cardGrowing) cardGrowing.classList.toggle("active", paState.mode === "growing_crop");
  };
})();

/* Board + history rendering with type/start-date columns. */
(function () {
  const paEsc = window.__paEsc;
  const paFmt = window.__paFmt;
  function renderBoard(board, sourceStatus) {
    const host = document.getElementById("paBoard");
    if (!host) return;
    const latest = board.advisories || [];
    const guidance = board.officer_guidance || [];
    const satellite = (sourceStatus && sourceStatus.satellite) || {};
    const cards = latest.length ? latest.map((item) => {
      const next = (board.active_alerts || []).find((alert) => alert.advisory_id === item.id);
      return `
      <div style="border:1px solid #e2e8f0;border-radius:10px;padding:10px;margin-bottom:8px">
        <b>${paEsc(item.crop_name)}</b> <small>· ${paEsc(window.__paModeLabel(item.advisory_type))}</small><br>
        <small>${paEsc(item.location_name)} · ${paEsc(paFmt(item.created_at))}</small><br>
        <small>Stage: ${paEsc(item.calculated_stage || item.reported_crop_stage || "not determined")} · ${paEsc(window.__paWorkflowLabel(item.workflow_status))}</small>
        ${item.farmer_question ? `<p style="margin:5px 0;font-size:.84rem">Question: ${paEsc(item.farmer_question)}</p>` : ""}
        <small>${next ? `Next attention: ${paEsc(next.title)}${next.expected_date ? ` · ${paEsc(next.expected_date)}` : ""}` : "No verified dated crop activity is configured for this record."}</small>
        <button class="fd-btn ghost sm" style="margin-top:6px" onclick="personalAdvisoryShowDetail(${item.id})">Open advisory</button>
      </div>`;}).join("") : `<p style="color:#64748b">No advisory requests yet. Choose a mode above and save your first request.</p>`;
    const officer = guidance.length ? `<div style="margin-top:10px"><b>Latest officer guidance</b>${guidance.slice(0, 2).map((g) => `<p style="margin:6px 0;font-size:.86rem;color:#334155"><b>${paEsc(g.guidance_type)}</b> — ${paEsc((g.content || "").slice(0, 120))}</p>`).join("")}</div>` : "";
    const source = (satellite.status === "not_configured" || satellite.status === "unavailable")
      ? "Satellite data is not configured, so none is used in these records."
      : `Satellite provider: ${paEsc(satellite.provider || "none")} · ${paEsc(satellite.status || "unknown")}.`;
    const ruleEngine = board.rule_engine || {};
    const boardAlerts = ruleEngine.alerts || [];
    const boardAlertText = boardAlerts.length
      ? boardAlerts.map((entry) => `Request #${entry.advisory_id}: ` + entry.alerts.map((alert) => `${alert.title} (${alert.severity})`).join("; ")).join(" | ")
      : (ruleEngine.message || "No timing flags from stored forecasts.");
    // Persistent alerts for this farmer, straight from advisory_alerts.
    const active = board.active_alerts || [];
    const openAlerts = active.length
      ? `<div style="margin-top:12px"><b><i class="fa-solid fa-bell" style="color:#b45309"></i> ${active.length} active alert${active.length === 1 ? "" : "s"}</b>
          <ul style="margin:8px 0 0;padding-left:20px;display:grid;gap:6px">${active.slice(0, 6).map((x) => `<li style="font-size:.85rem"><span class="fd-chip ${{ urgent: "red", high: "red", watch: "amber", info: "blue" }[x.severity] || "blue"}">${paEsc(x.severity)}</span> <b>${paEsc(x.title)}</b><br><small style="color:#64748b">${paEsc(x.crop_name || "")} · ${paEsc(x.location_name || "")}${x.expected_date ? " · " + paEsc(x.expected_date) : ""} · ${paEsc(x.status)}</small>
            <button class="fd-btn ghost sm" onclick="personalAdvisoryShowDetail(${x.advisory_id})">Open</button></li>`).join("")}</ul>
          ${active.length > 6 ? `<small style="color:#64748b">+${active.length - 6} more</small>` : ""}</div>`
      : `<div style="margin-top:12px"><b><i class="fa-solid fa-circle-check" style="color:#15803d"></i> No active alerts</b><p style="margin:4px 0 0;font-size:.82rem;color:#64748b">Upcoming activities and weather-sensitive warnings appear here automatically.</p></div>`;
    host.innerHTML = `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px"><div>${cards}</div><div style="padding:12px;border-radius:10px;background:#fffbeb"><strong><i class="fa-solid fa-circle-info"></i> Evidence status</strong><p style="margin:8px 0;color:#475569;font-size:.86rem">${source}</p><p style="margin:0;color:#475569;font-size:.86rem">${paEsc(boardAlertText)}</p>${openAlerts}</div></div>${officer}`;
  }
  function cropCell(a) {
    const soil = (a.soil_type || "").trim() || "Soil not set";
    const water = (a.water_supply || "").trim() || "Water not set";
    return `
      <div class="pa-crop-cell">
        <span class="pa-crop-name">${paEsc(a.crop_name || "—")}</span>
        <div class="pa-crop-tags">
          <span class="pa-subtag soil" title="Soil type"><i class="fa-solid fa-layer-group"></i> ${paEsc(soil)}</span>
          <span class="pa-subtag water" title="Water supply"><i class="fa-solid fa-droplet"></i> ${paEsc(water)}</span>
        </div>
      </div>`;
  }
  function locationCell(a) {
    const name = (a.location_name || "—").trim();
    const detail = (a.location_detail || "").trim();
    if (detail && detail.toLowerCase() !== name.toLowerCase()) {
      return `<div class="pa-loc-cell"><b class="pa-loc-name">${paEsc(name)}</b><small class="pa-loc-detail" title="${paEsc(detail)}"><i class="fa-solid fa-location-dot"></i> ${paEsc(detail)}</small></div>`;
    }
    return `<div class="pa-loc-cell"><b class="pa-loc-name">${paEsc(name)}</b></div>`;
  }
  function typeCell(a) {
    const isGrowing = a.advisory_type === "growing_crop";
    const typeBadge = isGrowing
      ? `<span class="fd-chip teal pa-type-badge"><i class="fa-solid fa-wheat-awn"></i> Already Growing Crop</span>`
      : `<span class="fd-chip green pa-type-badge"><i class="fa-solid fa-sprout"></i> Start New Crop</span>`;
    const statusLabel = a.crop_status_label || (isGrowing ? "" : "Planning Stage");
    const statusBadge = statusLabel
      ? `<div class="pa-crop-status" title="Current Crop Lifecycle Status"><i class="fa-solid fa-clock-rotate-left"></i> ${paEsc(statusLabel)}</div>`
      : "";
    return `<div class="pa-type-cell">${typeBadge}${statusBadge}</div>`;
  }
  function startDateCell(a) {
    if (a.advisory_type === "growing_crop" && a.crop_start_date) {
      return `<div class="pa-date-cell"><b class="pa-date-val">${paEsc(a.crop_start_date)}</b><small class="pa-date-lbl">Actual start</small></div>`;
    }
    if (a.has_planned_start_date && a.crop_start_date) {
      return `<div class="pa-date-cell"><span class="pa-date-muted">Not started</span><small class="pa-date-lbl">Planned: ${paEsc(a.crop_start_date)}</small></div>`;
    }
    return `<div class="pa-date-cell"><span class="pa-date-muted">Not started</span></div>`;
  }
  function requestedCell(a) {
    const formatted = a.created_at ? paFmt(a.created_at) : "—";
    return `<div class="pa-req-cell"><span>${paEsc(formatted)}</span></div>`;
  }
  function statusCell(a) {
    const st = a.workflow_status || "new";
    const chipClass = window.__paWorkflowChip(st);
    const label = window.__paWorkflowLabel(st);
    return `<span class="fd-chip ${chipClass} pa-status-chip">${paEsc(label)}</span>`;
  }
  function guidanceCell(a) {
    const count = Number(a.active_guidance_count || 0);
    if (count > 0) {
      return `<button type="button" class="pa-guidance-btn has-guidance" title="Click to view officer guidance for request #${a.id}" onclick="personalAdvisoryShowDetail(${a.id}, null, 'guidance')"><i class="fa-solid fa-user-doctor"></i> ${count}</button>`;
    }
    return `<span class="pa-guidance-btn is-zero" title="No officer guidance yet">0</span>`;
  }
  function actionCell(a) {
    return `<div style="display:flex;gap:6px;align-items:center">
      <button type="button" class="fd-btn ghost sm pa-view-action" title="View complete report for request #${a.id}" onclick="personalAdvisoryShowDetail(${a.id})"><i class="fa-solid fa-eye"></i> View</button>
      <button type="button" class="fd-btn ghost sm" title="Edit crop details for request #${a.id}" onclick="event.stopPropagation();personalAdvisoryOpenEditModal(${a.id})"><i class="fa-solid fa-pen-to-square"></i> Edit</button>
    </div>`;
  }
  function renderHistorySummary(summary) {
    const host = document.getElementById("paHistorySummary");
    if (!host) return;
    if (!summary) { host.hidden = true; host.innerHTML = ""; return; }
    host.hidden = false;
    const currentStatus = (window.__paState && window.__paState.history && window.__paState.history.status) || "";
    const items = [
      { key: "", label: "Total Advisories", value: summary.total || 0, icon: "fa-layer-group", colorClass: "c-total" },
      { key: "active", label: "Active Advisories", value: summary.active || 0, icon: "fa-seedling", colorClass: "c-active" },
      { key: "resolved", label: "Completed Advisories", value: summary.completed || 0, icon: "fa-circle-check", colorClass: "c-completed" },
      { key: "pending", label: "Pending / Processing", value: summary.pending || 0, icon: "fa-hourglass-half", colorClass: "c-pending" },
    ];
    host.innerHTML = items.map((item) => {
      const isSelected = (item.key === "" && !currentStatus && !window.__paState.history.q && !window.__paState.history.type) ||
                         (item.key && (currentStatus === item.key || (item.key === "pending" && (currentStatus === "new" || currentStatus === "officer_assistance_requested"))));
      return `
        <div class="pa-history-stat ${item.colorClass} ${isSelected ? 'is-selected' : ''}" role="button" tabindex="0" title="Click to filter by ${paEsc(item.label)}" onclick="personalAdvisoryFilterBySummary('${item.key}')">
          <span class="pa-history-stat-ic"><i class="fa-solid ${item.icon}"></i></span>
          <div class="pa-history-stat-body">
            <b>${paEsc(item.value)}</b>
            <small>${paEsc(item.label)}</small>
          </div>
        </div>`;
    }).join("");
  }
  function renderHistoryPager(meta) {
    const host = document.getElementById("paHistoryPager");
    if (!host) return;
    const pages = meta.pages || 1;
    const page = meta.page || 1;
    const total = meta.total || 0;
    if (total <= (meta.pageSize || 10) && pages <= 1) { host.hidden = true; host.innerHTML = ""; return; }
    host.hidden = false;
    host.innerHTML = `<small>Showing page ${paEsc(page)} of ${paEsc(pages)} · ${paEsc(total)} stored ${total === 1 ? "request" : "requests"}</small>
      <div class="pa-history-pager-btns">
        <button type="button" class="fd-btn ghost sm" ${page <= 1 ? "disabled" : ""} onclick="personalAdvisoryHistoryPage(${page - 1})"><i class="fa-solid fa-chevron-left"></i> Previous</button>
        <button type="button" class="fd-btn ghost sm" ${page >= pages ? "disabled" : ""} onclick="personalAdvisoryHistoryPage(${page + 1})">Next <i class="fa-solid fa-chevron-right"></i></button>
      </div>`;
  }
  function renderHistory(payload) {
    const host = document.getElementById("paHistory");
    if (!host) return;
    const list = Array.isArray(payload) ? payload : (payload && payload.advisories) || [];
    const meta = Array.isArray(payload) ? window.__paState.history : Object.assign(window.__paState.history, {
      total: payload.total !== undefined ? payload.total : list.length,
      page: payload.page || 1,
      pages: payload.pages || 1,
      pageSize: payload.page_size || window.__paState.history.pageSize,
      summary: payload.summary || window.__paState.history.summary,
    });
    renderHistorySummary(meta.summary);
    renderHistoryPager(meta);

    // Update reset button and search clear button visibility
    const resetBtn = document.getElementById("paHistoryResetBtn");
    const clearBtn = document.getElementById("paHistorySearchClear");
    const hasFilter = !!(meta.q || meta.type || meta.status);
    if (resetBtn) resetBtn.style.display = hasFilter ? "inline-flex" : "none";
    if (clearBtn) clearBtn.style.display = meta.q ? "inline-flex" : "none";

    if (!list.length) {
      if (hasFilter) {
        host.innerHTML = `<div class="fd-empty pa-empty-state">
          <div class="ei"><i class="fa-solid fa-magnifying-glass"></i></div>
          <h4>No matching advisory found</h4>
          <p>No stored requests match this search or filter. Your other advisory records remain safe and unchanged.</p>
          <button type="button" class="fd-btn primary sm" style="margin-top:12px" onclick="personalAdvisoryResetHistorySearch()"><i class="fa-solid fa-rotate-left"></i> Reset Filters</button>
        </div>`;
      } else {
        host.innerHTML = `<div class="fd-empty pa-empty-state">
          <div class="ei"><i class="fa-solid fa-clipboard-list"></i></div>
          <h4>No advisory requests yet</h4>
          <p>You have not created a Personal Farmer Advisory request yet. Saved requests stay in this history after refresh or logout.</p>
          <button type="button" class="fd-btn primary sm" style="margin-top:12px" onclick="personalAdvisoryFocusCreate()"><i class="fa-solid fa-plus"></i> Create New Advisory</button>
        </div>`;
      }
      return;
    }
    host.innerHTML = `<table class="fd-table pa-history-table">
      <thead>
        <tr>
          <th>Crop</th>
          <th>Location</th>
          <th>Type</th>
          <th>Start Date</th>
          <th>Requested</th>
          <th>Status</th>
          <th>Guidance</th>
          <th>Action</th>
        </tr>
      </thead>
      <tbody>${list.map((a) => `
        <tr>
          <td data-label="Crop">${cropCell(a)}</td>
          <td data-label="Location">${locationCell(a)}</td>
          <td data-label="Type">${typeCell(a)}</td>
          <td data-label="Start Date">${startDateCell(a)}</td>
          <td data-label="Requested">${requestedCell(a)}</td>
          <td data-label="Status">${statusCell(a)}</td>
          <td data-label="Guidance">${guidanceCell(a)}</td>
          <td data-label="Action">${actionCell(a)}</td>
        </tr>`).join("")}
      </tbody>
    </table>`;
  }

  window.personalAdvisoryResetHistorySearch = function () {
    const searchInput = document.getElementById("paHistorySearch");
    const typeSelect = document.getElementById("paHistoryType");
    const statusSelect = document.getElementById("paHistoryStatus");
    const clearBtn = document.getElementById("paHistorySearchClear");
    const resetBtn = document.getElementById("paHistoryResetBtn");
    if (searchInput) searchInput.value = "";
    if (typeSelect) typeSelect.value = "";
    if (statusSelect) statusSelect.value = "";
    if (clearBtn) clearBtn.style.display = "none";
    if (resetBtn) resetBtn.style.display = "none";
    window.__paState.history.q = "";
    window.__paState.history.type = "";
    window.__paState.history.status = "";
    window.__paState.history.page = 1;
    window.personalAdvisoryFetchHistory();
  };

  window.personalAdvisoryFilterBySummary = function (statusKey) {
    const statusSelect = document.getElementById("paHistoryStatus");
    if (statusSelect) statusSelect.value = statusKey;
    window.__paState.history.status = statusKey;
    window.__paState.history.page = 1;
    const resetBtn = document.getElementById("paHistoryResetBtn");
    if (resetBtn) resetBtn.style.display = statusKey ? "inline-flex" : "none";
    window.personalAdvisoryFetchHistory();
  };

  window.personalAdvisoryHistoryPage = async function (newPage) {
    if (newPage < 1) return;
    const state = window.__paState.history;
    if (newPage > (state.pages || 1)) return;
    state.page = newPage;
    await window.personalAdvisoryFetchHistory();
  };

  window.personalAdvisoryFocusCreate = function () {
    const formEl = document.getElementById("paFormPanel") || document.getElementById("paForm") || document.getElementById("paCrop");
    if (formEl) {
      formEl.scrollIntoView({ behavior: "smooth", block: "start" });
      const cropInput = document.getElementById("paCrop");
      if (cropInput) setTimeout(() => cropInput.focus(), 300);
    }
  };

  window.personalAdvisoryReloadHistory = function () {
    window.personalAdvisoryFetchHistory();
  };

  window.personalAdvisoryFetchHistory = async function () {
    const host = document.getElementById("paHistory");
    if (!host) return;
    const hState = window.__paState.history;
    const params = new URLSearchParams();
    if (hState.q) params.set("q", hState.q);
    if (hState.type) params.set("advisory_type", hState.type);
    if (hState.status) params.set("workflow_status", hState.status);
    params.set("page", hState.page || 1);
    params.set("page_size", hState.pageSize || 10);

    host.classList.add("pa-table-loading");
    try {
      const res = await api(`/api/farmer/advisories?${params.toString()}`);
      host.classList.remove("pa-table-loading");
      if (!res.ok) {
        host.innerHTML = `<div class="fd-empty pa-error-state">
          <div class="ei" style="background:#fee2e2;color:#b91c1c"><i class="fa-solid fa-triangle-exclamation"></i></div>
          <h4>Could not load advisory records</h4>
          <p>${paEsc((res.data && res.data.error) || "Could not retrieve your advisory records. Please retry.")}</p>
          <button type="button" class="fd-btn primary sm" onclick="personalAdvisoryReloadHistory()"><i class="fa-solid fa-rotate-right"></i> Retry Loading</button>
        </div>`;
        return;
      }
      renderHistory(res.data);
    } catch (err) {
      host.classList.remove("pa-table-loading");
      host.innerHTML = `<div class="fd-empty pa-error-state">
        <div class="ei" style="background:#fee2e2;color:#b91c1c"><i class="fa-solid fa-triangle-exclamation"></i></div>
        <h4>Network error</h4>
        <p>Unable to connect to the advisory service. Please check your network and retry.</p>
        <button type="button" class="fd-btn primary sm" onclick="personalAdvisoryReloadHistory()"><i class="fa-solid fa-rotate-right"></i> Retry Loading</button>
      </div>`;
    }
  };
  window.__paRenderBoard = renderBoard;
  window.__paRenderHistory = renderHistory;
})();

/* Load + location search + soil uploads (part 5a). */
(function () {
  const paEsc = window.__paEsc;
  const paState = window.__paState;
  async function loadPersonalAdvisory() {
    const [history, board, sources, options, profile] = await Promise.all([
      api("/api/farmer/advisories"), api("/api/farmer/advisory-board"),
      api("/api/farmer/advisory-sources/status"), api("/api/farmer/advisory-options"), api("/api/me")
    ]);
    if (!history.ok || !board.ok || !sources.ok) {
      const host = document.getElementById("paHistory");
      if (host) host.innerHTML = `<p style="color:#b91c1c">Could not retrieve your advisory records. Please retry.</p>`;
      return;
    }
    if (options.ok && options.data) {
      paState.options.soil_types = options.data.soil_types || [];
      paState.options.water_supply_types = options.data.water_supply_types || [];
      const soilSelect = document.getElementById("paSoil");
      if (soilSelect) {
        const curSoil = soilSelect.value;
        soilSelect.innerHTML = `<option value="">Select soil type…</option>` + paState.options.soil_types.map((s) => `<option value="${paEsc(s)}">${paEsc(s)}</option>`).join("");
        if (curSoil) soilSelect.value = curSoil;
      }
      const waterChecks = document.getElementById("paWaterChecks");
      if (waterChecks) {
        waterChecks.innerHTML = paState.options.water_supply_types.map((w, idx) => `
          <label style="display:flex;align-items:center;gap:6px;font-size:.82rem;cursor:pointer;background:#f8fafc;padding:5px 8px;border-radius:6px;border:1px solid #e2e8f0">
            <input type="checkbox" name="paWaterOption" value="${paEsc(w)}" style="cursor:pointer">
            <span>${paEsc(w)}</span>
          </label>
        `).join("");
      }
      const crops = [...new Set((history.data.advisories || []).map((a) => a.crop_name).filter(Boolean))];
      const cropList = document.getElementById("paCropOptions");
      if (cropList) cropList.innerHTML = crops.map((c) => `<option value="${paEsc(c)}">`).join("");
    }
    if (profile.ok && profile.data.user) {
      const farmerName = document.getElementById("paFarmerName");
      if (farmerName) farmerName.textContent = `Farmer: ${profile.data.user.name}`;
      const location = document.getElementById("paLocation");
      if (location && !location.value && !paState.location && profile.data.user.location) {
        location.value = profile.data.user.location === "-" ? "" : profile.data.user.location;
      }
    }
    // Crop Match hands off only the farmer-selected, non-coordinate inputs.
    // This stays in memory for the current authenticated session; the actual
    // advisory is still explicitly reviewed and persisted by this form.
    const cropMatchPrefill = window.__saAdvisoryPrefill;
    if (cropMatchPrefill) {
      const crop = document.getElementById("paCrop");
      const location = document.getElementById("paLocation");
      const soil = document.getElementById("paSoil");
      const water = document.getElementById("paWater");
      if (crop && cropMatchPrefill.crop_name) crop.value = cropMatchPrefill.crop_name;
      if (location && cropMatchPrefill.location_name) location.value = cropMatchPrefill.location_name;
      if (soil && cropMatchPrefill.soil_type) soil.value = cropMatchPrefill.soil_type;
      if (water && cropMatchPrefill.water_supply) water.value = cropMatchPrefill.water_supply;
      window.__saAdvisoryPrefill = null;
    }
    window.personalAdvisorySetMode(paState.mode);
    window.__paRenderBoard(board.data, sources.data);
    if (history.ok && history.data) {
      window.__paRenderHistory(history.data);
    } else {
      const hEl = document.getElementById("paHistory");
      if (hEl) {
        hEl.innerHTML = `<div class="fd-empty pa-error-state">
          <div class="ei" style="background:#fee2e2;color:#b91c1c"><i class="fa-solid fa-triangle-exclamation"></i></div>
          <h4>Could not load advisory records</h4>
          <p>We encountered an issue retrieving your advisory records. Please retry.</p>
          <button type="button" class="fd-btn primary sm" onclick="personalAdvisoryReloadHistory()"><i class="fa-solid fa-rotate-right"></i> Retry Loading</button>
        </div>`;
      }
    }
    if (!paState.refreshTimer) {
      paState.refreshTimer = window.setInterval(refreshVisibleAdvisory, 10 * 60 * 1000);
    }
  }

  async function refreshVisibleAdvisory() {
    if (paState.refreshing || document.visibilityState !== "visible") return;
    const main = document.getElementById("paMain");
    const detail = document.getElementById("paDetail");
    if (!main && !detail) {
      window.clearInterval(paState.refreshTimer);
      paState.refreshTimer = null;
      return;
    }
    paState.refreshing = true;
    try {
      if (detail && detail.style.display !== "none" && paState.detailId) {
        const scrollY = window.scrollY;
        await window.personalAdvisoryShowDetail(paState.detailId);
        window.scrollTo(0, scrollY);
      } else if (main && main.style.display !== "none") {
        const [board, sources] = await Promise.all([
          api("/api/farmer/advisory-board"), api("/api/farmer/advisory-sources/status"),
        ]);
        if (board.ok && sources.ok) window.__paRenderBoard(board.data, sources.data);
      }
    } finally {
      paState.refreshing = false;
    }
  }

  window.__paLoad = loadPersonalAdvisory;
  function setLocationSelection(item, inputEl, boxEl, hintEl) {
    paState.location = item;
    if (inputEl) inputEl.value = item.name;
    if (boxEl) boxEl.style.display = "none";
    if (hintEl) hintEl.textContent = `Selected: ${item.name}${item.location_detail ? " — " + item.location_detail : ""}. Coordinates resolve automatically.`;
    if (item.district) {
      const d = document.getElementById("paDistrict");
      if (d) d.value = item.district;
    } else if (item.location_detail) {
      const parts = item.location_detail.split(",");
      if (parts.length >= 2) {
        const d = document.getElementById("paDistrict");
        if (d && !d.value) d.value = parts[parts.length - 2].replace("District", "").replace("district", "").trim();
      }
    }
    if (item.village || item.taluk) {
      const v = document.getElementById("paVillage");
      if (v && !v.value) v.value = item.village || item.taluk;
    }
  }
  function bindLocationSearch() {
    const input = document.getElementById("paLocation");
    const box = document.getElementById("paLocResults");
    const hint = document.getElementById("paLocHint");
    if (!input || !box || input.dataset.bound) return;
    input.dataset.bound = "true";

    if (window.SmartAgriPlaces && window.SmartAgriPlaces.attach) {
      window.SmartAgriPlaces.attach({
        input: input,
        dropdown: box,
        onSelect: (item) => {
          setLocationSelection(item, input, box, hint);
        }
      });
      return;
    }

    const localPlaces = (typeof WX_PLACES_DB !== "undefined" && Array.isArray(WX_PLACES_DB)) ? WX_PLACES_DB : [];
    input.addEventListener("input", () => {
      const q = input.value.trim();
      paState.location = null;
      if (hint) hint.textContent = "Pick a result — coordinates resolve automatically.";
      if (q.length < 2) { box.style.display = "none"; box.innerHTML = ""; return; }
      const low = q.toLowerCase();
      const local = localPlaces.filter((p) => (p.name || "").toLowerCase().includes(low) || (p.sub || "").toLowerCase().includes(low)).slice(0, 6)
        .map((p) => ({ name: p.name, location_detail: p.sub || "", latitude: p.lat, longitude: p.lon, local: true }));
      const paint = (items) => {
        if (!items.length) { box.style.display = "none"; box.innerHTML = ""; return; }
        box.innerHTML = items.map((item, idx) => `<button type="button" class="pa-suggest-item" data-idx="${idx}"><b>${paEsc(item.name)}</b><small>${paEsc(item.location_detail || "")}${item.local ? " · saved place" : " · verified search"}</small></button>`).join("");
        box.style.display = "block";
        box.querySelectorAll(".pa-suggest-item").forEach((btn) => {
          btn.addEventListener("click", () => setLocationSelection(items[Number(btn.dataset.idx)], input, box, hint));
        });
      };
      paint(local);
      clearTimeout(paState.locTimer);
      if (q.length >= 3) {
        paState.locTimer = setTimeout(async () => {
          if (input.value.trim() !== q) return;
          const res = await api(`/api/farmer/advisory-location/search?q=${encodeURIComponent(q)}`);
          if (!res.ok || input.value.trim() !== q) return;
          const server = (res.data.results || []).map((r) => ({ name: r.name, location_detail: r.location_detail, latitude: r.latitude, longitude: r.longitude, local: false }));
          const merged = [...local];
          server.forEach((s) => { if (!merged.some((m) => m.name.toLowerCase() === s.name.toLowerCase())) merged.push(s); });
          paint(merged.slice(0, 8));
          if (!merged.length) { box.innerHTML = `<div class="pa-suggest-empty">No verified location found. Try village, taluk or district spelling.</div>`; box.style.display = "block"; }
        }, 300);
      }
    });
    document.addEventListener("click", (e) => {
      if (!box.contains(e.target) && e.target !== input) box.style.display = "none";
    });
  }
  window.__paBindLocation = bindLocationSearch;
})();

/* Submit handler (part 6a). */
(function () {
  const paState = window.__paState;
  function authHeaders() {
    let token = "";
    try { token = sessionStorage.getItem("sa_token") || ""; } catch (e) { token = ""; }
    return token ? { "Authorization": "Bearer " + token } : {};
  }
  async function uploadSoilImages(advisoryId, noteEl) {
    for (const slot of [1, 2]) {
      const file = paState.soilFiles[slot];
      if (!file) continue;
      const form = new FormData();
      form.append("slot", String(slot));
      form.append("image", file);
      let res;
      try {
        const raw = await fetch(`/api/farmer/advisories/${advisoryId}/soil-image`, { method: "POST", headers: authHeaders(), body: form });
        const data = await raw.json().catch(() => ({}));
        res = { ok: raw.ok, data };
      } catch (e) { res = { ok: false, data: { error: "Image upload failed." } }; }
      if (!res.ok) {
        if (noteEl) noteEl.textContent = res.data.error || `Soil Photo ${slot} could not be stored.`;
        return false;
      }
      paState.uploadedSoilImages = res.data.soil_images || paState.uploadedSoilImages;
    }
    return true;
  }
  window.__paUploadSoil = uploadSoilImages;
})();

/* Soil inputs + history search + submit + init (part 7). */
(function () {
  const paState = window.__paState;
  function bindSoilInputs() {
    [1, 2].forEach((slot) => {
      const file = document.getElementById("paSoilFile" + slot);
      if (!file || file.dataset.bound) return;
      file.dataset.bound = "true";
      file.addEventListener("change", () => {
        const picked = file.files && file.files[0];
        if (!picked) return;
        if (!/^image\/(jpeg|png|webp)$/.test(picked.type)) { if (typeof toast === "function") toast("error", "Soil photos must be JPG, PNG, or WEBP."); file.value = ""; return; }
        if (picked.size > 8 * 1024 * 1024) { if (typeof toast === "function") toast("error", "Soil photos must be under 8 MB."); file.value = ""; return; }
        paState.soilFiles[slot] = picked;
        const prev = document.getElementById("paSoilPrev" + slot);
        if (prev) { prev.innerHTML = ""; const img = document.createElement("img"); img.alt = "Soil Photo " + slot; img.src = URL.createObjectURL(picked); prev.appendChild(img); }
        const rm = document.getElementById("paSoilRemove" + slot);
        if (rm) rm.style.display = "";
      });
    });
  }
  window.__paBindSoil = bindSoilInputs;
  window.personalAdvisorySoilRemove = function (slot) {
    paState.soilFiles[slot] = null;
    const file = document.getElementById("paSoilFile" + slot);
    if (file) file.value = "";
    const prev = document.getElementById("paSoilPrev" + slot);
    if (prev) prev.innerHTML = `<i class="fa-solid fa-mountain-sun"></i><span>Soil Photo ${slot}</span>`;
    const rm = document.getElementById("paSoilRemove" + slot);
    if (rm) rm.style.display = "none";
  };
  function bindHistoryControls() {
    const input = document.getElementById("paHistorySearch");
    const typeSelect = document.getElementById("paHistoryType");
    const statusSelect = document.getElementById("paHistoryStatus");
    const clearBtn = document.getElementById("paHistorySearchClear");
    const resetBtn = document.getElementById("paHistoryResetBtn");

    const updateResetVisibility = () => {
      const hasFilter = !!((input && input.value.trim()) || (typeSelect && typeSelect.value) || (statusSelect && statusSelect.value));
      if (resetBtn) resetBtn.style.display = hasFilter ? "inline-flex" : "none";
      if (clearBtn) clearBtn.style.display = (input && input.value.trim()) ? "inline-flex" : "none";
    };

    if (input && !input.dataset.bound) {
      input.dataset.bound = "true";
      input.addEventListener("input", () => {
        updateResetVisibility();
        clearTimeout(paState.searchTimer);
        paState.searchTimer = setTimeout(() => {
          paState.history.q = input.value.trim();
          paState.history.page = 1;
          window.personalAdvisoryFetchHistory();
        }, 280);
      });
    }

    if (clearBtn && !clearBtn.dataset.bound) {
      clearBtn.dataset.bound = "true";
      clearBtn.addEventListener("click", () => {
        if (input) input.value = "";
        updateResetVisibility();
        paState.history.q = "";
        paState.history.page = 1;
        window.personalAdvisoryFetchHistory();
      });
    }

    if (typeSelect && !typeSelect.dataset.bound) {
      typeSelect.dataset.bound = "true";
      typeSelect.addEventListener("change", () => {
        updateResetVisibility();
        paState.history.type = typeSelect.value;
        paState.history.page = 1;
        window.personalAdvisoryFetchHistory();
      });
    }

    if (statusSelect && !statusSelect.dataset.bound) {
      statusSelect.dataset.bound = "true";
      statusSelect.addEventListener("change", () => {
        updateResetVisibility();
        paState.history.status = statusSelect.value;
        paState.history.page = 1;
        window.personalAdvisoryFetchHistory();
      });
    }
  }
  window.__paBindHistory = bindHistoryControls;
})();

/* Submit + init (part 8). */
(function () {
  const paState = window.__paState;
  function bindPersonalAdvisory() {
    const form = document.getElementById("paForm");
    if (!form || form.dataset.bound) return;
    form.dataset.bound = "true";
    window.__paBindLocation();
    window.__paBindSoil();
    window.__paBindHistory();
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const note = document.getElementById("paSubmitNote");
      const crop = document.getElementById("paCrop").value.trim();
      const locationText = document.getElementById("paLocation").value.trim();
      const soil = (document.getElementById("paSoil").value || "").trim();
      const checkedWaters = Array.from(document.querySelectorAll("input[name='paWaterOption']:checked")).map((cb) => cb.value);
      const water = checkedWaters.join(", ");
      const startDate = document.getElementById("paStartDate").value;
      if (note) note.textContent = "Saving request and retrieving verified weather…";
      if (!soil) {
        if (note) note.textContent = "Please select a soil type.";
        return;
      }
      if (paState.mode === "growing_crop" && !startDate) {
        if (note) note.textContent = "Crop start date is required for an already-growing crop.";
        return;
      }
      const stateEl = document.getElementById("paState");
      const distEl = document.getElementById("paDistrict");
      const vilEl = document.getElementById("paVillage");
      const varietyEl = document.getElementById("paVariety");
      const irrigEl = document.getElementById("paIrrigationMethod");
      const areaEl = document.getElementById("paLandArea");
      const areaUnitEl = document.getElementById("paLandAreaUnit");

      const payload = {
        crop_name: crop,
        advisory_type: paState.mode,
        location_name: locationText,
        state: (stateEl ? stateEl.value : "Karnataka") || "Karnataka",
        district: distEl ? distEl.value.trim() : "",
        village: vilEl ? vilEl.value.trim() : "",
        plant_variety: varietyEl ? varietyEl.value.trim() : "",
        soil_type: soil,
        irrigation_method: irrigEl ? irrigEl.value : "Flood / basin",
        land_area: areaEl && areaEl.value ? parseFloat(areaEl.value) : 1.0,
        land_area_unit: areaUnitEl ? areaUnitEl.value : "acres",
        water_supply: water,
        notes: document.getElementById("paNotes").value.trim(),
      };
      if (paState.mode === "growing_crop") payload.crop_start_date = startDate;
      if (paState.location && paState.location.name === locationText) {
        payload.location_detail = paState.location.location_detail || "";
        if (paState.location.latitude != null) payload.latitude = paState.location.latitude;
        if (paState.location.longitude != null) payload.longitude = paState.location.longitude;
      }
      const result = await api("/api/farmer/advisories", { method: "POST", body: JSON.stringify(payload) });
      if (!result.ok) { if (note) note.textContent = result.data.error || "Could not save advisory request."; return; }
      const advisoryId = result.data.advisory && result.data.advisory.id;
      paState.uploadedSoilImages = [];
      let soilUploadsOk = true;
      if (advisoryId && (paState.soilFiles[1] || paState.soilFiles[2])) {
        if (note) note.textContent = "Request saved. Uploading soil photos…";
        soilUploadsOk = await window.__paUploadSoil(advisoryId, note);
      }
      form.reset();
      paState.location = null;
      paState.soilFiles = { 1: null, 2: null };
      window.personalAdvisorySoilRemove(1);
      window.personalAdvisorySoilRemove(2);
      const hint = document.getElementById("paLocHint");
      if (hint) hint.textContent = "Pick a result — coordinates resolve automatically.";
      if (note) note.textContent = soilUploadsOk
        ? "Saved. Your advisory history has been refreshed."
        : "Advisory saved. One or more soil photos could not be stored; details are open below.";
      if (typeof toast === "function") toast("success", "Advisory request saved.");
      if (advisoryId) {
        const savedAdvisory = result.data.advisory;
        savedAdvisory.soil_images = paState.uploadedSoilImages;
        await window.personalAdvisoryShowDetail(advisoryId, savedAdvisory);
      }
      window.__paLoad().catch(() => {});
    });
  }
  window.maybeInitPersonalAdvisory = function (page) {
    if (page !== "advisory") return;
    bindPersonalAdvisory();
    window.__paLoad();
  };
})();


/* Detail view with dynamic crop lifecycle, interactive date navigation,
   weather conflicts, nutrient management, disease monitoring, and alert feedback (part 9). */
(function () {
  const paEsc = window.__paEsc;
  const paFmt = window.__paFmt;

  // Active sub-tab state for date navigation
  window.__paDetailTab = window.__paDetailTab || "today";

  // Tab switcher
  window.personalAdvisorySetDateTab = function (tabName) {
    window.__paDetailTab = tabName;
    document.querySelectorAll(".pa-nav-tab").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.tab === tabName);
    });
    document.querySelectorAll(".pa-tab-pane").forEach((pane) => {
      pane.style.display = pane.dataset.tab === tabName ? "block" : "none";
    });
  };

  // Record actual sowing date for Start New Crop
  window.personalAdvisoryRecordSowingDate = async function (advisoryId) {
    const input = document.getElementById("paRecordSowingInput");
    if (!input || !input.value) {
      if (typeof toast === "function") toast("error", "Please select a valid sowing date.");
      return;
    }
    const res = await api(`/api/farmer/advisories/${advisoryId}/update-start-date`, {
      method: "POST",
      body: JSON.stringify({ crop_start_date: input.value })
    });
    if (!res.ok) {
      if (typeof toast === "function") toast("error", (res.data && res.data.error) || "Could not update crop start date.");
      return;
    }
    if (typeof toast === "function") toast("success", res.data.message || "Crop start date recorded successfully!");
    window.personalAdvisoryShowDetail(advisoryId);
  };

  // Open feedback modal for alert
  window.personalAdvisoryOpenAlertFeedback = function (alertId, advisoryId, alertTitle) {
    const existing = document.getElementById("paFeedbackModal");
    if (existing) existing.remove();

    const modal = document.createElement("div");
    modal.id = "paFeedbackModal";
    modal.className = "pa-modal-desk";
    modal.innerHTML = `
      <div class="pa-modal-dialog">
        <div class="pa-modal-header">
          <h3><i class="fa-solid fa-clipboard-check" style="color:#15803d"></i> Alert Feedback</h3>
          <button type="button" class="dz-btn ghost sm" onclick="document.getElementById('paFeedbackModal').remove()"><i class="fa-solid fa-xmark"></i></button>
        </div>
        <div class="pa-modal-body">
          <p><b>Alert:</b> ${paEsc(alertTitle)}</p>
          <div>
            <label style="font-size:.82rem;font-weight:700;color:#1e293b;display:block;margin-bottom:6px">What action did you take?</label>
            <select id="paFeedbackOutcome" class="dz-input" style="width:100%">
              <option value="completed">Completed — I carried out the advised activity</option>
              <option value="helpful">Helpful — The warning helped me plan my schedule</option>
              <option value="postponed">Postponed — I delayed the activity as advised (e.g. due to rain)</option>
              <option value="ignored">Ignored / Not applicable to my field right now</option>
              <option value="problem_occurred">Problem occurred — Condition persisted or issues arose</option>
            </select>
          </div>
          <div>
            <label style="font-size:.82rem;font-weight:700;color:#1e293b;display:block;margin-bottom:6px">Field observations / notes (optional)</label>
            <textarea id="paFeedbackNotes" class="dz-input" rows="3" style="width:100%" placeholder="e.g. Postponed irrigation; soil was sufficiently wet from 12 mm rainfall."></textarea>
          </div>
        </div>
        <div class="pa-modal-footer">
          <button type="button" class="fd-btn ghost sm" onclick="document.getElementById('paFeedbackModal').remove()">Cancel</button>
          <button type="button" class="fd-btn primary sm" onclick="personalAdvisorySubmitAlertFeedback(${alertId}, ${advisoryId})"><i class="fa-solid fa-paper-plane"></i> Submit Feedback</button>
        </div>
      </div>
    `;
    document.body.appendChild(modal);
  };

  // Submit alert feedback
  window.personalAdvisorySubmitAlertFeedback = async function (alertId, advisoryId) {
    const outcome = document.getElementById("paFeedbackOutcome").value;
    const notes = document.getElementById("paFeedbackNotes").value.trim();
    const modal = document.getElementById("paFeedbackModal");

    const res = await api(`/api/farmer/advisory-alerts/${alertId}/feedback`, {
      method: "POST",
      body: JSON.stringify({ outcome, notes })
    });
    if (!res.ok) {
      if (typeof toast === "function") toast("error", (res.data && res.data.error) || "Could not submit feedback.");
      return;
    }
    if (modal) modal.remove();
    if (typeof toast === "function") toast("success", res.data.message || "Feedback recorded. Thank you!");
    window.personalAdvisoryShowDetail(advisoryId);
  };

  // 1. Recommended Start Window Panel (Start New Crop)
  function recommendedStartWindowPanel(a, lc) {
    const rsw = (lc && lc.recommended_start_window) || {};
    if (!rsw.available) {
      return `
        <div class="fd-panel" style="margin-top:14px;border-left:4px solid #f59e0b">
          <div class="fd-panel-h">
            <div class="ic" style="background:#fef3c7;color:#b45309"><i class="fa-solid fa-calendar-xmark"></i></div>
            <div><h3>Recommended Crop Start Date &amp; Window</h3><small style="color:#64748b">Verified crop calendar</small></div>
          </div>
          <p style="color:#64748b;margin:8px 0">${paEsc(rsw.message || "No verified seasonal calendar is configured for this crop.")}</p>
        </div>`;
    }

    const win = rsw.recommended_window || {};
    const isOpen = win.is_open_now;
    const badge = isOpen
      ? `<span class="fd-chip green"><i class="fa-solid fa-door-open"></i> Sowing Window Open Now</span>`
      : `<span class="fd-chip amber"><i class="fa-solid fa-hourglass-start"></i> Recommended Start in ${win.days_until_start} days</span>`;

    const soilMatch = rsw.soil_suitability || {};
    const todayStr = new Date().toISOString().slice(0, 10);
    const bestStartDate = win.from_date || "—";

    return `
      <div class="fd-panel" style="margin-top:14px;border-left:4px solid #10b981;background:linear-gradient(180deg,#ffffff 0%,#f0fdf4 100%)">
        <div class="fd-panel-h">
          <div class="ic" style="background:#dcfce7;color:#15803d"><i class="fa-solid fa-calendar-check"></i></div>
          <div>
            <h3 style="color:#065f46">Best Recommended Crop Start Date: ${paEsc(bestStartDate)}</h3>
            <small style="color:#64748b">Verified Agricultural Crop Calendar &amp; Agro-Climatic Planning Window</small>
          </div>
          <div style="margin-left:auto">${badge}</div>
        </div>

        <div class="pa-metrics" style="margin:14px 0">
          <div class="pa-metric"><span>Recommended Start Date</span><b style="color:#15803d">${paEsc(bestStartDate)}</b></div>
          <div class="pa-metric"><span>Optimal Cultivation Window</span><b>${paEsc(win.from_date)} → ${paEsc(win.to_date)}</b></div>
          <div class="pa-metric"><span>Crop Season</span><b>${paEsc(rsw.season_name)}</b></div>
          <div class="pa-metric"><span>Window Status</span><b>${isOpen ? "Active Now" : "Starts in " + win.days_until_start + " days"}</b></div>
          <div class="pa-metric"><span>Soil Compatibility</span><b>${soilMatch.compatible ? "Compatible" : "Conditioning Recommended"}</b></div>
        </div>

        <!-- Why This Date? (Agronomic Rationale) -->
        <div style="background:#ffffff;border:1px solid #86efac;border-radius:10px;padding:12px 16px;margin:12px 0">
          <div style="display:flex;align-items:center;gap:8px;margin-bottom:6px">
            <i class="fa-solid fa-circle-question" style="color:#15803d"></i>
            <b style="color:#166534;font-size:.9rem">Why this date is suitable for your crop and location:</b>
          </div>
          <p style="margin:0;font-size:.87rem;color:#1e293b;line-height:1.5">${paEsc(rsw.agronomic_rationale)}</p>
          <div style="margin-top:8px;padding-top:8px;border-top:1px dashed #e2e8f0;font-size:.83rem;color:#475569">
            <b>Soil &amp; Water Suitability:</b> ${paEsc(soilMatch.note)} ${paEsc(rsw.water_management_note || "")}
          </div>
        </div>

        <!-- Planning Reference Notice -->
        <div style="background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;padding:10px 14px;margin-bottom:12px;font-size:.82rem;color:#334155">
          <i class="fa-solid fa-compass" style="color:#0284c7"></i> <b>Planning Reference:</b>
          This advisory automatically uses <b>${paEsc(bestStartDate)}</b> as your <b>Planned Start date</b>. The full stage timeline, calendar milestones, and operational activities below are calculated from this reference date.
        </div>

        <!-- Confirm Actual Sowing Date -->
        <div style="padding:14px;border-radius:12px;background:#ffffff;border:1px solid #bbf7d0;display:flex;align-items:center;gap:14px;flex-wrap:wrap">
          <div>
            <b style="color:#166534;display:block;font-size:.9rem"><i class="fa-solid fa-seedling"></i> Have you already planted this crop?</b>
            <small style="color:#64748b">Record your actual field sowing date to switch from planning mode to active Day 0 crop monitoring.</small>
          </div>
          <div style="display:flex;gap:8px;align-items:center;margin-left:auto;flex-wrap:wrap">
            <input type="date" id="paRecordSowingInput" class="dz-input" value="${todayStr}" style="height:36px;font-size:.85rem">
            <button type="button" class="fd-btn primary sm" onclick="personalAdvisoryRecordSowingDate(${a.id})"><i class="fa-solid fa-check"></i> Record Sowing Date</button>
          </div>
        </div>
        <small style="display:block;margin-top:8px;color:#64748b;font-size:.76rem">
          <b>Reference Citation:</b> ${paEsc(rsw.source)} (${paEsc(rsw.citation_basis)}) · <a href="https://icar.org.in" target="_blank" rel="noopener noreferrer" style="color:#0284c7;text-decoration:underline">icar.org.in <i class="fa-solid fa-arrow-up-right-from-square" style="font-size:.68rem"></i></a>
        </small>
      </div>`;
  }

  // 2. Weather Impact on Crop Activities Panel
  function weatherImpactsPanel(impacts) {
    if (!impacts || !impacts.length) {
      return `
        <div class="fd-panel" style="margin-top:14px">
          <div class="fd-panel-h">
            <div class="ic" style="background:#e0f2fe;color:#0369a1"><i class="fa-solid fa-cloud-bolt"></i></div>
            <div><h3>Weather Impact on Crop Operations</h3><small style="color:#64748b">Operational conflict evaluation</small></div>
          </div>
          <p style="color:#15803d;margin:8px 0"><i class="fa-solid fa-circle-check"></i> No immediate weather conflicts detected for spraying, irrigation, or topdressing operations.</p>
        </div>`;
    }

    const cards = impacts.map((imp) => `
      <div class="pa-impact-card sev-${paEsc(imp.severity)}">
        <div class="pa-impact-card-h">
          <b>${paEsc(imp.title)}</b>
          <span class="fd-chip ${imp.severity === "high" ? "red" : "amber"}">${paEsc(imp.severity)}</span>
        </div>
        <p>${paEsc(imp.message)}</p>
        <div class="pa-impact-act"><i class="fa-solid fa-hand-point-right"></i> <b>Recommended Action:</b> ${paEsc(imp.action)}</div>
      </div>
    `).join("");

    return `
      <div class="fd-panel" style="margin-top:14px;border-left:4px solid #f59e0b">
        <div class="fd-panel-h">
          <div class="ic" style="background:#fef3c7;color:#b45309"><i class="fa-solid fa-triangle-exclamation"></i></div>
          <div>
            <h3>Weather Impact on Field Activities</h3>
            <small style="color:#64748b">Automated conflict analysis (Rain vs. Irrigation / Fertilizer, Wind vs. Spraying)</small>
          </div>
        </div>
        <div class="pa-impact-grid">${cards}</div>
      </div>`;
  }

  // 3. Fertilizer & Nutrient Management Schedule Panel
  function nutrientSchedulePanel(fert) {
    if (!fert || !fert.available) {
      return `
        <div class="fd-panel" style="margin-top:14px">
          <div class="fd-panel-h">
            <div class="ic" style="background:#f1f5f9;color:#475569"><i class="fa-solid fa-vial"></i></div>
            <div><h3>Fertilizer &amp; Nutrient Management</h3><small style="color:#64748b">ICAR Packages of Practices</small></div>
          </div>
          <p style="color:#64748b;margin:8px 0">${paEsc((fert && fert.message) || "No verified nutrient reference is currently configured for this crop.")} Visit the Fertilizer Guide section or consult your local extension office.</p>
        </div>`;
    }

    const gen = fert.general_requirement || {};
    const stages = (fert.stages || []).map((st) => `
      <div class="pa-fert-card ${st.status === "current" ? "current" : ""}">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <b style="color:#0f172a;font-size:.9rem">${paEsc(st.stage)}</b>
          ${st.status === "current" ? `<span class="fd-chip blue">Active Stage</span>` : `<small style="color:#64748b">${paEsc(st.timing)}</small>`}
        </div>
        <div class="pa-fert-npk">
          <span class="pa-npk-badge pa-npk-n">N: ${paEsc(st.N)} kg/ha</span>
          <span class="pa-npk-badge pa-npk-p">P: ${paEsc(st.P)} kg/ha</span>
          <span class="pa-npk-badge pa-npk-k">K: ${paEsc(st.K)} kg/ha</span>
        </div>
        <p style="margin:2px 0;font-size:.82rem;color:#334155">${paEsc(st.remarks)}</p>
      </div>
    `).join("");

    return `
      <div class="fd-panel" style="margin-top:14px;border-left:4px solid #16a34a">
        <div class="fd-panel-h">
          <div class="ic" style="background:#dcfce7;color:#15803d"><i class="fa-solid fa-flask-vial"></i></div>
          <div>
            <h3>Fertilizer &amp; Nutrient Management Schedule</h3>
            <small style="color:#64748b">Curated ICAR Reference · General requirement: N:${paEsc(gen.N || 0)} P:${paEsc(gen.P || 0)} K:${paEsc(gen.K || 0)} ${paEsc(gen.unit || "kg/ha")}</small>
          </div>
        </div>
        
        <div class="pa-fert-grid">${stages}</div>
        
        <div style="background:#f8fafc;border-radius:10px;padding:12px;margin-top:10px;font-size:.83rem;color:#334155;display:grid;gap:6px">
          <div><b>Organic Alternatives:</b> ${paEsc(fert.organic_alternatives || "FYM / Biofertilizers as per GAP.")}</div>
          ${fert.notes ? `<div><b>Agronomic Notes:</b> ${paEsc(fert.notes)}</div>` : ""}
          ${fert.caution ? `<div style="color:#b45309"><b>Caution:</b> ${paEsc(fert.caution)}</div>` : ""}
          <div style="color:#64748b;font-size:.76rem;margin-top:4px"><b>Source:</b> ${paEsc(fert.source)}</div>
        </div>
      </div>`;
  }

  // 4. Preventive Disease & Pest Risk Monitoring Panel
  function diseaseRiskPanel(alerts, cropName) {
    const diseaseAlerts = (alerts || []).filter((a) => a.category === "disease_monitoring" || a.event_type === "disease_monitoring");
    const head = `
      <div class="fd-panel-h">
        <div class="ic" style="background:#fee2e2;color:#b91c1c"><i class="fa-solid fa-shield-virus"></i></div>
        <div>
          <h3>Preventive Crop Health &amp; Pest Monitoring</h3>
          <small style="color:#64748b">Verified agro-meteorological risk signals (No fabricated diagnoses)</small>
        </div>
        <a href="#disease" onclick="navigate('disease')" class="fd-btn ghost sm" style="margin-left:auto"><i class="fa-solid fa-camera"></i> Open Disease Detection</a>
      </div>`;

    if (!diseaseAlerts.length) {
      return `
        <div class="fd-panel" style="margin-top:14px">${head}
          <p style="color:#15803d;margin:8px 0"><i class="fa-solid fa-circle-check"></i> Current environmental parameters (humidity and canopy temperature) do not meet epidemic thresholds for major monitored foliar pathogens in ${paEsc(cropName)}. Continue routine weekly field scouting.</p>
        </div>`;
    }

    const items = diseaseAlerts.map((d) => {
      const ev = d.source_evidence || d.evidence || {};
      const t = ev.treatment_info || {};
      return `
        <div class="pa-guidance" style="border-left:4px solid #ef4444;background:#fffafa;margin-top:10px">
          <div class="pa-guidance-h">
            <b style="color:#991b1b">${paEsc(d.title)}</b>
            <span class="fd-chip red">Risk Signal</span>
          </div>
          <p style="margin:6px 0;font-size:.85rem;color:#334155">${paEsc(d.message)}</p>
          <div style="background:#ffffff;border:1px solid #fed7aa;border-radius:8px;padding:10px;margin-top:6px;font-size:.82rem">
            <b>Verified Agronomic Measures:</b>
            <p style="margin:4px 0">${paEsc(t.product_name ? `Approved Protectant Option: ${t.product_name}` : "Cultural management and drainage clearing.")}</p>
            ${t.cultural_measures ? `<ul style="margin:4px 0;padding-left:18px">${t.cultural_measures.map((m) => `<li>${paEsc(m)}</li>`).join("")}</ul>` : ""}
            <small style="color:#64748b;display:block;margin-top:4px"><b>Reference:</b> ${paEsc(t.source || "ICAR Approved Package of Practices")} · <i>Notice: Preventive signal only. For actual foliar spots, take a photograph and scan with Crop Disease Detection.</i></small>
          </div>
        </div>`;
    }).join("");

    return `<div class="fd-panel" style="margin-top:14px;border-left:4px solid #ef4444">${head}${items}</div>`;
  }

  // 5. Interactive Date Navigation Tabs Panel (Today, 3-Days, 7-Days, Lifecycle)
  function interactiveDateNavigationPanel(lc, weather, isNewCrop, a) {
    const daily = (weather || {}).daily || {};
    const times = daily.time || [];
    const rains = daily.precipitation_sum || [];
    const tmaxs = daily.temperature_2m_max || [];
    const tmins = daily.temperature_2m_min || [];
    const acts = lc.next_actions || [];

    // Helper to render weather days table
    const renderWxTable = (numDays) => {
      const rows = times.slice(0, numDays).map((d, idx) => {
        const rVal = (rains[idx] != null) ? rains[idx] : 0;
        const matchingAct = acts.find((a) => a.date === d);
        return `
          <tr>
            <td><b>${paEsc(d)}</b></td>
            <td>${rVal > 0 ? `<b style="color:#0284c7">${paEsc(rVal)} mm</b>` : "0.0 mm"}</td>
            <td>${paEsc(tmaxs[idx] != null ? tmaxs[idx] : "—")} °C</td>
            <td>${paEsc(tmins[idx] != null ? tmins[idx] : "—")} °C</td>
            <td>${matchingAct ? `<span class="fd-chip blue">${paEsc(matchingAct.activity)}</span>` : `<small style="color:#94a3b8">Routine monitoring</small>`}</td>
          </tr>`;
      }).join("");

      return `
        <div class="fd-tablewrap" style="margin-top:10px">
          <table class="fd-table">
            <thead>
              <tr><th>Date</th><th>Forecast Rain</th><th>Max Temp</th><th>Min Temp</th><th>Scheduled Farm Activities</th></tr>
            </thead>
            <tbody>${rows || `<tr><td colspan="5">No weather forecast available.</td></tr>`}</tbody>
          </table>
        </div>`;
    };

    // Today Tab Content
    const todaySummary = lc.today_summary || {};
    const nextActs = lc.next_actions || [];
    const nextActionsList = nextActs.length ? `
      <div style="margin-top:14px;padding-top:12px;border-top:1px solid #e2e8f0">
        <b style="color:#0f172a;display:block;margin-bottom:8px"><i class="fa-solid fa-list-check" style="color:#0284c7"></i> Next Important Farm Actions:</b>
        <div style="display:grid;gap:8px">
          ${nextActs.map((act) => `
            <div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;padding:10px 12px;display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap">
              <div>
                <b style="color:#1e293b;font-size:.88rem">${paEsc(act.activity)}</b>
                <div style="font-size:.82rem;color:#64748b;margin-top:2px">
                  <b>Window:</b> ${paEsc(act.window || act.date || "Scheduled")}
                  ${act.stage ? ` · <b>Stage:</b> ${paEsc(act.stage)}` : ""}
                </div>
                ${act.water_guidance ? `<div style="font-size:.81rem;color:#475569;margin-top:3px"><i class="fa-solid fa-droplet" style="color:#0284c7"></i> ${paEsc(act.water_guidance)}</div>` : ""}
              </div>
              <span class="fd-chip ${act.status === "current" ? "green" : "blue"}" style="font-size:.76rem">${paEsc(act.status || "upcoming")}</span>
            </div>
          `).join("")}
        </div>
      </div>
    ` : "";

    // Officer Alert & Conversation Directives Section below Next Important Farm Actions
    const latestOfficerAlert = (a && a.latest_officer_alert) ||
      (a && a.officer_alerts && a.officer_alerts[0]) ||
      (a && (a.guidance || []).find(g => (g.guidance_type || "").toLowerCase().includes("alert"))) ||
      null;

    const officerAlertSection = `
      <div style="margin-top:14px;padding-top:12px;border-top:1.5px solid #e2e8f0" id="oaFarmerDashboardAlertSection">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;flex-wrap:wrap;gap:6px">
          <b style="color:#0f172a;display:inline-flex;align-items:center;gap:6px">
            <i class="fa-solid fa-bullhorn" style="color:#dc2626"></i> Official Officer Alert &amp; Advisory Directives:
          </b>
          ${latestOfficerAlert ? `<span class="fd-chip red sm"><i class="fa-solid fa-triangle-exclamation"></i> Active Alert</span>` : `<span class="fd-chip green sm"><i class="fa-solid fa-circle-check"></i> Monitored</span>`}
        </div>
        ${latestOfficerAlert ? `
          <div style="background:#fff5f5;border:1.5px solid #fecaca;border-left:5px solid #dc2626;border-radius:8px;padding:12px 14px">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px;flex-wrap:wrap">
              <b style="color:#991b1b;font-size:.9rem"><i class="fa-solid fa-triangle-exclamation"></i> ${paEsc(latestOfficerAlert.title || latestOfficerAlert.guidance_type || "Field Directive")}</b>
              <span class="fd-chip red sm" style="text-transform:uppercase">${paEsc(latestOfficerAlert.severity || "urgent")}</span>
            </div>
            <p style="margin:6px 0 6px;font-size:.86rem;color:#7f1d1d;font-weight:600;line-height:1.4">${paEsc(latestOfficerAlert.message || latestOfficerAlert.content || "")}</p>
            <div style="font-size:.78rem;color:#991b1b;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;border-top:1px dashed #fca5a5;padding-top:6px;margin-top:6px">
              <span><i class="fa-solid fa-user-shield"></i> Sent by: <b>${paEsc(latestOfficerAlert.officer_name || "Assigned Agriculture Officer")}</b></span>
              <span><i class="fa-regular fa-clock"></i> ${paEsc(paFmt(latestOfficerAlert.created_at))}</span>
            </div>
          </div>
        ` : `
          <div style="background:#ffffff;border:1px dashed #cbd5e1;border-radius:8px;padding:10px 12px;display:flex;align-items:center;gap:8px;color:#64748b;font-size:.82rem">
            <i class="fa-solid fa-circle-check" style="color:#10b981"></i>
            <span>No emergency officer alerts issued for this field stage. All conditions aligned with routine farm advisory.</span>
          </div>
        `}
      </div>
    `;

    const todayContent = `
      <div style="background:#f8fafc;border-radius:12px;padding:16px;border:1px solid #e2e8f0">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
          <div>
            <h4 style="margin:0;font-size:1.05rem;color:#0f172a">Today's Field Decision Context (${paEsc(todaySummary.date || "Today")})</h4>
            <small style="color:#64748b">Current stage: <b>${paEsc(todaySummary.stage || "—")}</b></small>
          </div>
          <div style="display:flex;gap:12px;font-size:.85rem">
            ${todaySummary.temperature_2m != null ? `<span><i class="fa-solid fa-temperature-half" style="color:#f59e0b"></i> <b>${todaySummary.temperature_2m} °C</b></span>` : ""}
            ${todaySummary.relative_humidity_2m != null ? `<span><i class="fa-solid fa-droplet" style="color:#0284c7"></i> <b>${todaySummary.relative_humidity_2m}%</b></span>` : ""}
            ${todaySummary.rain_now_mm != null ? `<span><i class="fa-solid fa-cloud-rain" style="color:#0284c7"></i> <b>${todaySummary.rain_now_mm} mm rain</b></span>` : ""}
          </div>
        </div>
        <div style="margin-top:12px">
          <b>Recommended Actions for Today:</b>
          ${(todaySummary.actions && todaySummary.actions.length)
            ? `<ul class="pa-list" style="margin-top:6px">${todaySummary.actions.map((act) => `<li>${paEsc(act)}</li>`).join("")}</ul>`
            : `<p style="margin:6px 0;color:#166534"><i class="fa-solid fa-circle-check"></i> Field condition is normal. Maintain scheduled routine scouting; no urgent intervention needed today.</p>`}
        </div>
        ${nextActionsList}
        ${officerAlertSection}
      </div>`;

    // Full Lifecycle Tab Content
    const timelineData = isNewCrop && (lc.prospective_timeline || []).length
      ? lc.prospective_timeline
      : (lc.timeline || []);

    const timelineRows = timelineData.map((entry) => {
      const dates = entry.from_date
        ? `<b>${entry.from_date} → ${entry.to_date}</b><br><small style="color:#64748b">${paEsc(entry.date_kind || "estimated")}</small>`
        : `Day ${entry.offset_from_days} → Day ${entry.offset_to_days} from start`;
      const statusBadge = entry.stage_is_current
        ? `<span class="fd-chip blue">Current Stage</span>`
        : `<span class="fd-chip ${window.__paChip(entry.status)}">${paEsc(entry.status)}</span>`;
      const offsetLabel = entry.from_offset != null
        ? `Day ${entry.from_offset} – ${entry.to_offset}`
        : (entry.offset_from_days != null ? `Day ${entry.offset_from_days} – ${entry.offset_to_days}` : "");
      return `
        <tr>
          <td><b style="color:#0f172a">${paEsc(entry.stage)}</b>${offsetLabel ? `<br><small style="color:#64748b">${paEsc(offsetLabel)}</small>` : ""}</td>
          <td>${dates}</td>
          <td>${statusBadge}</td>
        </tr>`;
    }).join("");

    const fullLifecycleContent = `
      <div>
        <p style="color:#64748b;font-size:.82rem;margin-bottom:8px">
          ${isNewCrop
            ? "Showing prospective seasonal calendar calculated from the Recommended Start Date. Recalculates dynamically once actual planting date is confirmed."
            : "Showing chronological crop lifecycle stages anchored to the confirmed Day 0 start date."}
        </p>
        <div class="fd-tablewrap">
          <table class="fd-table">
            <thead><tr><th>Stage &amp; Duration</th><th>Planned Dates</th><th>Stage Status</th></tr></thead>
            <tbody>${timelineRows || `<tr><td colspan="3">No lifecycle timeline available.</td></tr>`}</tbody>
          </table>
        </div>
      </div>`;

    return `
      <div class="fd-panel" style="margin-top:14px">
        <div class="fd-panel-h">
          <div class="ic" style="background:#e0e7ff;color:#4338ca"><i class="fa-solid fa-calendar-days"></i></div>
          <div>
            <h3>Interactive Schedule &amp; Activity Outlook</h3>
            <small style="color:#64748b">Switch perspectives between today, upcoming week, and the complete crop cycle</small>
          </div>
        </div>

        <div class="pa-nav-tabs">
          <button type="button" class="pa-nav-tab ${window.__paDetailTab === "today" ? "active" : ""}" data-tab="today" onclick="personalAdvisorySetDateTab('today')">
            <i class="fa-solid fa-calendar-day"></i> Today <span class="pa-nav-tab-badge">Focus</span>
          </button>
          <button type="button" class="pa-nav-tab ${window.__paDetailTab === "upcoming3" ? "active" : ""}" data-tab="upcoming3" onclick="personalAdvisorySetDateTab('upcoming3')">
            <i class="fa-solid fa-clock"></i> Upcoming 3 Days <span class="pa-nav-tab-badge">Weather sensitive</span>
          </button>
          <button type="button" class="pa-nav-tab ${window.__paDetailTab === "upcoming7" ? "active" : ""}" data-tab="upcoming7" onclick="personalAdvisorySetDateTab('upcoming7')">
            <i class="fa-solid fa-calendar-week"></i> Upcoming 7 Days <span class="pa-nav-tab-badge">7-Day Lookahead</span>
          </button>
          <button type="button" class="pa-nav-tab ${window.__paDetailTab === "lifecycle" ? "active" : ""}" data-tab="lifecycle" onclick="personalAdvisorySetDateTab('lifecycle')">
            <i class="fa-solid fa-timeline"></i> Full Crop Lifecycle <span class="pa-nav-tab-badge">${timelineData.length} Stages</span>
          </button>
        </div>

        <div class="pa-tab-pane" data-tab="today" style="${window.__paDetailTab === "today" ? "display:block" : "display:none"}">
          ${todayContent}
        </div>
        <div class="pa-tab-pane" data-tab="upcoming3" style="${window.__paDetailTab === "upcoming3" ? "display:block" : "display:none"}">
          <p style="font-size:.84rem;color:#475569;margin-bottom:6px">High-resolution 3-day weather and activity coordination for your field:</p>
          ${renderWxTable(3)}
        </div>
        <div class="pa-tab-pane" data-tab="upcoming7" style="${window.__paDetailTab === "upcoming7" ? "display:block" : "display:none"}">
          <p style="font-size:.84rem;color:#475569;margin-bottom:6px">7-day server-verified weather outlook aligned with scheduled farm operations:</p>
          ${renderWxTable(7)}
        </div>
        <div class="pa-tab-pane" data-tab="lifecycle" style="${window.__paDetailTab === "lifecycle" ? "display:block" : "display:none"}">
          ${fullLifecycleContent}
        </div>
      </div>`;
  }

  // 6. Persistent Alert History & Feedback Panel
  const SEV_CHIP = { urgent: "red", high: "red", watch: "amber", info: "blue" };
  function alertEvidence(alert) {
    const ev = alert.source_evidence || alert.evidence || {};
    const parts = [];
    if (ev.source) parts.push(ev.source);
    if (ev.basis) parts.push(ev.basis);
    if (ev.provider) parts.push(ev.provider);
    if (ev.forecast_precipitation_mm != null) parts.push(`forecast rain ${ev.forecast_precipitation_mm} mm`);
    if (ev.current_humidity_pct != null) parts.push(`humidity ${ev.current_humidity_pct}%`);
    if (ev.current_temp_c != null) parts.push(`${ev.current_temp_c} °C`);
    if (ev.crop_stage) parts.push(`stage: ${ev.crop_stage}`);
    if (ev.days_since_start != null) parts.push(`day ${ev.days_since_start} from start`);
    return parts.join(" · ");
  }

  function whenLabel(alert) {
    if (alert.expected_date) {
      const d = alert.days_until;
      if (d === 0) return `today (${alert.expected_date})`;
      if (d === 1) return `tomorrow (${alert.expected_date})`;
      if (d > 1) return `in ${d} days (${alert.expected_date})`;
      if (d < 0) return `was due ${alert.expected_date}`;
      return alert.expected_date;
    }
    return "";
  }

  function persistentAlertHistoryPanel(advisoryId, alerts) {
    const head = `
      <div class="fd-panel-h">
        <div class="ic" style="background:#fef3c7;color:#b45309"><i class="fa-solid fa-bell"></i></div>
        <div>
          <h3>Advisory Alert History &amp; Farmer Feedback</h3>
          <small style="color:#64748b">Persistent traceable decision log with verified outcomes</small>
        </div>
      </div>`;

    if (!alerts || !alerts.length) {
      return `
        <div class="fd-panel" style="margin-top:14px">${head}
          <p style="color:#166534;margin:8px 0"><i class="fa-solid fa-circle-check"></i> No alerts recorded for this advisory yet. Upcoming activities and weather conflicts are logged here automatically.</p>
        </div>`;
    }

    const items = alerts.map((a) => {
      const ev = alertEvidence(a);
      const when = whenLabel(a);
      const canAck = a.status !== "acknowledged" && a.status !== "resolved";
      const hasFeedback = !!a.feedback_outcome;

      return `
        <div class="pa-guidance pa-alert-item" data-sev="${paEsc(a.severity)}" style="margin-top:10px">
          <div class="pa-guidance-h">
            <b>${paEsc(a.title)}</b>
            <span>
              <span class="fd-chip ${SEV_CHIP[a.severity] || "blue"}">${paEsc(a.severity)}</span>
              <span class="fd-chip grey">${paEsc(a.status)}</span>
            </span>
          </div>
          <p style="margin:6px 0">${paEsc(a.message)}</p>
          <small>${when ? `<b>${paEsc(when)}</b> · ` : ""}${a.activity_type ? paEsc(a.activity_type) + " · " : ""}${paEsc(a.crop_name || "")}</small>
          ${ev ? `<br><small style="color:#64748b"><b>Evidence:</b> ${paEsc(ev)}</small>` : ""}
          
          <div style="display:flex;gap:10px;align-items:center;margin-top:8px;flex-wrap:wrap">
            ${canAck ? `
              <button type="button" class="fd-btn ghost sm" onclick="personalAdvisoryAcknowledgeAlert(${a.id}, ${advisoryId})">
                <i class="fa-solid fa-check"></i> Acknowledge
              </button>` : `
              <small style="color:#15803d"><i class="fa-solid fa-check-double"></i> Acknowledged ${paEsc(paFmt(a.acknowledged_at))}</small>`}

            ${hasFeedback ? `
              <span class="fd-chip green" style="font-size:.76rem">
                <i class="fa-solid fa-comment-check"></i> Feedback: ${paEsc(a.feedback_outcome)}
              </span>
              ${a.feedback_notes ? `<small style="color:#475569">"${paEsc(a.feedback_notes)}"</small>` : ""}` : `
              <button type="button" class="fd-btn ghost sm" onclick="personalAdvisoryOpenAlertFeedback(${a.id}, ${advisoryId}, '${paEsc(a.title).replace(/'/g, "\\'")}')">
                <i class="fa-solid fa-clipboard-question"></i> Record Feedback
              </button>`}
          </div>
        </div>`;
    }).join("");

    return `
      <div class="fd-panel" style="margin-top:14px">${head}
        <p style="color:#64748b;font-size:.82rem;margin-bottom:10px">${alerts.length} alert records in audit history.</p>
        ${items}
      </div>`;
  }

  window.personalAdvisoryAcknowledgeAlert = async function (alertId, advisoryId) {
    const res = await api(`/api/farmer/advisory-alerts/${alertId}/acknowledge`, { method: "POST" });
    if (!res.ok) {
      if (typeof toast === "function") toast("error", (res.data && res.data.error) || "Could not acknowledge alert.");
      return;
    }
    if (typeof toast === "function") toast("success", res.data.message || "Alert acknowledged.");
    window.personalAdvisoryShowDetail(advisoryId);
  };

  // Weather Panel
  function weatherPanel(title, snapshot, advisory) {
    const current = (snapshot || {}).current || {};
    const daily = (snapshot || {}).daily || {};
    if ((snapshot || {}).status !== "available") {
      return `<div class="fd-panel" style="margin-top:14px"><h3>${paEsc(title)}</h3><p style="color:#b45309">No verified weather snapshot is available (${paEsc((snapshot || {}).status || "unavailable")}).</p>${(snapshot || {}).message ? `<p style="color:#64748b;font-size:.82rem">${paEsc(snapshot.message)}</p>` : ""}</div>`;
    }
    const days = (daily.time || []).map((date, idx) => ({ date, rain: (daily.precipitation_sum || [])[idx], tmax: (daily.temperature_2m_max || [])[idx], tmin: (daily.temperature_2m_min || [])[idx] }));
    const fieldLat = (snapshot || {}).requested_latitude != null ? snapshot.requested_latitude
      : ((advisory || {}).latitude != null ? advisory.latitude : snapshot.latitude);
    const fieldLon = (snapshot || {}).requested_longitude != null ? snapshot.requested_longitude
      : ((advisory || {}).longitude != null ? advisory.longitude : snapshot.longitude);
    const providerDiffers = String(fieldLat) !== String(snapshot.latitude)
      || String(fieldLon) !== String(snapshot.longitude);
    const providerNote = providerDiffers
      ? ` · ${paEsc(snapshot.provider || "Provider")} returned ${paEsc(snapshot.latitude)} / ${paEsc(snapshot.longitude)}`
      : "";
    return `<div class="fd-panel" style="margin-top:14px"><h3>${paEsc(title)}</h3>
      <p><b>Provider:</b> <a href="https://open-meteo.com" target="_blank" rel="noopener noreferrer" style="color:#0284c7;text-decoration:underline">${paEsc(snapshot.provider)} <i class="fa-solid fa-arrow-up-right-from-square" style="font-size:.7rem"></i></a> · <b>Retrieved:</b> ${paEsc(paFmt(snapshot.retrieved_at))} · <b>Coordinates:</b> ${paEsc(fieldLat)} / ${paEsc(fieldLon)}${providerNote}${snapshot.timezone ? ` · ${paEsc(snapshot.timezone)}` : ""}</p>
      <div class="pa-metrics">
        <div class="pa-metric"><span>Temperature</span><b>${paEsc(current.temperature_2m)} °C</b></div>
        <div class="pa-metric"><span>Humidity</span><b>${paEsc(current.relative_humidity_2m)} %</b></div>
        <div class="pa-metric"><span>Rain now</span><b>${paEsc(current.rain)} mm</b></div>
        <div class="pa-metric"><span>Wind</span><b>${paEsc(current.wind_speed_10m)} km/h</b></div>
        <div class="pa-metric"><span>Cloud cover</span><b>${paEsc(current.cloud_cover)} %</b></div>
      </div>
      ${days.length ? `<div class="fd-tablewrap" style="margin-top:10px"><table class="fd-table"><thead><tr><th>Date</th><th>Rain (mm)</th><th>Max °C</th><th>Min °C</th></tr></thead><tbody>${days.map((d) => `<tr><td>${paEsc(d.date)}</td><td>${paEsc(d.rain)}</td><td>${paEsc(d.tmax)}</td><td>${paEsc(d.tmin)}</td></tr>`).join("")}</tbody></table></div>` : ""}
    </div>`;
  }

  // Satellite Panel
  function satellitePanel(satellite) {
    const status = (satellite || {}).status || "unavailable";
    const product = (satellite || {}).product || {};
    const granule = (satellite || {}).granule || {};
    const used = status === "available";
    return `<div class="fd-panel" style="margin-top:14px"><h3>MOSDAC Satellite Environmental Evidence</h3>
      <p><b>Provider:</b> <a href="https://mosdac.gov.in" target="_blank" rel="noopener noreferrer" style="color:#0284c7;text-decoration:underline">${paEsc((satellite || {}).provider || "MOSDAC / ISRO")} <i class="fa-solid fa-arrow-up-right-from-square" style="font-size:.7rem"></i></a> · <b>Status:</b> <span class="fd-chip ${used ? "green" : "grey"}">${paEsc(status)}</span>${(satellite || {}).retrieved_at ? ` · <b>Checked:</b> ${paEsc(paFmt(satellite.retrieved_at))}` : ""}</p>
      <p>${paEsc((satellite || {}).message || "No satellite observation was used.")}</p>
      ${product.name ? `<p><b>Product:</b> ${paEsc(product.name)}${product.content_date ? ` · observed ${paEsc(paFmt(product.content_date))}` : ""}${product.id ? ` · id ${paEsc(product.id)}` : ""}</p>` : ""}
      ${granule.dataset ? `<p><b>Dataset:</b> ${paEsc(granule.dataset)}${granule.granule_id ? ` · granule ${paEsc(granule.granule_id)}` : ""}</p>` : ""}
      ${used
        ? `<p class="pa-trace-inline"><b>Transparency:</b> verified MOSDAC satellite evidence was retrieved${(satellite.observation || {}).scene ? ` from scene ${paEsc((satellite.observation || {}).scene)}` : ""}${(satellite.observation || {}).observed_at ? ` (observed ${paEsc(paFmt((satellite.observation || {}).observed_at))})` : ""}${satellite.retrieved_at ? `, checked ${paEsc(paFmt(satellite.retrieved_at))}` : ""}; it is environmental evidence only, and no recommendation in this advisory is derived from it.</p>`
        : `<p class="pa-trace-inline"><b>Transparency:</b> no satellite-derived measurement was retrieved, so no recommendation in this advisory uses satellite data. This layer stays empty until a covering MOSDAC scene returns a real, validated observation.</p>`}
    </div>`;
  }

  // Soil Panel
  function soilPanel(a, report) {
    const images = a.soil_images || [];
    const analysis = (report && report.soil_analysis) || {};
    const cards = [1, 2].map((slot) => {
      const found = images.find((img) => img.slot === slot);
      return `<div class="pa-soil-slot small"><div class="pa-soil-prev">${found ? `<img src="${window.__paImgUrl("/api/farmer/advisories", a.id, slot)}" alt="Soil Photo ${slot}">` : `<i class="fa-solid fa-mountain-sun"></i><span>No Soil Photo ${slot}</span>`}</div><small style="color:#64748b">${paEsc(found ? (found.filename || ("Soil Photo " + slot)) : "not uploaded")}</small></div>`;
    }).join("");
    return `<div class="fd-panel" style="margin-top:14px"><h3>Soil Information</h3>
      <p><b>Soil type (farmer selected):</b> ${paEsc(a.soil_type || "Not supplied")} · <b>Water supply:</b> ${paEsc(a.water_supply || "Not supplied")}</p>
      <div class="pa-soil-grid" style="margin-top:8px">${cards}</div>
      <p class="pa-trace-inline"><b>Soil analysis status:</b> <span class="fd-chip ${analysis.status === "performed" ? "green" : "grey"}">${paEsc(analysis.status || "not_performed")}</span> ${paEsc(analysis.message || "No image-based soil analysis service is connected.")}</p>
      ${analysis.future_hook ? `<p class="pa-trace-inline">${paEsc(analysis.future_hook)}</p>` : ""}
    </div>`;
  }

  // Guidance Panel
  function guidancePanel(a) {
    const list = a.guidance || [];
    if (!list.length) return `<div class="fd-panel" id="paGuidanceSection" style="margin-top:14px"><h3>Officer Guidance &amp; Directives</h3><p style="color:#64748b">No officer guidance has been added yet. Authorized officers see this request in their dashboard and can add farmer-specific guidance at any time.</p></div>`;
    return `<div class="fd-panel" id="paGuidanceSection" style="margin-top:14px"><h3>Officer Guidance &amp; Directives</h3>${list.map((g) => {
      const isAlert = (g.guidance_type || "").toLowerCase().includes("alert");
      return `
        <div class="pa-guidance" style="${isAlert ? 'border-left:4px solid #ef4444;background:#fff5f5;' : ''}">
          <div class="pa-guidance-h">
            <b style="${isAlert ? 'color:#991b1b' : ''}">${isAlert ? '<i class="fa-solid fa-bullhorn" style="color:#dc2626"></i> ' : ''}${paEsc(g.guidance_type)}</b>
            <span class="fd-chip ${isAlert ? 'red' : (g.status === 'active' ? 'blue' : 'grey')}">${isAlert ? 'OFFICER ALERT' : paEsc(g.status)}</span>
          </div>
          <p style="${isAlert ? 'color:#7f1d1d;font-weight:600' : ''}">${paEsc(g.content)}</p>
          <small>${paEsc(g.officer_name)} &bull; ${paEsc(paFmt(g.created_at))}</small>
        </div>`;
    }).join("")}</div>`;
  }

  // Conversation Panel
  function conversationPanel(a) {
    const messages = a.followups || [];
    const thread = messages.length ? messages.map((item) => `<div class="pa-guidance"><div class="pa-guidance-h"><b>Your follow-up · ${paEsc(paFmt(item.created_at))}</b></div><p>${paEsc(item.farmer_message)}</p><small><b>System response:</b> ${paEsc(item.system_response)}</small></div>`).join("") : `<p style="color:#64748b">No follow-up messages for this crop advisory yet.</p>`;
    const status = a.workflow_status || "advisory_generated";
    const statusLabel = {
      new: "New", advisory_generated: "Advisory generated", ai_advisory_generated: "Advisory generated",
      officer_assistance_requested: "Officer assistance requested",
      officer_responded: "Officer responded", officer_alert_issued: "Officer Alert Issued", resolved: "Resolved",
    }[status] || status;

    const convAlert = (a && a.latest_officer_alert) ||
      (a && a.officer_alerts && a.officer_alerts[0]) ||
      (a && (a.guidance || []).find(g => (g.guidance_type || "").toLowerCase().includes("alert"))) ||
      null;
    const alertHtmlInConv = convAlert ? `
      <div class="pa-guidance" style="border-left:4px solid #ef4444;background:#fff5f5;margin-bottom:12px">
        <div class="pa-guidance-h">
          <b style="color:#991b1b"><i class="fa-solid fa-bullhorn" style="color:#dc2626"></i> Official Officer Alert: ${paEsc(convAlert.title || convAlert.guidance_type || "Advisory Alert")}</b>
          <span class="fd-chip red">OFFICER DIRECTIVE</span>
        </div>
        <p style="color:#7f1d1d;font-weight:600;margin:6px 0">${paEsc(convAlert.message || convAlert.content || "")}</p>
        <small>${paEsc(convAlert.officer_name || "Field Agriculture Officer")} &bull; ${paEsc(paFmt(convAlert.created_at))}</small>
      </div>
    ` : "";

    return `<div class="fd-panel" style="margin-top:14px"><div class="fd-panel-h"><h3>Follow-up &amp; Officer Assistance</h3><span class="fd-chip ${status === "resolved" ? "green" : (status === "officer_alert_issued" ? "red" : (status === "officer_assistance_requested" ? "amber" : "blue"))}">${paEsc(statusLabel)}</span></div>
      ${alertHtmlInConv}
      ${thread}
      <form id="paFollowupForm" style="display:grid;gap:8px;margin-top:10px" onsubmit="event.preventDefault();personalAdvisorySendFollowup(${a.id})"><label for="paFollowupMessage">Continue this crop advisory</label><textarea class="dz-input" id="paFollowupMessage" rows="3" maxlength="2000" required placeholder="Describe what changed or what you tried"></textarea><button class="fd-btn primary sm" type="submit"><i class="fa-solid fa-paper-plane"></i> Save follow-up</button></form>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px">${status !== "officer_assistance_requested" && status !== "officer_responded" && status !== "resolved" ? `<button class="fd-btn ghost sm" type="button" onclick="personalAdvisoryRequestOfficer(${a.id})"><i class="fa-solid fa-user-doctor"></i> Request Officer Assistance</button>` : ""}${status !== "resolved" ? `<button class="fd-btn ghost sm" type="button" onclick="personalAdvisoryResolve(${a.id})"><i class="fa-solid fa-check"></i> Mark Resolved</button>` : ""}</div>
    </div>`;
  }

  // Trace Panel
  function tracePanel(report, a) {
    const ev = (report && report.evidence_summary) || {};
    const updates = a.weather_updates || [];
    return `<div class="fd-panel" style="margin-top:14px"><h3>Evidence &amp; Traceability</h3>
      <h4 class="pa-sub">Verified inputs at request time</h4><ul class="pa-list">${(ev.verified_inputs || []).map((x) => `<li>${paEsc(x)}</li>`).join("")}</ul>
      <h4 class="pa-sub">Estimated inputs</h4><ul class="pa-list">${(ev.estimated_inputs || []).map((x) => `<li>${paEsc(x)}</li>`).join("")}</ul>
      <h4 class="pa-sub">Unavailable inputs</h4><ul class="pa-list">${(ev.unavailable_inputs || []).length ? ev.unavailable_inputs.map((x) => `<li>${paEsc(x)}</li>`).join("") : "<li>None — every configured source returned data for this request.</li>"}</ul>
      <p class="pa-trace-inline"><b>Decision basis:</b> ${paEsc(ev.decision_basis || "")}</p>
      ${updates.length ? `<h4 class="pa-sub">Later weather updates (original snapshot preserved)</h4><ul class="pa-list">${updates.map((u) => `<li>${paEsc(paFmt(u.created_at))} · ${paEsc(u.provider || "provider")}${u.weather_snapshot && u.weather_snapshot.current ? ` · ${paEsc(u.weather_snapshot.current.temperature_2m)} °C, rain ${paEsc(u.weather_snapshot.current.rain)} mm` : ""}</li>`).join("")}</ul>` : `<p class="pa-trace-inline">No weather refresh has been recorded; the snapshot above is the original evidence stored with the request.</p>`}
      <div style="margin-top:12px;padding-top:10px;border-top:1px dashed #cbd5e1;font-size:.82rem;color:#475569">
        <b>Official Reference Portals:</b>
        <a href="https://icar.org.in" target="_blank" rel="noopener noreferrer" style="color:#0284c7;text-decoration:underline;margin:0 6px">ICAR Agronomy Portal <i class="fa-solid fa-arrow-up-right-from-square" style="font-size:.68rem"></i></a> ·
        <a href="https://open-meteo.com" target="_blank" rel="noopener noreferrer" style="color:#0284c7;text-decoration:underline;margin:0 6px">Open-Meteo Weather API <i class="fa-solid fa-arrow-up-right-from-square" style="font-size:.68rem"></i></a> ·
        <a href="https://mosdac.gov.in" target="_blank" rel="noopener noreferrer" style="color:#0284c7;text-decoration:underline;margin:0 6px">ISRO MOSDAC Satellite Portal <i class="fa-solid fa-arrow-up-right-from-square" style="font-size:.68rem"></i></a>
      </div>
      <p class="pa-trace-inline">${paEsc((report && report.disclaimer) || "")}</p>
    </div>`;
  }

  // Master showDetail Method
  window.personalAdvisoryShowDetail = async function (id, savedAdvisory = null, targetSection = null) {
    window.__paState.detailId = id;
    const result = savedAdvisory ? { ok: true, data: { advisory: savedAdvisory } }
      : await api(`/api/farmer/advisories/${id}`);
    if (!result.ok) {
      if (typeof toast === "function") toast("error", result.data.error || "Could not load advisory details.");
      return;
    }

    let allAlerts = (result.data.advisory.alerts || []);
    try {
      const alertRes = await api(`/api/farmer/advisories/${id}/alerts?include_history=1`);
      if (alertRes.ok) allAlerts = alertRes.data.alerts || [];
    } catch (e) {
      // Keep alert snapshot from response
    }
    window.__paAlertCache = window.__paAlertCache || {};
    window.__paAlertCache[id] = allAlerts;

    const a = result.data.advisory;
    const main = document.getElementById("paMain"), detail = document.getElementById("paDetail");
    if (!main || !detail) return;

    const report = a.report || {};
    const lc = report.lifecycle || {};
    const weather = a.latest_weather_snapshot || a.weather_snapshot || {};
    const satellite = a.satellite_snapshot || {};
    const isNewCrop = a.advisory_type === "new_crop";

    // Top active alerts strip
    const activeAlerts = allAlerts.filter((al) => al.status === "generated" || al.status === "displayed" || al.status === "acknowledged");
    const topAlerts = activeAlerts.slice(0, 3).map((x) =>
      `<span class="fd-chip ${SEV_CHIP[x.severity] || "blue"}">${paEsc(x.severity)}: ${paEsc(x.title)}</span>`
    ).join(" ");

    const latestOfficerAlert = (a && a.latest_officer_alert) ||
      (a && a.officer_alerts && a.officer_alerts[0]) ||
      (a && (a.guidance || []).find(g => (g.guidance_type || "").toLowerCase().includes("alert"))) ||
      allAlerts.find(al => al.event_type === "officer_alert" || al.category === "officer_alert") ||
      null;

    // Crop start date display
    const cropStartDateDisplay = !isNewCrop && a.crop_start_date
      ? `${paEsc(a.crop_start_date)} <span class="fd-chip green" style="font-size:.72rem">Confirmed Day 0</span>`
      : (lc.start_date
        ? `<span class="fd-chip amber" style="font-size:.74rem"><i class="fa-solid fa-calendar-check"></i> Planned: ${paEsc(lc.start_date)}</span>`
        : "Not recorded");

    // Crop age calculation display
    const cropAgeDisplay = !isNewCrop && a.crop_start_date && lc.days_since_start != null
      ? `${paEsc(lc.days_since_start)} days`
      : (lc.days_since_start != null
        ? (lc.days_since_start < 0
          ? `<span style="color:#0284c7"><i class="fa-solid fa-clock"></i> Starts in ${Math.abs(lc.days_since_start)} days</span>`
          : `Window Open (Day 0 planning)`)
        : "Planning mode");

    const currentStageDisplay = !isNewCrop && lc.current_stage
      ? paEsc(lc.current_stage)
      : (lc.current_stage ? paEsc(lc.current_stage) : "Pre-sowing / Planning");

    detail.innerHTML = `
      <div class="fd-ph">
        <div class="ic" style="background:#0f766e"><i class="fa-solid fa-file-lines"></i></div>
        <div>
          <h2>Personal Farmer Advisory Details</h2>
          <p>Advisory request #${a.id} · ${paEsc(window.__paModeLabel(a.advisory_type))}</p>
        </div>
      </div>

      <div class="pa-detail-bar">
        <button class="fd-btn ghost sm" onclick="personalAdvisoryCloseDetail()"><i class="fa-solid fa-arrow-left"></i> Back to advisory history</button>
        <button class="fd-btn primary sm" onclick="personalAdvisoryRefreshWeather(${a.id})"><i class="fa-solid fa-rotate"></i> Refresh Weather Evidence</button>
        <button type="button" class="fd-btn ghost sm danger" style="margin-left:auto" onclick="personalAdvisoryConfirmDelete(${a.id}, '${paEsc(a.crop_name).replace(/'/g, "\\'")}')"><i class="fa-solid fa-trash"></i> Delete Advisory</button>
        <small id="paRefreshNote" style="color:#64748b"></small>
      </div>

      ${topAlerts ? `<div class="pa-alert-strip">${topAlerts}</div>` : ""}

      ${latestOfficerAlert ? `
        <div style="background:#fff5f5;border:2px solid #ef4444;border-left:6px solid #dc2626;border-radius:12px;padding:16px 20px;margin-top:14px;box-shadow:0 4px 14px rgba(239,68,68,0.12)">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap">
            <div style="display:flex;align-items:center;gap:10px">
              <div style="width:38px;height:38px;border-radius:50%;background:#fee2e2;color:#dc2626;display:flex;align-items:center;justify-content:center;font-size:1.2rem;flex-shrink:0">
                <i class="fa-solid fa-bullhorn"></i>
              </div>
              <div>
                <h4 style="margin:0;color:#991b1b;font-size:1.02rem;font-weight:800">Official Agriculture Officer Alert</h4>
                <small style="color:#b91c1c;font-weight:600">Priority Field Directive &bull; Action Required</small>
              </div>
            </div>
            <span class="fd-chip red sm" style="text-transform:uppercase"><i class="fa-solid fa-triangle-exclamation"></i> ${paEsc(latestOfficerAlert.severity || "urgent")}</span>
          </div>
          <div style="margin-top:10px;background:#ffffff;border:1px solid #fecaca;border-radius:8px;padding:12px 14px">
            <b style="color:#7f1d1d;font-size:0.92rem">${paEsc(latestOfficerAlert.title || latestOfficerAlert.guidance_type || "Officer Directive")}</b>
            <p style="margin:6px 0 0;color:#334155;font-size:0.88rem;line-height:1.4">${paEsc(latestOfficerAlert.message || latestOfficerAlert.content || "")}</p>
            <div style="margin-top:8px;font-size:0.78rem;color:#64748b;display:flex;justify-content:space-between;flex-wrap:wrap;border-top:1px dashed #fca5a5;padding-top:6px">
              <span><i class="fa-solid fa-user-shield" style="color:#dc2626"></i> Issued by: <b>${paEsc(latestOfficerAlert.officer_name || "Department Agriculture Officer")}</b></span>
              <span>${paEsc(paFmt(latestOfficerAlert.created_at))}</span>
            </div>
          </div>
        </div>
      ` : ""}

      <!-- 1. Advisory Overview Card -->
      <div class="fd-panel" style="margin-top:14px">
        <div class="fd-panel-h">
          <div class="ic" style="background:#dcfce7;color:#15803d"><i class="fa-solid fa-seedling"></i></div>
          <div>
            <h3>${paEsc(a.crop_name)} · ${paEsc(a.location_name)}</h3>
            <small style="color:#64748b">${paEsc(a.location_detail || "")}${a.latitude != null ? ` (coordinates: ${a.latitude}, ${a.longitude})` : ""}</small>
          </div>
          <div style="margin-left:auto"><span class="fd-chip ${window.__paWorkflowChip(a.workflow_status)}">${paEsc(window.__paWorkflowLabel(a.workflow_status))}</span></div>
        </div>

        <div class="pa-metrics">
          <div class="pa-metric"><span>Advisory Type</span><b>${paEsc(window.__paModeLabel(a.advisory_type))}</b></div>
          <div class="pa-metric"><span>Soil Type</span><b>${paEsc(a.soil_type || "Not supplied")}</b></div>
          <div class="pa-metric"><span>Water Supply</span><b>${paEsc(a.water_supply || "Not supplied")}</b></div>
          <div class="pa-metric"><span>Crop Start Date</span><b>${cropStartDateDisplay}</b></div>
          <div class="pa-metric"><span>Crop Age</span><b>${cropAgeDisplay}</b></div>
          <div class="pa-metric"><span>Current Stage</span><b>${currentStageDisplay}</b></div>
          <div class="pa-metric"><span>Requested On</span><b>${paEsc(paFmt(a.created_at))}</b></div>
          <div class="pa-metric"><span>Land Area</span><b>${a.land_area != null ? `${paEsc(a.land_area)} ${paEsc(a.land_area_unit || "")}` : "Not supplied"}</b></div>
        </div>

        <div style="margin-top:10px;font-size:.85rem;color:#475569;display:grid;gap:4px">
          ${a.plant_variety ? `<p style="margin:0"><b>Variety:</b> ${paEsc(a.plant_variety)}</p>` : ""}
          ${a.farmer_question ? `<p style="margin:0"><b>Question recorded:</b> ${paEsc(a.farmer_question)}</p>` : ""}
          ${a.input_notes ? `<p style="margin:0"><b>Field context:</b> ${paEsc(a.input_notes)}</p>` : ""}
        </div>
      </div>

      <!-- 2. Recommended Sowing Window for Start New Crop -->
      ${isNewCrop ? recommendedStartWindowPanel(a, lc) : ""}

      <!-- 3. Interactive Date Navigation Tabs (Today, 3-Days, 7-Days, Lifecycle) -->
      ${interactiveDateNavigationPanel(lc, weather, isNewCrop, a)}

      <!-- 4. Weather Impact on Field Activities -->
      ${weatherImpactsPanel(report.weather_impacts)}

      <!-- 5. Fertilizer & Nutrient Management Schedule -->
      ${nutrientSchedulePanel(report.nutrient_schedule)}

      <!-- 6. Preventive Crop Health & Pest Risk Monitoring -->
      ${diseaseRiskPanel(allAlerts, a.crop_name)}

      <!-- 7. Persistent Alert History & Feedback -->
      ${persistentAlertHistoryPanel(a.id, allAlerts)}

      <!-- 8. Verified Weather Snapshot -->
      ${weatherPanel("Latest Verified Weather Forecast Snapshot", weather, a)}

      <!-- 9. MOSDAC Satellite Environmental Evidence -->
      ${satellitePanel(satellite)}

      <!-- 10. Soil Photographs & Information -->
      ${soilPanel(a, report)}

      <!-- 11. Officer Guidance & Farmer Follow-up -->
      ${guidancePanel(a)}
      ${conversationPanel(a)}

      <!-- 12. Evidence & Traceability -->
      ${tracePanel(report, a)}

      <p style="color:#64748b;font-size:.8rem;margin-top:16px;text-align:center">
        Report generated ${paEsc(paFmt(lc.generated_at))} from verified server sources. Dates and weather conflicts calculate on each request.
      </p>
    `;

    main.style.display = "none";
    detail.style.display = "block";
    window.scrollTo({ top: 0, behavior: "instant" });

    if (targetSection === "guidance") {
      setTimeout(() => {
        const g = document.getElementById("paGuidanceSection");
        if (g) {
          g.scrollIntoView({ behavior: "smooth", block: "start" });
          g.classList.add("pa-highlight-pulse");
          setTimeout(() => g.classList.remove("pa-highlight-pulse"), 2500);
        }
      }, 150);
    }
  };

  // Follow-up, Officer assistance and Resolve actions
  window.personalAdvisoryRequestOfficer = async function (advisoryId) {
    const res = await api(`/api/farmer/advisories/${advisoryId}/request-officer`, { method: "POST" });
    if (!res.ok) { if (typeof toast === "function") toast("error", res.data.error || "Could not request officer assistance."); return; }
    if (typeof toast === "function") toast("success", res.data.message || "Officer assistance requested.");
    window.personalAdvisoryShowDetail(advisoryId);
  };

  window.personalAdvisoryResolve = async function (advisoryId) {
    const res = await api(`/api/farmer/advisories/${advisoryId}/resolve`, { method: "POST" });
    if (!res.ok) { if (typeof toast === "function") toast("error", res.data.error || "Could not update advisory status."); return; }
    window.personalAdvisoryShowDetail(advisoryId);
  };

  window.personalAdvisorySendFollowup = async function (advisoryId) {
    const form = document.getElementById("paFollowupForm");
    const field = document.getElementById("paFollowupMessage");
    if (!form || !field || !field.value.trim()) return;
    const res = await api(`/api/farmer/advisories/${advisoryId}/follow-ups`, {
      method: "POST", body: JSON.stringify({ message: field.value.trim() }),
    });
    if (!res.ok) { if (typeof toast === "function") toast("error", res.data.error || "Could not save follow-up."); return; }
    window.personalAdvisoryShowDetail(advisoryId);
  };

  window.personalAdvisoryRefreshWeather = async function (id) {
    const note = document.getElementById("paRefreshNote");
    if (note) note.textContent = "Retrieving a fresh verified weather snapshot…";
    const res = await api(`/api/farmer/advisories/${id}/weather-refresh`, { method: "POST" });
    if (!res.ok) { if (note) note.textContent = res.data.error || "Weather refresh failed."; return; }
    if (typeof toast === "function") toast("success", res.data.message || "Weather evidence updated.");
    window.personalAdvisoryShowDetail(id);
  };

  // Delete Advisory Confirmation & Execution
  window.personalAdvisoryConfirmDelete = function (advisoryId, cropName) {
    const existing = document.getElementById("paDeleteConfirmModal");
    if (existing) existing.remove();

    const modal = document.createElement("div");
    modal.id = "paDeleteConfirmModal";
    modal.className = "pa-modal-desk";
    modal.innerHTML = `
      <div class="pa-modal-dialog">
        <div class="pa-modal-header" style="background:#fef2f2;border-bottom:1px solid #fecaca">
          <div style="display:flex;align-items:center;gap:10px">
            <div style="width:36px;height:36px;border-radius:10px;background:#fee2e2;color:#dc2626;display:flex;align-items:center;justify-content:center;font-size:1.1rem">
              <i class="fa-solid fa-triangle-exclamation"></i>
            </div>
            <h3 style="color:#991b1b">Delete Advisory Request</h3>
          </div>
          <button type="button" class="fd-btn ghost sm" onclick="document.getElementById('paDeleteConfirmModal').remove()" style="padding:4px 8px"><i class="fa-solid fa-xmark"></i></button>
        </div>
        <div class="pa-modal-body">
          <p style="margin:0;font-size:.9rem;color:#1e293b;line-height:1.5">
            Are you sure you want to permanently delete this personal advisory request for <b>${paEsc(cropName || "Crop")}</b> (Request #${advisoryId})?
          </p>
          <div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:12px;font-size:.83rem;color:#475569">
            <b style="color:#0f172a;display:block;margin-bottom:6px">This action permanently removes:</b>
            <ul style="margin:0 0 0 16px;padding:0;line-height:1.6">
              <li>Advisory request and evidence-based crop lifecycle plan</li>
              <li>Stored field photographs and custom farmer notes</li>
              <li>Active and historical automated alerts and recorded feedback</li>
              <li>Associated officer guidance records for this request</li>
            </ul>
          </div>
          <p style="margin:0;font-size:.82rem;color:#dc2626">
            <i class="fa-solid fa-circle-exclamation"></i> <b>Warning:</b> This action cannot be undone. The advisory will be permanently removed from your active history.
          </p>
        </div>
        <div class="pa-modal-footer">
          <button type="button" class="fd-btn ghost sm" onclick="document.getElementById('paDeleteConfirmModal').remove()">Cancel</button>
          <button type="button" class="fd-btn sm danger" id="paConfirmDeleteBtn" onclick="personalAdvisoryExecuteDelete(${advisoryId})">
            <i class="fa-solid fa-trash"></i> Yes, Delete Advisory
          </button>
        </div>
      </div>
    `;
    document.body.appendChild(modal);
  };

  window.personalAdvisoryExecuteDelete = async function (advisoryId) {
    const btn = document.getElementById("paConfirmDeleteBtn");
    if (btn) {
      btn.disabled = true;
      btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Deleting…`;
    }
    const res = await api(`/api/farmer/advisories/${advisoryId}`, { method: "DELETE" });
    const modal = document.getElementById("paDeleteConfirmModal");
    if (modal) modal.remove();

    if (!res.ok) {
      if (typeof toast === "function") toast("error", (res.data && res.data.error) || "Could not delete advisory.");
      return;
    }
    if (typeof toast === "function") {
      toast("success", (res.data && res.data.message) || "Advisory request deleted successfully.");
    }
    window.personalAdvisoryCloseDetail();
  };

  window.personalAdvisoryCloseDetail = function () {
    window.__paState.detailId = null;
    const main = document.getElementById("paMain"), detail = document.getElementById("paDetail");
    if (main) main.style.display = "block";
    if (typeof window.personalAdvisoryFetchHistory === "function") {
      window.personalAdvisoryFetchHistory();
    } else {
      window.__paLoad();
    }
  };
})();
