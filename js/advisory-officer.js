/* Officer-only management for Personal Farmer Advisory records with strict jurisdiction enforcement. */
(function () {
  const esc = (v) => { const el = document.createElement("div"); el.textContent = v == null ? "" : String(v); return el.innerHTML; };
  const fmt = (v) => v ? String(v).replace("T", " ").slice(0, 16) : "—";
  const workflowLabel = (status) => ({
    advisory_generated: "Advisory generated", ai_advisory_generated: "Advisory generated",
    officer_assistance_requested: "Officer assistance requested",
    officer_responded: "Officer responded", resolved: "Resolved",
  }[status] || status || "Advisory generated");

  const reviewStatusBadge = (status) => {
    const s = (status || "pending").toLowerCase();
    if (s === "approved") return `<span class="fd-chip green"><i class="fa-solid fa-check"></i> Approved</span>`;
    if (s === "correction_requested") return `<span class="fd-chip red"><i class="fa-solid fa-rotate-left"></i> Correction Requested</span>`;
    if (s === "under_review") return `<span class="fd-chip amber"><i class="fa-solid fa-clock"></i> Under Review</span>`;
    return `<span class="fd-chip grey"><i class="fa-solid fa-hourglass-start"></i> Pending Review</span>`;
  };

  window.officerAdvisoryPage = function (feature) {
    return `
      <div class="fd-ph">
        <div class="ic" style="background:${feature.color}"><i class="fa-solid ${feature.icon}"></i></div>
        <div>
          <h2>Farmer Advisory Management &amp; Officer Review</h2>
          <p>Strict jurisdiction enforcement, evidence-based agronomic review, and FAO-56 irrigation validation.</p>
        </div>
      </div>

      <div id="oaListView">
        <!-- Assigned Jurisdiction Banner -->
        <div id="oaJurisdictionBanner" style="margin-bottom:18px;background:#f0fdf4;border:1px solid #86efac;border-left:4px solid #16a34a;border-radius:8px;padding:12px 16px;display:flex;align-items:center;gap:12px">
          <i class="fa-solid fa-map-location-dot" style="color:#16a34a;font-size:1.3rem"></i>
          <div style="flex:1">
            <b style="color:#166534">Assigned Jurisdiction: <span id="oaJurisdictionText">Detecting jurisdiction…</span></b>
            <p style="margin:2px 0 0;font-size:.78rem;color:#15803d">Boundary enforcement: viewing and reviewing farmer advisory requests within assigned location.</p>
          </div>
          <span class="fd-chip green sm" id="oaJurisdictionBadge"><i class="fa-solid fa-shield-halved"></i> Boundary Enforced</span>
        </div>

        <!-- Automated Active Alerts -->
        <div class="fd-panel">
          <div class="fd-panel-h">
            <div class="ic" style="background:#fef3c7;color:#b45309"><i class="fa-solid fa-bell"></i></div>
            <div>
              <h3>Active Advisory Alerts in Jurisdiction</h3>
              <p style="margin:2px 0 0;color:#64748b;font-size:.8rem">Automatically raised from verified weather, satellite and crop-lifecycle evidence.</p>
            </div>
          </div>
          <div class="fd-tablewrap" id="oaAlerts">Loading alerts…</div>
        </div>

        <!-- Farmer Advisory Records Table -->
        <div class="fd-panel" style="margin-top:18px">
          <div class="fd-panel-h">
            <div class="ic" style="background:#ccfbf1;color:#0f766e"><i class="fa-solid fa-users"></i></div>
            <div>
              <h3>Farmer Advisory Records in Jurisdiction</h3>
              <p style="margin:2px 0 0;color:#64748b;font-size:.8rem">Complete advisory requests with verified FAO-56 crop water schedules and stage plans.</p>
            </div>
          </div>
          <div class="fd-tablewrap" id="oaRecords">Loading advisory records…</div>
        </div>

        <!-- Activity History -->
        <div class="fd-panel" style="margin-top:18px">
          <div class="fd-panel-h">
            <div class="ic" style="background:#f1f5f9;color:#334155"><i class="fa-solid fa-clock-rotate-left"></i></div>
            <h3>Officer Advisory Activity &amp; Audit Log</h3>
          </div>
          <div class="fd-tablewrap" id="oaActivity">Loading activity…</div>
        </div>
      </div>

      <div id="oaDetailView" style="display:none"></div>
    `;
  };

  async function load() {
    const [records, activity, alerts] = await Promise.all([
      api("/api/officer/advisories"),
      api("/api/officer/advisory-activity"),
      api("/api/officer/advisory-alerts")
    ]);

    const jurText = document.getElementById("oaJurisdictionText");
    if (jurText && records.ok) {
      jurText.textContent = records.data.officer_jurisdiction || "Statewide (All Karnataka)";
    }

    const recordHost = document.getElementById("oaRecords"), activityHost = document.getElementById("oaActivity");
    const alertHost = document.getElementById("oaAlerts");
    if (recordHost) recordHost.innerHTML = !records.ok ? `<p style="color:#b91c1c">Could not load advisory records: ${records.data ? records.data.error : ""}</p>` : renderRecords(records.data.advisories || []);
    if (activityHost) activityHost.innerHTML = !activity.ok ? `<p style="color:#b91c1c">Could not load activity.</p>` : renderActivity(activity.data.activity || []);
    if (alertHost) alertHost.innerHTML = !alerts.ok ? `<p style="color:#b91c1c">Could not load alerts.</p>` : renderAlerts(alerts.data.alerts || []);
  }

  /* Automated alerts raised by the advisory engine across jurisdiction */
  function renderAlerts(rows) {
    if (!rows.length) return `<div class="fd-empty"><div class="ei"><i class="fa-solid fa-bell-slash"></i></div><h4>No active alerts</h4><p>Alerts appear here automatically when stored weather, satellite or crop-lifecycle evidence meets a verified threshold.</p></div>`;
    return `<table class="fd-table"><thead><tr><th>Severity</th><th>Alert</th><th>Farmer / crop</th><th>Expected</th><th>Status</th><th>Evidence</th><th>Action</th></tr></thead><tbody>${rows.map((r) => {
      const ev = r.source_evidence || r.evidence || {};
      const evText = [ev.provider, ev.forecast_precipitation_mm != null ? ev.forecast_precipitation_mm + " mm rain" : null, ev.current_humidity_pct != null ? ev.current_humidity_pct + "% RH" : null, ev.crop_stage].filter(Boolean).join(" · ");
      const chip = r.severity === "urgent" || r.severity === "high" ? "red" : (r.severity === "watch" ? "amber" : "blue");
      return `<tr><td><span class="fd-chip ${chip}">${esc(r.severity)}</span></td><td><b>${esc(r.title)}</b><br><small>${esc(r.message || "")}</small></td><td>${esc(r.farmer_name || "")}<br><small>${esc(r.crop_name || "")} · ${esc(r.location_name || "")}</small></td><td>${esc(r.expected_date || "—")}</td><td><span class="fd-chip grey">${esc(r.status)}</span></td><td><small>${esc(evText || "—")}<br>${esc(ev.source || "")}</small></td><td><button class="fd-btn ghost sm" onclick="officerAdvisoryOpen(${r.advisory_id})">View</button></td></tr>`;
    }).join("")}</tbody></table>`;
  }

  function renderRecords(rows) {
    if (!rows.length) return `<div class="fd-empty"><div class="ei"><i class="fa-solid fa-clipboard-list"></i></div><h4>No personal advisory requests in this jurisdiction</h4><p>Farmer requests will appear here once saved within your assigned district.</p></div>`;
    return `<table class="fd-table"><thead><tr><th>Farmer</th><th>Crop / Variety</th><th>Location</th><th>Area / Irrigation</th><th>Review Status</th><th>Workflow</th><th>Action</th></tr></thead><tbody>${rows.map((r) => `
      <tr>
        <td><b>${esc(r.farmer_name)}</b><br><small>${esc(r.farmer_registered_location || "—")}</small></td>
        <td><b>${esc(r.crop_name)}</b><br><small>${esc(r.plant_variety || (r.advisory_type === "growing_crop" ? "Growing Crop" : "New Crop"))}${r.crop_start_date ? " · Planted: " + esc(r.crop_start_date) : ""}</small></td>
        <td>${esc(r.district || r.location_name)}<br><small>${esc(r.village || r.location_detail || "")}</small></td>
        <td>${r.land_area != null ? `${esc(r.land_area)} ${esc(r.land_area_unit || "acres")}` : "1.0 acre"}<br><small>${esc(r.irrigation_method || "Flood / basin")}</small></td>
        <td>${reviewStatusBadge(r.officer_review_status)}</td>
        <td><span class="fd-chip ${r.workflow_status === "officer_assistance_requested" ? "amber" : (r.workflow_status === "resolved" ? "green" : "blue")}">${esc(workflowLabel(r.workflow_status))}</span></td>
        <td><button class="fd-btn primary sm" onclick="officerAdvisoryOpen(${r.id})"><i class="fa-solid fa-magnifying-glass"></i> Review</button></td>
      </tr>
    `).join("")}</tbody></table>`;
  }

  function renderActivity(rows) {
    if (!rows.length) return `<p style="color:#64748b">No officer-to-farmer advisory activity has been recorded yet.</p>`;
    return `<table class="fd-table"><thead><tr><th>Farmer</th><th>Officer</th><th>Guidance / action</th><th>Date & time</th><th>Status</th><th>Action</th></tr></thead><tbody>${rows.map((r) => `<tr><td>${esc(r.farmer_name || "Record removed")}</td><td>${esc(r.actor_name)}</td><td>${esc(r.action)}</td><td>${esc(fmt(r.created_at))}</td><td><span class="fd-chip blue">Recorded</span></td><td>${r.advisory_id ? `<button class="fd-btn ghost sm" onclick="officerAdvisoryOpen(${r.advisory_id})">View details</button>` : "—"}</td></tr>`).join("")}</tbody></table>`;
  }

  window.officerAdvisoryOpen = async function (id) {
    const result = await api(`/api/officer/advisories/${id}`);
    if (!result.ok) {
      if (typeof toast === "function") toast("error", result.data.error || "Could not load advisory.");
      return;
    }
    const a = result.data.advisory, list = document.getElementById("oaListView"), detail = document.getElementById("oaDetailView");
    const weather = a.latest_weather_snapshot || a.weather_snapshot || {}, current = weather.current || {};
    const report = a.report || {};
    const fao56 = report.fao56 || {};
    const faoReq = fao56.fao56_water_requirements || {};
    const stages = fao56.stage_breakdown || [];
    const tasks = a.tasks || [];

    const guidance = (a.guidance || []).length ? a.guidance.map((g) => `
      <div style="border:1px solid #d1fae5;border-radius:8px;padding:10px;margin-bottom:8px">
        <b>${esc(g.guidance_type)}</b>
        <p style="margin:5px 0">${esc(g.content)}</p>
        <small>${esc(g.officer_name)} · ${esc(fmt(g.created_at))}</small>
        <button class="fd-btn ghost sm" style="float:right" onclick="officerGuidanceDelete(${g.id})">Delete</button>
      </div>
    `).join("") : `<p style="color:#64748b">No guidance has been provided yet.</p>`;

    const soilImages = a.soil_images || [];
    const soilCards = [1, 2].map((slot) => {
      const found = soilImages.find((img) => img.slot === slot);
      return `<div style="border:1px dashed #bcd9bc;border-radius:10px;padding:8px;text-align:center">${found ? `<img src="/api/officer/advisories/${a.id}/soil-image/${slot}" alt="Soil Photo ${slot}" style="width:100%;height:120px;object-fit:cover;border-radius:8px">` : `<small style="color:#64748b">No Soil Photo ${slot}</small>`}</div>`;
    }).join("");

    detail.innerHTML = `
      <div class="fd-ph">
        <div class="ic" style="background:#0f766e"><i class="fa-solid fa-clipboard-check"></i></div>
        <div>
          <h2>Farmer Advisory Inspection &amp; Review</h2>
          <p>${esc(a.farmer_name)} · ${esc(a.crop_name)} · ${esc(a.district || a.location_name)}</p>
        </div>
      </div>
      <button class="fd-btn ghost sm" onclick="officerAdvisoryClose()"><i class="fa-solid fa-arrow-left"></i> Back to jurisdiction records</button>

      <!-- 1. Formal Officer Review & Approval Panel -->
      <div class="fd-panel" style="margin-top:14px;border-top:3px solid #0f766e">
        <div class="fd-panel-h">
          <div class="ic" style="background:#ccfbf1;color:#0f766e"><i class="fa-solid fa-stamp"></i></div>
          <div>
            <h3>Officer Advisory Review &amp; Quality Approval</h3>
            <p style="margin:2px 0 0;color:#64748b;font-size:.82rem">Review calculated FAO-56 requirements, regional growth stages, and provide verified agronomic approval or correction requests.</p>
          </div>
          <div style="margin-left:auto">
            ${reviewStatusBadge(a.officer_review_status)}
          </div>
        </div>

        <form id="oaReviewForm" style="display:grid;gap:12px;margin-top:14px">
          <div>
            <label style="font-size:.84rem;font-weight:700;display:block;margin-bottom:4px">Review Decision *</label>
            <select class="dz-input" id="oaReviewDecision" required style="width:100%">
              <option value="approved" ${a.officer_review_status === "approved" ? "selected" : ""}>Approve Advisory (Scientifically Sound &amp; Regionally Validated)</option>
              <option value="correction_requested" ${a.officer_review_status === "correction_requested" ? "selected" : ""}>Request Correction (Farmer needs to update inputs)</option>
              <option value="under_review" ${a.officer_review_status === "under_review" ? "selected" : ""}>Under Officer Review / Field Inspection</option>
            </select>
          </div>
          <div>
            <label style="font-size:.84rem;font-weight:700;display:block;margin-bottom:4px">Evidence-Based Agronomic Remarks &amp; Feedback</label>
            <textarea class="dz-input" id="oaReviewRemarks" rows="3" style="width:100%" placeholder="Enter verified agronomic comments, local soil/pest observations, or specific corrections needed...">${esc(a.officer_review_notes || "")}</textarea>
          </div>
          <div style="display:flex;align-items:center;gap:12px">
            <button class="fd-btn primary" type="submit"><i class="fa-solid fa-check-double"></i> Submit Formal Review Decision</button>
            ${a.reviewed_at ? `<small style="color:#64748b">Last reviewed: ${esc(fmt(a.reviewed_at))}</small>` : ""}
          </div>
        </form>
      </div>

      <!-- 2. Scientific FAO-56 Water & Growth Stages Verification -->
      ${fao56.available ? `
        <div class="fd-panel" style="margin-top:14px">
          <div class="fd-panel-h">
            <div class="ic" style="background:#e0f2fe;color:#0284c7"><i class="fa-solid fa-droplet"></i></div>
            <div>
              <h3>FAO-56 Water Requirement &amp; Crop Coefficients</h3>
              <p style="margin:2px 0 0;color:#64748b;font-size:.82rem">FAO-56 Penman-Monteith calculated water volume for ${esc(a.land_area || 1.0)} ${esc(a.land_area_unit || "acres")}.</p>
            </div>
            <div style="margin-left:auto"><span class="fd-chip teal">FAO-56 Verified</span></div>
          </div>

          <div class="pa-metrics" style="margin-top:12px">
            <div class="pa-metric"><span>Daily Water Demand</span><b>${faoReq.daily_water_need_liters ? Number(faoReq.daily_water_need_liters).toLocaleString() : "—"} L/day</b></div>
            <div class="pa-metric"><span>Per Irrigation Event</span><b>${faoReq.water_per_irrigation_event_liters ? Number(faoReq.water_per_irrigation_event_liters).toLocaleString() : "—"} L</b></div>
            <div class="pa-metric"><span>Irrigation Interval</span><b>Every ${faoReq.recommended_irrigation_interval_days || 4} days</b></div>
            <div class="pa-metric"><span>Current Kc</span><b>${faoReq.crop_coefficient_kc != null ? faoReq.crop_coefficient_kc.toFixed(2) : "—"}</b></div>
          </div>

          <div style="margin-top:12px;background:#f8fafc;padding:10px;border-radius:8px;font-size:.82rem;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:6px">
            <div><b>Reference ET₀:</b> ${faoReq.reference_et0_mm_day != null ? faoReq.reference_et0_mm_day.toFixed(2) : "—"} mm/day</div>
            <div><b>Crop ETc:</b> ${faoReq.crop_evapotranspiration_etc_mm_day != null ? faoReq.crop_evapotranspiration_etc_mm_day.toFixed(2) : "—"} mm/day</div>
            <div><b>Effective Rain:</b> ${faoReq.effective_rainfall_mm_day != null ? faoReq.effective_rainfall_mm_day.toFixed(2) : "0.00"} mm/day</div>
            <div><b>Efficiency:</b> ${faoReq.application_efficiency_pct}% (${esc(faoReq.efficiency_label || "")})</div>
          </div>
        </div>
      ` : ""}

      <!-- 3. Actionable Farm Task Tracker -->
      <div class="fd-panel" style="margin-top:14px">
        <div class="fd-panel-h">
          <div class="ic" style="background:#dcfce7;color:#15803d"><i class="fa-solid fa-list-check"></i></div>
          <div><h3>Farmer Activity &amp; Task Checklist (${tasks.length} total)</h3><p style="margin:2px 0 0;color:#64748b;font-size:.82rem">Track which activities and irrigation tasks have been marked completed by the farmer.</p></div>
        </div>
        <div style="margin-top:10px;display:grid;gap:6px">
          ${tasks.length ? tasks.map(t => `
            <div style="display:flex;align-items:center;gap:10px;padding:8px 12px;background:${t.status === 'completed' ? '#f0fdf4' : '#ffffff'};border:1px solid ${t.status === 'completed' ? '#86efac' : '#e2e8f0'};border-radius:6px;font-size:.82rem">
              <span class="fd-chip ${t.status === 'completed' ? 'green' : 'grey'} sm">${esc(t.status)}</span>
              <b>${esc(t.title)}</b>
              <span style="color:#64748b;margin-left:auto">Due: ${esc(t.due_date)}</span>
              ${t.water_liters ? `<span class="fd-chip teal sm">${Number(t.water_liters).toLocaleString()} L</span>` : ""}
            </div>
          `).join("") : `<p style="color:#64748b;font-size:.84rem">No tasks generated.</p>`}
        </div>
      </div>

      <!-- 4. Request Context & Agronomic Details -->
      <div class="fd-panel" style="margin-top:14px">
        <h3>Farmer &amp; Field Context</h3>
        <p><b>Farmer:</b> ${esc(a.farmer_name)} · <b>Registered location:</b> ${esc(a.farmer_registered_location || "—")}</p>
        <p><b>State / District / Village:</b> ${esc(a.state || "Karnataka")} · ${esc(a.district || "—")} · ${esc(a.village || "—")}</p>
        <p><b>Crop:</b> ${esc(a.crop_name)} · <b>Variety:</b> ${esc(a.plant_variety || "Not specified")} · <b>Land Area:</b> ${esc(a.land_area || 1.0)} ${esc(a.land_area_unit || "acres")}</p>
        <p><b>Type:</b> ${esc(a.advisory_type === "growing_crop" ? "Already Growing Crop" : "Start New Crop")} · <b>Crop start date:</b> ${esc(a.crop_start_date || "—")}</p>
        <p><b>Soil:</b> ${esc(a.soil_type || "Not supplied")} · <b>Irrigation:</b> ${esc(a.irrigation_method || "Flood / basin")} · <b>Water supply:</b> ${esc(a.water_supply || "Not supplied")}</p>
        <p><b>Weather source:</b> ${esc(weather.status || "unavailable")} ${weather.status === "available" ? `· ${esc(weather.provider)} · ${esc(current.temperature_2m)} °C` : ""}</p>
      </div>

      <!-- 5. Soil Photos -->
      <div class="fd-panel" style="margin-top:14px">
        <h3>Soil photos (stored only)</h3>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px">${soilCards}</div>
        <p style="color:#64748b;font-size:.8rem">No image-based chemical analysis has been performed on these images.</p>
      </div>

      <!-- 6. Additional Guidance -->
      <div class="fd-panel" style="margin-top:14px">
        <h3>Add Additional Specific Guidance</h3>
        <form id="oaGuidanceForm" style="display:grid;gap:10px">
          <label>Guidance type<input class="dz-input" id="oaGuidanceType" required value="General guidance"></label>
          <label>Guidance text<textarea class="dz-input" id="oaGuidanceText" required rows="3" placeholder="Enter additional specific guidance for this farmer"></textarea></label>
          <div>
            <button class="fd-btn primary" type="submit">Save Guidance Note</button>
            <button class="fd-btn ghost" type="button" style="margin-left:8px" onclick="officerAdvisoryDelete(${a.id})">Delete Advisory</button>
          </div>
        </form>
      </div>

      <div class="fd-panel" style="margin-top:14px"><h3>Guidance activity history</h3>${guidance}</div>
    `;

    list.style.display = "none"; detail.style.display = "block";

    // Bind review form
    const reviewForm = document.getElementById("oaReviewForm");
    if (reviewForm) {
      reviewForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const decision = document.getElementById("oaReviewDecision").value;
        const remarks = document.getElementById("oaReviewRemarks").value.trim();
        const res = await api(`/api/officer/advisories/${a.id}/review`, {
          method: "POST",
          body: JSON.stringify({ status: decision, notes: remarks })
        });
        if (!res.ok) {
          if (typeof toast === "function") toast("error", res.data.error || "Review submission failed.");
          return;
        }
        if (typeof toast === "function") toast("success", res.data.message || "Review decision recorded.");
        window.officerAdvisoryOpen(a.id);
      });
    }

    // Bind guidance form
    const guidanceForm = document.getElementById("oaGuidanceForm");
    if (guidanceForm) {
      guidanceForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const payload = { guidance_type: document.getElementById("oaGuidanceType").value.trim(), content: document.getElementById("oaGuidanceText").value.trim() };
        const saved = await api(`/api/officer/advisories/${a.id}/guidance`, { method: "POST", body: JSON.stringify(payload) });
        if (!saved.ok) { if (typeof toast === "function") toast("error", saved.data.error || "Could not save guidance."); return; }
        if (typeof toast === "function") toast("success", "Guidance saved for the farmer.");
        window.officerAdvisoryOpen(a.id);
      });
    }
  };

  window.officerAdvisoryClose = function () {
    document.getElementById("oaDetailView").style.display = "none";
    document.getElementById("oaListView").style.display = "block";
    load();
  };
  window.officerGuidanceDelete = async function (id) {
    if (!confirm("Delete this guidance from the persistent advisory record?")) return;
    const result = await api(`/api/officer/guidance/${id}`, { method: "DELETE" });
    if (!result.ok) { if (typeof toast === "function") toast("error", result.data.error || "Could not delete guidance."); return; }
    if (typeof toast === "function") toast("success", "Guidance deleted.");
    window.officerAdvisoryClose();
  };
  window.officerAdvisoryDelete = async function (id) {
    if (!confirm("Delete this advisory request from the persistent database? The audit trail remains.")) return;
    const result = await api(`/api/officer/advisories/${id}`, { method: "DELETE" });
    if (!result.ok) { if (typeof toast === "function") toast("error", result.data.error || "Could not delete advisory."); return; }
    if (typeof toast === "function") toast("success", "Advisory deleted.");
    window.officerAdvisoryClose();
  };
  window.officerAdvisoryInit = load;
})();
