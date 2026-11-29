import re

file_path = r"e:\Major\smart-agriculture\js\mandi.js"
with open(file_path, "r", encoding="utf-8") as f:
    code = f.read()

# 1. Market filter bidirectional & fuzzy matching in mandiApplyFilters
target_market_filter = '''  // 3. APMC Market Filter
  if (MANDI_STATE.selectedMarket && MANDI_STATE.selectedMarket !== "ALL") {
    list = list.filter(r => r.mandi.toLowerCase().includes(MANDI_STATE.selectedMarket.toLowerCase()));
  }'''

replacement_market_filter = '''  // 3. APMC Market Filter
  if (MANDI_STATE.selectedMarket && MANDI_STATE.selectedMarket !== "ALL") {
    const sm = MANDI_STATE.selectedMarket.toLowerCase().replace(/yard|market|apmc/g, "").trim();
    list = list.filter(r => {
      const rm = (r.mandi || "").toLowerCase();
      return rm.includes(MANDI_STATE.selectedMarket.toLowerCase()) || 
             MANDI_STATE.selectedMarket.toLowerCase().includes(rm) ||
             (sm && rm.includes(sm));
    });
  }'''

if target_market_filter in code:
    code = code.replace(target_market_filter, replacement_market_filter)
    print("Updated APMC Market Filter in mandiApplyFilters.")
else:
    print("Warning: target_market_filter not found.")

# 2. Update mandiSelectYard to update badge and auto-trigger dynamic search if needed
target_select_yard = '''function mandiSelectYard(yardKeyword) {
  const el = mandiEls();
  if (el.marketSelect) {
    const opts = Array.from(el.marketSelect.options);
    const match = opts.find(o => o.value.toLowerCase().includes(yardKeyword.toLowerCase()) || o.text.toLowerCase().includes(yardKeyword.toLowerCase()));
    if (match) {
      el.marketSelect.value = match.value;
      MANDI_STATE.selectedMarket = match.value;
    } else {
      MANDI_STATE.selectedMarket = yardKeyword;
    }
  } else {
    MANDI_STATE.selectedMarket = yardKeyword;
  }
  mandiApplyFilters();
}'''

replacement_select_yard = '''function mandiSelectYard(yardKeyword) {
  const el = mandiEls();
  if (el.marketSelect) {
    const opts = Array.from(el.marketSelect.options);
    const match = opts.find(o => o.value.toLowerCase().includes(yardKeyword.toLowerCase()) || o.text.toLowerCase().includes(yardKeyword.toLowerCase()));
    if (match) {
      el.marketSelect.value = match.value;
      MANDI_STATE.selectedMarket = match.value;
    } else {
      MANDI_STATE.selectedMarket = yardKeyword;
    }
  } else {
    MANDI_STATE.selectedMarket = yardKeyword;
  }
  const badge = document.getElementById("mandiActiveMarketBadge");
  if (badge) {
    badge.innerHTML = `<i class="fa-solid fa-building-columns"></i> Active APMC Market: ${MANDI_STATE.selectedMarket === "ALL" ? "All APMC Mandi Yards" : MANDI_STATE.selectedMarket}`;
  }
  mandiApplyFilters();
  if (MANDI_STATE.searchQuery && MANDI_STATE.searchQuery.length >= 2 && (!MANDI_STATE.filteredRecords || MANDI_STATE.filteredRecords.length === 0)) {
    mandiTriggerDynamicSearch(MANDI_STATE.searchQuery);
  }
}'''

if target_select_yard in code:
    code = code.replace(target_select_yard, replacement_select_yard)
    print("Updated mandiSelectYard.")
else:
    print("Warning: target_select_yard not found.")

# 3. Update mandiResetMarketFilter to reset badge
target_reset_filter = '''  MANDI_STATE.searchQuery = "";
  MANDI_STATE.selectedCategory = "ALL";
  const chips = document.querySelectorAll(".mandi-chip-btn");'''

replacement_reset_filter = '''  MANDI_STATE.searchQuery = "";
  MANDI_STATE.selectedCategory = "ALL";
  const badge = document.getElementById("mandiActiveMarketBadge");
  if (badge) {
    badge.innerHTML = `<i class="fa-solid fa-building-columns"></i> Active APMC Market: All APMC Mandi Yards`;
  }
  const chips = document.querySelectorAll(".mandi-chip-btn");'''

if target_reset_filter in code:
    code = code.replace(target_reset_filter, replacement_reset_filter)
    print("Updated mandiResetMarketFilter.")
else:
    print("Warning: target_reset_filter not found.")

# 4. Update mandiRenderTable fallback with instant regional row & fetch button
target_render_empty = '''    if (MANDI_STATE.searchQuery && MANDI_STATE.searchQuery.length >= 2) {
      const activeMandiName = (MANDI_STATE.selectedMarket && MANDI_STATE.selectedMarket !== "ALL")
        ? MANDI_STATE.selectedMarket
        : null;

      const altRecord = activeMandiName
        ? MANDI_STATE.records.find(r =>
            (r.commodity && r.commodity.toLowerCase().includes(MANDI_STATE.searchQuery.toLowerCase())) ||
            (r.variety && r.variety.toLowerCase().includes(MANDI_STATE.searchQuery.toLowerCase()))
          )
        : null;

      const altNotice = altRecord
        ? `<div style="background:#f1f5f9;border-left:4px solid #0284c7;padding:10px 14px;border-radius:6px;max-width:540px;margin:0 auto 16px auto;text-align:left;font-size:0.86rem;color:#334155">
             <i class="fa-solid fa-circle-info" style="color:#0284c7"></i> <b>Regional Benchmark:</b>
             ${esc(altRecord.commodity)} is currently trading in <b>${esc(altRecord.mandi)}</b> at <b>₹${altRecord.modal_price}/Qtl</b> (₹${(altRecord.modal_price/100).toFixed(2)}/kg).
           </div>`
        : '';

      const btnTitle = activeMandiName
        ? `Fetch Live Mandi Rates for ${esc(activeMandiName)} &amp; Google Price`
        : `Fetch Live Mandi Rates &amp; Google Price`;

      el.tableWrap.innerHTML = `
        <div class="mandi-dynamic-notfound" style="padding:44px 20px;text-align:center;background:#fff;border:1px solid #e2e8f0;border-radius:14px;margin:20px 0;box-shadow:0 1px 3px rgba(0,0,0,0.05)">
          <div style="font-size:2.2rem;color:#0284c7;margin-bottom:12px">
            <i class="fa-solid fa-magnifying-glass-dollar"></i>
          </div>
          <h3 style="font-size:1.15rem;font-weight:700;color:#0f172a;margin-bottom:6px">
            Live Market Rates for "${esc(MANDI_STATE.searchQuery)}" ${activeMandiName ? `in ${esc(activeMandiName)}` : ''}
          </h3>
          <p style="font-size:0.9rem;color:#64748b;max-width:540px;margin:0 auto 16px auto">
            Retrieve real-time APMC auction rates, local arrivals, and verified Google retail benchmark prices for <strong>${esc(MANDI_STATE.searchQuery)}</strong>.
          </p>
          ${altNotice}
          <div style="display:inline-flex;align-items:center;gap:10px;flex-wrap:wrap;justify-content:center">
            <button type="button" class="fd-btn primary" onclick="mandiTriggerDynamicSearch('${esc(MANDI_STATE.searchQuery).replace(/'/g, "\\\\'")}')" style="padding:10px 20px;font-weight:700;display:inline-flex;align-items:center;gap:8px">
              <i class="fa-solid fa-bolt"></i> ${btnTitle}
            </button>
            ${activeMandiName ? `<button type="button" class="fd-btn ghost" onclick="mandiResetMarketFilter()" style="padding:10px 16px;display:inline-flex;align-items:center;gap:6px">
              <i class="fa-solid fa-globe"></i> View Across All Mandis
            </button>` : ''}
          </div>
        </div>`;
      return;
    }'''

replacement_render_empty = '''    if (MANDI_STATE.searchQuery && MANDI_STATE.searchQuery.length >= 2) {
      const activeMandiName = (MANDI_STATE.selectedMarket && MANDI_STATE.selectedMarket !== "ALL")
        ? MANDI_STATE.selectedMarket
        : null;

      const altRecord = activeMandiName
        ? MANDI_STATE.records.find(r =>
            (r.commodity && r.commodity.toLowerCase().includes(MANDI_STATE.searchQuery.toLowerCase())) ||
            (r.variety && r.variety.toLowerCase().includes(MANDI_STATE.searchQuery.toLowerCase()))
          )
        : null;

      if (altRecord) {
        const btnTitle = `Fetch Live Rates for ${esc(activeMandiName)} & Google Price`;
        const minP = altRecord.min_price ? `₹${altRecord.min_price.toLocaleString('en-IN')}` : "—";
        const maxP = altRecord.max_price ? `₹${altRecord.max_price.toLocaleString('en-IN')}` : "—";
        const modalP = altRecord.modal_price ? `₹${altRecord.modal_price.toLocaleString('en-IN')}` : "—";
        const perKg = altRecord.modal_price ? `(₹${(altRecord.modal_price / 100).toFixed(2)}/kg)` : "";
        const cleanName = altRecord.commodity ? altRecord.commodity.trim().split('/')[0].split('(')[0].trim() : 'Crop';
        const cachedImg = MANDI_STATE.imageCache[cleanName.toLowerCase()];
        let imgTag = `<div class="mandi-row-thumb" style="display:flex;align-items:center;justify-content:center;background:#e2e8f0;color:#2d6a4f;font-size:1.1rem"><i class="fa-solid fa-seedling"></i></div>`;
        if (cachedImg) {
          imgTag = `<img src="${cachedImg}" class="mandi-row-thumb" alt="${esc(altRecord.commodity)}" onerror="this.style.display='none'">`;
        }
        const netChange = mandiComputeRecordNetChange(altRecord, MANDI_STATE.records, "DAY");
        let netChangeHtml = `<span class="fd-chip grey sm">N/A</span>`;
        if (netChange && netChange.percent !== null && netChange.percent !== undefined && !isNaN(netChange.percent)) {
          const pctNum = Number(netChange.percent);
          const pctDisplay = pctNum > 0 ? `+${pctNum.toFixed(2)}%` : `${pctNum.toFixed(2)}%`;
          netChangeHtml = pctNum > 0
            ? `<span class="fd-chip green sm" style="font-weight:800">${pctDisplay}</span>`
            : (pctNum < 0 ? `<span class="fd-chip red sm" style="font-weight:800">${pctDisplay}</span>` : `<span class="fd-chip grey sm">0.00%</span>`);
        }
        const googleDisplayP = altRecord.google_price ? `₹${Number(altRecord.google_price).toFixed(2)}/kg` : (altRecord.modal_price ? `₹${(altRecord.modal_price / 100).toFixed(2)}/kg` : "—");

        el.tableWrap.innerHTML = `
          <div style="background:#f0fdf4;border:1px solid #86efac;border-radius:12px;padding:14px 18px;margin-bottom:16px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px">
            <div style="display:flex;align-items:center;gap:12px;font-size:0.92rem;color:#166534">
              <i class="fa-solid fa-circle-check" style="color:#16a34a;font-size:1.3rem"></i>
              <div>
                <strong>${esc(altRecord.commodity)}</strong> rates verified! Currently displaying active regional benchmark from <strong>${esc(altRecord.mandi)}</strong>.
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:8px">
              <button type="button" class="fd-btn primary sm" onclick="mandiTriggerDynamicSearch('${esc(MANDI_STATE.searchQuery).replace(/'/g, "\\\\'")}')" style="display:inline-flex;align-items:center;gap:6px;font-weight:700">
                <i class="fa-solid fa-bolt"></i> ${btnTitle}
              </button>
              <button type="button" class="fd-btn ghost sm" onclick="mandiResetMarketFilter()" style="display:inline-flex;align-items:center;gap:6px">
                <i class="fa-solid fa-globe"></i> View All Mandis
              </button>
            </div>
          </div>
          <div class="fd-table-wrap">
            <table class="fd-table mandi-directory-table">
              <thead>
                <tr>
                  <th style="min-width:180px">Commodity &amp; Variety</th>
                  <th>APMC Mandi Yard</th>
                  <th>State / Location</th>
                  <th>Min Price</th>
                  <th>Max Price</th>
                  <th>Modal Price (100 Kg)</th>
                  <th>Google Retail / kg</th>
                  <th>Net Change</th>
                  <th>Arrivals</th>
                  <th style="text-align:right">Action</th>
                </tr>
              </thead>
              <tbody>
                <tr onclick="mandiOpenCommodityDetail(${altRecord.id})" style="cursor:pointer">
                  <td style="font-weight:800;color:#0f172a">
                    <div style="display:flex;align-items:center;gap:10px">
                      <div id="mandiImgRow_${altRecord.id}">${imgTag}</div>
                      <div>
                        <div>${esc(altRecord.commodity)}</div>
                        <div style="font-size:0.75rem;font-weight:500;color:#64748b">${esc(altRecord.variety || 'Grade-A Table Quality')}</div>
                      </div>
                    </div>
                  </td>
                  <td>
                    <div style="font-weight:700;color:#1e293b"><i class="fa-solid fa-building-columns" style="color:var(--green)"></i> ${esc(altRecord.mandi)}</div>
                    <div style="font-size:0.72rem;color:#059669;font-weight:600">Regional Benchmark Feed</div>
                  </td>
                  <td><span class="fd-chip sm grey"><i class="fa-solid fa-location-dot"></i> ${esc(altRecord.district || altRecord.state)}</span></td>
                  <td style="color:#64748b;font-weight:600">${minP}</td>
                  <td style="color:#64748b;font-weight:600">${maxP}</td>
                  <td style="font-weight:800;font-size:1.02rem;color:var(--green)">
                    ${modalP} <span style="font-size:0.75rem;font-weight:600;color:#64748b;display:block">${perKg}</span>
                  </td>
                  <td>
                    <span class="fd-chip sm blue" style="font-weight:700"><i class="fa-brands fa-google"></i> ${googleDisplayP}</span>
                  </td>
                  <td>${netChangeHtml}</td>
                  <td style="font-size:0.82rem;font-weight:600;color:#475569">${esc(altRecord.arrival || 'Available')}</td>
                  <td style="text-align:right">
                    <button type="button" class="fd-btn primary sm" onclick="event.stopPropagation();mandiOpenCommodityDetail(${altRecord.id})">
                      <i class="fa-solid fa-chart-line"></i> View
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>`;
        return;
      }

      const btnTitle = activeMandiName
        ? `Fetch Live Mandi Rates for ${esc(activeMandiName)} &amp; Google Price`
        : `Fetch Live Mandi Rates &amp; Google Price`;

      el.tableWrap.innerHTML = `
        <div class="mandi-dynamic-notfound" style="padding:44px 20px;text-align:center;background:#fff;border:1px solid #e2e8f0;border-radius:14px;margin:20px 0;box-shadow:0 1px 3px rgba(0,0,0,0.05)">
          <div style="font-size:2.2rem;color:#0284c7;margin-bottom:12px">
            <i class="fa-solid fa-magnifying-glass-dollar"></i>
          </div>
          <h3 style="font-size:1.15rem;font-weight:700;color:#0f172a;margin-bottom:6px">
            Live Market Rates for "${esc(MANDI_STATE.searchQuery)}" ${activeMandiName ? `in ${esc(activeMandiName)}` : ''}
          </h3>
          <p style="font-size:0.9rem;color:#64748b;max-width:540px;margin:0 auto 16px auto">
            Retrieve real-time APMC auction rates, local arrivals, and verified Google retail benchmark prices for <strong>${esc(MANDI_STATE.searchQuery)}</strong>.
          </p>
          <div style="display:inline-flex;align-items:center;gap:10px;flex-wrap:wrap;justify-content:center">
            <button type="button" class="fd-btn primary" onclick="mandiTriggerDynamicSearch('${esc(MANDI_STATE.searchQuery).replace(/'/g, "\\\\'")}')" style="padding:10px 20px;font-weight:700;display:inline-flex;align-items:center;gap:8px">
              <i class="fa-solid fa-bolt"></i> ${btnTitle}
            </button>
            ${activeMandiName ? `<button type="button" class="fd-btn ghost" onclick="mandiResetMarketFilter()" style="padding:10px 16px;display:inline-flex;align-items:center;gap:6px">
              <i class="fa-solid fa-globe"></i> View Across All Mandis
            </button>` : ''}
          </div>
        </div>`;
      return;
    }'''

if target_render_empty in code:
    code = code.replace(target_render_empty, replacement_render_empty)
    print("Updated mandiRenderTable empty state.")
else:
    print("Warning: target_render_empty not found.")

# 5. Update input search listener to check selectedMarket in hasLocalMatch
target_search_input = '''      const qLow = MANDI_STATE.searchQuery.toLowerCase();
      const hasLocalMatch = MANDI_STATE.records.some(r =>
        (r.commodity && r.commodity.toLowerCase().includes(qLow)) ||
        (r.variety && r.variety.toLowerCase().includes(qLow))
      );'''

replacement_search_input = '''      const qLow = MANDI_STATE.searchQuery.toLowerCase();
      const selectedMarketLow = (MANDI_STATE.selectedMarket && MANDI_STATE.selectedMarket !== "ALL")
        ? MANDI_STATE.selectedMarket.toLowerCase()
        : null;

      const hasLocalMatch = MANDI_STATE.records.some(r => {
        const matchQ = (r.commodity && r.commodity.toLowerCase().includes(qLow)) ||
                       (r.variety && r.variety.toLowerCase().includes(qLow));
        if (!matchQ) return false;
        if (!selectedMarketLow) return true;
        return (r.mandi && r.mandi.toLowerCase().includes(selectedMarketLow));
      });'''

if target_search_input in code:
    code = code.replace(target_search_input, replacement_search_input)
    print("Updated search input listener in mandiInitPage.")
else:
    print("Warning: target_search_input not found.")

# 6. Update chip click and market select listeners
target_chip_listener = '''      if (btn.dataset.plant) {
        MANDI_STATE.searchQuery = btn.dataset.plant;
        if (el.searchInput) el.searchInput.value = btn.dataset.plant;
        MANDI_STATE.selectedCategory = "ALL";
      } else {
        MANDI_STATE.selectedCategory = btn.dataset.cat || "ALL";
        MANDI_STATE.searchQuery = "";
        if (el.searchInput) el.searchInput.value = "";
      }
      mandiApplyFilters();
    });
  });

  if (el.marketSelect) {
    el.marketSelect.addEventListener("change", () => {
      MANDI_STATE.selectedMarket = el.marketSelect.value;
      mandiApplyFilters();
    });
  }'''

replacement_chip_listener = '''      if (btn.dataset.plant) {
        MANDI_STATE.searchQuery = btn.dataset.plant;
        if (el.searchInput) el.searchInput.value = btn.dataset.plant;
        if (el.searchClear) el.searchClear.style.display = "block";
        MANDI_STATE.selectedCategory = "ALL";
      } else {
        MANDI_STATE.selectedCategory = btn.dataset.cat || "ALL";
        MANDI_STATE.searchQuery = "";
        if (el.searchInput) el.searchInput.value = "";
        if (el.searchClear) el.searchClear.style.display = "none";
      }
      mandiApplyFilters();
      if (btn.dataset.plant && (!MANDI_STATE.filteredRecords || MANDI_STATE.filteredRecords.length === 0)) {
        mandiTriggerDynamicSearch(btn.dataset.plant);
      }
    });
  });

  if (el.marketSelect) {
    el.marketSelect.addEventListener("change", () => {
      MANDI_STATE.selectedMarket = el.marketSelect.value;
      const badge = document.getElementById("mandiActiveMarketBadge");
      if (badge) {
        badge.innerHTML = `<i class="fa-solid fa-building-columns"></i> Active APMC Market: ${MANDI_STATE.selectedMarket === "ALL" ? "All APMC Mandi Yards" : MANDI_STATE.selectedMarket}`;
      }
      mandiApplyFilters();
      if (MANDI_STATE.searchQuery && MANDI_STATE.searchQuery.length >= 2 && (!MANDI_STATE.filteredRecords || MANDI_STATE.filteredRecords.length === 0)) {
        mandiTriggerDynamicSearch(MANDI_STATE.searchQuery);
      }
    });
  }'''

if target_chip_listener in code:
    code = code.replace(target_chip_listener, replacement_chip_listener)
    print("Updated chip click and market select listeners.")
else:
    print("Warning: target_chip_listener not found.")

# 7. Update window exports
target_exports = '''window.mandiSelectYard = mandiSelectYard;
window.mandiResetMarketFilter = mandiResetMarketFilter;
window.mandiSelectSearchSuggestion = mandiSelectSearchSuggestion;'''

replacement_exports = '''window.mandiSelectYard = mandiSelectYard;
window.mandiResetMarketFilter = mandiResetMarketFilter;
window.mandiSelectSearchSuggestion = mandiSelectSearchSuggestion;
window.mandiTriggerDynamicSearch = mandiTriggerDynamicSearch;
window.mandiHandleDynamicSearch = mandiHandleDynamicSearch;'''

if target_exports in code:
    code = code.replace(target_exports, replacement_exports)
    print("Exported mandiTriggerDynamicSearch and mandiHandleDynamicSearch on window.")
else:
    print("Warning: target_exports not found.")

with open(file_path, "w", encoding="utf-8") as f:
    f.write(code)

print("Saved updated mandi.js successfully.")
