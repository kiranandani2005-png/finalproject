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

  // Officer Review & Verification Status Banner
  function officerReviewBanner(a) {
    const status = (a.officer_review_status || "pending").toLowerCase();
    const notes = a.officer_review_notes;
    const reviewedAt = a.reviewed_at ? paFmt(a.reviewed_at) : "";

    if (status === "approved") {
      return `
        <div style="background:#f0fdf4;border:1px solid #86efac;border-left:4px solid #16a34a;border-radius:8px;padding:12px 16px;margin:12px 0;display:flex;align-items:flex-start;gap:12px">
          <i class="fa-solid fa-circle-check" style="color:#16a34a;font-size:1.4rem;margin-top:2px"></i>
          <div style="flex:1">
            <div style="display:flex;align-items:center;gap:8px">
              <b style="color:#166534">Officially Reviewed &amp; Approved by Agriculture Officer</b>
              <span class="fd-chip green">Verified</span>
            </div>
            ${notes ? `<p style="margin:4px 0 0;font-size:.85rem;color:#14532d"><b>Officer Remarks:</b> ${paEsc(notes)}</p>` : ""}
            ${reviewedAt ? `<small style="color:#15803d">Reviewed on ${paEsc(reviewedAt)}</small>` : ""}
          </div>
        </div>
      `;
    } else if (status === "correction_requested") {
      return `
        <div style="background:#fef2f2;border:1px solid #fca5a5;border-left:4px solid #dc2626;border-radius:8px;padding:12px 16px;margin:12px 0;display:flex;align-items:flex-start;gap:12px">
          <i class="fa-solid fa-triangle-exclamation" style="color:#dc2626;font-size:1.4rem;margin-top:2px"></i>
          <div style="flex:1">
            <div style="display:flex;align-items:center;gap:8px">
              <b style="color:#991b1b">Officer Action Required: Correction Requested</b>
              <span class="fd-chip red">Attention Needed</span>
            </div>
            ${notes ? `<p style="margin:4px 0 0;font-size:.85rem;color:#7f1d1d"><b>Officer Remarks:</b> ${paEsc(notes)}</p>` : ""}
            <p style="margin:4px 0 0;font-size:.82rem;color:#b91c1c">Please click 'Edit Crop Details' above to update the requested parameters.</p>
          </div>
        </div>
      `;
    }
    return `
      <div style="background:#f8fafc;border:1px solid #e2e8f0;border-left:4px solid #0284c7;border-radius:8px;padding:10px 14px;margin:12px 0;display:flex;align-items:center;gap:10px">
        <i class="fa-solid fa-user-shield" style="color:#0284c7"></i>
        <span style="font-size:.84rem;color:#334155"><b>Jurisdiction Status:</b> Advisory generated and submitted to local Agriculture Officer for field verification.</span>
        <span class="fd-chip blue" style="margin-left:auto">Pending Review</span>
      </div>
    `;
  }

  // FAO-56 Crop Water Requirements & Irrigation Schedule Card
  function fao56WaterPanel(fao56) {
    if (!fao56 || !fao56.available) {
      return `
        <div class="fd-panel" style="margin-top:14px">
          <div class="fd-panel-h">
            <div class="ic" style="background:#e0f2fe;color:#0369a1"><i class="fa-solid fa-droplet"></i></div>
            <div><h3>FAO-56 Crop Water &amp; Irrigation Schedule</h3><small style="color:#64748b">FAO Irrigation and Drainage Paper No. 56 Penman-Monteith methodology</small></div>
          </div>
          <p style="color:#64748b;font-size:.88rem">Scientific FAO-56 crop water requirement is calculating or awaiting specific crop coefficient match.</p>
        </div>
      `;
    }

    const req = fao56.fao56_water_requirements || {};
    const stages = fao56.stage_breakdown || [];
    const weatherAdj = fao56.weather_based_adjustments || [];

    return `
      <div class="fd-panel" style="margin-top:14px;border-top:3px solid #0284c7">
        <div class="fd-panel-h">
          <div class="ic" style="background:#e0f2fe;color:#0284c7"><i class="fa-solid fa-faucet-drip"></i></div>
          <div>
            <h3>FAO-56 Crop Water Requirements &amp; Irrigation Schedule</h3>
            <p style="margin:2px 0 0;color:#64748b;font-size:.82rem">Scientifically computed using FAO-56 Penman-Monteith &amp; Hargreaves methodology, USDA SCS effective rainfall, and ${paEsc(req.efficiency_label || "selected irrigation method")}.</p>
          </div>
          <div style="margin-left:auto">
            <span class="fd-chip teal">FAO-56 Verified</span>
          </div>
        </div>

        <!-- Water requirement summary metrics -->
        <div class="pa-metrics" style="margin-top:14px">
          <div class="pa-metric" style="background:#f0f9ff;border-color:#bae6fd">
            <span style="color:#0369a1">Daily Field Water Demand</span>
            <b style="color:#0284c7;font-size:1.3rem">${req.daily_water_need_liters ? Number(req.daily_water_need_liters).toLocaleString() : "—"} <small style="font-size:.75rem">Liters/day</small></b>
            <small style="color:#64748b;font-size:.72rem">Area: ${paEsc(req.field_area_acre)} acres</small>
          </div>
          <div class="pa-metric" style="background:#f0fdf4;border-color:#bbf7d0">
            <span style="color:#15803d">Per Irrigation Event</span>
            <b style="color:#16a34a;font-size:1.3rem">${req.water_per_irrigation_event_liters ? Number(req.water_per_irrigation_event_liters).toLocaleString() : "—"} <small style="font-size:.75rem">Liters</small></b>
            <small style="color:#64748b;font-size:.72rem">Every ${paEsc(req.recommended_irrigation_interval_days || 4)} days</small>
          </div>
          <div class="pa-metric">
            <span>Weekly Water Need</span>
            <b>${req.weekly_water_need_liters ? Number(req.weekly_water_need_liters).toLocaleString() : "—"} <small style="font-size:.75rem">L/week</small></b>
            <small style="color:#64748b;font-size:.72rem">Net + application losses</small>
          </div>
          <div class="pa-metric">
            <span>Current Crop Coeff (Kc)</span>
            <b style="color:#0f766e">${req.crop_coefficient_kc != null ? req.crop_coefficient_kc.toFixed(2) : "—"}</b>
            <small style="color:#64748b;font-size:.72rem">${paEsc(req.kc_stage_label || "")}</small>
          </div>
        </div>

        <!-- Scientific parameter strip -->
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:8px;margin-top:12px;background:#f8fafc;padding:12px;border-radius:8px;border:1px solid #e2e8f0;font-size:.8rem">
          <div><b>Reference ET₀:</b> ${req.reference_et0_mm_day != null ? req.reference_et0_mm_day.toFixed(2) : "—"} mm/day <small style="color:#64748b">(${paEsc(req.et0_source || "Open-Meteo")})</small></div>
          <div><b>Crop ETc (Kc × ET₀):</b> ${req.crop_evapotranspiration_etc_mm_day != null ? req.crop_evapotranspiration_etc_mm_day.toFixed(2) : "—"} mm/day</div>
          <div><b>Effective Rainfall:</b> ${req.effective_rainfall_mm_day != null ? req.effective_rainfall_mm_day.toFixed(2) : "0.00"} mm/day (USDA SCS)</div>
          <div><b>Gross Irrigation Depth:</b> ${req.gross_irrigation_mm_day != null ? req.gross_irrigation_mm_day.toFixed(2) : "—"} mm/day</div>
          <div><b>Application Efficiency:</b> ${paEsc(req.application_efficiency_pct)}% (${paEsc(req.efficiency_label)})</div>
          <div><b>Soil Readily Avail. Water (RAW):</b> ${req.readily_available_moisture_raw_mm != null ? req.readily_available_moisture_raw_mm.toFixed(1) : "—"} mm</div>
        </div>

        <!-- Real-time dynamic weather adjustments -->
        ${weatherAdj.length ? `
          <div style="margin-top:12px">
            <h4 style="font-size:.86rem;margin:0 0 6px;color:#1e293b"><i class="fa-solid fa-cloud-bolt" style="color:#0284c7"></i> Dynamic Weather Irrigation Adjustments</h4>
            ${weatherAdj.map(adj => `
              <div style="background:${adj.type === 'rain_pause' ? '#eff6ff' : '#fffbeb'};border:1px solid ${adj.type === 'rain_pause' ? '#bfdbfe' : '#fde68a'};border-radius:6px;padding:8px 12px;margin-bottom:6px;font-size:.82rem">
                <b style="color:${adj.type === 'rain_pause' ? '#1d4ed8' : '#b45309'}">${paEsc(adj.type === 'rain_pause' ? 'Rain Pause Alert' : 'Heatwave Transpiration Advisory')}:</b> ${paEsc(adj.message)}
              </div>
            `).join("")}
          </div>
        ` : ""}

        <!-- Growth stage timeline -->
        ${stages.length ? `
          <div style="margin-top:14px">
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px">
              <h4 style="font-size:.88rem;margin:0;color:#1e293b"><i class="fa-solid fa-timeline" style="color:#15803d"></i> ICAR-UPAg Growth Stage Calendar &amp; Milestones</h4>
              <small style="color:#64748b">Estimated Harvest: <b>${paEsc(fao56.estimated_harvest_date || "—")}</b> (${paEsc(fao56.total_growth_duration_days || "—")} days total)</small>
            </div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px">
              ${stages.map((st, i) => `
                <div style="border:1px solid ${st.is_current ? '#0284c7' : (st.is_completed ? '#86efac' : '#e2e8f0')};background:${st.is_current ? '#f0f9ff' : (st.is_completed ? '#f0fdf4' : '#ffffff')};border-radius:8px;padding:10px">
                  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:4px">
                    <span style="font-size:.74rem;font-weight:700;color:${st.is_current ? '#0369a1' : (st.is_completed ? '#15803d' : '#64748b')}">Stage ${i + 1} (${st.stage_length_days}d)</span>
                    ${st.is_current ? '<span class="fd-chip blue sm">Current</span>' : (st.is_completed ? '<span class="fd-chip green sm"><i class="fa-solid fa-check"></i> Done</span>' : '<span class="fd-chip grey sm">Upcoming</span>')}
                  </div>
                  <b style="font-size:.84rem;display:block;margin-bottom:4px;color:#1e293b">${paEsc(st.stage_name)}</b>
                  <div style="font-size:.76rem;color:#475569;margin-bottom:4px"><i class="fa-regular fa-calendar"></i> ${paEsc(st.start_date)} to ${paEsc(st.end_date)}</div>
                  <p style="margin:0;font-size:.74rem;color:#64748b;line-height:1.3">${paEsc(st.agronomic_action)}</p>
                </div>
              `).join("")}
            </div>
          </div>
        ` : ""}
      </div>
    `;
  }

  // Actionable Farm Activity & Task Tracker Panel
  function actionableTaskTrackerPanel(advisoryId, tasks) {
    const taskList = tasks || [];
    const total = taskList.length;
    const completed = taskList.filter(t => t.status === "completed").length;
    const pct = total > 0 ? Math.round((completed / total) * 100) : 0;

    return `
      <div class="fd-panel" style="margin-top:14px;border-left:4px solid #15803d">
        <div class="fd-panel-h">
          <div class="ic" style="background:#dcfce7;color:#15803d"><i class="fa-solid fa-list-check"></i></div>
          <div>
            <h3>Actionable Farming Task Tracker</h3>
            <p style="margin:2px 0 0;color:#64748b;font-size:.82rem">Track field activities, irrigation events, and crop monitoring milestones. Toggle completion as you perform each farm task.</p>
          </div>
          <div style="margin-left:auto;text-align:right">
            <b style="color:#15803d;font-size:1.1rem">${completed} / ${total}</b> <small style="color:#64748b">Completed</small>
          </div>
        </div>

        <div style="margin-top:10px;background:#e2e8f0;border-radius:999px;height:8px;overflow:hidden">
          <div style="background:#16a34a;height:100%;width:${pct}%;transition:width .3s ease"></div>
        </div>

        <div style="margin-top:14px;display:grid;gap:8px">
          ${taskList.length ? taskList.map(task => {
            const isDone = task.status === "completed";
            const icon = task.activity_type === "irrigation" ? "fa-droplet" : (task.activity_type === "fertilizer" ? "fa-flask" : "fa-eye");
            const iconColor = task.activity_type === "irrigation" ? "#0284c7" : (task.activity_type === "fertilizer" ? "#b45309" : "#15803d");
            return `
              <div style="display:flex;align-items:flex-start;gap:12px;padding:12px;border:1px solid ${isDone ? '#86efac' : '#e2e8f0'};background:${isDone ? '#f0fdf4' : '#ffffff'};border-radius:8px">
                <button type="button" class="fd-btn sm ${isDone ? 'success' : 'ghost'}" onclick="personalAdvisoryToggleTask(${advisoryId}, ${task.id})" style="padding:6px 10px;margin-top:2px" title="Toggle status">
                  <i class="fa-solid ${isDone ? 'fa-circle-check' : 'fa-circle'}"></i> ${isDone ? 'Completed' : 'Mark Done'}
                </button>
                <div style="flex:1">
                  <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                    <span style="font-size:.76rem;color:${iconColor};font-weight:700"><i class="fa-solid ${icon}"></i> ${paEsc(task.stage_name)}</span>
                    <span style="font-size:.76rem;color:#64748b">· Due: <b>${paEsc(task.due_date)}</b></span>
                    ${task.water_liters ? `<span class="fd-chip teal sm">${Number(task.water_liters).toLocaleString()} L</span>` : ""}
                  </div>
                  <b style="font-size:.88rem;color:#1e293b;display:block;margin:3px 0 2px">${paEsc(task.title)}</b>
                  <p style="margin:0;font-size:.8rem;color:#475569;line-height:1.3">${paEsc(task.description)}</p>
                  ${isDone && task.completed_at ? `<small style="color:#15803d;font-size:.72rem">Completed at: ${paEsc(paFmt(task.completed_at))}</small>` : ""}
                </div>
              </div>
            `;
          }).join("") : `<p style="color:#64748b;font-size:.85rem">No tasks scheduled yet.</p>`}
        </div>
      </div>
    `;
  }

  // Interactive task toggle caller
  window.personalAdvisoryToggleTask = async function(advisoryId, taskId) {
    const res = await api(`/api/farmer/advisories/${advisoryId}/tasks/${taskId}/toggle`, { method: "POST" });
    if (!res.ok) {
      if (typeof toast === "function") toast("error", (res.data && res.data.error) || "Could not update task.");
      return;
    }
    if (typeof toast === "function") toast("success", res.data.message || "Task updated.");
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
            <div><h3>Cultivation Starting Window</h3><small style="color:#64748b">Verified crop calendar</small></div>
          </div>
          <p style="color:#64748b;margin:8px 0">${paEsc(rsw.message || "No verified seasonal calendar is configured for this crop.")}</p>
        </div>`;
    }

    const win = rsw.recommended_window || {};
    const isOpen = win.is_open_now;
    const badge = isOpen
      ? `<span class="fd-chip green"><i class="fa-solid fa-door-open"></i> Optimal Window Open Now</span>`
      : `<span class="fd-chip amber"><i class="fa-solid fa-hourglass-start"></i> Upcoming in ${win.days_until_start} days</span>`;

    const soilMatch = rsw.soil_suitability || {};
    const todayStr = new Date().toISOString().slice(0, 10);

    return `
      <div class="fd-panel" style="margin-top:14px;border-left:4px solid #10b981;background:linear-gradient(180deg,#ffffff 0%,#f0fdf4 100%)">
        <div class="fd-panel-h">
          <div class="ic" style="background:#dcfce7;color:#15803d"><i class="fa-solid fa-calendar-check"></i></div>
          <div>
            <h3>Recommended Sowing / Planting Window</h3>
            <small style="color:#64748b">Verified ICAR &amp; State Department Crop Calendar Reference</small>
          </div>
          <div style="margin-left:auto">${badge}</div>
        </div>
        
        <div class="pa-metrics" style="margin:14px 0">
          <div class="pa-metric"><span>Season</span><b>${paEsc(rsw.season_name)}</b></div>
          <div class="pa-metric"><span>Recommended Dates</span><b>${paEsc(win.from_date)} → ${paEsc(win.to_date)}</b></div>
          <div class="pa-metric"><span>Window Status</span><b>${isOpen ? "Active Now" : "Starts in " + win.days_until_start + " days"}</b></div>
          <div class="pa-metric"><span>Soil Compatibility</span><b>${soilMatch.compatible ? "Compatible" : "Conditioning Recommended"}</b></div>
        </div>

        <p style="margin:6px 0;font-size:.88rem;color:#1e293b"><b>Agronomic Rationale:</b> ${paEsc(rsw.agronomic_rationale)}</p>
        <p style="margin:6px 0;font-size:.84rem;color:#475569"><b>Soil &amp; Water Note:</b> ${paEsc(soilMatch.note)} ${paEsc(rsw.water_management_note || "")}</p>
        
        <div style="margin-top:16px;padding:14px;border-radius:12px;background:#ffffff;border:1px solid #bbf7d0;display:flex;align-items:center;gap:14px;flex-wrap:wrap">
          <div>
            <b style="color:#166534;display:block;font-size:.9rem"><i class="fa-solid fa-seedling"></i> Have you planted this crop?</b>
            <small style="color:#64748b">Record your actual field sowing date to activate dynamic age and day-by-day lifecycle schedules.</small>
          </div>
          <div style="display:flex;gap:8px;align-items:center;margin-left:auto;flex-wrap:wrap">
            <input type="date" id="paRecordSowingInput" class="dz-input" value="${todayStr}" style="height:36px;font-size:.85rem">
            <button type="button" class="fd-btn primary sm" onclick="personalAdvisoryRecordSowingDate(${a.id})"><i class="fa-solid fa-check"></i> Record Sowing Date</button>
          </div>
        </div>
        <small style="display:block;margin-top:8px;color:#64748b;font-size:.76rem"><b>Reference Source:</b> ${paEsc(rsw.source)} (${paEsc(rsw.citation_basis)})</small>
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
  function interactiveDateNavigationPanel(lc, weather, isNewCrop) {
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
      </div>`;

    // Full Lifecycle Tab Content
    const timelineData = isNewCrop && (lc.prospective_timeline || []).length
      ? lc.prospective_timeline
      : (lc.timeline || []);

    const timelineRows = timelineData.map((entry) => {
      const dates = entry.from_date
        ? `${entry.from_date} → ${entry.to_date}<br><small style="color:#64748b">${paEsc(entry.date_kind || "estimated")}</small>`
        : `Day ${entry.offset_from_days} → Day ${entry.offset_to_days} from start`;
      const statusBadge = entry.stage_is_current
        ? `<span class="fd-chip blue">Current Stage</span>`
        : `<span class="fd-chip ${window.__paChip(entry.status)}">${paEsc(entry.status)}</span>`;
      return `<tr><td><b>${paEsc(entry.stage)}</b></td><td>${dates}</td><td>${statusBadge}</td></tr>`;
    }).join("");

    const fullLifecycleContent = `
      <div>
        <p style="color:#64748b;font-size:.82rem;margin-bottom:8px">
          ${isNewCrop
            ? "Showing prospective seasonal calendar based on the recommended sowing window. Recalculates dynamically once actual planting date is confirmed."
            : "Showing chronological crop lifecycle stages anchored to the confirmed Day 0 start date."}
        </p>
        <div class="fd-tablewrap">
          <table class="fd-table">
            <thead><tr><th>Stage / Period</th><th>Date / Offset Range</th><th>Status</th></tr></thead>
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
      <p><b>Provider:</b> ${paEsc(snapshot.provider)} · <b>Retrieved:</b> ${paEsc(paFmt(snapshot.retrieved_at))} · <b>Coordinates:</b> ${paEsc(fieldLat)} / ${paEsc(fieldLon)}${providerNote}${snapshot.timezone ? ` · ${paEsc(snapshot.timezone)}` : ""}</p>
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
    return `<div class="fd-panel" style="margin-top:14px"><h3>Satellite Environmental Evidence</h3>
      <p><b>Provider:</b> ${paEsc((satellite || {}).provider || "none")} · <b>Status:</b> <span class="fd-chip ${used ? "green" : "grey"}">${paEsc(status)}</span>${(satellite || {}).retrieved_at ? ` · <b>Checked:</b> ${paEsc(paFmt(satellite.retrieved_at))}` : ""}</p>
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
    if (!list.length) return `<div class="fd-panel" id="paGuidanceSection" style="margin-top:14px"><h3>Officer Guidance</h3><p style="color:#64748b">No officer guidance has been added yet. Authorized officers see this request in their dashboard and can add farmer-specific guidance at any time.</p></div>`;
    return `<div class="fd-panel" id="paGuidanceSection" style="margin-top:14px"><h3>Officer Guidance</h3>${list.map((g) => `<div class="pa-guidance"><div class="pa-guidance-h"><b>${paEsc(g.guidance_type)}</b><span class="fd-chip ${g.status === "active" ? "blue" : "grey"}">${paEsc(g.status)}</span></div><p>${paEsc(g.content)}</p><small>${paEsc(g.officer_name)} · ${paEsc(paFmt(g.created_at))}</small></div>`).join("")}</div>`;
  }

  // Conversation Panel
  function conversationPanel(a) {
    const messages = a.followups || [];
    const thread = messages.length ? messages.map((item) => `<div class="pa-guidance"><div class="pa-guidance-h"><b>Your follow-up · ${paEsc(paFmt(item.created_at))}</b></div><p>${paEsc(item.farmer_message)}</p><small><b>System response:</b> ${paEsc(item.system_response)}</small></div>`).join("") : `<p style="color:#64748b">No follow-up messages for this crop advisory yet.</p>`;
    const status = a.workflow_status || "advisory_generated";
    const statusLabel = {
      new: "New", advisory_generated: "Advisory generated", ai_advisory_generated: "Advisory generated",
      officer_assistance_requested: "Officer assistance requested",
      officer_responded: "Officer responded", resolved: "Resolved",
    }[status] || status;
    return `<div class="fd-panel" style="margin-top:14px"><div class="fd-panel-h"><h3>Follow-up &amp; Officer Assistance</h3><span class="fd-chip ${status === "resolved" ? "green" : (status === "officer_assistance_requested" ? "amber" : "blue")}">${paEsc(statusLabel)}</span></div>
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

    // Crop age calculation display
    const cropAgeDisplay = !isNewCrop && a.crop_start_date && lc.days_since_start != null
      ? `${paEsc(lc.days_since_start)} days`
      : (isNewCrop ? "Not started (Planning mode)" : "—");

    const currentStageDisplay = !isNewCrop && lc.current_stage
      ? paEsc(lc.current_stage)
      : (isNewCrop ? "Pre-sowing Planning" : "Awaiting stage match");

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
        <button class="fd-btn ghost sm" onclick="personalAdvisoryOpenEditModal(${a.id})"><i class="fa-solid fa-pen-to-square"></i> Edit Crop Details</button>
        <button class="fd-btn primary sm" onclick="personalAdvisoryRefreshWeather(${a.id})"><i class="fa-solid fa-rotate"></i> Refresh Weather Evidence</button>
        <small id="paRefreshNote" style="color:#64748b"></small>
      </div>

      ${topAlerts ? `<div class="pa-alert-strip">${topAlerts}</div>` : ""}

      <!-- Officer Jurisdiction & Review Verification Banner -->
      ${officerReviewBanner(a)}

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
          <div class="pa-metric"><span>State / District</span><b>${paEsc(a.state || "Karnataka")}${a.district ? " · " + paEsc(a.district) : ""}</b></div>
          <div class="pa-metric"><span>Soil Type</span><b>${paEsc(a.soil_type || "Not supplied")}</b></div>
          <div class="pa-metric"><span>Irrigation Method</span><b>${paEsc(a.irrigation_method || "Flood / basin")}</b></div>
          <div class="pa-metric"><span>Crop Start Date</span><b>${paEsc(a.crop_start_date || (isNewCrop ? "Not started yet" : "Not recorded"))}</b></div>
          <div class="pa-metric"><span>Crop Age</span><b>${cropAgeDisplay}</b></div>
          <div class="pa-metric"><span>Current Stage</span><b>${currentStageDisplay}</b></div>
          <div class="pa-metric"><span>Land Area</span><b>${a.land_area != null ? `${paEsc(a.land_area)} ${paEsc(a.land_area_unit || "")}` : "Not supplied"}</b></div>
        </div>

        <div style="margin-top:10px;font-size:.85rem;color:#475569;display:grid;gap:4px">
          ${a.plant_variety ? `<p style="margin:0"><b>Variety:</b> ${paEsc(a.plant_variety)}</p>` : ""}
          ${a.village ? `<p style="margin:0"><b>Village / Taluk:</b> ${paEsc(a.village)}</p>` : ""}
          ${a.farmer_question ? `<p style="margin:0"><b>Question recorded:</b> ${paEsc(a.farmer_question)}</p>` : ""}
          ${a.input_notes ? `<p style="margin:0"><b>Field context:</b> ${paEsc(a.input_notes)}</p>` : ""}
        </div>
      </div>

      <!-- 2. FAO-56 Crop Water Requirements & Irrigation Schedule Card -->
      ${fao56WaterPanel(report.fao56)}

      <!-- 3. Actionable Farm Activity & Task Tracker -->
      ${actionableTaskTrackerPanel(a.id, a.tasks)}

      <!-- 4. Recommended Sowing Window for Start New Crop -->
      ${isNewCrop ? recommendedStartWindowPanel(a, lc) : ""}

      <!-- 5. Interactive Date Navigation Tabs (Today, 3-Days, 7-Days, Lifecycle) -->
      ${interactiveDateNavigationPanel(lc, weather, isNewCrop)}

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

  // Open Edit Crop Information Modal
  window.personalAdvisoryOpenEditModal = async function (id) {
    const existing = document.getElementById("paEditCropModal");
    if (existing) existing.remove();

    const res = await api(`/api/farmer/advisories/${id}`);
    if (!res.ok) {
      if (typeof toast === "function") toast("error", res.data.error || "Could not retrieve advisory data.");
      return;
    }
    const a = res.data.advisory;
    const paState = window.__paState || {};
    const soilTypes = (paState.options && paState.options.soil_types) || [];
    const waterTypes = (paState.options && paState.options.water_supply_types) || [];
    const currentWaters = (a.water_supply || "").split(",").map((s) => s.trim().toLowerCase());

    const soilOptions = soilTypes.map((s) =>
      `<option value="${paEsc(s)}" ${s === a.soil_type ? "selected" : ""}>${paEsc(s)}</option>`
    ).join("");

    const waterCheckboxes = waterTypes.map((w) => {
      const isChecked = currentWaters.includes(w.toLowerCase()) || currentWaters.some((cw) => w.toLowerCase().includes(cw) || cw.includes(w.toLowerCase()));
      return `
        <label style="display:flex;align-items:center;gap:6px;font-size:.82rem;background:#f8fafc;padding:5px 8px;border-radius:6px;border:1px solid #e2e8f0;cursor:pointer">
          <input type="checkbox" name="paEditWaterOption" value="${paEsc(w)}" ${isChecked ? "checked" : ""}>
          <span>${paEsc(w)}</span>
        </label>`;
    }).join("");

    const isGrowing = a.advisory_type === "growing_crop";

    const modal = document.createElement("div");
    modal.id = "paEditCropModal";
    modal.className = "pa-modal-desk";
    modal.style.cssText = "position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(15,23,42,.6);z-index:99999;display:flex;align-items:center;justify-content:center;padding:16px;overflow-y:auto";
    modal.innerHTML = `
      <div class="pa-modal-dialog" style="background:#ffffff;border-radius:14px;max-width:620px;width:100%;max-height:90vh;overflow-y:auto;box-shadow:0 25px 50px -12px rgba(0,0,0,0.25);border:1px solid #e2e8f0;padding:24px">
        <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #f1f5f9;padding-bottom:14px;margin-bottom:16px">
          <h3 style="margin:0;font-size:1.15rem;display:flex;align-items:center;gap:8px;color:#0f172a">
            <i class="fa-solid fa-pen-to-square" style="color:#0f766e"></i> Edit Advisory #${a.id} Information
          </h3>
          <button type="button" class="fd-btn ghost sm" onclick="document.getElementById('paEditCropModal').remove()"><i class="fa-solid fa-xmark"></i></button>
        </div>
        <form id="paEditCropForm" onsubmit="event.preventDefault();personalAdvisorySubmitEdit(${a.id})" style="display:grid;gap:14px">
          <div>
            <label style="font-size:.83rem;font-weight:700;display:block;margin-bottom:4px;color:#1e293b">Crop Type / Mode *</label>
            <select id="paEditType" class="dz-input" style="width:100%" onchange="document.getElementById('paEditStartWrap').style.display = this.value === 'growing_crop' ? 'block' : 'none'">
              <option value="new_crop" ${!isGrowing ? "selected" : ""}>Start New Crop (Planning Mode)</option>
              <option value="growing_crop" ${isGrowing ? "selected" : ""}>Already Growing Crop</option>
            </select>
          </div>
          <div>
            <label style="font-size:.83rem;font-weight:700;display:block;margin-bottom:4px;color:#1e293b">Crop Name *</label>
            <input type="text" id="paEditCrop" class="dz-input" required value="${paEsc(a.crop_name || "")}" style="width:100%">
          </div>
          <div id="paEditStartWrap" style="display:${isGrowing ? "block" : "none"}">
            <label style="font-size:.83rem;font-weight:700;display:block;margin-bottom:4px;color:#1e293b">Actual Sowing / Planting Date *</label>
            <input type="date" id="paEditStartDate" class="dz-input" value="${paEsc(a.crop_start_date || "")}" style="width:100%">
            <small style="color:#64748b;font-size:.76rem">Mandatory past/current date when your crop was planted.</small>
          </div>
          <div>
            <label style="font-size:.83rem;font-weight:700;display:block;margin-bottom:4px;color:#1e293b">Farming Location *</label>
            <input type="text" id="paEditLocation" class="dz-input" required value="${paEsc(a.location_name || "")}" style="width:100%">
            <div id="paEditLocResults" class="pa-suggest" style="display:none"></div>
          </div>
          <div>
            <label style="font-size:.83rem;font-weight:700;display:block;margin-bottom:4px;color:#1e293b">Soil Type * <small style="font-weight:400;color:#64748b">(Exactly one selection)</small></label>
            <select id="paEditSoil" class="dz-input" required style="width:100%">
              <option value="">Select soil type…</option>
              ${soilOptions}
            </select>
          </div>
          <div>
            <label style="font-size:.83rem;font-weight:700;display:block;margin-bottom:4px;color:#1e293b">Water Supply Sources <small style="font-weight:400;color:#64748b">(Select all that apply)</small></label>
            <div id="paEditWaterChecks" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:6px">
              ${waterCheckboxes}
            </div>
          </div>
          <div>
            <label style="font-size:.83rem;font-weight:700;display:block;margin-bottom:4px;color:#1e293b">Optional Advisory Requirements / Additional Information</label>
            <textarea id="paEditNotes" class="dz-input" rows="2" style="width:100%">${paEsc(a.input_notes || "")}</textarea>
          </div>
          <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:12px;border-top:1px solid #f1f5f9;padding-top:14px">
            <button type="button" class="fd-btn ghost sm" onclick="document.getElementById('paEditCropModal').remove()">Cancel</button>
            <button type="submit" class="fd-btn primary sm" id="paEditSubmitBtn"><i class="fa-solid fa-floppy-disk"></i> Save Changes</button>
          </div>
        </form>
      </div>
    `;
    document.body.appendChild(modal);

    const locInput = document.getElementById("paEditLocation");
    const locBox = document.getElementById("paEditLocResults");
    if (window.SmartAgriPlaces && window.SmartAgriPlaces.attach && locInput && locBox) {
      window.SmartAgriPlaces.attach({
        input: locInput,
        dropdown: locBox,
        onSelect: (item) => {
          locInput.value = item.name;
          locInput.dataset.detail = item.location_detail || "";
          if (item.latitude != null) locInput.dataset.lat = item.latitude;
          if (item.longitude != null) locInput.dataset.lon = item.longitude;
        }
      });
    }
  };

  // Submit Edit Crop Information
  window.personalAdvisorySubmitEdit = async function (id) {
    const btn = document.getElementById("paEditSubmitBtn");
    const crop = document.getElementById("paEditCrop").value.trim();
    const type = document.getElementById("paEditType").value;
    const locInput = document.getElementById("paEditLocation");
    const location = locInput.value.trim();
    const soil = document.getElementById("paEditSoil").value;
    const notes = document.getElementById("paEditNotes").value.trim();
    const startDate = document.getElementById("paEditStartDate") ? document.getElementById("paEditStartDate").value : "";

    const checkedWaters = Array.from(document.querySelectorAll("input[name='paEditWaterOption']:checked")).map((cb) => cb.value);
    const water = checkedWaters.join(", ");

    if (type === "growing_crop" && !startDate) {
      if (typeof toast === "function") toast("error", "Actual planting date is required for an already growing crop.");
      return;
    }

    if (btn) btn.disabled = true;
    const payload = {
      crop_name: crop,
      advisory_type: type,
      location_name: location,
      soil_type: soil,
      water_supply: water,
      notes: notes,
    };
    if (type === "growing_crop") payload.crop_start_date = startDate;
    if (locInput.dataset && locInput.dataset.lat) {
      payload.latitude = parseFloat(locInput.dataset.lat);
      payload.longitude = parseFloat(locInput.dataset.lon);
      payload.location_detail = locInput.dataset.detail || "";
    }

    const res = await api(`/api/farmer/advisories/${id}`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      if (btn) btn.disabled = false;
      if (typeof toast === "function") toast("error", res.data.error || "Could not update crop details.");
      return;
    }

    const modal = document.getElementById("paEditCropModal");
    if (modal) modal.remove();
    if (typeof toast === "function") toast("success", res.data.message || "Crop details updated successfully.");
    window.personalAdvisoryShowDetail(id);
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
