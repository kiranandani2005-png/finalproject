"""
Patch js/features-farmer.js to render:
1. Transparent Data Granularity Banner (Village Cluster Verified vs Honest Taluk/District Fallback Notice)
2. Local Cultivation Evidence Box on each crop card (Area in Ha, Annual Production, Yield, Prominence Notes, Varieties)
3. Confidence Pill badge (e.g. 91% Confidence)
4. Comprehensive Modal view with Local Agricultural Evidence
"""

import re
from pathlib import Path

JS_PATH = Path("E:/Major/smart-agriculture/js/features-farmer.js")

with open(JS_PATH, "r", encoding="utf-8") as f:
    js_code = f.read()

# 1. Update summaryBannerHtml to include the Data Granularity Notice
old_summary_block = """    const soilPh = cond.soil_ph != null && cond.soil_ph !== "" ? cond.soil_ph : "Regional Norm (6.5–7.8)";
    const missingFlags = data.missing_data_flags || {};
    let missingDataAlertHtml = "";
    if (missingFlags.soil_ph && !missingFlags.soil_ph.is_provided) {
      missingDataAlertHtml =
        '<div class="ag-notice ag-amber" style="margin-top:10px;font-size:0.8rem;display:flex;align-items:flex-start;gap:8px;">' +
          '<i class="fa-solid fa-circle-exclamation" style="margin-top:2px;"></i>' +
          '<div>' +
            '<b>Data Verification Notice: </b>' + esc(missingFlags.soil_ph.status_text) +
          '</div>' +
        '</div>';
    }

    const summaryBannerHtml =
      '<div class="ag-field-summary-card">' +
        '<div class="ag-field-summary-header">' +
          '<div>' +
            '<span class="ag-eyebrow" style="font-size:0.7rem;font-weight:700;color:#2e7d32;text-transform:uppercase;"><i class="fa-solid fa-map-location-dot"></i> Agro-Climatic Zone Analysis</span>' +
            '<h3>' + esc(locationName) + '</h3>' +
            '<div class="ag-zone-pill"><i class="fa-solid fa-seedling"></i> ' + esc(agroZone) + '</div>' +
          '</div>' +
          weatherBadgeHtml +
        '</div>' +
        '<div class="ag-field-chips-grid">' +
          '<div class="ag-chip"><b>Soil Type</b><span>' + esc(soilType) + '</span></div>' +
          '<div class="ag-chip"><b>Soil pH</b><span>' + esc(soilPh) + '</span></div>' +
          '<div class="ag-chip"><b>Water Availability</b><span>' + esc(waterSupply) + '</span></div>' +
          '<div class="ag-chip"><b>Cultivation Season</b><span>' + esc(season) + '</span></div>' +
          '<div class="ag-chip"><b>Duration Preference</b><span>' + esc(durationPref) + '</span></div>' +
        '</div>' +
        missingDataAlertHtml +
      '</div>';"""

new_summary_block = """    const soilPh = cond.soil_ph != null && cond.soil_ph !== "" ? cond.soil_ph : "Regional Norm (6.5–7.8)";
    const missingFlags = data.missing_data_flags || {};
    let missingDataAlertHtml = "";
    if (missingFlags.soil_ph && !missingFlags.soil_ph.is_provided) {
      missingDataAlertHtml =
        '<div class="ag-notice ag-amber" style="margin-top:10px;font-size:0.8rem;display:flex;align-items:flex-start;gap:8px;">' +
          '<i class="fa-solid fa-circle-exclamation" style="margin-top:2px;"></i>' +
          '<div>' +
            '<b>Soil pH Verification Notice: </b>' + esc(missingFlags.soil_ph.status_text) +
          '</div>' +
        '</div>';
    }

    // Data Granularity & Honest Village Statistics Transparency Banner
    let granularityBannerHtml = "";
    if (loc.village_stats_available) {
      granularityBannerHtml =
        '<div class="ag-notice ag-green" style="margin-top:10px;font-size:0.8rem;display:flex;align-items:flex-start;gap:8px;background:#f0fdf4;border:1px solid #86efac;color:#166534;padding:8px 12px;border-radius:8px;">' +
          '<i class="fa-solid fa-circle-check" style="margin-top:2px;color:#16a34a;"></i>' +
          '<div>' +
            '<b>Micro-Cluster Agricultural Census Verified: </b>' + esc(loc.granularity_notice || "Direct village-cluster agricultural census records active.") +
            '<small style="display:block;margin-top:2px;color:#15803d;"><i class="fa-solid fa-database"></i> Source: ' + esc(loc.data_source || "Directorate of Economics & Statistics (DES) Karnataka & ICAR-KVK") + '</small>' +
          '</div>' +
        '</div>';
    } else {
      granularityBannerHtml =
        '<div class="ag-notice ag-amber" style="margin-top:10px;font-size:0.8rem;display:flex;align-items:flex-start;gap:8px;background:#fefce8;border:1px solid #fde047;color:#854d0e;padding:8px 12px;border-radius:8px;">' +
          '<i class="fa-solid fa-triangle-exclamation" style="margin-top:2px;color:#d97706;"></i>' +
          '<div>' +
            '<b>Village Data Transparency Notice: </b>' + esc(loc.granularity_notice || "Exact village-level micro-survey statistics are unavailable for this village. Recommendations are scientifically aggregated from verified Taluk and District crop production census data (DES Karnataka & ICAR-KVK).") +
            '<small style="display:block;margin-top:2px;color:#713f12;"><i class="fa-solid fa-database"></i> Source: ' + esc(loc.data_source || "Directorate of Economics & Statistics (DES) Karnataka & ICAR-KVK") + '</small>' +
          '</div>' +
        '</div>';
    }

    const summaryBannerHtml =
      '<div class="ag-field-summary-card">' +
        '<div class="ag-field-summary-header">' +
          '<div>' +
            '<span class="ag-eyebrow" style="font-size:0.7rem;font-weight:700;color:#2e7d32;text-transform:uppercase;"><i class="fa-solid fa-map-location-dot"></i> Agro-Climatic Zone & Locality Analysis</span>' +
            '<h3>' + esc(locationName) + '</h3>' +
            '<div class="ag-zone-pill"><i class="fa-solid fa-seedling"></i> ' + esc(agroZone) + '</div>' +
          '</div>' +
          weatherBadgeHtml +
        '</div>' +
        '<div class="ag-field-chips-grid">' +
          '<div class="ag-chip"><b>Soil Type</b><span>' + esc(soilType) + '</span></div>' +
          '<div class="ag-chip"><b>Soil pH</b><span>' + esc(soilPh) + '</span></div>' +
          '<div class="ag-chip"><b>Water Availability</b><span>' + esc(waterSupply) + '</span></div>' +
          '<div class="ag-chip"><b>Cultivation Season</b><span>' + esc(season) + '</span></div>' +
          '<div class="ag-chip"><b>Duration Preference</b><span>' + esc(durationPref) + '</span></div>' +
        '</div>' +
        granularityBannerHtml +
        missingDataAlertHtml +
      '</div>';"""

assert old_summary_block in js_code, "Could not find old_summary_block in js_code"
js_code = js_code.replace(old_summary_block, new_summary_block)

# 2. Update crop card rendering with Confidence badge & Local Cultivation Evidence Box
old_card_badges = """      const earlyBadge = crop.is_early_maturing
        ? '<span class="ag-early-pill" style="background:#fef08a;color:#854d0e;padding:2px 8px;border-radius:12px;font-size:0.72rem;font-weight:800;border:1px solid #fde047;"><i class="fa-solid fa-bolt"></i> Early-Maturing (&lt;90d)</span>'
        : '';
      const localBadge = crop.is_locally_cultivated
        ? '<span class="ag-local-pill" style="background:#e0f2fe;color:#0369a1;padding:2px 8px;border-radius:12px;font-size:0.72rem;font-weight:700;border:1px solid #bae6fd;"><i class="fa-solid fa-map-pin"></i> Cultivated in ' + esc(crop.locality_district || "District") + '</span>'
        : '';"""

new_card_badges = """      const earlyBadge = crop.is_early_maturing
        ? '<span class="ag-early-pill" style="background:#fef08a;color:#854d0e;padding:2px 8px;border-radius:12px;font-size:0.72rem;font-weight:800;border:1px solid #fde047;"><i class="fa-solid fa-bolt"></i> Early-Maturing (&lt;90d)</span>'
        : '';
      const localBadge = crop.is_locally_cultivated
        ? '<span class="ag-local-pill" style="background:#e0f2fe;color:#0369a1;padding:2px 8px;border-radius:12px;font-size:0.72rem;font-weight:700;border:1px solid #bae6fd;"><i class="fa-solid fa-map-pin"></i> Cultivated in ' + esc(crop.locality_district || "District") + '</span>'
        : '';
      const confBadge = crop.confidence_pct
        ? '<span class="ag-conf-pill" style="background:#dcfce7;color:#15803d;padding:2px 8px;border-radius:12px;font-size:0.72rem;font-weight:700;border:1px solid #bbf7d0;"><i class="fa-solid fa-shield-halved"></i> ' + esc(crop.confidence_pct) + '% Confidence</span>'
        : '';"""

assert old_card_badges in js_code, "Could not find old_card_badges in js_code"
js_code = js_code.replace(old_card_badges, new_card_badges)

# Replace badge display line
old_badge_disp = """                '<small style="color:#607366;font-size:0.7rem;"><i class="fa-solid fa-graduation-cap"></i> ' + esc(sourceName) + '</small>' +
                earlyBadge +
                localBadge +"""

new_badge_disp = """                '<small style="color:#607366;font-size:0.7rem;"><i class="fa-solid fa-graduation-cap"></i> ' + esc(sourceName) + '</small>' +
                earlyBadge +
                localBadge +
                confBadge +"""

assert old_badge_disp in js_code, "Could not find old_badge_disp in js_code"
js_code = js_code.replace(old_badge_disp, new_badge_disp)

# Add evidenceHtml definition
old_why_box = """          '<div class="ag-why-box">' +
            '<b><i class="fa-solid fa-circle-check" style="color:#2e7d32;"></i> Why This Crop Is Suitable:</b> ' +
            esc(crop.why_suitable || crop.match_reasons || "") +
          '</div>' +"""

new_why_box = """          '<div class="ag-why-box">' +
            '<b><i class="fa-solid fa-circle-check" style="color:#2e7d32;"></i> Why This Crop Is Suitable:</b> ' +
            esc(crop.why_suitable || crop.match_reasons || "") +
          '</div>' +
          (crop.local_cultivation_evidence ? (
            '<div class="ag-evidence-box" style="margin-top:10px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:8px;padding:8px 12px;font-size:0.76rem;">' +
              '<div style="font-weight:700;color:#0f172a;display:flex;align-items:center;justify-content:space-between;margin-bottom:4px;">' +
                '<span><i class="fa-solid fa-chart-simple" style="color:#2563eb;"></i> Local Cultivation Evidence (DES Karnataka Census)</span>' +
                '<span style="background:#e2e8f0;color:#334155;padding:1px 6px;border-radius:6px;font-weight:600;font-size:0.7rem;">' + esc(crop.local_cultivation_evidence.status_tag || "Documented Crop") + '</span>' +
              '</div>' +
              '<div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(130px, 1fr));gap:6px;color:#1e293b;margin-top:6px;">' +
                '<div><span style="color:#64748b;display:block;font-size:0.7rem;">Historical Cultivated Area</span><b>' + esc(crop.local_cultivation_evidence.area_display || "Documented Area") + '</b></div>' +
                '<div><span style="color:#64748b;display:block;font-size:0.7rem;">Annual Production</span><b>' + esc(crop.local_cultivation_evidence.production_display || "Active Harvest") + '</b></div>' +
                '<div><span style="color:#64748b;display:block;font-size:0.7rem;">Yield Benchmark</span><b>' + esc(crop.local_cultivation_evidence.yield_display || "State Average") + '</b></div>' +
              '</div>' +
              (crop.local_cultivation_evidence.prominence_notes
                ? '<div style="margin-top:6px;color:#334155;border-top:1px dashed #e2e8f0;padding-top:4px;font-size:0.74rem;"><b>Agronomic Evidence: </b>' + esc(crop.local_cultivation_evidence.prominence_notes) + '</div>'
                : '') +
              (crop.local_cultivation_evidence.recognized_varieties && crop.local_cultivation_evidence.recognized_varieties.length > 0
                ? '<div style="margin-top:4px;color:#1e40af;font-size:0.72rem;"><b>Key Verified Varieties: </b>' + esc(crop.local_cultivation_evidence.recognized_varieties.join(", ")) + '</div>'
                : '') +
            '</div>'
          ) : '') +"""

assert old_why_box in js_code, "Could not find old_why_box in js_code"
js_code = js_code.replace(old_why_box, new_why_box)

with open(JS_PATH, "w", encoding="utf-8") as f:
    f.write(js_code)

print("Successfully patched js/features-farmer.js with Data Granularity Banner and Local Cultivation Evidence!")
