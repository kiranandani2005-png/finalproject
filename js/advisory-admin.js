/* Admin Advisory Management: Centralized Dataset Catalog, Live Kaggle Sync,
   CSV Upload & Validation, Privacy-Safe System Monitoring, and Audit Logs. */
(function () {
  const esc = (v) => { const el = document.createElement("div"); el.textContent = v == null ? "" : String(v); return el.innerHTML; };
  const fmt = (v) => v ? String(v).replace("T", " ").slice(0, 16) : "—";

  window.adminAdvisoryPage = function (feature) {
    return `
      <div class="fd-ph">
        <div class="ic" style="background:${feature.color}"><i class="fa-solid ${feature.icon}"></i></div>
        <div>
          <h2>Advisory Datasets &amp; Scientific System Monitoring</h2>
          <p>Centralized agronomic datasets, live Kaggle sync, CSV validation, and privacy-safe engine telemetry.</p>
        </div>
      </div>

      <!-- 1. Centralized Dataset Management Catalog -->
      <div class="fd-panel" style="margin-bottom:18px;border-top:3px solid #0f766e">
        <div class="fd-panel-h">
          <div class="ic" style="background:#ccfbf1;color:#0f766e"><i class="fa-solid fa-database"></i></div>
          <div>
            <h3>Centralized Agricultural Dataset Catalog</h3>
            <p style="margin:2px 0 0;color:#64748b;font-size:.8rem">Verified FAO-56 crop coefficients, ICAR-UPAg regional crop calendars, and live Kaggle benchmark datasets.</p>
          </div>
          <div style="margin-left:auto;display:flex;gap:8px">
            <button type="button" class="fd-btn primary sm" onclick="adminSyncKaggle()"><i class="fa-solid fa-arrows-rotate"></i> Sync Kaggle API</button>
            <button type="button" class="fd-btn ghost sm" onclick="adminOpenUploadCsvModal()"><i class="fa-solid fa-cloud-arrow-up"></i> Upload CSV</button>
          </div>
        </div>
        <div id="aaDatasetsTable" class="fd-tablewrap" style="margin-top:10px">Loading datasets catalog…</div>
      </div>

      <!-- 2. Privacy-Safe System Monitoring (Zero Farmer PII) -->
      <div class="fd-panel" style="margin-bottom:18px;border-top:3px solid #0284c7">
        <div class="fd-panel-h">
          <div class="ic" style="background:#e0f2fe;color:#0284c7"><i class="fa-solid fa-chart-line"></i></div>
          <div>
            <h3>Advisory Engine Telemetry &amp; Quality Monitoring</h3>
            <p style="margin:2px 0 0;color:#64748b;font-size:.8rem">Strictly privacy-safe: real-time performance, FAO-56 execution rates, and missing inputs breakdown without farmer PII.</p>
          </div>
        </div>
        <div id="aaMonitoringKPIs" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin-top:14px"></div>
        <div id="aaMissingInputsBreakdown" style="margin-top:14px"></div>
        <div style="margin-top:16px">
          <h4 style="font-size:.88rem;margin:0 0 8px;color:#1e293b"><i class="fa-solid fa-microchip"></i> Recent Calculation Telemetry (Strictly Anonymized)</h4>
          <div id="aaCalculationLogs" class="fd-tablewrap">Loading calculation logs…</div>
        </div>
      </div>

      <!-- 3. Advisory Alert Audit -->
      <div id="aaAlertsPanel" style="margin-bottom:18px">
        <div class="fd-panel">
          <div class="fd-panel-h">
            <div class="ic" style="background:#fef3c7;color:#b45309"><i class="fa-solid fa-bell"></i></div>
            <div>
              <h3>Automated Advisory Alert Audit</h3>
              <p style="margin:2px 0 0;color:#64748b;font-size:.8rem">Every automated alert and its lifecycle: generated, displayed, acknowledged, resolved.</p>
            </div>
          </div>
          <div id="aaAlertCounts" style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px"></div>
          <div id="aaAlerts" class="fd-tablewrap">Loading alerts…</div>
        </div>
      </div>

      <!-- 4. Officer-to-Farmer Activity Audit Trail -->
      <div id="aaList">
        <div class="fd-panel">
          <div class="fd-panel-h">
            <div class="ic" style="background:#f1f5f9;color:#334155"><i class="fa-solid fa-list-check"></i></div>
            <h3>Officer-to-Farmer Advisory Activity Audit</h3>
          </div>
          <div id="aaTable" class="fd-tablewrap">Loading advisory audit…</div>
        </div>
      </div>

      <div id="aaDetail" style="display:none"></div>
    `;
  };

  async function load() {
    const [result, alertsRes, datasetsRes, monitoringRes] = await Promise.all([
      api("/api/admin/advisory-activity"),
      api("/api/admin/advisory-alerts"),
      api("/api/admin/advisory-datasets"),
      api("/api/admin/advisory-monitoring")
    ]);

    // 1. Render Datasets Catalog
    const dsHost = document.getElementById("aaDatasetsTable");
    if (dsHost) {
      if (!datasetsRes.ok) {
        dsHost.innerHTML = `<p style="color:#b91c1c">Could not load datasets catalog.</p>`;
      } else {
        const dss = datasetsRes.data.datasets || [];
        dsHost.innerHTML = dss.length ? `
          <table class="fd-table">
            <thead>
              <tr>
                <th>Dataset Name &amp; Category</th>
                <th>Provider / Source</th>
                <th>Records &amp; Schema</th>
                <th>Version / Published</th>
                <th>Quality Verification</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              ${dss.map(d => {
                const val = d.validation_summary || {};
                const cols = d.columns || [];
                return `
                  <tr>
                    <td><b>${esc(d.name)}</b><br><small style="color:#0f766e">${esc(d.category)}</small></td>
                    <td>${esc(d.provider)}<br><small>${esc(d.geographic_coverage || "Pan-India")}</small></td>
                    <td><b>${Number(d.record_count || 0).toLocaleString()}</b> records<br><small style="color:#64748b">${cols.slice(0, 4).join(", ")}${cols.length > 4 ? "..." : ""}</small></td>
                    <td>${esc(d.version || "v1.0")}<br><small>${esc(d.publication_date || "—")}</small></td>
                    <td>
                      <span class="fd-chip green sm">${esc(val.quality_status || "Verified")}</span><br>
                      <small style="color:#64748b">Nulls: ${val.missing_values_count || 0} · Dups: ${val.duplicate_rows_count || 0}</small>
                    </td>
                    <td>
                      <span class="fd-chip ${d.status === "active" ? "green" : "grey"} sm">${esc(d.status)}</span>
                    </td>
                    <td>
                      <button type="button" class="fd-btn ghost sm" onclick="adminTogglePublishDataset(${d.id})">
                        ${d.status === "active" ? "Unpublish" : "Publish"}
                      </button>
                    </td>
                  </tr>
                `;
              }).join("")}
            </tbody>
          </table>
        ` : `<p style="color:#64748b">No datasets registered in catalog.</p>`;
      }
    }

    // 2. Render Telemetry & Monitoring (Zero Farmer PII)
    if (monitoringRes.ok) {
      const m = monitoringRes.data;
      const kpiHost = document.getElementById("aaMonitoringKPIs");
      if (kpiHost) {
        kpiHost.innerHTML = `
          <div class="pa-metric" style="background:#f0fdf4;border-color:#bbf7d0">
            <span style="color:#15803d">Total Calculations Run</span>
            <b style="color:#16a34a;font-size:1.3rem">${Number(m.total_calculations || 0).toLocaleString()}</b>
            <small style="color:#64748b;font-size:.72rem">Calculations on record</small>
          </div>
          <div class="pa-metric" style="background:#f0f9ff;border-color:#bae6fd">
            <span style="color:#0369a1">FAO-56 Applied Rate</span>
            <b style="color:#0284c7;font-size:1.3rem">${m.fao56_coverage_rate_pct}%</b>
            <small style="color:#64748b;font-size:.72rem">Penman-Monteith engine</small>
          </div>
          <div class="pa-metric">
            <span>Live Weather Rate</span>
            <b>${m.weather_integration_rate_pct}%</b>
            <small style="color:#64748b;font-size:.72rem">Open-Meteo live sync</small>
          </div>
          <div class="pa-metric">
            <span>Avg Execution Time</span>
            <b style="color:#0f766e">${m.average_calculation_duration_ms} ms</b>
            <small style="color:#64748b;font-size:.72rem">Sub-100ms benchmark</small>
          </div>
          <div class="pa-metric">
            <span>Active Datasets</span>
            <b>${m.active_datasets_count}</b>
            <small style="color:#64748b;font-size:.72rem">Registered in catalog</small>
          </div>
        `;
      }

      // Missing inputs breakdown
      const missingHost = document.getElementById("aaMissingInputsBreakdown");
      if (missingHost && m.missing_inputs_frequency) {
        const keys = Object.keys(m.missing_inputs_frequency);
        if (keys.length) {
          missingHost.innerHTML = `
            <div style="background:#f8fafc;padding:12px;border-radius:8px;border:1px solid #e2e8f0;font-size:.82rem">
              <b style="color:#334155;display:block;margin-bottom:6px"><i class="fa-solid fa-triangle-exclamation" style="color:#f59e0b"></i> Most Common Omitted Farmer Inputs (Fallback Defaults Applied):</b>
              <div style="display:flex;gap:12px;flex-wrap:wrap">
                ${keys.map(k => `<span>${esc(k)}: <b>${m.missing_inputs_frequency[k]}</b> times</span>`).join(" · ")}
              </div>
            </div>
          `;
        }
      }

      // Calculation logs
      const calcLogsHost = document.getElementById("aaCalculationLogs");
      if (calcLogsHost) {
        const logs = m.recent_calculation_logs || [];
        calcLogsHost.innerHTML = logs.length ? `
          <table class="fd-table">
            <thead>
              <tr>
                <th>Crop</th>
                <th>Region</th>
                <th>Calculation Status</th>
                <th>FAO-56 Applied</th>
                <th>Weather Applied</th>
                <th>Duration</th>
                <th>Timestamp</th>
              </tr>
            </thead>
            <tbody>
              ${logs.map(l => `
                <tr>
                  <td><b>${esc(l.crop_name)}</b></td>
                  <td>${esc(l.state || "Karnataka")}${l.district ? " · " + esc(l.district) : ""}</td>
                  <td><span class="fd-chip ${l.calculation_status === "success" ? "green" : "amber"} sm">${esc(l.calculation_status)}</span></td>
                  <td>${l.fao56_applied ? '<span class="fd-chip teal sm">Yes</span>' : '<span class="fd-chip grey sm">No</span>'}</td>
                  <td>${l.weather_applied ? '<span class="fd-chip blue sm">Yes</span>' : '<span class="fd-chip grey sm">No</span>'}</td>
                  <td>${l.duration_ms} ms</td>
                  <td><small>${esc(fmt(l.created_at))}</small></td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        ` : `<p style="color:#64748b">No calculation telemetry recorded yet.</p>`;
      }
    }

    // 3. Render Activity Table
    const host = document.getElementById("aaTable");
    if (host) {
      if (!result.ok) { host.innerHTML = `<p style="color:#b91c1c">Could not load advisory audit activity.</p>`; }
      else {
        const rows = result.data.activity || [];
        host.innerHTML = rows.length ? `<table class="fd-table"><thead><tr><th>Farmer</th><th>Officer / actor</th><th>Activity type</th><th>Date & time</th><th>Status</th><th>Action</th></tr></thead><tbody>${rows.map((r) => `<tr><td>${esc(r.farmer_name || "Deleted farmer record")}</td><td>${esc(r.actor_name)}<br><small>${esc(r.actor_role)}</small></td><td>${esc(r.action)}</td><td>${esc(fmt(r.created_at))}</td><td><span class="fd-chip blue">Audited</span></td><td>${r.advisory_id ? `<button class="fd-btn ghost sm" onclick="adminAdvisoryOpen(${r.advisory_id})">View details</button>` : "—"}</td></tr>`).join("")}</tbody></table>` : `<div class="fd-empty"><div class="ei"><i class="fa-solid fa-clipboard-list"></i></div><h4>No advisory activity yet</h4><p>Activity is recorded when a farmer saves an advisory request or an officer acts on it.</p></div>`;
      }
    }

    // 4. Render Alert Audit
    const alertHost = document.getElementById("aaAlerts");
    const countHost = document.getElementById("aaAlertCounts");
    if (alertHost) {
      if (!alertsRes.ok) { alertHost.innerHTML = `<p style="color:#b91c1c">Could not load advisory alerts.</p>`; }
      else {
        const counts = alertsRes.data.status_counts || {};
        if (countHost) {
          countHost.innerHTML = Object.keys(counts).sort().map((k) => {
            const chip = k === "resolved" ? "green" : (k === "acknowledged" ? "blue" : (k === "generated" ? "grey" : "amber"));
            return `<span class="fd-chip ${chip}">${esc(k)}: ${esc(counts[k])}</span>`;
          }).join(" ");
        }
        const alerts = alertsRes.data.alerts || [];
        alertHost.innerHTML = alerts.length ? `<table class="fd-table"><thead><tr><th>Severity</th><th>Alert</th><th>Farmer / crop</th><th>Expected</th><th>Status</th><th>Source</th><th>Action</th></tr></thead><tbody>${alerts.map((r) => {
          const ev = r.source_evidence || r.evidence || {};
          const chip = r.severity === "urgent" || r.severity === "high" ? "red" : (r.severity === "watch" ? "amber" : "blue");
          return `<tr><td><span class="fd-chip ${chip}">${esc(r.severity)}</span></td><td><b>${esc(r.title)}</b><br><small>${esc(r.message || "")}</small></td><td>${esc(r.farmer_name || "")}<br><small>${esc(r.crop_name || "")}</small></td><td>${esc(r.expected_date || "—")}</td><td><span class="fd-chip grey">${esc(r.status)}</span></td><td><small>${esc(ev.source || ev.provider || "—")}</small></td><td><button class="fd-btn ghost sm" onclick="adminAdvisoryOpen(${r.advisory_id})">View</button></td></tr>`;
        }).join("")}</tbody></table>` : `<p style="color:#64748b">No alerts have been generated yet.</p>`;
      }
    }
  }

  // Live Kaggle API Sync Caller
  window.adminSyncKaggle = async function () {
    if (!confirm("Trigger real-time live dataset sync from Kaggle API using configured backend/.env credentials?")) return;
    if (typeof toast === "function") toast("info", "Syncing verified datasets from Kaggle API…");
    const res = await api("/api/admin/advisory-datasets/kaggle-sync", { method: "POST" });
    if (!res.ok) {
      if (typeof toast === "function") toast("error", (res.data && res.data.error) || "Kaggle sync failed.");
      return;
    }
    const results = res.data.results || [];
    const summary = results.map(r => `${r.dataset_key}: ${r.status === 'synced' ? r.records + ' records synced' : r.status}`).join(", ");
    if (typeof toast === "function") toast("success", `Kaggle Sync Completed: ${summary}`);
    load();
  };

  // Toggle publish status for a dataset
  window.adminTogglePublishDataset = async function (id) {
    const res = await api(`/api/admin/advisory-datasets/${id}/publish`, { method: "POST" });
    if (!res.ok) {
      if (typeof toast === "function") toast("error", (res.data && res.data.error) || "Publish action failed.");
      return;
    }
    if (typeof toast === "function") toast("success", res.data.message || "Dataset status updated.");
    load();
  };

  // CSV Upload & Validation Modal
  window.adminOpenUploadCsvModal = function () {
    const existing = document.getElementById("aaUploadModal");
    if (existing) existing.remove();

    const modal = document.createElement("div");
    modal.id = "aaUploadModal";
    modal.className = "pa-modal-desk";
    modal.innerHTML = `
      <div class="pa-modal-dialog" style="max-width:550px">
        <div class="pa-modal-header">
          <h3><i class="fa-solid fa-file-csv" style="color:#0f766e"></i> Upload &amp; Validate Agronomic CSV Dataset</h3>
          <button type="button" class="dz-btn ghost sm" onclick="document.getElementById('aaUploadModal').remove()"><i class="fa-solid fa-xmark"></i></button>
        </div>
        <form id="aaUploadForm" class="pa-modal-body" style="display:grid;gap:10px">
          <div>
            <label style="font-size:.82rem;font-weight:700;display:block;margin-bottom:4px">Dataset Name *</label>
            <input class="dz-input" id="aaDsName" required placeholder="e.g. Karnataka Cotton Crop Water Benchmark" style="width:100%">
          </div>
          <div>
            <label style="font-size:.82rem;font-weight:700;display:block;margin-bottom:4px">Dataset Category</label>
            <select class="dz-input" id="aaDsCategory" style="width:100%">
              <option value="crop_water_benchmark">Crop Water Benchmark</option>
              <option value="crop_calendar">Regional Crop Calendar</option>
              <option value="soil_hydraulics">Soil Hydraulic Reference</option>
              <option value="custom_agronomy">Custom Agronomy Dataset</option>
            </select>
          </div>
          <div>
            <label style="font-size:.82rem;font-weight:700;display:block;margin-bottom:4px">Select CSV File *</label>
            <input type="file" id="aaDsFile" accept=".csv,text/csv" required class="dz-input" style="width:100%">
            <small style="color:#64748b;font-size:.75rem">Upload a clean CSV. The system checks schemas, detects missing values and flags duplicate rows.</small>
          </div>
          <div id="aaValidationPreview" style="display:none;background:#f8fafc;padding:10px;border-radius:6px;border:1px solid #e2e8f0;font-size:.8rem"></div>
          <div class="pa-modal-footer" style="padding:10px 0 0">
            <button type="button" class="fd-btn ghost sm" onclick="document.getElementById('aaUploadModal').remove()">Cancel</button>
            <button type="submit" class="fd-btn primary sm"><i class="fa-solid fa-check"></i> Validate &amp; Register Dataset</button>
          </div>
        </form>
      </div>
    `;
    document.body.appendChild(modal);

    document.getElementById("aaUploadForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const fileInput = document.getElementById("aaDsFile");
      if (!fileInput.files.length) return;

      const file = fileInput.files[0];
      const text = await file.text();
      const name = document.getElementById("aaDsName").value.trim();
      const category = document.getElementById("aaDsCategory").value;

      const res = await api("/api/admin/advisory-datasets/upload-csv", {
        method: "POST",
        body: JSON.stringify({
          filename: file.name,
          content: text,
          name: name,
          category: category
        })
      });

      if (!res.ok) {
        if (typeof toast === "function") toast("error", (res.data && res.data.error) || "CSV upload failed.");
        return;
      }

      const val = res.data.validation || {};
      modal.remove();
      if (typeof toast === "function") toast("success", `Dataset registered: ${res.data.total_rows} rows verified (${val.duplicate_rows_count} duplicates, ${val.missing_values_count} nulls detected).`);
      load();
    });
  };

  window.adminAdvisoryOpen = async function (id) {
    const result = await api(`/api/admin/advisories/${id}`);
    if (!result.ok) { if (typeof toast === "function") toast("error", result.data.error || "Could not load advisory details."); return; }
    const a = result.data.advisory, list = document.getElementById("aaList"), detail = document.getElementById("aaDetail"), weather = a.weather_snapshot || {};
    const guidance = (a.guidance || []).length ? a.guidance.map((g) => `<li><b>${esc(g.officer_name)}</b> · ${esc(g.guidance_type)} · ${esc(fmt(g.created_at))}<br>${esc(g.content)} <small>(${esc(g.status)})</small></li>`).join("") : "<li>No officer guidance exists for this advisory.</li>";
    detail.innerHTML = `<div class="fd-ph"><div class="ic" style="background:#0f766e"><i class="fa-solid fa-file-shield"></i></div><div><h2>Authorized Advisory Details</h2><p>Record #${a.id}</p></div></div><button class="fd-btn ghost sm" onclick="adminAdvisoryClose()"><i class="fa-solid fa-arrow-left"></i> Back to audit</button><div class="fd-panel" style="margin-top:14px"><h3>Farmer request</h3><p><b>Farmer:</b> ${esc(a.farmer_name)} · <b>Crop:</b> ${esc(a.crop_name)} · <b>Location:</b> ${esc(a.location_name)}</p><p><b>Type:</b> ${esc(a.advisory_type === "growing_crop" ? "Already Growing Crop" : "Start New Crop")} · <b>Crop start date:</b> ${esc(a.crop_start_date || "—")}</p><p><b>Soil:</b> ${esc(a.soil_type || "—")} · <b>Water supply:</b> ${esc(a.water_supply || "—")}</p><p><b>Request date:</b> ${esc(fmt(a.created_at))} · <b>Record status:</b> ${esc(a.status)}</p><p><b>Weather evidence:</b> ${esc(weather.status || "unavailable")} ${weather.retrieved_at ? `· ${esc(fmt(weather.retrieved_at))}` : ""}</p><p><b>Satellite evidence:</b> ${esc((a.satellite_snapshot || {}).status || "not_configured")}</p></div><div class="fd-panel" style="margin-top:14px"><h3>Officer guidance history</h3><ul style="margin:0;padding-left:20px;display:grid;gap:10px">${guidance}</ul></div>`;
    list.style.display = "none"; detail.style.display = "block";
  };
  window.adminAdvisoryClose = function () { document.getElementById("aaDetail").style.display = "none"; document.getElementById("aaList").style.display = "block"; load(); };
  window.adminAdvisoryInit = load;
})();
