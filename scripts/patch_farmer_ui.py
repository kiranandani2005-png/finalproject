"""
Patch script to apply all farmer interface improvements:
1. Marketplace product authentic visuals & error fallbacks
2. Marketplace hero ghost buttons fix
3. Emerald green primary button & danger styles
4. Crop Match agronomic readiness preview
5. Farmer Home dashboard Quick Access & Announcements formatting
6. Safe bottom clearance for WhatsApp floating widget
"""
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# -------------------------------------------------------------
# 1. Update css/features.css
# -------------------------------------------------------------
features_css_path = os.path.join(BASE_DIR, "css", "features.css")
with open(features_css_path, "r", encoding="utf-8") as f:
    fcss = f.read()

# Add hero ghost button styles and photographic selectors if not present
ghost_btn_rules = """
/* Hero Transparent Ghost Buttons (Fixes White-on-White Button Bug) */
.ag-hero .fd-btn.ghost {
  background: rgba(255, 255, 255, 0.16) !important;
  color: #ffffff !important;
  border: 1px solid rgba(255, 255, 255, 0.45) !important;
  backdrop-filter: blur(8px);
  font-weight: 600;
  border-radius: 10px;
  transition: all 0.2s ease;
}
.ag-hero .fd-btn.ghost:hover {
  background: rgba(255, 255, 255, 0.28) !important;
  border-color: rgba(255, 255, 255, 0.75) !important;
  color: #ffffff !important;
  transform: translateY(-1px);
}

/* Category cards tactile refinement */
.ag-cat-card {
  border-radius: 14px !important;
  border: 1px solid #ddecde !important;
  background: #ffffff !important;
  box-shadow: 0 2px 8px rgba(15, 42, 24, 0.04) !important;
  transition: all 0.22s ease !important;
}
.ag-cat-card:hover {
  border-color: #2e7d32 !important;
  transform: translateY(-2px) !important;
  box-shadow: 0 6px 16px rgba(46, 125, 50, 0.12) !important;
}
.ag-cat-card.active {
  border-color: #2e7d32 !important;
  background: #f0fdf4 !important;
  color: #1b5e20 !important;
  box-shadow: 0 4px 14px rgba(46, 125, 50, 0.16) !important;
}

/* Marketplace Product Image & Card Elevation */
.ag-market-image {
  width: 100%;
  height: 180px;
  object-fit: cover;
  display: block;
  border-top-left-radius: 14px;
  border-top-right-radius: 14px;
  background: #f8fafc;
  transition: transform 0.3s ease;
}
.ag-card-image.photo-wrap {
  position: relative;
  height: 180px;
  padding: 0 !important;
  overflow: hidden;
  border-top-left-radius: 14px;
  border-top-right-radius: 14px;
  background: #f8fafc;
  display: block !important;
}
.ag-market-card:hover .ag-market-image {
  transform: scale(1.03);
}
.ag-market-card {
  border-radius: 16px !important;
  border: 1px solid #ddecde !important;
  box-shadow: 0 4px 16px rgba(15, 42, 24, 0.06) !important;
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease !important;
}
.ag-market-card:hover {
  transform: translateY(-4px) !important;
  box-shadow: 0 14px 30px rgba(15, 42, 24, 0.12) !important;
  border-color: #a7d7b0 !important;
}

/* AI Crop Match Readiness Card */
.ag-crop-ready-state {
  text-align: center;
  padding: 36px 24px;
}
.ag-crop-ready-icon-wrap {
  width: 64px;
  height: 64px;
  border-radius: 20px;
  background: #f0fdf4;
  color: #1b5e20;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 1.75rem;
  margin-bottom: 16px;
  box-shadow: 0 4px 14px rgba(46, 125, 50, 0.15);
}
.ag-crop-ready-state h3 {
  font-size: 1.25rem;
  font-weight: 800;
  color: #1e293b;
  margin: 0 0 8px;
}
.ag-crop-ready-state p {
  font-size: 0.88rem;
  color: #64748b;
  max-width: 440px;
  margin: 0 auto 24px;
  line-height: 1.5;
}
.ag-crop-ready-features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 14px;
  text-align: left;
  max-width: 580px;
  margin: 0 auto;
}
.ag-ready-feat-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 12px 14px;
  transition: transform 0.2s ease, border-color 0.2s ease;
}
.ag-ready-feat-item:hover {
  transform: translateY(-2px);
  border-color: #a7f3d0;
  background: #ffffff;
}
.ag-ready-feat-item i {
  font-size: 1.15rem;
  color: #16a34a;
  margin-top: 2px;
}
.ag-ready-feat-item b {
  display: block;
  font-size: 0.84rem;
  color: #0f172a;
}
.ag-ready-feat-item span {
  display: block;
  font-size: 0.74rem;
  color: #64748b;
  margin-top: 2px;
  line-height: 1.35;
}

/* Safe Clearance for WhatsApp Floating Button */
.fd-main,
#mpMainView,
#page-marketplace,
#page-cropmatch,
#page-fertilizer,
#page-disease,
#page-mandi,
#page-schemes,
#page-weather,
#page-advisory,
#page-news,
#page-forum,
#page-community_farmer {
  padding-bottom: 96px !important;
}

#page-marketplace .ag-hero,
#mpMainView .ag-hero,
.ag-hero-marketplace {
  background: linear-gradient(135deg, rgba(14, 53, 29, 0.90) 0%, rgba(23, 84, 43, 0.85) 55%, rgba(42, 125, 66, 0.80) 100%),
              url('../images/feature-direct-marketplace.jpg') center/cover no-repeat !important;
  box-shadow: 0 16px 36px rgba(14, 53, 29, 0.28) !important;
}

#page-cropmatch .ag-hero,
#cropmatchView .ag-hero,
.ag-hero-cropmatch {
  background: linear-gradient(135deg, rgba(58, 16, 84, 0.90) 0%, rgba(88, 22, 128, 0.85) 55%, rgba(123, 31, 162, 0.80) 100%),
              url('../images/feature-crop-match.jpg') center/cover no-repeat !important;
  box-shadow: 0 16px 36px rgba(58, 16, 84, 0.28) !important;
}

#page-fertilizer .ag-hero,
#fertilizerView .ag-hero,
.ag-hero-fertilizer {
  background: linear-gradient(135deg, rgba(0, 77, 85, 0.90) 0%, rgba(0, 105, 115, 0.85) 55%, rgba(0, 151, 167, 0.80) 100%),
              url('../images/feature-fertilizer-guide.jpg') center/cover no-repeat !important;
  box-shadow: 0 16px 36px rgba(0, 77, 85, 0.28) !important;
}

#page-news .ag-hero,
#newsView .ag-hero,
.ag-hero-news {
  background: linear-gradient(135deg, rgba(38, 50, 56, 0.90) 0%, rgba(55, 71, 79, 0.85) 55%, rgba(84, 110, 122, 0.80) 100%),
              url('../images/hero-farmer-field.jpg') center/cover no-repeat !important;
  box-shadow: 0 16px 36px rgba(38, 50, 56, 0.28) !important;
}

#page-forum .ag-hero,
#forumView .ag-hero,
.ag-hero-forum {
  background: linear-gradient(135deg, rgba(46, 74, 25, 0.90) 0%, rgba(68, 112, 37, 0.85) 55%, rgba(104, 159, 56, 0.80) 100%),
              url('../images/feature-community-forum.jpg') center/cover no-repeat !important;
  box-shadow: 0 16px 36px rgba(46, 74, 25, 0.28) !important;
}
"""

if "/* Hero Transparent Ghost Buttons" not in fcss:
    fcss += "\n" + ghost_btn_rules
    with open(features_css_path, "w", encoding="utf-8") as f:
        f.write(fcss)
    print("Updated css/features.css")
else:
    print("css/features.css already contains ghost button rules")

# -------------------------------------------------------------
# 2. Update css/farmer.css
# -------------------------------------------------------------
farmer_css_path = os.path.join(BASE_DIR, "css", "farmer.css")
with open(farmer_css_path, "r", encoding="utf-8") as f:
    farmer_css = f.read()

# Enhance Quick access cards
old_qcard = """.fd-quick { display: grid; grid-template-columns: repeat(auto-fill, minmax(168px, 1fr)); gap: 14px; }
.fd-qcard { background: var(--surface); border: 1px solid var(--line); border-radius: var(--r-lg); padding: 18px 16px;
  text-decoration: none; box-shadow: var(--sh-sm); transition: .22s; display: block; position: relative; overflow: hidden; }
.fd-qcard::after { content: ""; position: absolute; left: 0; top: 0; height: 3px; width: 100%;
  background: var(--accent, var(--green)); opacity: .85; }
.fd-qcard:hover { transform: translateY(-5px); box-shadow: var(--sh-lg); border-color: #d3e4d2; }
.fd-qcard .qi { width: 44px; height: 44px; border-radius: 12px; display: flex; align-items: center;
  justify-content: center; color: #fff; font-size: 1.08rem; margin-bottom: 12px; }
.fd-qcard h4 { margin: 0 0 5px; font-size: .9rem; color: var(--t1); }
.fd-qcard small { color: var(--t2); font-size: .73rem; line-height: 1.45; display: block; }
.fd-qcard .arr { position: absolute; right: 14px; bottom: 14px; color: #b7ccb7; font-size: .8rem;
  opacity: 0; transition: .2s; }
.fd-qcard:hover .arr { opacity: 1; transform: translateX(3px); }"""

new_qcard = """.fd-quick { display: grid; grid-template-columns: repeat(auto-fill, minmax(172px, 1fr)); gap: 14px; }
.fd-qcard { background: var(--surface); border: 1px solid #dce8db; border-radius: var(--r-lg); padding: 20px 18px;
  text-decoration: none; box-shadow: 0 4px 14px rgba(15, 42, 24, 0.05); transition: all 0.24s cubic-bezier(0.16, 1, 0.3, 1); display: block; position: relative; overflow: hidden; }
.fd-qcard::before { content: ""; position: absolute; left: 0; top: 0; height: 4px; width: 100%;
  background: var(--accent, var(--green)); }
.fd-qcard:hover { transform: translateY(-5px); box-shadow: 0 14px 28px rgba(15, 42, 24, 0.12); border-color: #b7d6b9; }
.fd-qcard .qi { width: 48px; height: 48px; border-radius: 14px; display: flex; align-items: center;
  justify-content: center; color: #fff; font-size: 1.2rem; margin-bottom: 14px; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12); transition: transform 0.24s ease; }
.fd-qcard:hover .qi { transform: scale(1.08) rotate(3deg); }
.fd-qcard h4 { margin: 0 0 6px; font-size: 0.94rem; font-weight: 800; color: var(--t1); }
.fd-qcard small { color: var(--t2); font-size: 0.75rem; line-height: 1.45; display: block; }
.fd-qcard .arr { position: absolute; right: 14px; bottom: 14px; color: #2e7d32; font-size: 0.82rem;
  opacity: 0; transform: translateX(-4px); transition: all 0.2s ease; }
.fd-qcard:hover .arr { opacity: 1; transform: translateX(0); }"""

farmer_css = farmer_css.replace(old_qcard.replace("\r\n", "\n"), new_qcard)
farmer_css = farmer_css.replace(old_qcard, new_qcard)

# Add advisory formatting & table styling
farmer_extra_css = """
/* Advisory & Announcement Structured Content */
.fd-info {
  background: #ffffff;
  border: 1px solid #ddecde;
  border-radius: var(--r-md);
  padding: 16px 18px;
  margin-bottom: 14px;
  box-shadow: 0 2px 10px rgba(15, 42, 24, 0.04);
  transition: all 0.22s ease;
}
.fd-info:hover {
  border-color: #b7d6b9;
  box-shadow: 0 8px 20px rgba(15, 42, 24, 0.09);
}
.fd-info .ih {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 10px;
}
.fd-info .ih h4 {
  margin: 0;
  font-size: 0.98rem;
  font-weight: 800;
  color: var(--t1);
  line-height: 1.4;
}
.fd-info-content {
  color: #334155;
  font-size: 0.84rem;
  line-height: 1.6;
  margin-bottom: 12px;
}
.advisory-field-label {
  color: #166534;
  font-size: 0.83rem;
  font-weight: 700;
  display: inline-block;
  margin-top: 6px;
}
.fd-info .im {
  display: flex;
  gap: 18px;
  font-size: 0.74rem;
  color: var(--t2);
  border-top: 1px solid #f1f5f9;
  padding-top: 10px;
}

/* Data Table Polishing Across Portals */
.fd-table,
.pa-table,
.mandi-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
}
.fd-table th,
.pa-table th,
.mandi-table th {
  background: #f0fdf4 !important;
  color: #166534 !important;
  font-weight: 700 !important;
  font-size: 0.78rem !important;
  text-transform: uppercase !important;
  letter-spacing: 0.4px !important;
  border-bottom: 1.5px solid #bbf7d0 !important;
  padding: 12px 14px !important;
}
.fd-table td,
.pa-table td,
.mandi-table td {
  padding: 12px 14px !important;
  border-bottom: 1px solid #eef4ed !important;
  font-size: 0.84rem !important;
}
.fd-table tbody tr:hover,
.pa-table tbody tr:hover,
.mandi-table tbody tr:hover {
  background: #f8faf8 !important;
}
"""

if "/* Advisory & Announcement Structured Content */" not in farmer_css:
    farmer_css += "\n" + farmer_extra_css
    with open(farmer_css_path, "w", encoding="utf-8") as f:
        f.write(farmer_css)
    print("Updated css/farmer.css")
else:
    print("css/farmer.css already contains advisory styles")

# -------------------------------------------------------------
# 3. Update js/features-farmer.js
# -------------------------------------------------------------
features_js_path = os.path.join(BASE_DIR, "js", "features-farmer.js")
with open(features_js_path, "r", encoding="utf-8") as f:
    fjs = f.read()

# Add getMarketplaceProductVisual function
resolver_code = """
  /* Authentic Agricultural Product Visual Resolver */
  function getMarketplaceProductVisual(item) {
    if (item.image_available) {
      return '<div class="ag-card-image photo-wrap">' +
        '<img class="ag-market-image" alt="' + esc(item.title) + '" src="' + tokenUrl("/api/farmer/marketplace/listings/" + item.id + "/image") + '" onerror="this.onerror=null;this.src=\\'images/products/urea.svg\\';">' +
        '</div>';
    }
    const t = (item.title || "").toLowerCase();
    const c = (item.category || "").toLowerCase();

    let asset = "images/products/urea.svg";
    if (t.includes("urea")) {
      asset = "images/products/urea.svg";
    } else if (t.includes("dap") || t.includes("di-ammonium")) {
      asset = "images/products/dap.svg";
    } else if (t.includes("potash") || t.includes("mop")) {
      asset = "images/products/potash.svg";
    } else if (t.includes("10:26:26") || t.includes("19:19:19") || t.includes("npk")) {
      asset = "images/products/npk.svg";
    } else if (t.includes("single super phosphate") || t.includes("ssp")) {
      asset = "images/products/ssp.svg";
    } else if (t.includes("zinc")) {
      asset = "images/products/zinc.svg";
    } else if (t.includes("vermicompost") || t.includes("compost")) {
      asset = "images/products/vermicompost.svg";
    } else if (t.includes("neem cake")) {
      asset = "images/products/neem_cake.svg";
    } else if (t.includes("bio-fertilizer") || t.includes("rhizobium") || c.includes("bio-fertiliz")) {
      asset = "images/products/bio_fertilizer.svg";
    } else if (t.includes("trichoderma")) {
      asset = "images/products/trichoderma.svg";
    } else if (t.includes("neem oil") || c.includes("bio-pesticid")) {
      asset = "images/products/neem_oil.svg";
    } else if (t.includes("wheat")) {
      asset = "images/products/wheat_seeds.svg";
    } else if (t.includes("paddy") || t.includes("rice")) {
      asset = "images/products/paddy_seeds.svg";
    } else if (t.includes("maize") || t.includes("corn")) {
      asset = "images/products/maize_seeds.svg";
    } else if (t.includes("rhizome")) {
      asset = "images/products/turmeric_rhizomes.svg";
    } else if (t.includes("sprayer")) {
      asset = "images/products/knapsack_sprayer.svg";
    } else if (t.includes("cono weeder") || t.includes("weeder")) {
      asset = "images/products/cono_weeder.svg";
    } else if (t.includes("power tiller") || t.includes("tiller") || c.includes("machin")) {
      asset = "images/products/power_tiller.svg";
    } else if (t.includes("drip") || (c.includes("irrigat") && !t.includes("rain gun"))) {
      asset = "images/products/drip_irrigation.svg";
    } else if (t.includes("rain gun") || t.includes("sprinkler")) {
      asset = "images/products/rain_gun.svg";
    } else if (t.includes("gypsum") || c.includes("soil amend")) {
      asset = "images/products/gypsum.svg";
    } else if (t.includes("jaggery") || t.includes("bella")) {
      asset = "images/products/jaggery.svg";
    } else if (t.includes("turmeric") || c.includes("produce")) {
      asset = "images/products/turmeric_fingers.svg";
    } else if (c.includes("seed")) {
      asset = "images/products/paddy_seeds.svg";
    } else if (c.includes("tool")) {
      asset = "images/products/knapsack_sprayer.svg";
    } else if (c.includes("organic")) {
      asset = "images/products/vermicompost.svg";
    }

    return '<div class="ag-card-image photo-wrap">' +
      '<img class="ag-market-image" alt="' + esc(item.title) + '" src="' + asset + '" loading="lazy" onerror="this.parentElement.innerHTML=\\'<i class=\\\\'fa-solid ' + getCategoryIcon(item.category) + '\\\\'></i><span>' + esc(textOr(item.category, "Agricultural Input")) + '</span>\\';">' +
      '</div>';
  }
"""

if "function getMarketplaceProductVisual" not in fjs:
    target_needle = "let cachedMarketplaceListings = [];"
    fjs = fjs.replace(target_needle, target_needle + "\n" + resolver_code)

# Replace the visual assignment in marketplaceCard
old_visual_mc = """    const visual = item.image_available
      ? '<img class="ag-market-image" alt="' + esc(item.title) + '" src="' + tokenUrl("/api/farmer/marketplace/listings/" + item.id + "/image") + '">'
      : '<div class="ag-card-image"><i class="fa-solid ' + getCategoryIcon(item.category) + '"></i><span>' + esc(textOr(item.category, "Agricultural Input")) + '</span></div>';"""

new_visual_mc = """    const visual = getMarketplaceProductVisual(item);"""

fjs = fjs.replace(old_visual_mc.replace("\r\n", "\n"), new_visual_mc)
fjs = fjs.replace(old_visual_mc, new_visual_mc)

# Replace the visual assignment in openMarketplaceDetail
old_visual_md = """    const visual = item.image_available
      ? '<img alt="' + esc(item.title) + '" src="' + tokenUrl("/api/farmer/marketplace/listings/" + item.id + "/image") + '">'
      : '<i class="fa-solid ' + getCategoryIcon(item.category) + '"></i>';"""

new_visual_md = """    const visual = item.image_available
      ? '<img alt="' + esc(item.title) + '" src="' + tokenUrl("/api/farmer/marketplace/listings/" + item.id + "/image") + '">'
      : getMarketplaceProductVisual(item);"""

fjs = fjs.replace(old_visual_md.replace("\r\n", "\n"), new_visual_md)
fjs = fjs.replace(old_visual_md, new_visual_md)

# Replace AI Crop Match empty state in cropMatchPage
old_cm_empty = """        '<!-- Analysis Results Area -->' +
        '<section class="ag-panel ag-result-placeholder" id="cmResults">' +
          emptyStateHtml(
            "Ready for Field Inputs",
            "Select your farm location, soil type, water source, and cultivation season to run the documented agronomic suitability engine.",
            "fa-location-dot"
          ) +
        '</section>'"""

new_cm_empty = """        '<!-- Analysis Results Area -->' +
        '<section class="ag-panel ag-result-placeholder" id="cmResults">' +
          '<div class="ag-crop-ready-state">' +
            '<div class="ag-crop-ready-icon-wrap">' +
              '<i class="fa-solid fa-wheat-awn"></i>' +
            '</div>' +
            '<h3>Ready for Field Inputs</h3>' +
            '<p>Select your farm location, soil type, water source, and cultivation season to run the documented agronomic suitability engine.</p>' +
            '<div class="ag-crop-ready-features">' +
              '<div class="ag-ready-feat-item">' +
                '<i class="fa-solid fa-earth-asia"></i>' +
                '<div><b>Agro-Climatic Zoning</b><span>ICAR & Karnataka agro-zone matching</span></div>' +
              '</div>' +
              '<div class="ag-ready-feat-item">' +
                '<i class="fa-solid fa-layer-group"></i>' +
                '<div><b>Soil Texture Matrix</b><span>pH, organic carbon & drainage suitability</span></div>' +
              '</div>' +
              '<div class="ag-ready-feat-item">' +
                '<i class="fa-solid fa-droplet"></i>' +
                '<div><b>Hydrological Demand</b><span>Canal, borewell, or rainfed crop fitting</span></div>' +
              '</div>' +
              '<div class="ag-ready-feat-item">' +
                '<i class="fa-solid fa-shield-halved"></i>' +
                '<div><b>Verified Benchmarks</b><span>Scientific university crop packages</span></div>' +
              '</div>' +
            '</div>' +
          '</div>' +
        '</section>'"""

fjs = fjs.replace(old_cm_empty.replace("\r\n", "\n"), new_cm_empty)
fjs = fjs.replace(old_cm_empty, new_cm_empty)

with open(features_js_path, "w", encoding="utf-8") as f:
    f.write(fjs)
print("Updated js/features-farmer.js")

# -------------------------------------------------------------
# 4. Update js/dashboard-farmer.js
# -------------------------------------------------------------
dashboard_js_path = os.path.join(BASE_DIR, "js", "dashboard-farmer.js")
with open(dashboard_js_path, "r", encoding="utf-8") as f:
    djs = f.read()

advisory_fmt_func = """
function formatAdvisoryContent(text) {
  if (!text) return "";
  let s = esc(text);
  const headings = [
    "Department:", "Objective:", "Eligibility:", "Benefits:",
    "Documents:", "Process:", "Portal:", "Deadline:", "State:"
  ];
  headings.forEach(h => {
    const re = new RegExp("(^|\\\\s)(" + h.replace(":", "\\\\:") + ")", "g");
    s = s.replace(re, '<br><strong class="advisory-field-label">$2</strong> ');
  });
  s = s.replace(/(https?:\\/\\/[^\\s<]+)/g, '<a href="$1" target="_blank" rel="noopener noreferrer" style="color:#1b5e20;font-weight:700;text-decoration:underline;">$1</a>');
  return s.replace(/^<br>/, "");
}
"""

if "function formatAdvisoryContent" not in djs:
    djs = djs.replace("function infoCard(a) {", advisory_fmt_func + "\nfunction infoCard(a) {")

old_infocard = """function infoCard(a) {
  const c = FEATURES.find(f => f.cat === a.category);
  return '<div class="fd-info"><div class="ih"><h4>' + esc(a.title) + '</h4>' +
    '<span class="fd-chip ' + (c ? c.chip : "grey") + '">' + esc(a.category) + '</span></div>' +
    '<p>' + esc(a.content) + '</p><div class="im">' +
    '<span><i class="fa-solid fa-user-tie"></i> ' + esc(a.author_name) + '</span>' +
    '<span><i class="fa-regular fa-clock"></i> ' + esc(fmt(a.updated_at)) + '</span></div></div>';
}"""

new_infocard = """function infoCard(a) {
  const c = FEATURES.find(f => f.cat === a.category);
  return '<div class="fd-info"><div class="ih"><h4>' + esc(a.title) + '</h4>' +
    '<span class="fd-chip ' + (c ? c.chip : "grey") + '">' + esc(a.category) + '</span></div>' +
    '<div class="fd-info-content">' + formatAdvisoryContent(a.content) + '</div><div class="im">' +
    '<span><i class="fa-solid fa-user-tie"></i> ' + esc(a.author_name) + '</span>' +
    '<span><i class="fa-regular fa-clock"></i> ' + esc(fmt(a.updated_at)) + '</span></div></div>';
}"""

djs = djs.replace(old_infocard.replace("\r\n", "\n"), new_infocard)
djs = djs.replace(old_infocard, new_infocard)

with open(dashboard_js_path, "w", encoding="utf-8") as f:
    djs_clean = djs
    with open(dashboard_js_path, "w", encoding="utf-8") as f2:
        f2.write(djs_clean)
print("Updated js/dashboard-farmer.js")
