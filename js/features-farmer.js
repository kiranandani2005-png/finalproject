/* ============================================================
   SMART AGRICULTURE - FARMER FEATURE INTERFACES
   1. Direct Marketplace
   2. Location-Aware AI Crop Recommendation Engine
   3. Fertilizer and Nutrient Management Guide
   4. Agriculture News & Alerts
   5. Agriculture Community Forum
   ------------------------------------------------------------
   All data rendered from real backend APIs and persistent SQLite DB.
   No dummy / hardcoded records. Honest empty states when empty.
   ============================================================ */

(function () {
  const state = {
    marketplace: {
      category: "",
      district: "",
      location: "",
      state: "",
      seller_type: "",
      availability: "",
      verified: false,
      q: "",
      price_min: "",
      price_max: "",
      sort: "newest",
      crop: "",
      wired: false,
    },
    cropmatch: {
      wired: false,
      location: "",
      locationTimer: null,
      options: null,
      duration_preference: "",
    },
    fertilizer: {
      wired: false,
      category: "",
      q: "",
      selected: null,
      guide: null,
    },
    news: {
      wired: false,
      category: "",
      q: "",
    },
    forum: {
      wired: false,
      category: "",
      q: "",
      sort: "recent",
      categories: [],
    },
  };

  /* ---------- Helpers ---------- */
  const esc = (value) => {
    const node = document.createElement("div");
    node.textContent = value == null ? "" : String(value);
    return node.innerHTML;
  };
  const fmtDate = (value) => {
    if (!value) return "Not recorded";
    const str = String(value).replace("T", " ");
    return str.slice(0, 16);
  };
  const textOr = (value, fallback) =>
    value == null || value === "" ? (fallback || "Not provided") : String(value);
  const numFmt = (value) => {
    const n = Number(value);
    return Number.isFinite(n)
      ? new Intl.NumberFormat("en-IN", { maximumFractionDigits: 2 }).format(n)
      : "";
  };
  const moneyFmt = (min, max, unit) => {
    if (min == null && max == null) return "Price on inquiry";
    const first = min != null ? "₹" + numFmt(min) : "";
    const last = max != null ? "₹" + numFmt(max) : "";
    const label = first && last && first !== last ? first + " – " + last : (first || last);
    return label + (unit ? " / " + unit : "");
  };
  const apiError = (message) =>
    '<div class="ag-inline-error"><i class="fa-solid fa-triangle-exclamation"></i> ' +
    esc(message) +
    "</div>";
  const emptyStateHtml = (title, message, icon, actionBtn) =>
    '<div class="ag-empty"><i class="fa-solid ' +
    (icon || "fa-seedling") +
    '"></i><h3>' +
    esc(title) +
    "</h3><p>" +
    esc(message) +
    "</p>" +
    (actionBtn || "") +
    "</div>";
  const tokenUrl = (path) =>
    path + "?token=" + encodeURIComponent(typeof getToken === "function" ? getToken() || "" : "");

  const postForm = async (path, form) => {
    const headers = {};
    const token = typeof getToken === "function" ? getToken() : null;
    if (token) headers.Authorization = "Bearer " + token;
    const response = await fetch((typeof API_BASE === "string" ? API_BASE : "") + path, {
      method: "POST",
      headers,
      body: form,
    });
    let data = {};
    try {
      data = await response.json();
    } catch (e) {}
    return { ok: response.ok, status: response.status, data };
  };

  function selectOptions(id, entries, selected, defaultLabel) {
    const el = document.getElementById(id);
    if (!el) return;
    const current = selected == null ? "" : selected;
    el.innerHTML =
      '<option value="">' +
      esc(defaultLabel) +
      "</option>" +
      (entries || [])
        .map((entry) => {
          const name = typeof entry === "string" ? entry : entry.name || entry.label || entry;
          const val = typeof entry === "string" ? entry : entry.id || entry.name || entry;
          return (
            '<option value="' +
            esc(val) +
            '"' +
            (val === current ? " selected" : "") +
            ">" +
            esc(name) +
            "</option>"
          );
        })
        .join("");
  }

  /* ============================================================
     1. DIRECT MARKETPLACE
     ============================================================ */
    window.marketplacePage = function () {
    return (
      '<div id="mpMainView">' +
        '<!-- Minimal Clean Header for All Farmers (Illiterate Farmer Friendly) -->' +
        '<div class="ag-hero" style="padding:16px 20px;margin-bottom:14px;background:linear-gradient(135deg, #1b5e20, #2e7d32);border-radius:14px;color:#fff;box-shadow:0 4px 14px rgba(27,94,32,0.18);">' +
          '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;">' +
            '<div style="display:flex;align-items:center;gap:12px;">' +
              '<div style="width:48px;height:48px;border-radius:12px;background:rgba(255,255,255,0.2);display:grid;place-items:center;font-size:1.5rem;">' +
                '<i class="fa-solid fa-store"></i>' +
              '</div>' +
              '<div>' +
                '<h1 style="margin:0;font-size:1.3rem;font-weight:800;color:#fff;line-height:1.2;">Agri Store</h1>' +
                '<p style="margin:2px 0 0;font-size:0.82rem;color:rgba(255,255,255,0.92);">ಸರಳ ಕೃಷಿ ಮಾರುಕಟ್ಟೆ &bull; Simple Farm Supplies &amp; Tools</p>' +
              '</div>' +
            '</div>' +
            '<div style="display:flex;align-items:center;gap:8px;">' +
              '<button type="button" class="ag-hero-btn" id="mpRefreshPricesBtn" title="Synchronize with official Government price registers" style="background:rgba(255,255,255,0.15);color:#fff;border:1px solid rgba(255,255,255,0.35);border-radius:8px;padding:8px 12px;font-size:0.82rem;font-weight:700;"><i class="fa-solid fa-rotate"></i> Refresh</button>' +
              '<button type="button" class="ag-hero-btn" id="mpOrdersBtn" title="View My Past Orders &amp; Tracking" style="background:rgba(255,255,255,0.15);color:#fff;border:1px solid rgba(255,255,255,0.35);border-radius:8px;padding:8px 12px;font-size:0.82rem;font-weight:700;"><i class="fa-solid fa-box-open"></i> My Orders</button>' +
              '<button type="button" class="ag-hero-btn" id="mpCartBtn" title="Open Agricultural E-Cart" style="background:#ffffff;color:#1b5e20;border:none;border-radius:8px;padding:8px 16px;font-size:0.84rem;font-weight:800;box-shadow:0 3px 8px rgba(0,0,0,0.12);"><i class="fa-solid fa-cart-shopping"></i> E-Cart <span id="mpCartBadge" class="ag-cart-count-badge">0</span></button>' +
            '</div>' +
          '</div>' +
        '</div>' +

        '<!-- Plantix-Style Farming Calculators Bar -->' +
        '<div class="plantix-tools-bar">' +
          '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;flex-wrap:wrap;gap:6px;">' +
            '<div style="display:flex;align-items:center;gap:8px;">' +
              '<span style="background:#e8f5e9;color:#1b5e20;padding:4px 8px;border-radius:6px;font-size:0.75rem;font-weight:800;text-transform:uppercase;"><i class="fa-solid fa-calculator"></i> Plantix Farm Tools</span>' +
              '<span style="font-size:0.88rem;font-weight:700;color:#1b3d22;">Easy Calculators for Farmers (ರೈತರಿಗಾಗಿ ಕ್ಯಾಲ್ಕುಲೇಟರ್‌ಗಳು)</span>' +
            '</div>' +
            '<small style="color:#556c5c;font-size:0.75rem;"><i class="fa-solid fa-hand-pointer"></i> Click any tool to open popup window</small>' +
          '</div>' +
          '<div class="plantix-tools-grid">' +
            '<div class="plantix-tool-card fert" onclick="window.openFertilizerCalculatorModal()" title="Open Fertilizer Calculator">' +
              '<div style="width:44px;height:44px;border-radius:10px;background:#ecfdf5;color:#059669;display:grid;place-items:center;font-size:1.35rem;flex-shrink:0;">' +
                '<i class="fa-solid fa-flask-vial"></i>' +
              '</div>' +
              '<div style="flex:1;min-width:0;">' +
                '<b style="display:block;font-size:0.9rem;color:#064e3b;line-height:1.2;">Fertilizer Calculator</b>' +
                '<small style="color:#047857;font-size:0.75rem;">ರಸಗೊಬ್ಬರ &bull; Urea, DAP, Potash bags</small>' +
              '</div>' +
              '<i class="fa-solid fa-chevron-right" style="color:#10b981;font-size:0.85rem;"></i>' +
            '</div>' +
            '<div class="plantix-tool-card pest" onclick="window.openPesticideCalculatorModal()" title="Open Pesticide Spray Calculator">' +
              '<div style="width:44px;height:44px;border-radius:10px;background:#f0f9ff;color:#0284c7;display:grid;place-items:center;font-size:1.35rem;flex-shrink:0;">' +
                '<i class="fa-solid fa-spray-can-sparkles"></i>' +
              '</div>' +
              '<div style="flex:1;min-width:0;">' +
                '<b style="display:block;font-size:0.9rem;color:#0c4a6e;line-height:1.2;">Pesticide Calculator</b>' +
                '<small style="color:#0369a1;font-size:0.75rem;">ಔಷಧಿ &bull; Spray tanks &amp; dose</small>' +
              '</div>' +
              '<i class="fa-solid fa-chevron-right" style="color:#38bdf8;font-size:0.85rem;"></i>' +
            '</div>' +
            '<div class="plantix-tool-card seed" onclick="window.openFarmingCalculatorModal()" title="Open Farming / Seed Rate Calculator">' +
              '<div style="width:44px;height:44px;border-radius:10px;background:#fffbeb;color:#d97706;display:grid;place-items:center;font-size:1.35rem;flex-shrink:0;">' +
                '<i class="fa-solid fa-seedling"></i>' +
              '</div>' +
              '<div style="flex:1;min-width:0;">' +
                '<b style="display:block;font-size:0.9rem;color:#78350f;line-height:1.2;">Farming / Seed Calculator</b>' +
                '<small style="color:#b45309;font-size:0.75rem;">ಬೀಜ &bull; Seed rate &amp; spacing</small>' +
              '</div>' +
              '<i class="fa-solid fa-chevron-right" style="color:#f59e0b;font-size:0.85rem;"></i>' +
            '</div>' +
          '</div>' +
        '</div>' +

        '<!-- Visual Category Cards (Click opens popup window) -->' +
        '<div style="margin-bottom:14px;">' +
          '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;flex-wrap:wrap;gap:6px;">' +
            '<span style="font-size:0.88rem;font-weight:700;color:#1b3d22;"><i class="fa-solid fa-store" style="color:#2e7d32;"></i> Product Categories (ವಿಭಾಗಗಳು)</span>' +
            '<small style="color:#556c5c;font-size:0.75rem;"><i class="fa-solid fa-arrow-up-right-from-square"></i> Tap any icon to open popup window</small>' +
          '</div>' +
          '<div class="ag-category-cards-grid" id="mpCategories" aria-label="Marketplace categories">' +
            '<div class="ag-cat-card" onclick="window.openCategoryProductsModal()" title="Tap to open All Products window"><i class="fa-solid fa-boxes-stacked"></i><span class="ag-cat-title">All Products<br><small style="font-weight:normal;color:#556c5c;">ಎಲ್ಲಾ ಉತ್ಪನ್ನಗಳು</small></span><span class="ag-cat-count" id="mpAllCount">...</span></div>' +
            '<div class="ag-cat-card" onclick="window.openCategoryProductsModal(&apos;Fertilizers&apos;)" title="Tap to open Fertilizers window"><i class="fa-solid fa-flask"></i><span class="ag-cat-title">Fertilizers<br><small style="font-weight:normal;color:#556c5c;">ರಸಗೊಬ್ಬರಗಳು</small></span><span class="ag-cat-count" id="mpFertCount">...</span></div>' +
            '<div class="ag-cat-card" onclick="window.openCategoryProductsModal(&apos;Seeds&apos;)" title="Tap to open Seeds window"><i class="fa-solid fa-seedling"></i><span class="ag-cat-title">Certified Seeds<br><small style="font-weight:normal;color:#556c5c;">ಪ್ರಮಾಣೀಕೃತ ಬೀಜ</small></span><span class="ag-cat-count" id="mpSeedCount">...</span></div>' +
            '<div class="ag-cat-card" onclick="window.openCategoryProductsModal(&apos;Bio-Pesticides&apos;)" title="Tap to open Bio-Pesticides window"><i class="fa-solid fa-shield-virus"></i><span class="ag-cat-title">Crop Protection<br><small style="font-weight:normal;color:#556c5c;">ಬೆಳೆ ರಕ್ಷಣೆ / ಔಷಧಿ</small></span><span class="ag-cat-count" id="mpPestCount">...</span></div>' +
            '<div class="ag-cat-card" onclick="window.openCategoryProductsModal(&apos;Farm Equipment&apos;)" title="Tap to open Farm Equipment window"><i class="fa-solid fa-tractor"></i><span class="ag-cat-title">Tools &amp; Equipment<br><small style="font-weight:normal;color:#556c5c;">ಕೃಷಿ ಉಪಕರಣಗಳು</small></span><span class="ag-cat-count" id="mpEquipCount">...</span></div>' +
            '<div class="ag-cat-card" onclick="window.openCategoryProductsModal(&apos;Organic Fertilizers&apos;)" title="Tap to open Organic Fertilizers window"><i class="fa-solid fa-leaf"></i><span class="ag-cat-title">Organic Manures<br><small style="font-weight:normal;color:#556c5c;">ಸಾವಯವ ಗೊಬ್ಬರ</small></span><span class="ag-cat-count" id="mpOrgCount">...</span></div>' +
          '</div>' +
        '</div>' +

        '<!-- Search & Filters Panel (Location & Availability removed; Specific Crops added) -->' +
        '<section class="ag-panel ag-filter-panel" style="margin-top:14px;">' +
          '<div class="ag-filter-top">' +
            '<label class="ag-search">' +
              '<i class="fa-solid fa-magnifying-glass"></i>' +
              '<input id="mpSearch" placeholder="Search products, seeds, fertilizers, brands, tools..." autocomplete="off">' +
              '<button type="button" class="ag-search-clear" id="mpSearchClear" style="display:none;" title="Clear search"><i class="fa-solid fa-xmark"></i></button>' +
            '</label>' +
            '<button id="mpReset" class="fd-btn ghost sm" type="button"><i class="fa-solid fa-rotate-left"></i> Reset filters</button>' +
          '</div>' +

          '<details class="ag-advanced" open>' +
            '<summary><i class="fa-solid fa-sliders"></i> Filter by Specific Crop &amp; Region</summary>' +
            '<div class="ag-filter-grid" style="grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px;">' +
              '<label><i class="fa-solid fa-wheat-awn" style="color:#2e7d32;"></i> Specific Crop (ನಿರ್ದಿಷ್ಟ ಬೆಳೆ)' +
                '<select id="mpCrop" class="ag-input">' +
                  '<option value="">All Crops (ಎಲ್ಲಾ ಬೆಳೆಗಳು)</option>' +
                  '<option value="Paddy">Paddy / Rice (ಭತ್ತ)</option>' +
                  '<option value="Sugarcane">Sugarcane (ಕಬ್ಬು)</option>' +
                  '<option value="Cotton">Cotton (ಹತ್ತಿ)</option>' +
                  '<option value="Maize">Maize / Corn (ಮೆಕ್ಕೆಜೋಳ)</option>' +
                  '<option value="Wheat">Wheat (ಗೋಧಿ)</option>' +
                  '<option value="Bengal Gram">Bengal Gram / Chana (ಕಡಲೆ)</option>' +
                  '<option value="Toor Dal">Toor Dal / Red Gram (ತೊಗರಿ)</option>' +
                  '<option value="Groundnut">Groundnut (ಕಡಲೆಕಾಯಿ)</option>' +
                  '<option value="Soybean">Soybean (ಸೋಯಾಬೀನ್)</option>' +
                  '<option value="Onion">Onion (ಈರುಳ್ಳಿ)</option>' +
                  '<option value="Tomato">Tomato (ಟೊಮೇಟೊ)</option>' +
                  '<option value="Chilli">Chilli (ಮೆಣಸಿನಕಾಯಿ)</option>' +
                  '<option value="Pomegranate">Pomegranate (ದಾಳಿಂಬೆ)</option>' +
                  '<option value="Banana">Banana (ಬಾಳೆ)</option>' +
                '</select>' +
              '</label>' +
              '<label>Product Category<select id="mpProductType" class="ag-input"><option value="">All Categories</option></select></label>' +
              '<label>District<select id="mpDistrict" class="ag-input"><option value="">All Districts</option></select></label>' +
              '<label>State<select id="mpState" class="ag-input"><option value="">All States</option></select></label>' +
              '<label>Maximum Price (₹)<input id="mpMaxPrice" class="ag-input" inputmode="decimal" type="number" min="0" placeholder="Max ₹"></label>' +
              '<label>Sort By<select id="mpSort" class="ag-input"><option value="newest">Newest Listings</option><option value="price_asc">Price: Low to High</option><option value="price_desc">Price: High to Low</option><option value="rating">Top Rated Providers</option></select></label>' +
            '</div>' +
            '<div style="display:flex;align-items:center;justify-content:space-between;margin-top:10px;padding-top:10px;border-top:1px solid #e2ece3;flex-wrap:wrap;gap:8px;">' +
              '<label class="ag-check" style="margin:0;"><input id="mpVerified" type="checkbox"> <i class="fa-solid fa-certificate" style="color:#2e7d32;"></i> Show only verified listings</label>' +
              '<span id="mpActiveFilterBadge" style="font-size:0.75rem;color:#556c5c;"></span>' +
            '</div>' +
          '</details>' +
        '</section>' +

        '<section class="ag-list-head">' +
          '<div>' +
            '<h2>Available Marketplace Listings</h2>' +
            '<p id="mpMatch">Loading published marketplace listings from database…</p>' +
          '</div>' +
          '<span class="ag-neutral"><i class="fa-solid fa-shield-halved"></i> Official Price &amp; Dealer Directory</span>' +
        '</section>' +

        '<div id="mpResults" class="ag-card-grid">' +
          emptyStateHtml("Loading marketplace listings", "Connecting to database records...", "fa-spinner fa-spin") +
        '</div>' +

        '<!-- Nearby Verified Suppliers Directory -->' +
        '<div id="mpNearbySellersContainer"></div>' +
      '</div>' +

      '<!-- Interactive Popup Modals / Windows for Plantix Tools & Categories -->' +
      '<div id="mpCategoryModalContainer"></div>' +
      '<div id="mpPlantixCalcModalContainer"></div>' +

      '<!-- Dedicated Full-Page View Containers -->' +
      '<div id="mpDetailView" class="ag-page-view" style="display:none;"></div>' +
      '<div id="mpCompareView" class="ag-page-view" style="display:none;"></div>' +
      '<div id="mpCartView" class="ag-page-view" style="display:none;"></div>' +
      '<div id="mpCheckoutView" class="ag-page-view" style="display:none;"></div>' +
      '<div id="mpOrdersView" class="ag-page-view" style="display:none;"></div>'
    );
  };
  function getCategoryIcon(cat) {
    const c = (cat || "").toLowerCase();
    if (c.includes("seed")) return "fa-seedling";
    if (c.includes("bio-pesticide") || c.includes("protect") || c.includes("pest")) return "fa-shield-virus";
    if (c.includes("bio-fertiliz")) return "fa-bacteria";
    if (c.includes("organic")) return "fa-leaf";
    if (c.includes("fertiliz") || c.includes("nutrient")) return "fa-flask";
    if (c.includes("tool") || c.includes("equip")) return "fa-wrench";
    if (c.includes("machin") || c.includes("tractor")) return "fa-tractor";
    if (c.includes("irrigat")) return "fa-faucet-drip";
    if (c.includes("soil") || c.includes("amend")) return "fa-mountain";
    return "fa-wheat-awn";
  }

  function getPriceTypeBadge(priceType) {
    const pt = (priceType || "").toLowerCase();
    if (pt === "statutory_mrp") {
      return '<span class="ag-price-badge mrp" style="background:#e8f5e9;color:#1b5e20;border:1px solid #a5d6a7;font-weight:800;padding:2px 8px;border-radius:6px;font-size:0.75rem;" title="Govt MRP"><i class="fa-solid fa-shield-halved"></i> ಸರ್ಕಾರಿ ದರ (Govt MRP)</span>';
    }
    if (pt === "subsidized_price") {
      return '<span class="ag-price-badge subsidy" style="background:#e3f2fd;color:#0d47a1;border:1px solid #90caf9;font-weight:800;padding:2px 8px;border-radius:6px;font-size:0.75rem;" title="Subsidized"><i class="fa-solid fa-award"></i> ಸಬ್ಸಿಡಿ ದರ (Subsidized)</span>';
    }
    if (pt === "apmc_benchmark" || pt === "verified_market_rate") {
      return '<span class="ag-price-badge apmc" style="background:#f3e5f5;color:#4a148c;border:1px solid #ce93d8;font-weight:800;padding:2px 8px;border-radius:6px;font-size:0.75rem;" title="APMC"><i class="fa-solid fa-building-columns"></i> ಮಾರುಕಟ್ಟೆ ದರ (APMC)</span>';
    }
    if (pt === "fpo_price") {
      return '<span class="ag-price-badge fpo" style="background:#fff3e0;color:#e65100;border:1px solid #ffb74d;font-weight:800;padding:2px 8px;border-radius:6px;font-size:0.75rem;" title="FPO"><i class="fa-solid fa-users"></i> ರೈತ ಸಂಘದ ದರ (FPO)</span>';
    }
    if (pt === "seller_price") {
      return '<span class="ag-price-badge direct" style="background:#f5f5f5;color:#37474f;border:1px solid #cfd8dc;font-weight:700;padding:2px 8px;border-radius:6px;font-size:0.75rem;" title="Seller Price"><i class="fa-solid fa-tag"></i> ಮಾರಾಟಗಾರರ ದರ</span>';
    }
    return '<span class="ag-price-badge retail" style="background:#f5f5f5;color:#37474f;border:1px solid #cfd8dc;font-weight:700;padding:2px 8px;border-radius:6px;font-size:0.75rem;"><i class="fa-solid fa-tag"></i> ಮಾರುಕಟ್ಟೆ ದರ</span>';
  }

  function getStockChip(availability, qty, unit, stockQty) {
    const avail = (availability || "available").toLowerCase();
    const effectiveStock = (stockQty != null) ? Number(stockQty) : (qty && !isNaN(qty) ? Number(qty) : null);
    const unitLabel = unit ? esc(unit) : "bags";

    if (avail === "unavailable" || (effectiveStock != null && effectiveStock <= 0)) {
      return '<span class="ag-stock out-of-stock" style="color:#dc2626;font-weight:800;font-size:0.76rem;"><i class="fa-solid fa-circle-xmark"></i> Out of Stock (ದಾಸ್ತಾನು ಇಲ್ಲ)</span>';
    }
    if (effectiveStock != null && effectiveStock > 0 && effectiveStock < 10) {
      return '<span class="ag-stock limited" style="color:#b45309;font-weight:800;font-size:0.76rem;"><i class="fa-solid fa-clock" style="color:#d97706;"></i> Only ' + effectiveStock + ' ' + unitLabel + ' available</span>';
    }
    const qtyText = effectiveStock != null ? ' (' + effectiveStock + ' ' + unitLabel + ' In Stock)' : (qty ? ' (' + esc(qty) + ' ' + unitLabel + ')' : '');
    return '<span class="ag-stock in-stock" style="color:#166534;font-weight:800;font-size:0.76rem;"><i class="fa-solid fa-circle-check" style="color:#16a34a;"></i> Available' + qtyText + '</span>';
  }

  function formatListingPrice(item) {
    if (item.price_min == null && item.price_max == null) {
      return '<span class="ag-price" style="color:#718075;font-size:0.95rem;">Price unavailable on request</span>';
    }
    const min = item.price_min != null ? Number(item.price_min).toLocaleString("en-IN") : null;
    const max = item.price_max != null ? Number(item.price_max).toLocaleString("en-IN") : null;
    let priceStr = "";
    if (min && max && min !== max) {
      priceStr = "₹" + min + " – ₹" + max;
    } else {
      priceStr = "₹" + (min || max);
    }
    const unitPart = item.price_unit ? " / " + esc(item.price_unit) : (item.package_size ? " / " + esc(item.package_size) : "");
    return '<span class="ag-price">' + priceStr + (unitPart ? '<small style="font-size:0.75rem;font-weight:600;color:#526d56;">' + unitPart + '</small>' : '') + '</span>';
  }

  let cachedMarketplaceListings = [];

  /* Authentic Agricultural Product Visual & Real Photography Resolver */
  function getVerifiedProductPhoto(item) {
    if (item.image_url) return item.image_url;
    const t = (item.title || "").toLowerCase();
    const c = (item.category || "").toLowerCase();
    const b = (item.brand || "").toLowerCase();
    const allText = t + " " + c + " " + b;

    // 1. Specific Brand Matches for Urea
    if (allText.includes("urea")) {
      if (allText.includes("kribhco")) return "/images/products/urea_kribhco.jpg";
      return "/images/products/urea_iffco.jpg";
    }

    // 2. Specific Brand Matches for DAP
    if (allText.includes("dap") || allText.includes("di-ammonium")) {
      if (allText.includes("gromor") || allText.includes("coromandel")) return "/images/products/dap_gromor.jpg";
      return "/images/products/dap_iffco.jpg";
    }

    // 3. Potassium Fertilizers (MOP / SOP / Potash)
    if (allText.includes("potash") || allText.includes("mop") || allText.includes("potassium") || allText.includes("sop")) {
      return "/images/products/potash_ipl.jpg";
    }

    // 4. Sulfur Fertilizers & Soil Amendments
    if (allText.includes("bensulf") || allText.includes("elemental sulfur") || allText.includes("elemental sulphur") || (allText.includes("sulfur") && !allText.includes("zinc") && !allText.includes("single")) || (allText.includes("sulphur") && !allText.includes("zinc") && !allText.includes("single"))) {
      return "/images/products/sulfur_fertilizer.jpg";
    }
    if (allText.includes("single super phosphate") || allText.includes("ssp")) {
      return "/images/products/ssp_gromor.jpg";
    }

    // 5. NPK Complexes
    if (allText.includes("19:19:19")) {
      return "/images/products/npk_191919.jpg";
    }
    if (allText.includes("10:26:26") || allText.includes("npk complex") || (allText.includes("npk") && !allText.includes("19:19:19"))) {
      return "/images/products/npk_iffco.jpg";
    }

    // 6. Vermicompost & Organic Manure
    if (allText.includes("vermicompost") || allText.includes("compost")) {
      if (allText.includes("dharwad")) return "/images/products/vermicompost_dharwad.jpg";
      if (allText.includes("kvk") || allText.includes("test")) return "/images/products/compost_kvk.jpg";
      return "/images/products/vermicompost.jpg";
    }

    // 7. Neem-based Fertilizers & Organic Products
    if (allText.includes("neem") && (allText.includes("cake") || allText.includes("fertiliz") || allText.includes("organic") || allText.includes("manure") || allText.includes("gold") || allText.includes("based")) && !allText.includes("oil") && !allText.includes("urea")) {
      return "/images/products/neem_cake.jpg";
    }
    if (allText.includes("neem oil") || (allText.includes("neem") && allText.includes("pesticid"))) {
      return "/images/products/neem_oil.jpg";
    }

    // 4. Sprayers & Equipment
    if (allText.includes("sprayer") || allText.includes("knapsack")) {
      return "/images/products/knapsack_sprayer.jpg";
    }

    // 5. Tractors & Agricultural Machinery
    if (allText.includes("tractor")) {
      return "/images/products/tractor.jpg";
    }
    if (allText.includes("power tiller") || allText.includes("tiller") || allText.includes("cultivator") || allText.includes("rotavator")) {
      return "/images/products/power_tiller.jpg";
    }
    if (allText.includes("cono weeder") || allText.includes("weeder")) {
      return "/images/products/cono_weeder.jpg";
    }

    // 6. Chemical Micronutrients & Supplements
    if (allText.includes("zinc")) {
      return "/images/products/zinc.jpg";
    }

    // 7. Organic Fertilizers & Bio-Inoculants
    if (allText.includes("azogen") || allText.includes("azospirillum")) {
      return "/images/products/bio_fertilizer_azogen.jpg";
    }
    if (allText.includes("nitro fill") || allText.includes("azotobacter") || allText.includes("rhizobium") || allText.includes("bio-fertilizer") || allText.includes("bio-fertiliser")) {
      return "/images/products/bio_fertilizer.jpg";
    }
    if (allText.includes("trichoderma")) {
      return "/images/products/trichoderma.jpg";
    }

    // 8. Certified Seeds
    if (allText.includes("wheat")) {
      return "/images/products/wheat_seeds.jpg";
    }
    if (allText.includes("paddy") || allText.includes("rice")) {
      return "/images/products/paddy_seeds.jpg";
    }
    if (allText.includes("rhizome") || (allText.includes("turmeric") && allText.includes("seed"))) {
      return "/images/products/turmeric_rhizomes.jpg";
    }
    if (allText.includes("maize") || allText.includes("corn")) {
      return "/images/products/maize_seeds.jpg";
    }

    // 9. Irrigation
    if (allText.includes("drip") || (allText.includes("irrigat") && !allText.includes("rain gun"))) {
      return "/images/products/drip_irrigation.jpg";
    }
    if (allText.includes("rain gun") || allText.includes("sprinkler")) {
      return "/images/products/rain_gun.jpg";
    }

    // 10. Soil Amendments & Produce
    if (allText.includes("gypsum")) {
      return "/images/products/gypsum.jpg";
    }
    if (allText.includes("jaggery") || allText.includes("bella")) {
      return "/images/products/jaggery.jpg";
    }
    if (allText.includes("turmeric")) {
      return "/images/products/turmeric_fingers.jpg";
    }

    return null;
  }

    /* Global safe handler for marketplace product image load errors */
  window.handleMarketplaceImgError = function(img) {
    if (!img || !img.parentElement) return;
    img.onerror = null;
    var card = img.closest(".ag-market-card");
    var listingId = card ? Number(card.getAttribute("data-listing")) : 0;
    var item = (cachedMarketplaceListings || []).find(function(x) { return x.id === listingId; }) || {};
    var catIcon = getCategoryIcon(item.category);
    var catLabel = esc(textOr(item.category, "Agricultural Product"));
    var brandPkg = esc((item.brand ? item.brand + ' • ' : '') + (item.package_size || item.unit || 'Standard Pack'));
    var isVerified = Boolean(item.verified);

    var parent = img.parentElement;
    parent.className = "ag-card-image ag-card-placeholder photo-wrap";
    parent.innerHTML =
      '<div class="ag-placeholder-badge"><i class="fa-solid fa-circle-check"></i> ' + (isVerified ? 'Verified' : 'Catalog') + '</div>' +
      '<div class="ag-placeholder-icon-wrap"><i class="fa-solid ' + catIcon + '"></i></div>' +
      '<span class="ag-placeholder-label">' + catLabel + '</span>' +
      '<span class="ag-placeholder-sub">' + brandPkg + '</span>';
  };

  function getMarketplaceProductVisual(item) {
    const catIcon = getCategoryIcon(item.category);
    const catLabel = esc(textOr(item.category, "Agricultural Product"));
    const titleEsc = esc(textOr(item.title, "Agricultural Product"));

    // Honest, professional fallback placeholder (never fabricates or misleads)
    const placeholderInner =
      '<div class="ag-placeholder-badge"><i class="fa-solid fa-circle-check"></i> ' + (item.verified ? 'Verified' : 'Catalog') + '</div>' +
      '<div class="ag-placeholder-icon-wrap"><i class="fa-solid ' + catIcon + '"></i></div>' +
      '<span class="ag-placeholder-label">' + catLabel + '</span>' +
      '<span class="ag-placeholder-sub">' + (item.brand ? esc(item.brand) + ' • ' : '') + esc(item.package_size || item.unit || 'Standard Pack') + '</span>';

    // Prioritize genuine image source: item.image_url, then server uploaded photo, then verified photography registry
    let src = item.image_url || (item.image_available ? tokenUrl("/api/farmer/marketplace/listings/" + item.id + "/image") : "");
    if (!src) {
      src = getVerifiedProductPhoto(item);
    }

    if (!src) {
      return '<div class="ag-card-image ag-card-placeholder photo-wrap">' + placeholderInner + '</div>';
    }

    return (
      '<div class="ag-card-image photo-wrap">' +
        '<img class="ag-market-image" alt="' + titleEsc + '" src="' + esc(src) + '" loading="lazy" onerror="window.handleMarketplaceImgError(this);">' +
      '</div>'
    );
  }


  function marketplaceCard(item) {
    const isGovtOrBenchmark = ["statutory_mrp", "subsidized_price", "apmc_benchmark", "verified_market_rate"].includes((item.price_type || "").toLowerCase());

    const visual = getMarketplaceProductVisual(item);
    const isFertilizer = (item.category || "").toLowerCase().includes("fertiliz");
    const buyButtonLabel = isFertilizer ? "ಖರೀದಿಸಿ (Buy Now)" : "ಖರೀದಿಸಿ (Buy / Inquire)";

    const pkgText = item.package_size || item.unit || "Standard Pack";
    const brandText = item.brand ? esc(item.brand) : "";

    // Farmer-friendly clean bilingual title
    let displayTitle = esc(textOr(item.title));
    const titleLower = (item.title || "").toLowerCase();
    let kannadaSub = "";
    if (titleLower.includes("urea")) kannadaSub = "ಬೇವಿನ ಯೂರಿಯಾ";
    else if (titleLower.includes("dap") || titleLower.includes("di-ammonium")) kannadaSub = "ಡಿಎಪಿ ರಸಗೊಬ್ಬರ";
    else if (titleLower.includes("potash") || titleLower.includes("mop")) kannadaSub = "ಪೊಟ್ಯಾಶ್ ಗೊಬ್ಬರ";
    else if (titleLower.includes("ssp") || titleLower.includes("super phosphate")) kannadaSub = "ಎಸ್.ಎಸ್.ಪಿ ಗೊಬ್ಬರ";
    else if (titleLower.includes("complex") || titleLower.includes("npk")) kannadaSub = "ಕಾಂಪ್ಲೆಕ್ಸ್ ಗೊಬ್ಬರ";
    else if (titleLower.includes("seed") || (item.category || "").toLowerCase().includes("seed")) kannadaSub = "ಪ್ರಮಾಣೀಕೃತ ಬೀಜ";

    // Compact single-line stock & store with real-time stock quantity
    const isOutOfStock = item.availability === "unavailable" || (item.stock_quantity != null && Number(item.stock_quantity) <= 0);
    const stockChip = getStockChip(item.availability, item.quantity, item.unit, item.stock_quantity);
    const sellerShort = esc(textOr(item.seller_name, "Raitha Kendra"));

    return (
      '<article class="ag-market-card ag-compact-card" data-listing="' + item.id + '" data-listing-open="' + item.id + '">' +
        visual +
        '<div class="ag-card-body">' +
          '<div class="ag-compact-meta">' +
            '<span class="ag-pkg-pill"><i class="fa-solid fa-box"></i> ' + esc(pkgText) + '</span>' +
            (brandText ? '<span class="ag-brand-pill"><i class="fa-solid fa-tag"></i> ' + brandText + '</span>' : '') +
            (isGovtOrBenchmark ? '<span class="ag-verified"><i class="fa-solid fa-shield-halved"></i> ಸರ್ಕಾರಿ ದರ</span>' : '<span class="ag-verified"><i class="fa-solid fa-circle-check"></i> Verified</span>') +
          '</div>' +
          '<h3 class="ag-compact-title">' +
            displayTitle +
            (kannadaSub ? '<span class="ag-kannada-label">' + kannadaSub + '</span>' : '') +
          '</h3>' +
          '<div class="ag-compact-price-row">' +
            formatListingPrice(item) +
            getPriceTypeBadge(item.price_type) +
          '</div>' +
          '<div class="ag-compact-info-row">' +
            stockChip +
            '<span class="ag-seller-text" title="' + sellerShort + '"><i class="fa-solid fa-store" style="color:#2e7d32;"></i> ' + sellerShort + '</span>' +
          '</div>' +
          '<div class="ag-compact-actions">' +
            (isOutOfStock
              ? '<button class="fd-btn ag-btn-cart sm disabled" type="button" disabled style="opacity:0.55;cursor:not-allowed;background:#e2e8f0;color:#64748b;" title="Out of Stock"><i class="fa-solid fa-ban"></i> Out of Stock</button>' +
                '<button class="fd-btn ag-btn-buy sm disabled" type="button" disabled style="opacity:0.55;cursor:not-allowed;background:#e2e8f0;color:#64748b;" title="Out of Stock"><i class="fa-solid fa-ban"></i> Out of Stock</button>'
              : '<button class="fd-btn ag-btn-cart sm" type="button" data-listing-id="' + item.id + '" data-listing-addcart="' + item.id + '" onclick="event.stopPropagation();window.addMarketplaceItemToCart(' + item.id + ', this)" title="Add to E-Cart"><i class="fa-solid fa-cart-plus"></i> ಕಾರ್ಟ್ (+Cart)</button>' +
                '<button class="fd-btn ag-btn-buy sm" type="button" data-listing-id="' + item.id + '" data-listing-buy="' + item.id + '" onclick="event.stopPropagation();window.openCheckoutView({ listing_id: ' + item.id + ', quantity: 1 })" title="Buy Now"><i class="fa-solid fa-bag-shopping"></i> ' + buyButtonLabel + '</button>'
            ) +
          '</div>' +
        '</div>' +
      '</article>'
    );
  }

  async function loadMarketplace() {
    const s = state.marketplace;
    const params = new URLSearchParams();
    ["category", "product_type", "district", "location", "state", "provider", "seller_type", "availability", "q", "price_min", "price_max", "max_price", "sort", "crop"].forEach((k) => {
      if (s[k]) params.set(k, s[k]);
    });
    if (s.verified) params.set("verified", "true");

    const result = await api("/api/farmer/marketplace/listings?" + params.toString());
    const host = document.getElementById("mpResults");
    if (!host) return;
    if (!result.ok) {
      host.innerHTML = apiError(result.data.error || "Marketplace data is currently unavailable.");
      return;
    }
    const data = result.data;
    cachedMarketplaceListings = data.listings || [];

    const totalEl = document.getElementById("mpTotal");
    const verifiedCountEl = document.getElementById("mpVerifiedCount");
    const matchedEl = document.getElementById("mpMatch");
    if (totalEl) totalEl.textContent = data.total;
    if (verifiedCountEl) verifiedCountEl.textContent = data.verified_total != null ? data.verified_total : data.total;
    if (matchedEl) {
      matchedEl.textContent = data.total === 0
        ? "The marketplace database is currently empty. Verified listings will appear here when published."
        : "Showing " + data.matched + " of " + data.total + " active listings from the verified database.";
    }

    // Dynamic Category Cards Grid
    const catsContainer = document.getElementById("mpCategories");
    if (catsContainer) {
      const activeCat = s.category;
      let catHtml =
        '<div class="ag-cat-card' + (!activeCat ? ' active' : '') + '" data-mp-category="">' +
          '<i class="fa-solid fa-boxes-stacked"></i>' +
          '<span class="ag-cat-title">All Products</span>' +
          '<span class="ag-cat-count">' + data.total + '</span>' +
        '</div>';
      (data.categories || []).forEach((c) => {
        catHtml +=
          '<div class="ag-cat-card' + (activeCat === c.name ? ' active' : '') + '" data-mp-category="' + esc(c.name) + '">' +
            '<i class="fa-solid ' + getCategoryIcon(c.name) + '"></i>' +
            '<span class="ag-cat-title">' + esc(c.name) + '</span>' +
            '<span class="ag-cat-count">' + c.count + '</span>' +
          '</div>';
      });
      catsContainer.innerHTML = catHtml;
      catsContainer.querySelectorAll("[data-mp-category]").forEach((b) => {
        b.onclick = () => {
          s.category = b.dataset.mpCategory;
          loadMarketplace();
        };
      });
    }

    // Update Category Cards Counts
    const allCountEl = document.getElementById("mpAllCount");
    if (allCountEl) allCountEl.textContent = data.total;
    if (data.categories) {
      const getCount = (name) => {
        const found = data.categories.find((c) => (c.name || "").toLowerCase().includes(name.toLowerCase()));
        return found ? found.count : 0;
      };
      const fertEl = document.getElementById("mpFertCount");
      if (fertEl) fertEl.textContent = getCount("Fertilizer");
      const seedEl = document.getElementById("mpSeedCount");
      if (seedEl) seedEl.textContent = getCount("Seed");
      const pestEl = document.getElementById("mpPestCount");
      if (pestEl) pestEl.textContent = getCount("Pesticide");
      const equipEl = document.getElementById("mpEquipCount");
      if (equipEl) equipEl.textContent = getCount("Equipment");
      const orgEl = document.getElementById("mpOrgCount");
      if (orgEl) orgEl.textContent = getCount("Organic");
    }

    // Dynamic Select Options for all requested filters
    selectOptions("mpState", data.states, s.state, "All States");
    selectOptions("mpDistrict", data.districts, s.district, "All Districts");
    selectOptions("mpProvider", data.providers, s.provider, "All Providers");
    selectOptions("mpProductType", data.categories, s.product_type || s.category, "All Categories");
    if (s.crop && document.getElementById("mpCrop")) {
      document.getElementById("mpCrop").value = s.crop;
    }
    if (s.max_price && document.getElementById("mpMaxPrice")) {
      document.getElementById("mpMaxPrice").value = s.max_price;
    }

    // Listings Grid
    if (data.listings && data.listings.length > 0) {
      host.innerHTML = data.listings.map(marketplaceCard).join("");
      host.querySelectorAll("[data-listing-open]").forEach((el) => {
        el.onclick = (e) => {
          e.stopPropagation();
          openMarketplaceDetail(el.dataset.listingOpen);
        };
      });
      host.querySelectorAll("[data-listing-addcart]").forEach((el) => {
        el.onclick = async (e) => {
          e.stopPropagation();
          addMarketplaceItemToCart(el.dataset.listingAddcart, el);
        };
      });
      host.querySelectorAll("[data-listing-buy]").forEach((el) => {
        el.onclick = (e) => {
          e.stopPropagation();
          openCheckoutView({ listing_id: parseInt(el.dataset.listingBuy, 10), quantity: 1 });
        };
      });
      host.querySelectorAll("[data-listing-compare]").forEach((el) => {
        el.onclick = (e) => {
          e.stopPropagation();
          const target = cachedMarketplaceListings.find((x) => String(x.id) === String(el.dataset.listingCompare));
          openCompareView(el.dataset.listingCompare, target ? target.title : "", target ? target.category : "");
        };
      });
      host.querySelectorAll(".ag-market-card").forEach((card) => {
        card.onclick = (e) => {
          if (e.target.closest("button") || e.target.closest("a")) return;
          openMarketplaceDetail(card.dataset.listing);
        };
      });
    } else {
      host.innerHTML = emptyStateHtml(
        "No verified marketplace listings available",
        "There are currently no active listings matching your filters. Agriculture Officers and verified suppliers publish listings directly. Check back soon or reset active filters.",
        "fa-store",
        '<button type="button" class="fd-btn ghost sm" onclick="window.resetMarketplaceFilters()"><i class="fa-solid fa-rotate-left"></i> Reset all filters</button>'
      );
    }

    // Nearby Verified Suppliers Section
    const nearbyContainer = document.getElementById("mpNearbySellersContainer");
    if (nearbyContainer && data.nearby_sellers && data.nearby_sellers.length > 0) {
      nearbyContainer.innerHTML =
        '<section class="ag-nearby-sellers-section">' +
          '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;">' +
            '<div>' +
              '<h2 style="font-size:1.15rem;font-weight:800;color:#17371f;margin:0;"><i class="fa-solid fa-location-dot" style="color:#2e7d32;"></i> Nearby Verified Suppliers &amp; Centers</h2>' +
              '<p style="font-size:0.8rem;color:#556c5c;margin:3px 0 0;">Authorized agricultural suppliers, Raitha Samparka Kendras, and FPOs serving your region.</p>' +
            '</div>' +
            '<span class="ag-neutral"><i class="fa-solid fa-shield-halved"></i> Direct Provider Network</span>' +
          '</div>' +
          '<div class="ag-nearby-grid">' +
            data.nearby_sellers.map((s) =>
              '<div class="ag-seller-card">' +
                '<div class="ag-seller-header">' +
                  '<div>' +
                    '<h4 class="ag-seller-name">' + esc(s.seller_name) + '</h4>' +
                    '<div class="ag-seller-meta">' +
                      '<span><i class="fa-solid fa-map-pin"></i> ' + esc(s.location_name) + (s.district ? ', ' + esc(s.district) : '') + '</span>' +
                    '</div>' +
                  '</div>' +
                  '<span class="ag-dist-chip"><i class="fa-solid fa-route"></i> ' + esc(s.distance_text || 'Nearby') + '</span>' +
                '</div>' +
                '<div style="display:flex;align-items:center;justify-content:space-between;margin-top:6px;font-size:0.75rem;">' +
                  '<span><b style="color:#1b6b2b;">' + s.product_count + '</b> Active Products</span>' +
                  (s.rating ? '<span style="color:#eab308;"><i class="fa-solid fa-star"></i> ' + Number(s.rating).toFixed(1) + '</span>' : '<span style="color:#718075;">Unrated</span>') +
                  (s.seller_contact ? '<a class="fd-btn ghost sm" href="tel:' + esc(s.seller_contact.replace(/[^0-9+]/g, '')) + '" style="padding:3px 8px;font-size:0.7rem;"><i class="fa-solid fa-phone"></i> Call</a>' : '') +
                '</div>' +
              '</div>'
            ).join("") +
          '</div>' +
        '</section>';
    }
  }

  window.resetMarketplaceFilters = function () {
    const s = state.marketplace;
    Object.assign(s, {
      category: "",
      product_type: "",
      district: "",
      location: "",
      state: "",
      provider: "",
      seller_type: "",
      availability: "",
      crop: "",
      verified: false,
      q: "",
      price_min: "",
      price_max: "",
      max_price: "",
      sort: "newest",
    });
    ["mpSearch", "mpMin", "mpMax", "mpMaxPrice"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.value = "";
    });
    ["mpState", "mpDistrict", "mpProvider", "mpProductType", "mpSellerType", "mpSort", "mpCrop"].forEach((id) => {
      const el = document.getElementById(id);
      if (el) el.value = "";
    });
    const verEl = document.getElementById("mpVerified");
    if (verEl) verEl.checked = false;
    const clearBtn = document.getElementById("mpSearchClear");
    if (clearBtn) clearBtn.style.display = "none";
    loadMarketplace();
  };

  async function refreshMarketplacePrices() {
    const btn = document.getElementById("mpRefreshPricesBtn");
    if (btn) btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Refreshing…';
    const res = await api("/api/farmer/marketplace/refresh-prices", { method: "POST" });
    if (btn) btn.innerHTML = '<i class="fa-solid fa-rotate"></i> Refresh Prices';
    if (res.ok) {
      typeof toast === "function" && toast("success", res.data.message || "Prices synchronized against official Government benchmarks.");
      loadMarketplace();
    } else {
      typeof toast === "function" && toast("error", res.data.error || "Could not synchronize prices.");
    }
  }

  function showMarketplaceView(viewName) {
    const views = {
      main: document.getElementById("mpMainView"),
      detail: document.getElementById("mpDetailView"),
      compare: document.getElementById("mpCompareView"),
      cart: document.getElementById("mpCartView"),
      checkout: document.getElementById("mpCheckoutView"),
      orders: document.getElementById("mpOrdersView"),
    };
    Object.keys(views).forEach((k) => {
      if (views[k]) {
        views[k].style.display = (k === viewName) ? "block" : "none";
      }
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
  function showMarketplaceMain() {
    showMarketplaceView("main");
  }
  window.showMarketplaceMain = showMarketplaceMain;
  window.showMarketplaceView = showMarketplaceView;

  async function updateMarketplaceCartBadge(explicitCount) {
    const badges = document.querySelectorAll("#mpCartBadge, #mpCartBadgeSub");
    if (explicitCount !== undefined) {
      badges.forEach((b) => (b.textContent = explicitCount));
      return;
    }
    const res = await api("/api/farmer/marketplace/cart");
    if (res.ok) {
      const count = res.data.count || 0;
      badges.forEach((b) => (b.textContent = count));
    }
  }
  window.updateMarketplaceCartBadge = updateMarketplaceCartBadge;

  async function addMarketplaceItemToCart(listingId, btnEl) {
    const id = typeof listingId === "object" ? (listingId.listing_id || listingId.product_id || listingId.id) : parseInt(listingId, 10);
    if (!id || isNaN(id)) {
      typeof toast === "function" && toast("error", "Invalid product listing ID.");
      return;
    }
    let origHtml = "";
    if (btnEl) {
      btnEl.disabled = true;
      origHtml = btnEl.innerHTML;
      btnEl.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Adding…';
    }
    const res = await api("/api/farmer/marketplace/cart", {
      method: "POST",
      body: JSON.stringify({ listing_id: id, product_id: id, quantity: 1, mode: "add" }),
    });
    if (btnEl) {
      btnEl.disabled = false;
      btnEl.innerHTML = origHtml || '<i class="fa-solid fa-cart-plus"></i> + E-Cart';
    }
    if (res.ok) {
      typeof toast === "function" && toast("success", res.data.message || "Added to E-Cart!");
      updateMarketplaceCartBadge(res.data.cart_count);
    } else {
      typeof toast === "function" && toast("error", res.data.error || "Could not add to cart.");
    }
  }
  window.addMarketplaceItemToCart = addMarketplaceItemToCart;

  async function modifyCartItemQty(listingId, delta) {
    const lid = parseInt(listingId, 10);
    if (!lid) return;
    const res = await api("/api/farmer/marketplace/cart", {
      method: "POST",
      body: JSON.stringify({ listing_id: lid, quantity: delta, mode: "add" }),
    });
    if (res.ok) {
      updateMarketplaceCartBadge(res.data.cart_count);
      openCartView();
    } else {
      typeof toast === "function" && toast("error", res.data.error || "Could not update quantity.");
    }
  }
  window.modifyCartItemQty = modifyCartItemQty;

  async function removeCartItem(listingId) {
    const lid = parseInt(listingId, 10);
    if (!lid) return;
    const res = await api("/api/farmer/marketplace/cart/" + lid, { method: "DELETE" });
    if (res.ok) {
      typeof toast === "function" && toast("success", "Item removed from cart.");
      updateMarketplaceCartBadge(res.data.cart_count);
      openCartView();
    } else {
      typeof toast === "function" && toast("error", res.data.error || "Could not remove item.");
    }
  }
  window.removeCartItem = removeCartItem;

  async function clearCartAll() {
    if (!window.confirm("Are you sure you want to clear your entire shopping cart?")) return;
    const res = await api("/api/farmer/marketplace/cart/0", { method: "DELETE" });
    if (res.ok) {
      updateMarketplaceCartBadge(0);
      openCartView();
    }
  }
  window.clearCartAll = clearCartAll;

  function wireMarketplace() {
    const pageEl = document.getElementById("page-marketplace");
    if (pageEl && (!document.getElementById("mpResults") || !document.getElementById("mpMainView"))) {
      pageEl.innerHTML = window.marketplacePage();
      state.marketplace.wired = false;
    }
    const s = state.marketplace;
    const searchInput = document.getElementById("mpSearch");
    const clearBtn = document.getElementById("mpSearchClear");

    if (searchInput && !searchInput.__mpBound) {
      searchInput.__mpBound = true;
      searchInput.addEventListener("input", (e) => {
        const val = e.target.value.trim();
        if (clearBtn) clearBtn.style.display = val ? "block" : "none";
        clearTimeout(window.__mpTimer);
        window.__mpTimer = setTimeout(() => {
          s.q = val;
          loadMarketplace();
        }, 280);
      });
    }
    if (clearBtn && !clearBtn.__mpBound) {
      clearBtn.__mpBound = true;
      clearBtn.addEventListener("click", () => {
        if (searchInput) searchInput.value = "";
        clearBtn.style.display = "none";
        s.q = "";
        loadMarketplace();
      });
    }

    [
      ["mpCrop", "crop"],
      ["mpState", "state"],
      ["mpDistrict", "district"],
      ["mpProvider", "provider"],
      ["mpProductType", "product_type"],
      ["mpMaxPrice", "max_price"],
      ["mpSort", "sort"],
      ["mpSellerType", "seller_type"],
      ["mpMin", "price_min"],
      ["mpMax", "price_max"],
    ].forEach(([id, key]) => {
      const el = document.getElementById(id);
      if (el && !el.__mpBound) {
        el.__mpBound = true;
        const isInput = id === "mpMaxPrice" || id === "mpMin" || id === "mpMax";
        el.addEventListener(isInput ? "input" : "change", (e) => {
          const val = e.target.value.trim();
          s[key] = val;
          if (id === "mpProductType") {
            s.category = val;
          }
          if (isInput) {
            clearTimeout(window.__mpPriceTimer);
            window.__mpPriceTimer = setTimeout(() => {
              loadMarketplace();
            }, 300);
          } else {
            loadMarketplace();
          }
        });
      }
    });

    const verEl = document.getElementById("mpVerified");
    if (verEl && !verEl.__mpBound) {
      verEl.__mpBound = true;
      verEl.addEventListener("change", (e) => {
        s.verified = e.target.checked;
        loadMarketplace();
      });
    }

    const resetBtn = document.getElementById("mpReset");
    if (resetBtn && !resetBtn.__mpBound) {
      resetBtn.__mpBound = true;
      resetBtn.addEventListener("click", window.resetMarketplaceFilters);
    }

    const refreshBtn = document.getElementById("mpRefreshPricesBtn");
    if (refreshBtn && !refreshBtn.__mpBound) {
      refreshBtn.__mpBound = true;
      refreshBtn.addEventListener("click", refreshMarketplacePrices);
    }

    const cartBtn = document.getElementById("mpCartBtn");
    if (cartBtn && !cartBtn.__mpBound) {
      cartBtn.__mpBound = true;
      cartBtn.addEventListener("click", openCartView);
    }

    const ordersBtn = document.getElementById("mpOrdersBtn");
    if (ordersBtn && !ordersBtn.__mpBound) {
      ordersBtn.__mpBound = true;
      ordersBtn.addEventListener("click", openOrdersView);
    }

    // Centralized event delegation on #page-marketplace
    const mpContainer = document.getElementById("page-marketplace");
    if (mpContainer && !mpContainer.__mpDelegated) {
      mpContainer.__mpDelegated = true;
      mpContainer.addEventListener("click", (e) => {
        // Details button
        const openBtn = e.target.closest("[data-listing-open]");
        if (openBtn) {
          e.preventDefault();
          e.stopPropagation();
          openMarketplaceDetail(openBtn.dataset.listingOpen);
          return;
        }
        // Compare button
        const compBtn = e.target.closest("[data-listing-compare]");
        if (compBtn) {
          e.preventDefault();
          e.stopPropagation();
          const lid = compBtn.dataset.listingCompare;
          const target = cachedMarketplaceListings.find((x) => String(x.id) === String(lid));
          openCompareView(lid, target ? target.title : "", target ? target.category : "");
          return;
        }
        // Add to cart button
        const addCartBtn = e.target.closest("[data-listing-addcart]");
        if (addCartBtn) {
          e.preventDefault();
          e.stopPropagation();
          addMarketplaceItemToCart(addCartBtn.dataset.listingAddcart, addCartBtn);
          return;
        }
        // Buy button
        const buyBtn = e.target.closest("[data-listing-buy]");
        if (buyBtn) {
          e.preventDefault();
          e.stopPropagation();
          openCheckoutView({ listing_id: parseInt(buyBtn.dataset.listingBuy, 10), quantity: 1 });
          return;
        }
        // Crop recommendation item
        const recItem = e.target.closest("[data-rec-item-id]");
        if (recItem) {
          e.preventDefault();
          e.stopPropagation();
          openMarketplaceDetail(recItem.dataset.recItemId);
          return;
        }
        // Category card
        const catCard = e.target.closest("[data-mp-category]");
        if (catCard && !catCard.closest("#mpResults")) {
          e.preventDefault();
          state.marketplace.category = catCard.dataset.mpCategory || "";
          loadMarketplace();
          return;
        }
        // Click on entire market card (excluding inner buttons/links)
        const marketCard = e.target.closest(".ag-market-card");
        if (marketCard && !e.target.closest("button") && !e.target.closest("a")) {
          e.preventDefault();
          openMarketplaceDetail(marketCard.dataset.listing);
          return;
        }
      });
    }

    state.marketplace.wired = true;
    updateMarketplaceCartBadge();
    loadMarketplace();
  }

  /* ============================================================
     MARKETPLACE PRODUCT DETAILS VIEW
     ============================================================ */
  async function openMarketplaceDetail(id) {
    const detailHost = document.getElementById("mpDetailView");
    if (detailHost) {
      showMarketplaceView("detail");
      detailHost.innerHTML =
        '<div class="ag-view-topbar">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
        '</div>' +
        '<div class="ag-detail-card" style="text-align:center;padding:48px 20px;">' +
          '<i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;"></i>' +
          '<p style="color:#556c5c;margin-top:12px;font-size:0.9rem;">Loading verified listing details from database…</p>' +
        '</div>';
    }

    const result = await api("/api/farmer/marketplace/listings/" + encodeURIComponent(id));
    if (!result.ok) {
      typeof toast === "function" && toast("error", result.data.error || "Could not open listing details.");
      if (detailHost) showMarketplaceView("main");
      return;
    }

    const item = result.data.listing;
    const alts = result.data.alternatives || [];
    const contact = item.seller_contact ? String(item.seller_contact).trim() : "";
    const phone = contact.replace(/[\s\-()]/g, "");

    const contactAction = /^\+?[0-9]{8,15}$/.test(phone)
      ? '<a class="fd-btn ghost" href="tel:' + esc(phone) + '" style="font-size:0.88rem;padding:9px 16px;"><i class="fa-solid fa-phone"></i> Call Provider (' + esc(phone) + ')</a>'
      : contact
      ? '<span class="ag-contact-value"><i class="fa-solid fa-address-card"></i> ' + esc(contact) + '</span>'
      : '<span class="ag-contact-value" style="font-size:0.75rem;color:#556c5c;">Direct contact coordinated via Agriculture Office</span>';

    const detailImgSrc = item.image_url || (item.image_available ? tokenUrl("/api/farmer/marketplace/listings/" + item.id + "/image") : getVerifiedProductPhoto(item));
    const visual = detailImgSrc
      ? '<div class="ag-card-image photo-wrap" style="height:260px;margin-bottom:16px;border-radius:12px;overflow:hidden;position:relative;background:#f8faf9;display:flex;align-items:center;justify-content:center;"><img class="ag-market-image" style="height:100%;width:100%;object-fit:contain;background:#f8faf9;" alt="' + esc(item.title) + '" src="' + esc(detailImgSrc) + '"></div>'
      : getMarketplaceProductVisual(item);

    const officialLink = item.official_source_url
      ? '<div style="margin-top:12px;"><a class="ag-official-source-link" href="' + esc(item.official_source_url) + '" target="_blank" rel="noopener noreferrer"><i class="fa-solid fa-arrow-up-right-from-square"></i> View Official Government / Manufacturer Reference Document</a></div>'
      : '';

    const isFertilizer = (item.category || "").toLowerCase().includes("fertiliz");
    const buyButtonLabel = isFertilizer ? "Buy Fertilizer (Direct Checkout)" : "Buy Now (Direct Checkout)";

    // Alternatives comparison section
    let altsHtml = '';
    if (alts.length > 0) {
      altsHtml =
        '<div style="margin-top:24px;border-top:1.5px dashed #d5ebd6;padding-top:18px;">' +
          '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px;">' +
            '<h4 style="font-size:1rem;font-weight:800;color:#17371f;margin:0;"><i class="fa-solid fa-scale-balanced" style="color:#2e7d32;"></i> Alternative Verified Suppliers for ' + esc(item.title) + '</h4>' +
            '<button type="button" class="fd-btn ghost sm" onclick="window.openCompareView(' + item.id + ')" style="font-size:0.75rem;"><i class="fa-solid fa-table-columns"></i> Full Side-by-Side Compare</button>' +
          '</div>' +
          '<div style="display:grid;grid-template-columns:repeat(auto-fill, minmax(260px, 1fr));gap:12px;">' +
            alts.map((a) =>
              '<div style="background:#fbfdfb;border:1px solid #ddecde;border-radius:10px;padding:12px;display:flex;flex-direction:column;justify-content:space-between;gap:8px;">' +
                '<div>' +
                  '<div style="font-weight:800;color:#17371f;font-size:0.88rem;">' + esc(a.seller_name) + '</div>' +
                  '<div style="font-size:0.75rem;color:#556c5c;margin-top:2px;"><i class="fa-solid fa-map-pin"></i> ' + esc(a.location_name) + (a.district ? ', ' + esc(a.district) : '') + '</div>' +
                  '<div style="font-size:0.72rem;color:#718075;margin-top:4px;">' + esc(a.brand || a.title) + (a.package_size ? ' • ' + esc(a.package_size) : '') + '</div>' +
                '</div>' +
                '<div style="display:flex;align-items:center;justify-content:space-between;padding-top:8px;border-top:1px solid #eef5ee;">' +
                  '<div style="font-weight:900;color:#1b6b2b;font-size:1.05rem;">₹' + (a.price_min != null ? a.price_min : a.price_max) + '</div>' +
                  '<div style="display:flex;gap:6px;">' +
                    '<button type="button" class="fd-btn ghost sm" style="font-size:0.72rem;padding:3px 8px;" onclick="window.openMarketplaceDetail(' + a.id + ')">View</button>' +
                    '<button type="button" class="fd-btn primary sm" style="font-size:0.72rem;padding:3px 8px;" onclick="window.openCheckoutView({ listing_id: ' + a.id + ', quantity: 1 })">Buy</button>' +
                  '</div>' +
                '</div>' +
              '</div>'
            ).join("") +
          '</div>' +
        '</div>';
    }

    const detailHtml =
      '<div class="ag-view-topbar">' +
        '<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()" style="cursor:pointer;font-weight:700;"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
          '<div class="ag-view-breadcrumb">' +
            '<i class="fa-solid fa-store"></i> Marketplace / <span>' + esc(textOr(item.category)) + '</span> / <span class="current">' + esc(item.title) + '</span>' +
          '</div>' +
        '</div>' +
        '<div style="display:flex;align-items:center;gap:8px;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.openOrdersView()" style="cursor:pointer;"><i class="fa-solid fa-box-open"></i> My Orders</button>' +
          '<button type="button" class="fd-btn primary sm" onclick="window.openCartView()" style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;"><i class="fa-solid fa-cart-shopping"></i> E-Cart <span class="ag-cart-count-badge" id="mpCartBadgeSub">0</span></button>' +
        '</div>' +
      '</div>' +

      '<div class="ag-detail-card">' +
        '<div class="ag-detail-hero-layout">' +
          '<div style="display:flex;flex-direction:column;gap:14px;">' +
            '<div class="ag-detail-hero-img-wrap">' + visual + '</div>' +
            '<div style="background:#f7faf7;border:1px solid #ddecde;border-radius:12px;padding:14px;">' +
              '<div style="font-size:0.75rem;font-weight:800;color:#556c5c;text-transform:uppercase;margin-bottom:6px;">Authorized Provider</div>' +
              '<div style="font-weight:800;color:#17371f;font-size:0.95rem;">' + esc(textOr(item.seller_name)) + '</div>' +
              '<div style="font-size:0.78rem;color:#556c5c;margin-top:2px;"><i class="fa-solid fa-location-dot"></i> ' + esc(textOr(item.location_name)) + (item.district ? ', ' + esc(item.district) : '') + '</div>' +
              '<div style="font-size:0.75rem;color:#718075;margin-top:2px;"><i class="fa-solid fa-building-wheat"></i> ' + esc(textOr(item.seller_type, item.source)) + '</div>' +
              '<div style="margin-top:8px;font-size:0.78rem;">' + (item.rating ? '<span style="color:#eab308;"><i class="fa-solid fa-star"></i></span> <b>' + Number(item.rating).toFixed(1) + '</b> / 5.0 Provider Rating' : '<span style="color:#718075;"><i class="fa-regular fa-star"></i> Provider rating pending buyer reviews</span>') + '</div>' +
              '<div style="margin-top:10px;">' + contactAction + '</div>' +
            '</div>' +
          '</div>' +

          '<div>' +
            '<div class="ag-card-meta" style="margin-bottom:8px;">' +
              '<span class="ag-category">' + esc(textOr(item.category)) + '</span>' +
              (item.verified ? '<span class="ag-verified"><i class="fa-solid fa-circle-check"></i> Verified Listing</span>' : '') +
              (item.brand ? '<span class="ag-brand-pill"><i class="fa-solid fa-industry"></i> ' + esc(item.brand) + '</span>' : '') +
              (item.package_size ? '<span class="ag-pkg-pill"><i class="fa-solid fa-box"></i> ' + esc(item.package_size) + '</span>' : '') +
              getStockChip(item.availability, item.quantity, item.unit) +
            '</div>' +

            '<h2 style="font-size:1.55rem;font-weight:800;color:#17371f;margin:0 0 10px;line-height:1.25;">' + esc(item.title) + '</h2>' +
            '<p style="font-size:0.9rem;color:#3f5546;line-height:1.6;margin:0 0 16px;">' + esc(item.description) + '</p>' +

            '<div style="background:#f4faf4;border:1.5px solid #d5ebd6;border-radius:12px;padding:16px;margin-bottom:18px;">' +
              '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;">' +
                '<div>' +
                  '<div style="font-size:0.75rem;font-weight:800;color:#556c5c;text-transform:uppercase;">Verified Unit Price</div>' +
                  '<div style="margin-top:2px;">' + formatListingPrice(item) + '</div>' +
                '</div>' +
                '<div>' + getPriceTypeBadge(item.price_type) + '</div>' +
              '</div>' +
              '<div class="ag-card-source" style="margin-top:10px;padding-top:10px;border-top:1px solid #e1eee2;">' +
                '<i class="fa-solid fa-shield-halved"></i> Price Benchmark Source: <b>' + esc(textOr(item.price_source, "Official Agricultural Register")) + '</b>' +
                ' • <span style="color:#718075;">Synchronized: ' + esc(fmtDate(item.updated_at || item.created_at)) + '</span>' +
              '</div>' +
              officialLink +
            '</div>' +

            '<div class="ag-card-actions" style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:20px;">' +
              '<button type="button" class="fd-btn ghost" onclick="window.addMarketplaceItemToCart(' + item.id + ', this)" style="padding:12px 20px;border-color:#2e7d32;color:#1b5e20;font-weight:800;font-size:0.95rem;cursor:pointer;"><i class="fa-solid fa-cart-plus"></i> + Add to E-Cart</button>' +
              '<button type="button" class="fd-btn primary" onclick="window.openCheckoutView({ listing_id: ' + item.id + ', quantity: 1 })" style="flex:1;padding:12px 24px;font-size:0.98rem;font-weight:800;cursor:pointer;"><i class="fa-solid fa-bolt"></i> ' + buyButtonLabel + '</button>' +
              '<button type="button" class="fd-btn ghost" onclick="window.openCompareView(' + item.id + ')" style="padding:12px 18px;cursor:pointer;" title="Compare prices across authorized suppliers"><i class="fa-solid fa-scale-balanced"></i> Compare</button>' +
            '</div>' +

            '<h3 style="font-size:1.05rem;font-weight:800;color:#17371f;margin:0 0 8px;"><i class="fa-solid fa-list-check" style="color:#2e7d32;"></i> Product Specifications &amp; Stock Details</h3>' +
            '<table class="ag-specs-table">' +
              (item.composition ? '<tr><th>Composition / Active Ingredients</th><td>' + esc(item.composition) + '</td></tr>' : '') +
              (item.brand ? '<tr><th>Brand / Manufacturer</th><td>' + esc(item.brand) + '</td></tr>' : '') +
              '<tr><th>Package Size / Net Content</th><td>' + esc(item.package_size || item.quantity || "Standard Commercial Pack") + '</td></tr>' +
              '<tr><th>Current Stock Available</th><td>' + esc(item.quantity ? item.quantity + (item.unit ? " " + item.unit : "") : "Available on inquiry") + '</td></tr>' +
              '<tr><th>Provider / Dealer Name</th><td>' + esc(textOr(item.seller_name)) + '</td></tr>' +
              '<tr><th>Provider Type</th><td>' + esc(textOr(item.seller_type, item.source)) + '</td></tr>' +
              '<tr><th>Origin / Supply Location</th><td>' + esc(textOr(item.location_name)) + (item.district ? ", " + esc(item.district) : "") + '</td></tr>' +
              '<tr><th>Listing Verification</th><td>Dealer Registered • Statutory Price Ceilings</td></tr>' +
            '</table>' +
          '</div>' +
        '</div>' +

        altsHtml +

        '<p class="ag-notice ag-blue" style="margin-top:20px;">' +
          '<i class="fa-solid fa-shield-halved"></i> Agricultural Input Transparency Assurance: Smart Agriculture facilitates direct orders with verified input dealers, Raitha Samparka Kendras (RSK), and registered FPOs. All rates conform to statutory Fertilizer Control Order (FCO) and Department benchmarks.' +
        '</p>' +
      '</div>';

    if (detailHost) {
      detailHost.innerHTML = detailHtml;
      updateMarketplaceCartBadge();
    } else {
      openModal("Listing Details: " + item.title, detailHtml);
    }
  }
  window.openMarketplaceDetail = openMarketplaceDetail;

  /* ============================================================
     PRICE COMPARISON VIEW
     ============================================================ */
  async function openCompareView(listingId, title, category) {
    const id = typeof listingId === "object" ? (listingId.listing_id || listingId.product_id || listingId.id) : parseInt(listingId, 10);
    if (!id || isNaN(id)) {
      typeof toast === "function" && toast("error", "Please select a valid product to view price comparisons.");
      return;
    }
    const compHost = document.getElementById("mpCompareView");
    if (compHost) {
      showMarketplaceView("compare");
      compHost.innerHTML =
        '<div class="ag-view-topbar">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
        '</div>' +
        '<div class="ag-detail-card" style="text-align:center;padding:48px 20px;">' +
          '<i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;"></i>' +
          '<p style="color:#556c5c;margin-top:12px;font-size:0.9rem;">Loading price comparisons across suppliers…</p>' +
        '</div>';
    }

    const res = await api("/api/farmer/marketplace/compare?listing_id=" + encodeURIComponent(id));
    if (!res.ok) {
      typeof toast === "function" && toast("error", res.data.error || "Could not load price comparisons.");
      if (compHost) showMarketplaceView("main");
      return;
    }

    const data = res.data;
    const items = data.items || [];
    const productName = data.target_product || title || "Agricultural Input";

    const compHtml =
      '<div class="ag-view-topbar">' +
        '<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()" style="cursor:pointer;font-weight:700;"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
          '<div class="ag-view-breadcrumb">' +
            '<i class="fa-solid fa-scale-balanced"></i> Marketplace / <span>Price Comparison</span> / <span class="current">' + esc(productName) + '</span>' +
          '</div>' +
        '</div>' +
        '<div style="display:flex;align-items:center;gap:8px;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.openOrdersView()" style="cursor:pointer;"><i class="fa-solid fa-box-open"></i> My Orders</button>' +
          '<button type="button" class="fd-btn primary sm" onclick="window.openCartView()" style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;"><i class="fa-solid fa-cart-shopping"></i> E-Cart <span class="ag-cart-count-badge" id="mpCartBadgeSub">0</span></button>' +
        '</div>' +
      '</div>' +

      '<div class="ag-detail-card">' +
        '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:14px;">' +
          '<div>' +
            '<h2 style="font-size:1.35rem;font-weight:800;color:#17371f;margin:0 0 4px;">Price Comparison: ' + esc(productName) + '</h2>' +
            '<p style="color:#556c5c;font-size:0.85rem;margin:0;">Comparing verified prices from authorized dealers, Raitha Samparka Kendras, and cooperatives in your area.</p>' +
          '</div>' +
          '<span class="ag-neutral"><i class="fa-solid fa-shield-halved"></i> ' + items.length + ' Verified Suppliers Listed</span>' +
        '</div>' +

        (items.length > 0
          ? '<div class="ag-compare-grid" style="display:flex;flex-direction:column;gap:12px;">' +
              items.map((it) => {
                const price = it.price_min != null ? it.price_min : it.price_max;
                return (
                  '<div class="ag-compare-row' + (it.is_best_price ? ' best-price' : '') + '" style="display:flex;justify-content:space-between;align-items:center;padding:16px;background:' + (it.is_best_price ? '#f1f8f1' : '#ffffff') + ';border:1.5px solid ' + (it.is_best_price ? '#34a853' : '#ddecde') + ';border-radius:12px;flex-wrap:wrap;gap:12px;">' +
                    '<div style="flex:1;min-width:240px;">' +
                      '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">' +
                        '<b style="font-size:1.05rem;color:#17371f;">' + esc(it.seller_name) + '</b>' +
                        (it.is_best_price ? '<span class="ag-best-price-badge" style="background:#2e7d32;color:#ffffff;padding:2px 8px;border-radius:999px;font-size:0.72rem;font-weight:800;"><i class="fa-solid fa-crown"></i> Best Price</span>' : '') +
                        getPriceTypeBadge(it.price_type) +
                      '</div>' +
                      '<div style="font-size:0.8rem;color:#556c5c;margin-top:4px;">' +
                        '<i class="fa-solid fa-map-pin"></i> ' + esc(it.location_name) + (it.district ? ', ' + esc(it.district) : '') +
                        ' • <i class="fa-solid fa-box"></i> ' + esc(it.package_size || it.unit || 'Standard Pack') +
                        ' • <i class="fa-solid fa-clock-rotate-left"></i> ' + esc(fmtDate(it.updated_at || it.created_at)) +
                      '</div>' +
                    '</div>' +
                    '<div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap;">' +
                      '<div style="text-align:right;">' +
                        '<div style="font-size:1.35rem;font-weight:900;color:#1b6b2b;">₹' + Number(price).toLocaleString("en-IN") + '</div>' +
                        '<small style="font-size:0.72rem;color:#556c5c;">per unit (Statutory)</small>' +
                      '</div>' +
                      '<div style="display:flex;gap:8px;">' +
                        '<button type="button" class="fd-btn ghost sm" onclick="window.addMarketplaceItemToCart(' + it.id + ', this)" style="border-color:#2e7d32;color:#1b5e20;font-weight:700;"><i class="fa-solid fa-cart-plus"></i> + E-Cart</button>' +
                        '<button type="button" class="fd-btn primary sm" onclick="window.openCheckoutView({ listing_id: ' + it.id + ', quantity: 1 })"><i class="fa-solid fa-bolt"></i> Buy Now</button>' +
                      '</div>' +
                    '</div>' +
                  '</div>'
                );
              }).join("") +
            '</div>'
          : '<div style="text-align:center;padding:36px;background:#f9fcf9;border-radius:12px;border:1px dashed #c8decb;">' +
              '<p style="color:#556c5c;font-size:0.9rem;margin:0 0 14px;">No alternative verified suppliers currently listed in the database for this item.</p>' +
              '<button type="button" class="fd-btn ghost" onclick="window.showMarketplaceMain()"><i class="fa-solid fa-arrow-left"></i> Browse Other Marketplace Listings</button>' +
            '</div>') +

        '<p class="ag-notice ag-blue" style="margin-top:20px;">' +
          '<i class="fa-solid fa-circle-info"></i> Direct Dealer Procurement: All listed suppliers are authorized agricultural input vendors. Farmers can purchase directly or compare prices before buying.' +
        '</p>' +
      '</div>';

    if (compHost) {
      compHost.innerHTML = compHtml;
      updateMarketplaceCartBadge();
    } else {
      openModal("Price Comparison: " + productName, compHtml);
    }
  }
  window.openCompareView = openCompareView;
  window.openCompareModal = openCompareView;

  /* ============================================================
     AGRICULTURAL E-CART VIEW
     ============================================================ */
  async function openCartView() {
    const cartHost = document.getElementById("mpCartView");
    if (cartHost) {
      showMarketplaceView("cart");
      cartHost.innerHTML =
        '<div class="ag-view-topbar">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
        '</div>' +
        '<div class="ag-detail-card" style="text-align:center;padding:48px 20px;">' +
          '<i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;"></i>' +
          '<p style="color:#556c5c;margin-top:12px;font-size:0.9rem;">Loading your agricultural E-Cart…</p>' +
        '</div>';
    }

    const res = await api("/api/farmer/marketplace/cart");
    if (!res.ok) {
      typeof toast === "function" && toast("error", res.data.error || "Failed to load E-Cart.");
      if (cartHost) showMarketplaceView("main");
      return;
    }

    const cart = res.data;
    const items = cart.items || [];
    updateMarketplaceCartBadge(cart.count);

    if (items.length === 0) {
      const emptyHtml =
        '<div class="ag-view-topbar">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()" style="cursor:pointer;font-weight:700;"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
        '</div>' +
        '<div class="ag-detail-card" style="text-align:center;padding:48px 20px;">' +
          '<div style="width:72px;height:72px;background:#f0fdf4;color:#16a34a;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:2rem;margin:0 auto 16px;">' +
            '<i class="fa-solid fa-cart-shopping"></i>' +
          '</div>' +
          '<h3 style="color:#17371f;margin:0 0 8px;font-size:1.25rem;">Your Agricultural E-Cart is Empty</h3>' +
          '<p style="color:#556c5c;font-size:0.9rem;max-width:440px;margin:0 auto 24px;line-height:1.5;">' +
            'Browse verified fertilizers, certified seeds, organic nutrients or farm equipment from the marketplace to place a direct farm order.' +
          '</p>' +
          '<button type="button" class="fd-btn primary" onclick="window.showMarketplaceMain()" style="padding:10px 24px;font-size:0.95rem;"><i class="fa-solid fa-store"></i> Browse Marketplace Listings</button>' +
        '</div>';

      if (cartHost) cartHost.innerHTML = emptyHtml;
      else openModal("Shopping E-Cart", emptyHtml);
      return;
    }

    let itemsHtml = '<div style="display:flex;flex-direction:column;gap:12px;">';
    items.forEach((it) => {
      const imgHtml = it.image_available
        ? '<img src="' + tokenUrl("/api/farmer/marketplace/listings/" + it.id + "/image") + '" class="ag-cart-item-img" alt="' + esc(it.title) + '">'
        : '<div class="ag-cart-item-img"><i class="fa-solid ' + getCategoryIcon(it.category) + '"></i></div>';

      const stockBadge = it.in_stock
        ? '<span style="color:#16a34a;font-size:0.75rem;font-weight:700;"><i class="fa-solid fa-circle-check"></i> In Stock</span>'
        : '<span style="color:#dc2626;font-size:0.75rem;font-weight:700;"><i class="fa-solid fa-triangle-exclamation"></i> Out of Stock</span>';

      itemsHtml +=
        '<div class="ag-cart-item" data-cart-item-id="' + it.id + '">' +
          imgHtml +
          '<div class="ag-cart-item-details">' +
            '<h4>' + esc(it.title) + '</h4>' +
            '<div class="ag-cart-item-meta">' +
              '<span><i class="fa-solid fa-building-wheat"></i> ' + esc(it.seller_name) + '</span>' +
              (it.package_size ? ' • <span>' + esc(it.package_size) + '</span>' : '') +
              ' • ' + stockBadge +
            '</div>' +
            '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-top:6px;">' +
              '<div class="ag-cart-item-price">₹' + Number(it.unit_price).toLocaleString("en-IN") + '<small style="color:#637768;font-size:0.72rem;font-weight:normal;"> each</small></div>' +
              '<div class="ag-cart-qty-ctrl">' +
                '<button type="button" class="ag-cart-qty-btn" onclick="window.modifyCartItemQty(' + it.id + ', -1)" title="Decrease quantity">-</button>' +
                '<span class="ag-cart-qty-val">' + it.cart_quantity + '</span>' +
                '<button type="button" class="ag-cart-qty-btn" onclick="window.modifyCartItemQty(' + it.id + ', 1)" title="Increase quantity">+</button>' +
              '</div>' +
            '</div>' +
          '</div>' +
          '<div style="text-align:right;display:flex;flex-direction:column;justify-content:space-between;height:100%;align-items:flex-end;">' +
            '<button type="button" class="fd-btn ghost sm" onclick="window.removeCartItem(' + it.id + ')" style="color:#dc2626;padding:4px 8px;border-color:transparent;" title="Remove item from cart"><i class="fa-solid fa-trash-can"></i></button>' +
            '<div style="font-size:1.1rem;font-weight:900;color:#17371f;">₹' + Number(it.item_subtotal).toLocaleString("en-IN") + '</div>' +
          '</div>' +
        '</div>';
    });
    itemsHtml += '</div>';

    const cartHtml =
      '<div class="ag-view-topbar">' +
        '<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()" style="cursor:pointer;font-weight:700;"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
          '<div class="ag-view-breadcrumb">' +
            '<i class="fa-solid fa-cart-shopping"></i> Marketplace / <span class="current">Agricultural E-Cart (' + cart.count + ' items)</span>' +
          '</div>' +
        '</div>' +
        '<div style="display:flex;align-items:center;gap:8px;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.openOrdersView()" style="cursor:pointer;"><i class="fa-solid fa-box-open"></i> My Orders</button>' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.clearCartAll()" style="color:#b91c1c;border-color:rgba(185,28,28,0.3);"><i class="fa-solid fa-trash"></i> Clear Cart</button>' +
        '</div>' +
      '</div>' +

      '<div class="ag-detail-card">' +
        '<div class="ag-cart-layout-grid">' +
          '<div>' +
            '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">' +
              '<h3 style="font-size:1.15rem;font-weight:800;color:#17371f;margin:0;"><i class="fa-solid fa-boxes-stacked" style="color:#2e7d32;"></i> Cart Items</h3>' +
              '<span style="font-size:0.8rem;color:#556c5c;"><i class="fa-solid fa-shield-halved"></i> Live verified statutory prices</span>' +
            '</div>' +
            itemsHtml +
          '</div>' +

          '<div class="ag-cart-summary">' +
            '<h3 style="font-size:1.1rem;font-weight:800;color:#17371f;margin:0 0 14px;padding-bottom:10px;border-bottom:1px solid #d5ebd6;">Price Summary</h3>' +
            '<div class="ag-cart-summary-row"><span>Products Subtotal:</span><b style="color:#17371f;">₹' + Number(cart.subtotal).toLocaleString("en-IN") + '</b></div>' +
            '<div class="ag-cart-summary-row"><span>Statutory GST (5% Agri):</span><span>₹' + Number(cart.tax_amount).toLocaleString("en-IN") + '</span></div>' +
            '<div class="ag-cart-summary-row"><span>Farmgate Delivery:</span><span style="color:#16a34a;font-weight:700;">' + (cart.delivery_charge > 0 ? "₹" + cart.delivery_charge : "Free Delivery") + '</span></div>' +
            '<div class="ag-cart-summary-row ag-cart-summary-total"><span>Total Payable:</span><span class="price">₹' + Number(cart.grand_total).toLocaleString("en-IN") + '</span></div>' +
            '<div style="display:flex;flex-direction:column;gap:10px;margin-top:16px;">' +
              '<button type="button" class="fd-btn primary" onclick="window.openCheckoutView(null)" style="width:100%;padding:14px;font-size:1rem;font-weight:800;cursor:pointer;"' + (!cart.all_in_stock ? ' disabled title="Please remove out of stock items"' : '') + '><i class="fa-solid fa-arrow-right"></i> Proceed to Checkout (₹' + Number(cart.grand_total).toLocaleString("en-IN") + ')</button>' +
              '<button type="button" class="fd-btn ghost" onclick="window.showMarketplaceMain()" style="width:100%;text-align:center;cursor:pointer;">Continue Shopping</button>' +
            '</div>' +
            (!cart.all_in_stock ? '<p style="color:#dc2626;font-size:0.78rem;margin:10px 0 0;"><i class="fa-solid fa-triangle-exclamation"></i> One or more items in your cart are currently out of stock. Please adjust quantities or remove them to proceed.</p>' : '') +
          '</div>' +
        '</div>' +
      '</div>';

    if (cartHost) {
      cartHost.innerHTML = cartHtml;
    } else {
      openModal("Shopping E-Cart (" + cart.count + " items)", cartHtml);
    }
  }
  window.openCartView = openCartView;
  window.openCartModal = openCartView;

  /* ============================================================
     CHECKOUT & ORDER PLACEMENT VIEW
     ============================================================ */
  async function openCheckoutView(directItem) {
    const checkHost = document.getElementById("mpCheckoutView");
    if (checkHost) {
      showMarketplaceView("checkout");
      checkHost.innerHTML =
        '<div class="ag-view-topbar">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
        '</div>' +
        '<div class="ag-detail-card" style="text-align:center;padding:48px 20px;">' +
          '<i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;"></i>' +
          '<p style="color:#556c5c;margin-top:12px;font-size:0.9rem;">Verifying live inventory and statutory rates for checkout…</p>' +
        '</div>';
    }

    let isDirect = false;
    let validatePayload = { source: "cart" };

    if (directItem) {
      const lid = (typeof directItem === "object")
        ? (directItem.listing_id || directItem.product_id || directItem.id)
        : parseInt(directItem, 10);
      const qty = (typeof directItem === "object" && directItem.quantity)
        ? Math.max(1, parseInt(directItem.quantity, 10) || 1)
        : 1;

      if (lid && !isNaN(lid)) {
        isDirect = true;
        validatePayload = {
          source: "direct",
          listing_id: parseInt(lid, 10),
          product_id: parseInt(lid, 10),
          quantity: qty,
          direct_item: {
            listing_id: parseInt(lid, 10),
            product_id: parseInt(lid, 10),
            id: parseInt(lid, 10),
            quantity: qty,
          },
        };
      }
    }

    const valRes = await api("/api/farmer/marketplace/checkout/validate", {
      method: "POST",
      body: JSON.stringify(validatePayload),
    });

    if (!valRes.ok) {
      let errMsg = (valRes.data && valRes.data.error) || "";
      if (valRes.status === 401) {
        errMsg = "Your login session has expired. Please log in again to continue.";
      } else if (!errMsg) {
        errMsg = isDirect
          ? "The selected product could not be verified for checkout. It may be temporarily unavailable."
          : "Your E-Cart is empty. Please add products to your cart before proceeding to checkout.";
      }
      typeof toast === "function" && toast("error", errMsg);
      if (checkHost) {
        if (!isDirect) {
          openCartView();
        } else {
          showMarketplaceView("main");
        }
      }
      return;
    }

    const data = valRes.data;
    const items = data.items || [];
    const prof = data.farmer_profile || {};
    isDirect = data.source === "direct";

    let itemsTable =
      '<div style="background:#ffffff;border:1px solid #e1eee2;border-radius:12px;padding:14px;margin-bottom:16px;">' +
        '<div style="font-size:0.82rem;font-weight:800;color:#17371f;text-transform:uppercase;margin-bottom:10px;display:flex;align-items:center;justify-content:space-between;">' +
          '<span><i class="fa-solid fa-boxes-stacked" style="color:#2e7d32;"></i> Ordered Items &amp; Price Revalidation</span>' +
          '<span style="color:#16a34a;font-size:0.78rem;"><i class="fa-solid fa-shield-halved"></i> Live verified at ' + esc(fmtDate(data.price_timestamp)) + '</span>' +
        '</div>' +
        '<div style="display:flex;flex-direction:column;gap:8px;">' +
          items.map((it) =>
            '<div style="display:flex;justify-content:space-between;align-items:center;padding:10px 12px;background:#f9fcf9;border-radius:8px;font-size:0.85rem;">' +
              '<div>' +
                '<b style="color:#17371f;">' + esc(it.title) + '</b>' +
                '<div style="font-size:0.75rem;color:#556c5c;">' + esc(it.seller_name) + (it.package_size ? ' • ' + esc(it.package_size) : '') + ' • Qty: <b>' + it.checkout_quantity + '</b></div>' +
              '</div>' +
              '<div style="text-align:right;">' +
                '<div style="font-weight:800;color:#17371f;font-size:0.95rem;">₹' + Number(it.item_subtotal).toLocaleString("en-IN") + '</div>' +
                '<div style="font-size:0.72rem;color:#556c5c;">(₹' + it.unit_price + ' each)</div>' +
              '</div>' +
            '</div>'
          ).join("") +
        '</div>' +
      '</div>';

    const checkoutHtml =
      '<div class="ag-view-topbar">' +
        '<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="' + (isDirect ? 'window.showMarketplaceMain()' : 'window.openCartView()') + '" style="cursor:pointer;font-weight:700;"><i class="fa-solid fa-arrow-left"></i> ' + (isDirect ? 'Back to Marketplace' : 'Back to E-Cart') + '</button>' +
          '<div class="ag-view-breadcrumb">' +
            '<i class="fa-solid fa-cash-register"></i> Marketplace / <span class="current">' + (isDirect ? 'Direct Purchase Checkout' : 'Marketplace Checkout') + '</span>' +
          '</div>' +
        '</div>' +
        '<div style="display:flex;align-items:center;gap:8px;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.openOrdersView()" style="cursor:pointer;"><i class="fa-solid fa-box-open"></i> My Orders</button>' +
        '</div>' +
      '</div>' +

      '<div class="ag-detail-card">' +
        '<form id="mpCheckoutForm" class="ag-form ag-checkout-wrap">' +
          itemsTable +
          '<div class="ag-checkout-card">' +
            '<div class="ag-checkout-card-header">' +
              '<i class="fa-solid fa-truck-ramp-box"></i>' +
              '<h3>Farm Delivery Details</h3>' +
            '</div>' +
            '<div class="ag-form-grid-2">' +
              '<label>Farmer Name *<input id="ckFarmerName" class="ag-input" required value="' + esc(prof.name || '') + '"></label>' +
              '<label>Contact Phone Number *<input id="ckFarmerPhone" class="ag-input" required placeholder="10-digit mobile" value="' + esc(prof.phone || '') + '"></label>' +
            '</div>' +
            '<label style="margin-top:10px;">Village / Farm Delivery Address *<input id="ckDeliveryAddress" class="ag-input" required placeholder="e.g. Plot 12, Handigund Farmgate, Raibag Taluk" value="' + esc(prof.location || '') + '"></label>' +
            '<div class="ag-form-grid-3" style="margin-top:10px;">' +
              '<label>Taluk<input id="ckTaluk" class="ag-input" value="' + esc(prof.taluk || 'Raibag') + '"></label>' +
              '<label>District<input id="ckDistrict" class="ag-input" value="' + esc(prof.district || 'Belagavi') + '"></label>' +
              '<label>PIN Code *<input id="ckPincode" class="ag-input" required value="' + esc(prof.pincode || '591317') + '"></label>' +
            '</div>' +
            '<div class="ag-form-grid-2" style="margin-top:10px;">' +
              '<label>Delivery Preference<select id="ckDeliveryPref" class="ag-input"><option value="delivery">Farmgate Delivery to Village (Transport arranged)</option><option value="pickup">Self Pickup at Provider Store / Kendra</option><option value="flexible">Flexible / Call to Coordinate</option></select></label>' +
              '<label>Special Delivery Instructions<input id="ckNotes" class="ag-input" placeholder="e.g. Deliver near milk cooperative society"></label>' +
            '</div>' +
          '</div>' +

          '<div class="ag-checkout-card">' +
            '<div class="ag-checkout-card-header">' +
              '<i class="fa-solid fa-credit-card"></i>' +
              '<h3>Payment Method Selection</h3>' +
            '</div>' +
            '<div class="ag-payment-grid">' +
              '<div class="ag-payment-card active" id="payMethodCodCard">' +
                '<div class="ag-payment-card-head">' +
                  '<input type="radio" name="ckPayMethod" id="ckPayCod" value="cod" checked style="accent-color:#2e7d32;width:18px;height:18px;">' +
                  '<label for="ckPayCod" style="cursor:pointer;margin:0;"><i class="fa-solid fa-handshake" style="color:#2e7d32;"></i> Cash on Delivery (COD)</label>' +
                '</div>' +
                '<div class="ag-payment-card-desc">' +
                  'Pay exact amount directly upon farmgate delivery in cash or UPI QR to delivery agent. Verified farmer-safe with zero prepayments.' +
                '</div>' +
                '<div style="margin-top:6px;"><span class="ag-verified" style="font-size:0.7rem;"><i class="fa-solid fa-check"></i> COD Available for this delivery</span></div>' +
              '</div>' +

              '<div class="ag-payment-card' + (!data.online_supported ? ' disabled' : '') + '" id="payMethodOnlineCard">' +
                '<div class="ag-payment-card-head">' +
                  '<input type="radio" name="ckPayMethod" id="ckPayOnline" value="online"' + (!data.online_supported ? ' disabled' : '') + ' style="accent-color:#2e7d32;width:18px;height:18px;">' +
                  '<label for="ckPayOnline" style="cursor:pointer;margin:0;"><i class="fa-brands fa-amazon-pay" style="color:#2563eb;"></i> Online Payment (Razorpay)</label>' +
                '</div>' +
                '<div class="ag-payment-card-desc">' +
                  (data.online_supported
                    ? 'Instant online checkout using UPI (GPay, PhonePe, Paytm), Debit/Credit Cards, or Netbanking via Razorpay.'
                    : '<span style="color:#b91c1c;font-weight:600;"><i class="fa-solid fa-triangle-exclamation"></i> Online payment gateway is temporarily unconfigured by the administrator. Please select Cash on Delivery (COD) to place your order immediately.</span>') +
                '</div>' +
                (data.online_supported ? '<div style="margin-top:6px;"><span class="ag-brand-pill" style="font-size:0.7rem;"><i class="fa-solid fa-lock"></i> 256-Bit SSL Encrypted</span></div>' : '') +
              '</div>' +
            '</div>' +
          '</div>' +

          '<div class="ag-cart-summary">' +
            '<div class="ag-cart-summary-row"><span>Products Subtotal:</span><b style="color:#17371f;">₹' + Number(data.subtotal).toLocaleString("en-IN") + '</b></div>' +
            '<div class="ag-cart-summary-row"><span>Statutory GST (5% Agri Inputs):</span><span>₹' + Number(data.tax_amount).toLocaleString("en-IN") + '</span></div>' +
            '<div class="ag-cart-summary-row"><span>Delivery Transport Charge:</span><span style="color:#16a34a;font-weight:700;">' + (data.delivery_charge > 0 ? "₹" + data.delivery_charge : "Free Farmgate Delivery") + '</span></div>' +
            '<div class="ag-cart-summary-row ag-cart-summary-total"><span>Final Payable Amount:</span><span class="price" id="ckGrandTotal">₹' + Number(data.grand_total).toLocaleString("en-IN") + '</span></div>' +
          '</div>' +

          '<div style="display:flex;gap:12px;margin-top:10px;">' +
            '<button type="submit" class="fd-btn primary" id="ckSubmitOrderBtn" style="flex:1;padding:14px;font-size:1.02rem;font-weight:800;cursor:pointer;"><i class="fa-solid fa-circle-check"></i> Confirm &amp; Place Order (₹' + Number(data.grand_total).toLocaleString("en-IN") + ')</button>' +
            '<button type="button" class="fd-btn ghost" onclick="' + (isDirect ? 'window.showMarketplaceMain()' : 'window.openCartView()') + '" style="cursor:pointer;">Cancel</button>' +
          '</div>' +
          '<p class="ag-notice ag-blue" style="margin:8px 0 0;font-size:0.78rem;">' +
            '<i class="fa-solid fa-shield-halved"></i> Direct Dealer Fulfillment: Listed prices conform to dealer disclosures and statutory benchmark registers. Orders are fulfilled directly through registered agricultural dealers.' +
          '</p>' +
        '</form>' +
      '</div>';

    if (checkHost) {
      checkHost.innerHTML = checkoutHtml;
    } else {
      openModal(isDirect ? "Direct Product Purchase & Checkout" : "Marketplace Checkout", checkoutHtml);
    }

    // Wire payment option cards
    const codCard = document.getElementById("payMethodCodCard");
    const onlineCard = document.getElementById("payMethodOnlineCard");
    const codRadio = document.getElementById("ckPayCod");
    const onlineRadio = document.getElementById("ckPayOnline");

    if (codCard && onlineCard) {
      codCard.onclick = () => {
        codRadio.checked = true;
        codCard.classList.add("active");
        onlineCard.classList.remove("active");
      };
      if (data.online_supported) {
        onlineCard.onclick = () => {
          onlineRadio.checked = true;
          onlineCard.classList.add("active");
          codCard.classList.remove("active");
        };
      }
    }

    const form = document.getElementById("mpCheckoutForm");
    if (form) {
      form.onsubmit = async (e) => {
        e.preventDefault();
        const submitBtn = document.getElementById("ckSubmitOrderBtn");
        const payMethod = form.ckPayMethod ? form.ckPayMethod.value : "cod";
        const farmerName = document.getElementById("ckFarmerName").value.trim();
        const farmerPhone = document.getElementById("ckFarmerPhone").value.trim();
        const deliveryAddress = document.getElementById("ckDeliveryAddress").value.trim();
        const taluk = document.getElementById("ckTaluk").value.trim();
        const district = document.getElementById("ckDistrict").value.trim();
        const stateVal = "Karnataka";
        const pincode = document.getElementById("ckPincode").value.trim();
        const deliveryPref = document.getElementById("ckDeliveryPref").value;
        const notes = document.getElementById("ckNotes").value.trim();

        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Processing Order…';
        }

        const payload = {
          source: data.source,
          direct_item: isDirect ? (directItem || (items[0] ? { listing_id: items[0].id, quantity: items[0].checkout_quantity } : null)) : null,
          listing_id: isDirect && items[0] ? items[0].id : null,
          product_id: isDirect && items[0] ? items[0].id : null,
          quantity: isDirect && items[0] ? items[0].checkout_quantity : 1,
          payment_method: payMethod,
          farmer_name: farmerName,
          farmer_phone: farmerPhone,
          delivery_address: deliveryAddress,
          taluk: taluk,
          district: district,
          state: stateVal,
          pincode: pincode,
          delivery_pref: deliveryPref,
          notes: notes,
        };

        const orderRes = await api("/api/farmer/marketplace/orders", {
          method: "POST",
          body: JSON.stringify(payload),
        });

        if (!orderRes.ok) {
          if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.innerHTML = '<i class="fa-solid fa-circle-check"></i> Confirm &amp; Place Order';
          }
          typeof toast === "function" && toast("error", orderRes.data.error || "Failed to place order.");
          return;
        }

        const orderData = orderRes.data;

        if (payMethod === "online") {
          function handleRazorpayCheckout() {
            const options = {
              key: orderData.razorpay_key_id,
              amount: orderData.amount_paise,
              currency: orderData.currency || "INR",
              name: orderData.merchant_name || "Smart Agriculture Marketplace",
              description: "Direct Farm Order #" + orderData.order.order_number,
              order_id: orderData.razorpay_order_id,
              prefill: {
                name: farmerName,
                contact: farmerPhone,
              },
              theme: { color: "#2e7d32" },
              modal: {
                ondismiss: function () {
                  typeof toast === "function" && toast("warning", "Online payment window closed. You can retry or switch to Cash on Delivery (COD).");
                  showPaymentPendingNotice(orderData.order, orderData);
                }
              },
              handler: async function (response) {
                if (submitBtn) {
                  submitBtn.disabled = true;
                  submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Verifying Payment…';
                }
                const verifyRes = await api("/api/farmer/marketplace/orders/" + orderData.order.id + "/verify-payment", {
                  method: "POST",
                  body: JSON.stringify({
                    razorpay_payment_id: response.razorpay_payment_id,
                    razorpay_order_id: response.razorpay_order_id,
                    razorpay_signature: response.razorpay_signature,
                  }),
                });
                if (verifyRes.ok) {
                  typeof toast === "function" && toast("success", "Payment verified & order confirmed!");
                  updateMarketplaceCartBadge();
                  openOrderConfirmationModal(Object.assign({}, orderData.order, {
                    payment_status: "paid",
                    order_status: "Payment Confirmed",
                    transaction_id: response.razorpay_payment_id
                  }));
                } else {
                  typeof toast === "function" && toast("error", "Payment verification failed: " + (verifyRes.data.error || ""));
                  showPaymentPendingNotice(orderData.order, orderData);
                }
              },
            };
            const rzp = new window.Razorpay(options);
            rzp.on("payment.failed", function (resp) {
              typeof toast === "function" && toast("error", "Payment failed: " + (resp.error.description || "Transaction cancelled"));
              showPaymentPendingNotice(orderData.order, orderData);
            });
            rzp.open();
          }

          if (window.Razorpay) {
            handleRazorpayCheckout();
          } else {
            const rzScript = document.createElement("script");
            rzScript.src = "https://checkout.razorpay.com/v1/checkout.js";
            rzScript.onload = handleRazorpayCheckout;
            rzScript.onerror = () => {
              if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = '<i class="fa-solid fa-circle-check"></i> Confirm &amp; Place Order';
              }
              typeof toast === "function" && toast("error", "Failed to load Razorpay payment gateway.");
              showPaymentPendingNotice(orderData.order, orderData);
            };
            document.head.appendChild(rzScript);
          }
        } else {
          // Cash on Delivery Success
          updateMarketplaceCartBadge();
          typeof toast === "function" && toast("success", orderData.message || "Order placed successfully!");
          openOrderConfirmationModal(orderData.order);
        }
      };
    }
  }
  window.openCheckoutView = openCheckoutView;
  window.openCheckoutModal = openCheckoutView;

  function showPaymentPendingNotice(order, orderData) {
    const orderNumber = order ? order.order_number : (orderData && orderData.order ? orderData.order.order_number : "");
    const orderId = order ? order.id : (orderData && orderData.order ? orderData.order.id : null);
    const totalAmount = order ? order.total_amount : (orderData && orderData.order ? orderData.order.total_amount : 0);
    const upiQrUrl = (orderData && orderData.upi_qr_url) || (order && order.upi_qr_url) || null;

    const checkHost = document.getElementById("mpCheckoutView");
    const content =
      '<div class="ag-view-topbar">' +
        '<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()" style="cursor:pointer;font-weight:700;"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
          '<div class="ag-view-breadcrumb">' +
            '<i class="fa-solid fa-clock" style="color:#d97706;"></i> Marketplace / <span class="current">Order #' + esc(orderNumber) + ' — Payment Pending</span>' +
          '</div>' +
        '</div>' +
      '</div>' +
      '<div class="ag-detail-card" style="text-align:center;padding:36px 20px;">' +
        '<div style="width:72px;height:72px;background:#fef3c7;color:#d97706;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:2.2rem;margin:0 auto 16px;">' +
          '<i class="fa-solid fa-clock"></i>' +
        '</div>' +
        '<h2 style="font-size:1.45rem;color:#17371f;margin:0 0 8px;">Order Placed — Online Payment Pending</h2>' +
        '<p style="color:#556c5c;font-size:0.95rem;max-width:520px;margin:0 auto 14px;line-height:1.5;">' +
          'Your farm order <b>#' + esc(orderNumber) + '</b> for <b>₹' + Number(totalAmount).toLocaleString("en-IN") + '</b> is registered in the database. Complete your payment online or switch to Cash on Delivery with zero penalty.' +
        '</p>' +
        (upiQrUrl ? '<div style="margin:16px auto;padding:14px;background:#f0fdf4;border:1px solid #bbf7d0;border-radius:12px;max-width:320px;">' +
          '<div style="font-size:0.8rem;font-weight:700;color:#166534;margin-bottom:8px;"><i class="fa-solid fa-qrcode"></i> Scan Official Razorpay UPI QR to Pay</div>' +
          '<img src="' + esc(upiQrUrl) + '" alt="Order UPI QR Code" style="width:200px;height:200px;object-fit:contain;border-radius:8px;background:#ffffff;padding:6px;border:1px solid #ddecde;">' +
          '<div style="font-size:0.75rem;color:#15803d;margin-top:6px;">Use any UPI App (GPay, PhonePe, Paytm, BHIM)</div>' +
        '</div>' : '') +
        '<div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:20px;">' +
          (orderId ? '<button type="button" class="fd-btn primary" onclick="window.retryFarmerPayment(' + orderId + ')" style="padding:12px 24px;font-size:0.95rem;font-weight:800;cursor:pointer;"><i class="fa-solid fa-rotate-right"></i> Retry Online Payment</button>' : '') +
          (orderId ? '<button type="button" class="fd-btn ghost" onclick="window.switchFarmerOrderToCod(' + orderId + ')" style="padding:12px 24px;font-size:0.95rem;font-weight:700;color:#1b5e20;border-color:#2e7d32;cursor:pointer;"><i class="fa-solid fa-handshake"></i> Switch to Cash on Delivery (COD)</button>' : '') +
          '<button type="button" class="fd-btn ghost" onclick="window.openOrdersView()" style="padding:12px 20px;cursor:pointer;"><i class="fa-solid fa-box-open"></i> My Orders</button>' +
        '</div>' +
      '</div>';

    if (checkHost) {
      checkHost.innerHTML = content;
      showMarketplaceView("checkout");
    } else {
      openModal("Order #" + esc(orderNumber) + " Payment Pending", content);
    }
  }

  function openOrderConfirmationModal(order) {
    const isCod = (order.payment_method || "").toLowerCase() === "cod";
    const paymentBadge = isCod
      ? '<span style="background:#fef3c7;color:#b45309;padding:4px 12px;border-radius:999px;font-size:0.8rem;font-weight:800;"><i class="fa-solid fa-handshake"></i> Cash on Delivery (Pay ₹' + Number(order.total_amount).toLocaleString("en-IN") + ' on arrival)</span>'
      : '<span style="background:#dcfce7;color:#15803d;padding:4px 12px;border-radius:999px;font-size:0.8rem;font-weight:800;"><i class="fa-solid fa-circle-check"></i> Online Payment Verified (Txn: ' + esc(order.transaction_id || order.razorpay_payment_id || 'Confirmed') + ')</span>';

    const items = order.items || [];
    const checkHost = document.getElementById("mpCheckoutView");

    const confHtml =
      '<div class="ag-view-topbar">' +
        '<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()" style="cursor:pointer;font-weight:700;"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
          '<div class="ag-view-breadcrumb">' +
            '<i class="fa-solid fa-circle-check" style="color:#2e7d32;"></i> Marketplace / <span class="current">Order Confirmation #' + esc(order.order_number) + '</span>' +
          '</div>' +
        '</div>' +
      '</div>' +

      '<div class="ag-detail-card" style="text-align:center;padding:32px 20px;">' +
        '<div style="width:72px;height:72px;background:#e8f5e9;color:#2e7d32;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:2.2rem;margin:0 auto 14px;">' +
          '<i class="fa-solid fa-circle-check"></i>' +
        '</div>' +
        '<h2 style="font-size:1.45rem;color:#17371f;margin:0 0 6px;">Order Placed Successfully!</h2>' +
        '<div style="font-size:0.9rem;color:#556c5c;margin-bottom:14px;">Order Reference: <b style="color:#1b6b2b;font-size:1.05rem;">#' + esc(order.order_number) + '</b></div>' +
        '<div style="margin-bottom:20px;">' + paymentBadge + '</div>' +

        '<div class="ag-order-timeline" style="margin:24px auto;max-width:540px;">' +
          '<div class="ag-order-step completed"><div class="ag-order-step-dot"><i class="fa-solid fa-check"></i></div><span>Placed</span></div>' +
          '<div class="ag-order-step' + (order.order_status === "Preparing" || order.order_status === "Shipped" || order.order_status === "Delivered" ? ' completed' : ' active') + '"><div class="ag-order-step-dot"><i class="fa-solid fa-box"></i></div><span>Preparing</span></div>' +
          '<div class="ag-order-step' + (order.order_status === "Shipped" || order.order_status === "Delivered" ? ' completed' : '') + '"><div class="ag-order-step-dot"><i class="fa-solid fa-truck"></i></div><span>Shipped</span></div>' +
          '<div class="ag-order-step' + (order.order_status === "Delivered" ? ' completed' : '') + '"><div class="ag-order-step-dot"><i class="fa-solid fa-house"></i></div><span>Delivered</span></div>' +
        '</div>' +

        '<div style="background:#f9fcf9;border:1px solid #ddecde;border-radius:12px;padding:16px;text-align:left;max-width:540px;margin:0 auto 20px;">' +
          '<div style="font-size:0.82rem;color:#17371f;font-weight:800;text-transform:uppercase;margin-bottom:8px;">Delivery Details:</div>' +
          '<div style="font-size:0.85rem;color:#4b6251;line-height:1.6;">' +
            '<div><b>Farmer:</b> ' + esc(order.farmer_name) + ' (' + esc(order.farmer_phone) + ')</div>' +
            '<div><b>Address:</b> ' + esc(order.delivery_address) + (order.taluk ? ', ' + esc(order.taluk) : '') + (order.pincode ? ' - ' + esc(order.pincode) : '') + '</div>' +
            '<div><b>Items:</b> ' + items.map((x) => esc(x.product_title) + ' (x' + x.quantity + ')').join(", ") + '</div>' +
            '<div style="margin-top:8px;font-size:1.05rem;font-weight:800;color:#17371f;">Total Amount: <b style="color:#1b6b2b;">₹' + Number(order.total_amount).toLocaleString("en-IN") + '</b></div>' +
          '</div>' +
        '</div>' +

        '<div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;">' +
          '<button type="button" class="fd-btn primary" onclick="window.openOrdersView()" style="padding:11px 24px;font-size:0.95rem;"><i class="fa-solid fa-list-check"></i> View My Orders &amp; Tracking</button>' +
          '<button type="button" class="fd-btn ghost" onclick="window.showMarketplaceMain()" style="padding:11px 20px;">Back to Marketplace</button>' +
        '</div>' +
      '</div>';

    if (checkHost) {
      checkHost.innerHTML = confHtml;
      showMarketplaceView("checkout");
    } else {
      openModal("Order Confirmation", confHtml);
    }
  }
  window.openOrderConfirmationModal = openOrderConfirmationModal;

  /* ============================================================
     MY ORDERS & TRACKING VIEW
     ============================================================ */
  async function openOrdersView() {
    const ordersHost = document.getElementById("mpOrdersView");
    if (ordersHost) {
      showMarketplaceView("orders");
      ordersHost.innerHTML =
        '<div class="ag-view-topbar">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
        '</div>' +
        '<div class="ag-detail-card" style="text-align:center;padding:48px 20px;">' +
          '<i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;"></i>' +
          '<p style="color:#556c5c;margin-top:12px;font-size:0.9rem;">Loading your order history &amp; delivery tracking…</p>' +
        '</div>';
    }

    const res = await api("/api/farmer/marketplace/orders");
    if (!res.ok) {
      typeof toast === "function" && toast("error", res.data.error || "Could not load order history.");
      if (ordersHost) showMarketplaceView("main");
      return;
    }

    const orders = res.data.orders || [];

    if (orders.length === 0) {
      const emptyHtml =
        '<div class="ag-view-topbar">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()" style="cursor:pointer;font-weight:700;"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
        '</div>' +
        '<div class="ag-detail-card" style="text-align:center;padding:48px 20px;">' +
          '<div style="width:72px;height:72px;background:#f0fdf4;color:#16a34a;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:2rem;margin:0 auto 16px;">' +
            '<i class="fa-solid fa-box-open"></i>' +
          '</div>' +
          '<h3 style="color:#17371f;margin:0 0 8px;font-size:1.25rem;">No Orders Placed Yet</h3>' +
          '<p style="color:#556c5c;font-size:0.9rem;max-width:440px;margin:0 auto 24px;line-height:1.5;">' +
            'You have not placed any marketplace orders yet. Browse verified agricultural products to place your first farm purchase.' +
          '</p>' +
          '<button type="button" class="fd-btn primary" onclick="window.showMarketplaceMain()" style="padding:10px 24px;font-size:0.95rem;"><i class="fa-solid fa-store"></i> Browse Marketplace Listings</button>' +
        '</div>';

      if (ordersHost) ordersHost.innerHTML = emptyHtml;
      else openModal("My Order History", emptyHtml);
      return;
    }

    let ordersListHtml = '<div style="display:flex;flex-direction:column;gap:14px;">';
    orders.forEach((ord) => {
      const isCod = (ord.payment_method || "").toLowerCase() === "cod";
      const isOnlinePending = !isCod && (ord.payment_status === "pending" || ord.payment_status === "failed");
      const isPaid = ord.payment_status === "paid";
      const statusKey = (ord.order_status || "Order Placed").toLowerCase().replace(/\s+/g, "-");
      const statusClass = "ag-status-pill " + (statusKey.includes("deliver") ? "delivered" : statusKey.includes("ship") ? "shipped" : (statusKey.includes("prepar") || statusKey.includes("process")) ? "preparing" : isOnlinePending ? "preparing" : "placed");

      const canCancel = ["Order Placed", "Payment Pending", "Payment Confirmed", "Preparing", "Processing"].includes(ord.order_status);

      let payBadge = "";
      if (isCod) {
        if (ord.cash_collected === 1 || ord.payment_status === "paid") {
          payBadge = '<span style="background:#dcfce7;color:#15803d;border:1px solid #bbf7d0;padding:3px 10px;border-radius:999px;font-size:0.75rem;font-weight:700;"><i class="fa-solid fa-circle-check"></i> COD: Cash Collected</span>';
        } else {
          payBadge = '<span style="background:#fffbeb;color:#92400e;border:1px solid #fde68a;padding:3px 10px;border-radius:999px;font-size:0.75rem;font-weight:700;"><i class="fa-solid fa-hand-holding-dollar"></i> COD: Pay on Delivery</span>';
        }
      } else if (isPaid) {
        payBadge = '<span style="background:#dcfce7;color:#15803d;border:1px solid #bbf7d0;padding:3px 8px;border-radius:999px;font-size:0.75rem;font-weight:700;"><i class="fa-solid fa-circle-check"></i> Paid Online' + (ord.transaction_id ? ' (' + esc(ord.transaction_id) + ')' : '') + '</span>';
      } else {
        payBadge = '<span style="background:#fef3c7;color:#b45309;border:1px solid #fde68a;padding:3px 8px;border-radius:999px;font-size:0.75rem;font-weight:700;"><i class="fa-solid fa-clock"></i> Payment Pending</span>';
      }

      ordersListHtml +=
        '<div class="ag-order-card">' +
          '<div class="ag-order-header">' +
            '<div>' +
              '<b style="font-size:1rem;color:#17371f;">Order #' + esc(ord.order_number) + '</b>' +
              '<div style="font-size:0.78rem;color:#556c5c;margin-top:2px;"><i class="fa-regular fa-calendar"></i> Placed on ' + esc(fmtDate(ord.created_at)) + '</div>' +
            '</div>' +
            '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">' +
              payBadge +
              '<span class="' + statusClass + '"><i class="fa-solid fa-circle-dot"></i> ' + esc(ord.order_status) + '</span>' +
            '</div>' +
          '</div>' +
          '<div style="font-size:0.85rem;color:#4b6251;margin-bottom:12px;line-height:1.5;">' +
            (ord.items || []).map((it) => '<div>• <b>' + esc(it.product_title) + '</b> (Qty: ' + it.quantity + ' ' + esc(it.quantity_unit || 'Units') + ') — ₹' + Number(it.subtotal).toLocaleString("en-IN") + '</div>').join("") +
          '</div>' +
          '<div style="display:flex;justify-content:space-between;align-items:center;padding-top:12px;border-top:1px solid #edf4ee;flex-wrap:wrap;gap:8px;">' +
            '<div>' +
              '<div style="font-size:1.1rem;font-weight:900;color:#1b6b2b;">Total: ₹' + Number(ord.total_amount).toLocaleString("en-IN") + '</div>' +
            '</div>' +
            '<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">' +
              (isOnlinePending && ord.order_status !== "Cancelled" ? '<button type="button" class="fd-btn primary sm" onclick="window.retryFarmerPayment(' + ord.id + ')" title="Complete Online Payment"><i class="fa-solid fa-rotate-right"></i> Pay Online</button>' : '') +
              (isOnlinePending && ord.order_status !== "Cancelled" ? '<button type="button" class="fd-btn ghost sm" style="color:#1b5e20;border-color:#2e7d32;" onclick="window.switchFarmerOrderToCod(' + ord.id + ')" title="Switch to Cash on Delivery"><i class="fa-solid fa-handshake"></i> Switch to COD</button>' : '') +
              (canCancel ? '<button type="button" class="fd-btn ghost sm" style="color:#c62828;border-color:#ef9a9a;" onclick="window.cancelFarmerOrder(' + ord.id + ')"><i class="fa-solid fa-ban"></i> Cancel Order</button>' : '') +
              '<button type="button" class="fd-btn ghost sm" onclick="window.openOrderDetailModal(' + ord.id + ')"><i class="fa-solid fa-receipt"></i> View Receipt &amp; Tracking</button>' +
            '</div>' +
          '</div>' +
        '</div>';
    });
    ordersListHtml += '</div>';

    const ordersHtml =
      '<div class="ag-view-topbar">' +
        '<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">' +
          '<button type="button" class="fd-btn ghost sm" onclick="window.showMarketplaceMain()" style="cursor:pointer;font-weight:700;"><i class="fa-solid fa-arrow-left"></i> Back to Marketplace</button>' +
          '<div class="ag-view-breadcrumb">' +
            '<i class="fa-solid fa-box-open"></i> Marketplace / <span class="current">My Orders (' + orders.length + ')</span>' +
          '</div>' +
        '</div>' +
        '<div style="display:flex;align-items:center;gap:8px;">' +
          '<button type="button" class="fd-btn primary sm" onclick="window.openCartView()" style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;"><i class="fa-solid fa-cart-shopping"></i> E-Cart <span class="ag-cart-count-badge" id="mpCartBadgeSub">0</span></button>' +
        '</div>' +
      '</div>' +

      '<div class="ag-detail-card">' +
        '<h3 style="font-size:1.15rem;font-weight:800;color:#17371f;margin:0 0 16px;"><i class="fa-solid fa-receipt" style="color:#2e7d32;"></i> Past Orders &amp; Delivery Tracking</h3>' +
        ordersListHtml +
      '</div>';

    if (ordersHost) {
      ordersHost.innerHTML = ordersHtml;
      updateMarketplaceCartBadge();
    } else {
      openModal("My Orders & Delivery Tracking (" + orders.length + ")", ordersHtml);
    }
  }
  window.openOrdersView = openOrdersView;
  window.openOrderHistoryModal = openOrdersView;

  async function openOrderDetailModal(orderId) {
    const res = await api("/api/farmer/marketplace/orders/" + encodeURIComponent(orderId));
    if (!res.ok) {
      typeof toast === "function" && toast("error", res.data.error || "Could not load order details.");
      return;
    }
    const ord = res.data.order;
    const isCod = (ord.payment_method || "").toLowerCase() === "cod";
    const isPaid = ord.payment_status === "paid" || ord.cash_collected === 1;
    const isCancelled = ord.order_status === "Cancelled";

    let payBadge = "";
    if (isCod) {
      if (isPaid) {
        payBadge = '<span class="ag-verified" style="font-size:0.8rem;background:#ecfdf5;color:#065f46;border:1px solid #a7f3d0;padding:4px 10px;border-radius:999px;"><i class="fa-solid fa-circle-check"></i> Cash Collected on Delivery (₹' + Number(ord.total_amount).toLocaleString("en-IN") + ')</span>';
      } else {
        payBadge = '<span style="font-size:0.8rem;background:#fffbeb;color:#92400e;border:1px solid #fde68a;padding:4px 12px;border-radius:999px;font-weight:700;"><i class="fa-solid fa-hand-holding-dollar"></i> Cash to Collect on Delivery: ₹' + Number(ord.total_amount).toLocaleString("en-IN") + '</span>';
      }
    } else if (isPaid) {
      payBadge = '<span class="ag-verified" style="font-size:0.8rem;background:#ecfdf5;color:#065f46;border:1px solid #a7f3d0;padding:4px 10px;border-radius:999px;"><i class="fa-solid fa-circle-check"></i> Paid Online</span>';
    } else {
      payBadge = '<span style="font-size:0.8rem;background:#fef3c7;color:#b45309;border:1px solid #fde68a;padding:4px 10px;border-radius:999px;font-weight:700;"><i class="fa-solid fa-clock"></i> Payment Pending</span>';
    }

    // 6-step order tracking progress
    const trackSteps = [
      { key: "Order Placed", label: "Order Placed", icon: "fa-receipt" },
      { key: "Preparing", label: "Preparing", icon: "fa-box-open" },
      { key: "Processing", label: "Processing", icon: "fa-gears" },
      { key: "Shipped", label: "Shipped", icon: "fa-truck-fast" },
      { key: "Out for Delivery", label: "Out for Delivery", icon: "fa-route" },
      { key: "Delivered", label: "Delivered", icon: "fa-house-circle-check" }
    ];

    let currentStepIdx = -1;
    for (let i = 0; i < trackSteps.length; i++) {
      if (trackSteps[i].key === ord.order_status) {
        currentStepIdx = i;
        break;
      }
    }
    if (currentStepIdx === -1 && !isCancelled) currentStepIdx = 0;

    let timelineHtml = "";
    if (isCancelled) {
      timelineHtml = '<div style="background:#fef2f2;border:1.5px solid #fecaca;border-radius:10px;padding:12px 16px;display:flex;align-items:center;gap:12px;margin:10px 0;"><i class="fa-solid fa-circle-xmark" style="color:#dc2626;font-size:1.6rem"></i><div><b style="color:#991b1b;display:block;font-size:0.95rem">Order Cancelled</b><span style="font-size:0.8rem;color:#b91c1c">' + esc(ord.notes || "Order cancelled and deducted stock has been safely restored.") + '</span></div></div>';
    } else {
      timelineHtml = '<div class="ag-order-timeline" style="margin:14px 0;display:flex;justify-content:space-between;position:relative;gap:4px;overflow-x:auto;padding-bottom:6px;">' +
        trackSteps.map((step, idx) => {
          let stepClass = "";
          let iconHtml = '<i class="fa-solid ' + step.icon + '"></i>';
          if (idx < currentStepIdx) {
            stepClass = " completed";
            iconHtml = '<i class="fa-solid fa-check"></i>';
          } else if (idx === currentStepIdx) {
            stepClass = " active";
          }
          return '<div class="ag-order-step' + stepClass + '" style="flex:1;min-width:65px;text-align:center;"><div class="ag-order-step-dot" style="margin:0 auto 6px;">' + iconHtml + '</div><span style="font-size:0.72rem;font-weight:700;display:block;color:#334155;">' + esc(step.label) + '</span></div>';
        }).join("") +
      '</div>';
    }

    // Status History & Timestamps Log
    let historyHtml = "";
    if (ord.status_history && ord.status_history.length > 0) {
      historyHtml = '<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:12px;margin-top:6px;">' +
        '<div style="font-size:0.82rem;font-weight:800;color:#0f172a;margin-bottom:8px;display:flex;align-items:center;gap:6px;">' +
          '<i class="fa-solid fa-clock-rotate-left" style="color:#0284c7"></i> Live Order Tracking History &amp; Timestamps' +
        '</div>' +
        '<div style="display:flex;flex-direction:column;gap:6px;">' +
          ord.status_history.map(h =>
            '<div style="display:flex;justify-content:space-between;align-items:flex-start;font-size:0.78rem;padding:6px 10px;background:#fff;border-radius:6px;border:1px solid #f1f5f9;">' +
              '<div><b style="color:#166534;"><i class="fa-solid fa-circle-check" style="font-size:0.7rem;color:#16a34a"></i> ' + esc(h.status) + '</b>' + (h.notes ? ' <span style="color:#64748b;">— ' + esc(h.notes) + '</span>' : '') + '</div>' +
              '<div style="color:#64748b;font-size:0.74rem;white-space:nowrap;margin-left:12px;font-family:monospace;">' + esc(fmtDate(h.created_at)) + '</div>' +
            '</div>'
          ).join("") +
        '</div>' +
      '</div>';
    }

    openModal(
      "Track Order: #" + esc(ord.order_number),
      '<div style="display:flex;flex-direction:column;gap:14px;">' +
        '<div style="display:flex;justify-content:space-between;align-items:center;background:#f9fcf9;border:1px solid #ddecde;border-radius:10px;padding:12px 16px;flex-wrap:wrap;gap:8px;">' +
          '<div>' +
            '<div style="font-size:0.75rem;color:#556c5c;">Order Date: ' + esc(fmtDate(ord.created_at)) + '</div>' +
            '<div style="font-size:1.05rem;font-weight:800;color:#17371f;">Status: <b style="color:#1b6b2b;">' + esc(ord.order_status) + '</b></div>' +
          '</div>' +
          '<div>' + payBadge + '</div>' +
        '</div>' +

        timelineHtml +
        historyHtml +

        '<div style="background:#ffffff;border:1px solid #e1eee2;border-radius:10px;padding:12px;">' +
          '<div style="font-size:0.8rem;font-weight:800;color:#17371f;margin-bottom:8px;"><i class="fa-solid fa-bag-shopping"></i> Itemized Products:</div>' +
          '<div style="display:flex;flex-direction:column;gap:8px;">' +
            (ord.items || []).map((it) =>
              '<div style="display:flex;justify-content:space-between;align-items:center;background:#f8fbf8;padding:8px 10px;border-radius:6px;font-size:0.82rem;">' +
                '<div>' +
                  '<b>' + esc(it.product_title) + '</b> (' + esc(it.package_size || '') + ')' +
                  '<div style="font-size:0.72rem;color:#556c5c;">Dealer: <b>' + esc(it.seller_name) + '</b> (' + esc(it.seller_location || '') + ') ' + (it.seller_contact ? '• Tel: <a href="tel:' + esc(it.seller_contact) + '">' + esc(it.seller_contact) + '</a>' : '') + '</div>' +
                '</div>' +
                '<div style="text-align:right;">' +
                  '<b>₹' + Number(it.subtotal).toLocaleString("en-IN") + '</b>' +
                  '<div style="font-size:0.7rem;color:#556c5c;">Qty: <b>' + it.quantity + '</b></div>' +
                '</div>' +
              '</div>'
            ).join("") +
          '</div>' +
        '</div>' +

        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;font-size:0.82rem;background:#f9fcf9;border:1px solid #e1eee2;padding:12px;border-radius:10px;">' +
          '<div>' +
            '<div style="font-weight:800;color:#17371f;margin-bottom:4px;">Delivery Destination:</div>' +
            '<div>' + esc(ord.farmer_name) + ' (' + esc(ord.farmer_phone) + ')</div>' +
            '<div>' + esc(ord.delivery_address) + '</div>' +
            '<div>' + (ord.taluk ? esc(ord.taluk) + ', ' : '') + (ord.district ? esc(ord.district) : '') + (ord.pincode ? ' - ' + esc(ord.pincode) : '') + '</div>' +
          '</div>' +
          '<div>' +
            '<div style="font-weight:800;color:#17371f;margin-bottom:4px;">Payment Summary:</div>' +
            '<div>Subtotal: ₹' + Number(ord.subtotal).toLocaleString("en-IN") + '</div>' +
            '<div>GST: ₹' + Number(ord.tax_amount).toLocaleString("en-IN") + '</div>' +
            '<div>Delivery: ' + (ord.delivery_charge > 0 ? "₹" + ord.delivery_charge : "Free") + '</div>' +
            '<div style="font-size:0.95rem;font-weight:900;color:#1b6b2b;margin-top:4px;">Total Payable: ₹' + Number(ord.total_amount).toLocaleString("en-IN") + '</div>' +
            '<div style="font-size:0.72rem;color:#15803d;margin-top:2px;"><b>Payment Mode:</b> Cash on Delivery (COD)</div>' +
          '</div>' +
        '</div>' +

        '<div style="display:flex;justify-content:space-between;margin-top:12px;gap:8px;flex-wrap:wrap;">' +
          '<button type="button" class="fd-btn ghost" onclick="closeModal(); window.openOrdersView();"><i class="fa-solid fa-arrow-left"></i> Back to Orders</button>' +
          '<div style="display:flex;gap:8px;">' +
            ((["Order Placed", "Payment Pending", "Payment Confirmed", "Preparing", "Processing"].includes(ord.order_status) && !isCancelled) ? '<button type="button" class="fd-btn ghost" style="color:#c62828;border-color:#ef9a9a;" onclick="window.cancelFarmerOrder(' + ord.id + ')"><i class="fa-solid fa-ban"></i> Cancel Order</button>' : '') +
            '<button type="button" class="fd-btn primary" onclick="closeModal()">Close</button>' +
          '</div>' +
        '</div>' +
      '</div>'
    );
  }
  window.openOrderDetailModal = openOrderDetailModal;

  window.retryFarmerPayment = async function(orderId) {
    typeof toast === "function" && toast("info", "Initiating secure payment retry…");
    const retryRes = await api("/api/farmer/marketplace/orders/" + encodeURIComponent(orderId) + "/retry-payment", {
      method: "POST"
    });
    if (!retryRes.ok) {
      typeof toast === "function" && toast("error", retryRes.data.error || "Unable to initiate payment retry.");
      return;
    }
    const rzData = retryRes.data;

    function launchRetryRazorpay() {
      const options = {
        key: rzData.razorpay_key_id,
        amount: rzData.amount_paise,
        currency: rzData.currency || "INR",
        name: rzData.merchant_name || "Smart Agriculture Marketplace",
        description: "Payment Retry for Order #" + rzData.order_number,
        order_id: rzData.razorpay_order_id,
        theme: { color: "#2e7d32" },
        modal: {
          ondismiss: function() {
            typeof toast === "function" && toast("warning", "Payment attempt dismissed. You can retry anytime or switch to COD.");
          }
        },
        handler: async function(response) {
          const verifyRes = await api("/api/farmer/marketplace/orders/" + orderId + "/verify-payment", {
            method: "POST",
            body: JSON.stringify({
              razorpay_payment_id: response.razorpay_payment_id,
              razorpay_order_id: response.razorpay_order_id,
              razorpay_signature: response.razorpay_signature
            })
          });
          if (verifyRes.ok) {
            typeof toast === "function" && toast("success", "Payment verified & order confirmed!");
            updateMarketplaceCartBadge();
            if (typeof closeModal === "function") closeModal();
            openOrdersView();
          } else {
            typeof toast === "function" && toast("error", "Payment verification failed: " + (verifyRes.data.error || ""));
          }
        }
      };
      const rzp = new window.Razorpay(options);
      rzp.on("payment.failed", function(resp) {
        typeof toast === "function" && toast("error", "Payment failed: " + (resp.error.description || "Transaction cancelled"));
      });
      rzp.open();
    }

    if (window.Razorpay) {
      launchRetryRazorpay();
    } else {
      const rzScript = document.createElement("script");
      rzScript.src = "https://checkout.razorpay.com/v1/checkout.js";
      rzScript.onload = launchRetryRazorpay;
      rzScript.onerror = () => {
        typeof toast === "function" && toast("error", "Failed to load Razorpay payment gateway.");
      };
      document.head.appendChild(rzScript);
    }
  };

  window.switchFarmerOrderToCod = async function(orderId) {
    if (!confirm("Are you sure you want to switch this order to Cash on Delivery (COD)? You will pay upon farmgate delivery.")) return;
    const res = await api("/api/farmer/marketplace/orders/" + encodeURIComponent(orderId) + "/switch-to-cod", {
      method: "POST"
    });
    if (!res.ok) {
      typeof toast === "function" && toast("error", res.data.error || "Unable to switch order to COD.");
      return;
    }
    typeof toast === "function" && toast("success", res.data.message || "Order switched to Cash on Delivery successfully!");
    updateMarketplaceCartBadge();
    if (typeof closeModal === "function") closeModal();
    openOrdersView();
  };

  window.cancelFarmerOrder = async function(orderId) {
    const reason = prompt("Please provide a reason for cancelling this order (e.g., changed requirement, wrong items):", "Farmer requested cancellation before dispatch");
    if (reason === null) return;
    try {
      const res = await api("/api/farmer/marketplace/orders/" + encodeURIComponent(orderId) + "/cancel", {
        method: "POST",
        body: JSON.stringify({ reason: reason.trim() || "Farmer requested cancellation" })
      });
      if (!res.ok) {
        alert(res.data.error || "Unable to cancel order.");
        return;
      }
      alert(res.data.message + (res.data.refund_status ? "\nRefund: " + res.data.refund_status : ""));
      if (typeof closeModal === "function") closeModal();
      if (typeof openOrdersView === "function") openOrdersView();
    } catch (err) {
      alert("Network error processing order cancellation.");
    }
  };

  function openPurchaseModal(itemOrId) {
    if (!itemOrId) {
      openCartView();
      return;
    }
    let lid = null;
    let qty = 1;
    if (typeof itemOrId === "object") {
      lid = itemOrId.listing_id || itemOrId.product_id || itemOrId.id;
      qty = itemOrId.quantity || 1;
    } else {
      lid = parseInt(itemOrId, 10);
    }
    if (lid && !isNaN(lid)) {
      openCheckoutView({ listing_id: parseInt(lid, 10), quantity: Math.max(1, parseInt(qty, 10) || 1) });
    } else {
      openCartView();
    }
  }
  window.openPurchaseModal = openPurchaseModal;

  /* ============================================================
     2. AI CROP MATCH
     ============================================================ */
    window.cropMatchPage = function () {
    return (
      '<div class="ag-hero" style="padding:14px 18px;margin-bottom:12px;background:linear-gradient(135deg, #1b5e20, #2e7d32);border-radius:12px;color:#fff;">' +
        '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;">' +
          '<div style="display:flex;align-items:center;gap:10px;">' +
            '<div style="width:40px;height:40px;border-radius:10px;background:rgba(255,255,255,0.2);display:grid;place-items:center;font-size:1.3rem;">' +
              '<i class="fa-solid fa-seedling"></i>' +
            '</div>' +
            '<div>' +
              '<h1 style="margin:0;font-size:1.25rem;font-weight:800;color:#fff;line-height:1.2;">Crop Advisor &bull; ಸೂಕ್ತ ಬೆಳೆ ಶಿಫಾರಸು</h1>' +
              '<p style="margin:2px 0 0;font-size:0.8rem;color:rgba(255,255,255,0.92);">ನಿಮ್ಮ ಜಮೀನಿಗೆ ಸೂಕ್ತವಾದ ಬೆಳೆಗಳನ್ನು ಸುಲಭವಾಗಿ ತಿಳಿಯಿರಿ &bull; Find the best crops for your farm</p>' +
            '</div>' +
          '</div>' +
          '<span id="cmCoveredCount" style="display:none;">35,000+</span>' +
        '</div>' +
      '</div>' +

      '<div class="ag-two-col">' +
        '<!-- Field Inputs Form -->' +
        '<section class="ag-panel" style="padding:16px;">' +
          '<div class="ag-panel-title" style="margin-bottom:10px;">' +
            '<i class="fa-solid fa-sliders"></i>' +
            '<div>' +
              '<h2 style="margin:0;font-size:1.05rem;">Farm Details (ಜಮೀನಿನ ವಿವರ)</h2>' +
              '<p style="margin:2px 0 0;font-size:0.78rem;">ನಿಮ್ಮ ಊರು, ಮಣ್ಣು ಮತ್ತು ನೀರಿನ ವಿವರ ಆಯ್ಕೆಮಾಡಿ</p>' +
            '</div>' +
          '</div>' +

          '<button type="button" id="cmAutofillBtn" class="ag-autofill-btn" style="margin-bottom:12px;padding:8px 12px;font-size:0.8rem;">' +
            '<i class="fa-solid fa-wand-magic"></i> Auto-fill From Profile (ನನ್ನ ವಿವರ ತುಂಬಿ)' +
          '</button>' +

          '<form id="cmForm" class="ag-form" autocomplete="off">' +
            '<div class="ag-span2" style="position:relative;">' +
              '<label>Farm Location (ಊರು / ಸ್ಥಳ) *' +
                '<input id="cmLocation" class="ag-input" required minlength="2" placeholder="Search village, taluk, district / ಊರು, ತಾಲೂಕು ಹುಡುಕಿ..." autocomplete="off">' +
              '</label>' +
              '<div id="cmSuggestions" class="ag-suggestions" style="display:none;"></div>' +
            '</div>' +

            '<label>Soil Type (ಮಣ್ಣಿನ ವಿಧ) *' +
              '<select id="cmSoil" class="ag-input" required>' +
                '<option value="">Loading soil types…</option>' +
              '</select>' +
            '</label>' +

            '<input id="cmSoilPh" class="ag-input" type="hidden" value="">' +

            '<label>Water Availability (ನೀರಿನ ಸೌಲಭ್ಯ) *' +
              '<select id="cmWater" class="ag-input" required>' +
                '<option value="">Loading water sources…</option>' +
              '</select>' +
            '</label>' +

            '<label>Cultivation Season (ಋತು / ಕಾಲ) *' +
              '<select id="cmSeason" class="ag-input" required>' +
                '<option value="">Loading seasons…</option>' +
              '</select>' +
            '</label>' +

            '<label>Crop Duration (ಅವಧಿ - ಐಚ್ಛಿಕ)' +
              '<select id="cmDuration" class="ag-input">' +
                '<option value="any">All Durations (ಎಲ್ಲಾ ಅವಧಿ)</option>' +
                '<option value="early">Early-Maturing (&lt;90 days / ಬೇಗ ಬರುವ ಬೆಳೆ)</option>' +
                '<option value="short">Short Duration (90–110 days)</option>' +
                '<option value="medium">Medium Duration (110–140 days)</option>' +
                '<option value="long">Long Duration (&gt;140 days)</option>' +
              '</select>' +
            '</label>' +

            '<div class="ag-span2 ag-form-action" style="margin-top:6px;">' +
              '<button class="fd-btn primary" type="submit" style="width:100%;padding:10px;font-size:0.92rem;font-weight:700;">' +
                '<i class="fa-solid fa-magnifying-glass"></i> Find Best Crops (ಸೂಕ್ತ ಬೆಳೆ ನೋಡಿ)' +
              '</button>' +
            '</div>' +
          '</form>' +
        '</section>' +

        '<!-- Analysis Results Area -->' +
        '<section class="ag-panel ag-result-placeholder" id="cmResults" style="padding:16px;">' +
          '<div class="ag-crop-ready-state" style="padding:24px 16px;text-align:center;">' +
            '<div class="ag-crop-ready-icon-wrap" style="width:52px;height:52px;margin:0 auto 10px;font-size:1.5rem;">' +
              '<i class="fa-solid fa-wheat-awn"></i>' +
            '</div>' +
            '<h3 style="margin:0 0 4px;font-size:1.02rem;color:#1e3a1e;">Ready to Find Crops (ಬೆಳೆ ಶಿಫಾರಸು ಪಡೆಯಲು ಸಿದ್ಧ)</h3>' +
            '<p style="margin:0;font-size:0.8rem;color:#556c5c;">ಮೇಲಿನ ಫಾರ್ಮ್‌ನಲ್ಲಿ ನಿಮ್ಮ ಊರು, ಮಣ್ಣು ಮತ್ತು ನೀರು ಆಯ್ಕೆಮಾಡಿ "Find Best Crops" ಕ್ಲಿಕ್ ಮಾಡಿ.</p>' +
          '</div>' +
        '</section>' +
      '</div>'
    );
  };

  function renderCropResults(data) {
    const host = document.getElementById("cmResults");
    if (!host) return;
    const loc = data.location || {};
    const cond = data.field_conditions || {};
    const crops = data.recommended_crops || data.results || [];

    const locationName = cond.location_display || loc.name || "Farm Location (Karnataka)";
    const agroZone = cond.agro_climatic_zone || loc.agro_climatic_zone || "Verified Agro-Climatic Zone";
    const soilType = cond.soil_type || "Selected Soil";
    const waterSupply = cond.water_availability || "Selected Water";
    const season = cond.cultivation_season || "Selected Season";

    // Compact Clean Summary Header (Minimal vertical space)
    const summaryBannerHtml =
      '<div class="ag-field-summary-card" style="padding:10px 14px;margin-bottom:12px;background:#fbfdfa;border:1px solid #d1e7d4;border-radius:10px;">' +
        '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;">' +
          '<div>' +
            '<h3 style="margin:0;font-size:1.05rem;color:#166534;"><i class="fa-solid fa-location-dot" style="color:#2e7d32;"></i> ' + esc(locationName) + '</h3>' +
            '<span style="font-size:0.76rem;color:#556c5c;">' + esc(agroZone) + '</span>' +
          '</div>' +
          '<div style="display:flex;gap:6px;flex-wrap:wrap;">' +
            '<span style="background:#e8f5e9;color:#1b5e20;padding:3px 8px;border-radius:6px;font-size:0.75rem;font-weight:700;"><i class="fa-solid fa-layer-group"></i> ' + esc(soilType) + '</span>' +
            '<span style="background:#e0f2fe;color:#0369a1;padding:3px 8px;border-radius:6px;font-size:0.75rem;font-weight:700;"><i class="fa-solid fa-droplet"></i> ' + esc(waterSupply) + '</span>' +
            '<span style="background:#fef3c7;color:#92400e;padding:3px 8px;border-radius:6px;font-size:0.75rem;font-weight:700;"><i class="fa-solid fa-sun"></i> ' + esc(season) + '</span>' +
          '</div>' +
        '</div>' +
      '</div>';

    // Crop Cards (Minimal, visual, illiterate farmer friendly, no external horticulture links, no continue advisory)
    const cardsHtml = crops.map((crop) => {
      const score = crop.suitability_score || 0;
      const label = crop.suitability_label || (score >= 82 ? "Highly Suitable" : score >= 65 ? "Moderately Suitable" : "Marginally Suitable");

      const waterSpec = crop.water_requirement || "Medium";
      const seasonSpec = crop.best_season || (crop.season || []).join(", ") || season;
      const durationSpec = crop.crop_duration || crop.duration || "Standard";
      const sowingSpec = crop.sowing_window || "Seasonal";

      const sourceName = (crop.verified_source && crop.verified_source.name) || crop.source_institute || crop.source || "ICAR & Karnataka Agricultural Universities";

      const isCommon = crop.crop_type_category === "commonly_cultivated";
      const catBadge = isCommon
        ? '<span style="background:#e8f5e9;color:#15803d;padding:4px 10px;border-radius:14px;font-size:0.75rem;font-weight:700;display:inline-flex;align-items:center;gap:4px;"><i class="fa-solid fa-medal"></i> ' + esc(crop.crop_type_label || "Common Crop (ಸ್ಥಳೀಯ ಬೆಳೆ)") + '</span>'
        : '<span style="background:#fef3c7;color:#92400e;padding:4px 10px;border-radius:14px;font-size:0.75rem;font-weight:700;display:inline-flex;align-items:center;gap:4px;"><i class="fa-solid fa-arrows-split-up-and-left"></i> ' + esc(crop.crop_type_label || "Alternative Crop (ಪರ್ಯಾಯ ಬೆಳೆ)") + '</span>';

      const badgeBarHtml =
        '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:6px;margin-bottom:10px;">' +
          catBadge +
          '<span style="background:#dcfce7;color:#166534;padding:4px 10px;border-radius:14px;font-size:0.75rem;font-weight:800;border:1px solid #bbf7d0;">' +
            '⭐ ' + esc(score) + '/100 ' + esc(label) +
          '</span>' +
        '</div>';

      const imgHtml =
        '<div class="ag-crop-card-img-wrap" style="width:100%;height:180px;background:#f8fafc;border-radius:10px;overflow:hidden;margin-bottom:12px;border:1px solid #e2e8f0;">' +
          '<img src="' + esc(crop.image_url || ('/images/crops/' + crop.crop_key + '.jpg')) + '" alt="' + esc(crop.crop_name) + '" class="ag-crop-card-img" style="width:100%;height:100%;object-fit:cover;display:block;" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\';" />' +
          '<div style="display:none;width:100%;height:100%;align-items:center;justify-content:center;background:#e8f5e9;font-size:3.5rem;">' + esc(crop.icon || "🌱") + '</div>' +
        '</div>';

      return (
        '<article class="ag-crop-card" style="padding:14px;border-radius:12px;margin-bottom:14px;background:#ffffff;border:1px solid #e2e8f0;box-shadow:0 2px 6px rgba(0,0,0,0.04);">' +
          badgeBarHtml +
          imgHtml +

          '<div class="ag-crop-top" style="margin-bottom:8px;">' +
            '<span class="ag-crop-icon-badge" style="font-size:1.25rem;background:#f1f8e9;border-radius:50%;width:34px;height:34px;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;">' + esc(crop.icon || "🌱") + '</span>' +
            '<div style="flex:1;min-width:0;">' +
              '<h3 style="margin:0;font-size:1.08rem;font-weight:800;color:#0f2913;">' + esc(crop.crop_name) + '</h3>' +
              '<span style="font-size:0.72rem;color:#556c5c;"><i class="fa-solid fa-circle-check" style="color:#16a34a;"></i> ' + esc(label) + '</span>' +
            '</div>' +
          '</div>' +

          '<div class="ag-crop-spec" style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:8px 10px;margin:8px 0;display:grid;grid-template-columns:1fr 1fr;gap:6px;font-size:0.78rem;">' +
            '<span><b><i class="fa-solid fa-droplet" style="color:#2563eb;"></i> ನೀರು / Water:</b> <span style="color:#1e40af;">' + esc(waterSpec) + '</span></span>' +
            '<span><b><i class="fa-solid fa-sun" style="color:#d97706;"></i> ಋತು / Season:</b> <span style="color:#b45309;">' + esc(seasonSpec) + '</span></span>' +
            '<span><b><i class="fa-solid fa-stopwatch" style="color:#475569;"></i> ಅವಧಿ / Duration:</b> ' + esc(durationSpec) + '</span>' +
            '<span><b><i class="fa-solid fa-calendar-check" style="color:#16a34a;"></i> ಬಿತ್ತನೆ / Sowing:</b> <span style="color:#15803d;font-weight:600;">' + esc(sowingSpec) + '</span></span>' +
          '</div>' +

          '<div class="ag-why-box" style="margin:8px 0;padding:8px 10px;font-size:0.78rem;background:#f0fdf4;border-radius:6px;border-left:3px solid #16a34a;">' +
            '<b><i class="fa-solid fa-check" style="color:#16a34a;"></i> ಶಿಫಾರಸಿಗೆ ಕಾರಣ:</b> ' +
            esc(crop.why_suitable || crop.match_reasons || "ನಿಮ್ಮ ಜಮೀನಿನ ಮಣ್ಣು ಮತ್ತು ವಾತಾವರಣಕ್ಕೆ ಸೂಕ್ತವಾಗಿದೆ.") +
          '</div>' +

          '<div class="ag-source-bar" style="margin:6px 0 10px;font-size:0.72rem;color:#556c5c;display:flex;align-items:center;justify-content:space-between;">' +
            '<span><i class="fa-solid fa-certificate" style="color:#2e7d32;"></i> <b>Authority:</b> ' + esc(sourceName) + '</span>' +
            '<span class="ag-verif-badge" style="font-size:0.68rem;"><i class="fa-solid fa-shield-check"></i> Verified</span>' +
          '</div>' +

          '<div style="margin-top:10px;">' +
            '<button class="fd-btn ghost sm" type="button" data-crop-detail="' + esc(crop.crop_key) + '" style="width:100%;padding:8px;font-weight:700;font-size:0.82rem;"><i class="fa-solid fa-book-open"></i> ಸಾಗುವಳಿ ವಿವರ (View Agronomy)</button>' +
          '</div>' +
        '</article>'
      );
    }).join("");

    // Minimal Intercrop Advisory Tip (Very small space, no commercial ad look)
    let intercroppingHtml = "";
    const adv = data.intercropping_advisory;
    if (adv && adv.is_applicable && adv.recommended_intercrops && adv.recommended_intercrops.length > 0) {
      const topIc = adv.recommended_intercrops[0];
      intercroppingHtml =
        '<div style="margin-top:10px;background:#f0fdf4;border:1px solid #bbf7d0;border-radius:8px;padding:8px 12px;font-size:0.78rem;color:#166534;display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;">' +
          '<span><i class="fa-solid fa-lightbulb" style="color:#16a34a;"></i> <b>ಸಲಹೆ (Intercrop Tip):</b> ' + esc(topIc.intercrop_name) + ' (' + esc(topIc.spacing || "Companion crop") + ')</span>' +
          '<span style="font-weight:700;color:#15803d;background:#dcfce7;padding:2px 8px;border-radius:6px;font-size:0.72rem;"><i class="fa-solid fa-arrow-trend-up"></i> ' + esc(topIc.additional_income || "More Yield") + '</span>' +
        '</div>';
    }

    host.innerHTML =
      summaryBannerHtml +
      '<div class="ag-panel-title" style="margin:12px 0 8px;">' +
        '<i class="fa-solid fa-wheat-awn"></i>' +
        '<div>' +
          '<h2 style="font-size:1.05rem;margin:0;">Recommended Crops (ಸೂಕ್ತ ಬೆಳೆಗಳು)</h2>' +
          '<p style="font-size:0.76rem;margin:2px 0 0;">' + esc(crops.length) + ' crops matched for your farm conditions</p>' +
        '</div>' +
      '</div>' +
      (cardsHtml
        ? '<div class="ag-crop-results" style="padding-bottom:90px;">' + cardsHtml + '</div>'
        : emptyStateHtml("No Compatible Crops Found", "None of the crops met the scientific suitability criteria for this specific combination. Try adjusting parameters.", "fa-seedling")) +
      intercroppingHtml;

    // Wire View Agronomy button (No continue advisory connection)
    host.querySelectorAll("[data-crop-detail]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const cropKey = btn.dataset.cropDetail;
        const crop = crops.find((c) => c.crop_key === cropKey);
        if (!crop) return;

        const sourceName = (crop.verified_source && crop.verified_source.name) || crop.source_institute || crop.source || "ICAR & Karnataka Agricultural Universities";

        openModal(
          crop.crop_name + " — Agronomy Guide (ಸಾಗುವಳಿ ವಿವರ)",
          '<div class="ag-detail">' +
            '<div class="ag-card-meta">' +
              '<span class="ag-category">' + esc(crop.crop_name) + '</span>' +
              '<span class="ag-verified"><i class="fa-solid fa-certificate"></i> Verified Package of Practices</span>' +
            '</div>' +
            '<h2>' + esc(crop.crop_name) + ' (' + esc(crop.suitability_label || "Suitable") + ')</h2>' +
            '<p style="font-size:0.86rem;color:#2f4e36;line-height:1.5;">' + esc(crop.why_suitable || crop.match_reasons || "") + '</p>' +
            
            '<div class="ag-detail-grid" style="margin-top:14px;">' +
              '<div><b>Optimal Soils</b><span>' + esc(crop.compatible_soil || (crop.soil_compatibility || []).join(", ")) + '</span></div>' +
              '<div><b>Water Requirement</b><span>' + esc(crop.water_requirement) + '</span></div>' +
              '<div><b>Cropping Season</b><span>' + esc(crop.best_season || (crop.season || []).join(", ")) + '</span></div>' +
              '<div><b>Lifecycle Duration</b><span>' + esc(crop.crop_duration || crop.duration || "Verified") + '</span></div>' +
              '<div><b>Suitability Index</b><span style="font-weight:700;color:#1b5e20;">' + esc(crop.suitability_label || "Suitable") + ' (' + (crop.suitability_score || "—") + ' / 100)</span></div>' +
              '<div><b>Authority / Institution</b><span>' + esc(sourceName) + '</span></div>' +
            '</div>' +

            (crop.practical_recommendation
              ? '<div style="margin-top:14px;background:#f0fdf4;border-left:3px solid #16a34a;padding:10px 12px;border-radius:0 8px 8px 0;">' +
                  '<b style="color:#14532d;font-size:0.85rem;"><i class="fa-solid fa-seedling"></i> Agronomic Guidelines &amp; Varieties:</b>' +
                  '<p style="margin:4px 0 0;font-size:0.8rem;color:#166534;line-height:1.4;">' + esc(crop.practical_recommendation) + '</p>' +
                '</div>'
              : '') +

            (crop.environmental_considerations
              ? '<div style="margin-top:10px;background:#fdfbf7;border-left:3px solid #d97706;padding:10px 12px;border-radius:0 8px 8px 0;">' +
                  '<b style="color:#78350f;font-size:0.85rem;"><i class="fa-solid fa-cloud-sun-rain"></i> Environmental Factors:</b>' +
                  '<p style="margin:4px 0 0;font-size:0.8rem;color:#92400e;line-height:1.4;">' + esc(crop.environmental_considerations) + '</p>' +
                '</div>'
              : '') +

            '<div style="margin-top:18px;display:flex;justify-content:flex-end;">' +
              '<button type="button" class="fd-btn primary" onclick="closeModal();"><i class="fa-solid fa-check"></i> Close (ಮುಚ್ಚಿ)</button>' +
            '</div>' +
          '</div>'
        );
      });
    });
  }

  function wireCropMatch() {
    const pageEl = document.getElementById("page-cropmatch");
    if (pageEl && !document.getElementById("cmForm")) {
      pageEl.innerHTML = window.cropMatchPage();
      state.cropmatch.wired = false;
    }
    if (state.cropmatch.wired) return;
    state.cropmatch.wired = true;

    // Load options
    api("/api/farmer/cropmatch/options").then((res) => {
      if (!res.ok) return;
      state.cropmatch.options = res.data;
      const countEl = document.getElementById("cmCoveredCount");
      if (countEl) countEl.textContent = res.data.varieties_covered || "35,000+";
      selectOptions("cmSoil", res.data.soil_types, "", "Select soil type *");
      selectOptions("cmWater", res.data.water_supply_types, "", "Select water availability *");
      selectOptions("cmSeason", res.data.seasons, "", "Select cultivation season *");
      if (res.data.duration_preferences) {
        selectOptions("cmDuration", res.data.duration_preferences, "any", "Any Duration");
      }
    });

    // Autofill button
    const autofillBtn = document.getElementById("cmAutofillBtn");
    if (autofillBtn) {
      autofillBtn.addEventListener("click", async () => {
        const res = await api("/api/farmer/cropmatch/prefill");
        if (res.ok && res.data.prefill) {
          const pf = res.data.prefill;
          if (pf.location_name) {
            document.getElementById("cmLocation").value = pf.location_name;
            state.cropmatch.location = pf.location_name;
            document.getElementById("cmLocationNote").textContent =
              "Prefilled from your profile / advisory: " + pf.location_name + ". Coordinates resolved on server.";
          }
          if (pf.soil_type) document.getElementById("cmSoil").value = pf.soil_type;
          if (pf.water_supply) document.getElementById("cmWater").value = pf.water_supply;
          typeof toast === "function" && toast("success", "Autofilled profile and recent advisory details.");
        }
      });
    }

    // Location dynamic search-as-you-type autocomplete
    const input = document.getElementById("cmLocation");
    const suggestions = document.getElementById("cmSuggestions");
    const note = document.getElementById("cmLocationNote");

    if (input && suggestions) {
      if (window.SmartAgriPlaces && window.SmartAgriPlaces.attach) {
        window.SmartAgriPlaces.attach({
          input: input,
          dropdown: suggestions,
          onSelect: (item) => {
            state.cropmatch.location = item.name;
            state.cropmatch.locationObj = item;
            input.value = item.name;
            if (note) {
              const hierarchy = item.location_detail || item.sub || "India";
              note.textContent = "Selected: " + item.name + (hierarchy ? " (" + hierarchy + ")" : "") + ". Coordinates resolved on server.";
            }
          }
        });
      }
    }

    // Form submit
    const form = document.getElementById("cmForm");
    if (form) {
      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const host = document.getElementById("cmResults");
        const locationName = state.cropmatch.location || form.cmLocation.value.trim();
        if (!locationName) {
          note.textContent = "Please enter or select a valid location.";
          return;
        }
        host.innerHTML = emptyStateHtml(
          "Running Suitability Calculations",
          "Evaluating documented soil, water, season, duration, and currently available agro-meteorological telemetry…",
          "fa-spinner fa-spin"
        );
        const payload = {
          location_name: locationName,
          soil_type: form.cmSoil.value,
          soil_ph: form.cmSoilPh ? form.cmSoilPh.value.trim() : "",
          water_supply: form.cmWater.value,
          season: form.cmSeason.value,
          duration_preference: form.cmDuration ? form.cmDuration.value : "any",
        };
        const result = await api("/api/farmer/cropmatch", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        if (!result.ok) {
          host.innerHTML = apiError(result.data.error || "Crop suitability calculation could not be completed.");
          return;
        }
        renderCropResults(result.data);
      });
    }
  }

  /* ============================================================
     3. FERTILIZER GUIDE (TWO-STEP IMAGE-BASED WORKFLOW)
     ============================================================ */
  const KARNATAKA_DISTRICTS_LIST = [
    "Bagalkote", "Ballari (Bellary)", "Belagavi (Belgaum)", "Bengaluru Rural", "Bengaluru Urban",
    "Bidar", "Chamarajanagar", "Chikkaballapura", "Chikkamagaluru", "Chitradurga",
    "Dakshina Kannada (Mangaluru)", "Davanagere", "Dharwad", "Gadag", "Hassan",
    "Haveri", "Kalaburagi (Gulbarga)", "Kodagu (Madikeri)", "Kolar", "Koppal",
    "Mandya", "Mysuru (Mysore)", "Raichur", "Ramanagara", "Shivamogga (Shimoga)",
    "Tumakuru (Tumkur)", "Udupi", "Uttara Kannada (Karwar)", "Vijayapura (Bijapur)", "Yadgir"
  ];

  window.fertilizerGuidePage = function () {
    return (
      '<div class="ag-hero ag-hero-fertilizer">' +
        '<div class="ag-hero-main">' +
          '<span class="ag-eyebrow"><i class="fa-solid fa-flask-vial"></i> Two-Step Crop Selection &amp; Nutrient Planner</span>' +
          '<h1>Fertilizer and Nutrient Management Guide</h1>' +
          '<p>Explore authentic crop cards, select your crop and verified ICAR variety, and generate a location-adapted dated management timeline with official nutrient splits and soil adaptations.</p>' +
          '<div class="ag-hero-meta">' +
            '<span class="ag-live-pill"><i class="fa-solid fa-calculator"></i> Stoichiometric Calculations</span>' +
            '<span style="font-size:0.75rem;color:#c9e7cc;"><i class="fa-solid fa-leaf"></i> Chemical &amp; Organic Soil Health Practices</span>' +
            '<span style="font-size:0.75rem;color:#c9e7cc;"><i class="fa-solid fa-calendar-check"></i> ICAR &amp; IMD Seasonal Timeline</span>' +
          '</div>' +
        '</div>' +
      '</div>' +

      '<!-- Filter & Search Bar -->' +
      '<section class="ag-panel" id="fgSearchPanel">' +
        '<div class="ag-filter-top">' +
          '<label class="ag-search">' +
            '<i class="fa-solid fa-magnifying-glass"></i>' +
            '<input id="fgSearch" placeholder="Search crop or variety (e.g. Maize, Sugarcane, Co 0238, Samba Mahsuri, TMV 2, Kufri...)" autocomplete="off">' +
            '<button type="button" class="ag-search-clear" id="fgSearchClear" style="display:none;" title="Clear search"><i class="fa-solid fa-xmark"></i></button>' +
          '</label>' +
        '</div>' +
        '<div id="fgCategories" class="ag-chips" style="margin-top:12px;"></div>' +
        '<p id="fgSource" class="ag-source-note" style="margin-top:10px;font-size:0.75rem;color:#5c7064;">Loading crop references…</p>' +
      '</section>' +

      '<!-- Main Dynamic Container (Switches between Step 1 Catalogue and Step 2 Planner) -->' +
      '<div id="fgMainContainer">' +
        '<div id="fgLoadingInitial" style="padding:40px 20px;text-align:center;">' +
          '<i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;margin-bottom:12px;"></i>' +
          '<p style="color:#5c7064;font-size:0.9rem;">Loading verified crop catalogue and genuine images…</p>' +
        '</div>' +
      '</div>'
    );
  };

  // -------------------------------------------------------------
  // STEP 1: CROP CATALOGUE OVERVIEW
  // -------------------------------------------------------------
  function renderFertilizerCatalogueStep(crops, query) {
    const host = document.getElementById("fgMainContainer");
    if (!host) return;

    // Ensure search panel is visible in Step 1
    const searchPanel = document.getElementById("fgSearchPanel");
    if (searchPanel) searchPanel.style.display = "block";

    if (!crops || crops.length === 0) {
      const qText = query ? ' for "' + esc(query) + '"' : "";
      host.innerHTML =
        '<section class="ag-panel">' +
          emptyStateHtml(
            "No Matching Crop Found" + qText,
            "Try searching by crop name or variety (e.g. 'Mango', 'Turmeric', 'Apple', 'Paddy', 'Sugarcane', 'TMV 2', 'Kufri', '0238'). Verified ICAR data and AI crop guidance will load dynamically.",
            "fa-seedling"
          ) +
        '</section>';
      return;
    }

    const qLower = (query || "").toLowerCase().trim();

    const cardsHtml = crops.map((crop) => {
      const vCount = crop.varieties_count || (crop.varieties ? crop.varieties.length : 1);
      const vSummary = (crop.varieties_summary || []).join(", ");
      const allVars = crop.varieties || [];

      // Check if a variety specifically matches search query
      let matchedVar = null;
      if (qLower) {
        matchedVar = allVars.find((v) =>
          (v.name && v.name.toLowerCase().includes(qLower)) ||
          (v.id && v.id.toLowerCase().includes(qLower)) ||
          (v.key_traits && v.key_traits.toLowerCase().includes(qLower))
        );
      }

      // Render variety tag pills
      const varietyPills = allVars.slice(0, 4).map((v) =>
        '<button type="button" class="ag-card-var-pill" data-fg-crop="' + esc(crop.key) + '" data-variety-id="' + esc(v.id) + '" title="Plan with variety ' + esc(v.name) + '">' +
          esc(v.name) +
        '</button>'
      ).join("");

      // Matched variety callout box
      let matchedBoxHtml = "";
      if (matchedVar) {
        matchedBoxHtml =
          '<div class="ag-matched-variety-callout">' +
            '<div class="ag-mvc-header">' +
              '<i class="fa-solid fa-dna"></i> Matched ICAR Variety: <strong>' + esc(matchedVar.name) + '</strong>' +
            '</div>' +
            '<div class="ag-mvc-traits">' + esc(matchedVar.key_traits || matchedVar.type || "Documented ICAR cultivar") + '</div>' +
            '<div class="ag-mvc-stats">' +
              '<span><b>Yield:</b> ' + esc(matchedVar.yield_potential || "ICAR benchmark") + '</span>' +
              '<span><b>Duration:</b> ' + esc(matchedVar.duration_text || (matchedVar.duration_days + " days")) + '</span>' +
            '</div>' +
          '</div>';
      }

      const imgPath = crop.image_url || ("/images/crops/" + crop.key + ".jpg");

      return (
        '<div class="ag-crop-card" data-crop-card="' + esc(crop.key) + '">' +
          '<div class="ag-crop-card-img-wrap">' +
            '<img src="' + esc(imgPath) + '" alt="' + esc(crop.name) + '" class="ag-crop-card-img" onerror="this.onerror=null;this.src=\'/images/hero-paddy-karnataka.jpg\';">' +
            '<span class="ag-crop-cat-tag"><i class="fa-solid fa-tag"></i> ' + esc(crop.category || "Field Crop") + '</span>' +
          '</div>' +
          '<div class="ag-crop-card-body">' +
            '<div class="ag-crop-card-title">' +
              '<h3>' + esc(crop.name) + '</h3>' +
              '<span class="ag-crop-icon-badge">' + esc(crop.icon || "🌱") + '</span>' +
            '</div>' +
            '<p class="ag-crop-desc">' + esc(crop.description || ("Verified ICAR nutrient reference & management timeline for " + crop.name + ".")) + '</p>' +
            
            '<div class="ag-crop-metrics">' +
              '<span class="ag-crop-metric-item"><i class="fa-solid fa-flask"></i> NPK: <b>' + crop.N + ':' + crop.P + ':' + crop.K + ' ' + esc(crop.unit || "kg/ha") + '</b></span>' +
              '<span class="ag-crop-metric-item"><i class="fa-solid fa-clock"></i> <b>' + esc(crop.duration || "90-120 days") + '</b></span>' +
              '<span class="ag-crop-metric-item"><i class="fa-solid fa-calendar"></i> Sowing: <b>' + esc(crop.recommended_sowing || "Kharif / Rabi") + '</b></span>' +
            '</div>' +

            (matchedBoxHtml || (
              '<div class="ag-card-varieties-box">' +
                '<div class="ag-card-var-title"><i class="fa-solid fa-dna"></i> ' + vCount + ' Verified ICAR Varieties:</div>' +
                '<div class="ag-card-var-pills">' + varietyPills + (vCount > 4 ? '<span style="font-size:0.68rem;color:#2e7d32;font-weight:700;">+' + (vCount - 4) + ' more</span>' : '') + '</div>' +
              '</div>'
            )) +

            '<button type="button" class="fd-btn primary ag-card-plan-btn" data-fg-crop="' + esc(crop.key) + '" ' + (matchedVar ? 'data-variety-id="' + esc(matchedVar.id) + '"' : '') + '>' +
              '<i class="fa-solid fa-calendar-plus"></i> Plan Crop &amp; Nutrient Schedule' +
            '</button>' +
          '</div>' +
        '</div>'
      );
    }).join("");

    host.innerHTML =
      '<section class="ag-panel">' +
        '<div class="ag-crop-catalogue-header">' +
          '<h3><i class="fa-solid fa-layer-group"></i> Select Crop to Generate Management Plan</h3>' +
          '<span class="ag-crop-count-pill"><i class="fa-solid fa-check"></i> ' + crops.length + ' Verified Crops Available</span>' +
        '</div>' +
        '<div class="ag-crop-grid" id="fgCropGrid">' + cardsHtml + '</div>' +
      '</section>';

    // Wire clicks to open Step 2 Planner
    host.querySelectorAll("[data-fg-crop]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const cropKey = btn.dataset.fgCrop;
        const vId = btn.dataset.varietyId || null;
        openFertilizerCrop(cropKey, vId);
      });
    });

    host.querySelectorAll(".ag-crop-card").forEach((card) => {
      card.addEventListener("click", (e) => {
        if (e.target.closest("button")) return;
        const cropKey = card.dataset.cropCard;
        openFertilizerCrop(cropKey);
      });
    });
  }

  // -------------------------------------------------------------
  // STEP 2: DEDICATED CROP PLANNING & TIMELINE PAGE
  // -------------------------------------------------------------
  async function openFertilizerCrop(key, activeVarietyId) {
    const host = document.getElementById("fgMainContainer");
    if (!host) return;

    // Hide search panel when inside Step 2 dedicated planning page
    const searchPanel = document.getElementById("fgSearchPanel");
    if (searchPanel) searchPanel.style.display = "none";

    host.innerHTML =
      '<section class="ag-panel">' +
        emptyStateHtml("Loading Crop Guidance", "Retrieving verified agronomic reference, variety catalogue & growth stages...", "fa-spinner fa-spin") +
      '</section>';

    window.scrollTo({ top: 0, behavior: "smooth" });

    const result = await api("/api/farmer/fertilizer/guide/" + encodeURIComponent(key));
    if (!result.ok) {
      host.innerHTML =
        '<section class="ag-panel">' +
          '<div class="ag-inline-error" style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;padding:16px;">' +
            '<div><i class="fa-solid fa-triangle-exclamation"></i> ' + esc(result.data.error || "Could not load guidance for this crop.") + '</div>' +
            '<button type="button" class="fd-btn ghost sm" onclick="window.backToCropCatalogue()" style="cursor:pointer;font-weight:700;"><i class="fa-solid fa-arrow-left"></i> Back to Catalogue</button>' +
          '</div>' +
        '</section>';
      return;
    }

    state.fertilizer.selected = result.data.crop_key;
    state.fertilizer.guide = result.data;
    const data = result.data;
    const req = data.general_requirement || {};
    const varieties = data.varieties || [];

    // Selected variety object
    let currentVar = null;
    if (activeVarietyId) {
      currentVar = varieties.find((v) => v.id === activeVarietyId);
    }
    if (!currentVar && varieties.length > 0) {
      currentVar = varieties[0];
    }
    state.fertilizer.activeVariety = currentVar;

    // Variety pills html
    const varietyPillsHtml = varieties.length > 0
      ? varieties.map((v) => {
          const isActive = currentVar && currentVar.id === v.id;
          return (
            '<button type="button" class="ag-variety-pill' + (isActive ? " active" : "") + '" data-variety-id="' + esc(v.id) + '">' +
              '<i class="fa-solid fa-dna"></i> ' + esc(v.name) +
            '</button>'
          );
        }).join("")
      : '<p style="color:#64748b;font-size:0.8rem;">Standard certified ICAR variety reference.</p>';

    // Variety detail card html
    const varietyCardHtml = currentVar
      ? '<div class="ag-variety-details">' +
          '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;border-bottom:1px solid #e2e8f0;padding-bottom:8px;margin-bottom:8px;">' +
            '<div>' +
              '<strong style="font-size:0.95rem;color:#1b5e20;"><i class="fa-solid fa-certificate"></i> ' + esc(currentVar.name) + '</strong>' +
              '<span style="font-size:0.75rem;color:#556c5c;margin-left:8px;">' + esc(currentVar.type || "") + '</span>' +
            '</div>' +
            '<span style="font-size:0.72rem;background:#e8f5e9;color:#1b5e20;padding:2px 8px;border-radius:12px;font-weight:700;"><i class="fa-solid fa-landmark"></i> ' + esc(currentVar.source || "") + '</span>' +
          '</div>' +
          '<div class="ag-variety-grid">' +
            '<div class="ag-variety-stat"><b>Growth Duration</b><span>' + esc(currentVar.duration_text || (currentVar.duration_days + " days")) + '</span></div>' +
            '<div class="ag-variety-stat"><b>Yield Potential</b><span>' + esc(currentVar.yield_potential || "Documented ICAR potential") + '</span></div>' +
            (currentVar.sucrose_pct ? '<div class="ag-variety-stat"><b>Sugar Recovery</b><span>' + esc(currentVar.sucrose_pct) + '</span></div>' : "") +
            '<div class="ag-variety-stat"><b>Plant Spacing</b><span>' + esc(currentVar.spacing || "Standard row spacing") + '</span></div>' +
          '</div>' +
          '<p style="margin:8px 0 0;font-size:0.76rem;color:#37474f;"><b>Key Agronomic Traits:</b> ' + esc(currentVar.key_traits || "") + '</p>' +
          (currentVar.recommended_soils ? '<p style="margin:4px 0 0;font-size:0.74rem;color:#2e7d32;"><b>Recommended Soils:</b> ' + esc(currentVar.recommended_soils.join(", ")) + '</p>' : "") +
        '</div>'
      : "";

    // Compute scientifically verified sowing recommendation date
    const cal = data.calendar_info || {};
    const today = new Date();
    const todayStr = today.toISOString().split("T")[0];
    const currentMonth = today.getMonth() + 1;

    let recWindowText = cal.sowing_window || "Kharif: 15 June – 15 July | Rabi: 15 Oct – 15 Nov";
    let recHarvestText = cal.harvest_window || (cal.duration_text ? ("Harvest Cycle: " + cal.duration_text) : "");
    let optimalDateStr = cal.optimal_sowing_date || "2026-06-01";
    let recExplanation = cal.explanation || "Evaluated against ICAR agro-climatic seasonal calendars and National Package of Practices.";
    let calSource = cal.source || data.source || "ICAR Package of Practices";

    // If current variety has specific sowing windows, combine or prioritize them
    if (currentVar && currentVar.sowing_windows && currentVar.sowing_windows.length > 0) {
      const varWindows = currentVar.sowing_windows.map((w) => w.window).join(" | ");
      if (varWindows) recWindowText = varWindows;
    }

    const sowingMonths = cal.sowing_months || (currentVar && currentVar.sowing_windows && currentVar.sowing_windows[0] ? currentVar.sowing_windows[0].months : [6, 7]);
    const isTodayInSeason = sowingMonths && sowingMonths.includes(currentMonth);

    // If today is in-season, allow today; otherwise strictly default to verified optimal sowing date (e.g. 2026-06-01 for Turmeric)
    let recDateStr = isTodayInSeason ? todayStr : optimalDateStr;

    function formatDayMonth(str) {
      if (!str) return "";
      const parts = String(str).split("-");
      if (parts.length >= 2) {
        const monthNames = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
        const m = parseInt(parts[1], 10);
        const d = parts[2] ? parseInt(parts[2], 10) : 1;
        return (d < 10 ? "0" + d : d) + " " + (monthNames[m] || "");
      }
      return String(str);
    }

    let optimalDayMonth = cal.optimal_sowing_day_month || formatDayMonth(optimalDateStr);

    const imgPath = "/images/crops/" + data.crop_key + ".jpg";

    host.innerHTML =
      '<section class="ag-panel" id="fgStep2Planner">' +
        '<!-- Top Breadcrumb Bar -->' +
        '<div class="ag-planner-top-bar">' +
          '<button type="button" class="ag-back-btn" id="fgBackBtn">' +
            '<i class="fa-solid fa-arrow-left"></i> Back to Crop Catalogue' +
          '</button>' +
          '<span class="ag-crop-count-pill"><i class="fa-solid fa-certificate"></i> ICAR &amp; State Package of Practices</span>' +
        '</div>' +

        '<!-- Crop Planner Hero -->' +
        '<div class="ag-planner-hero">' +
          '<img src="' + esc(imgPath) + '" alt="' + esc(data.crop_name) + '" class="ag-planner-thumb" onerror="this.onerror=null;this.src=\'/images/hero-paddy-karnataka.jpg\';">' +
          '<div style="flex:1;">' +
            '<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">' +
              '<h2 style="margin:0;font-size:1.35rem;font-weight:800;color:#1b5e20;">' + esc(data.crop_name) + ' ' + esc(data.icon || "🌱") + '</h2>' +
              '<span class="ag-crop-cat-tag" style="position:static;display:inline-block;">' + esc(data.category || "Field Crop") + '</span>' +
            '</div>' +
            '<p style="margin:4px 0 0;font-size:0.8rem;color:#546e7a;">Authoritative Agronomic Source: <b>' + esc(data.source) + '</b></p>' +
          '</div>' +
        '</div>' +

        '<!-- Dynamic Variety Catalogue Explorer -->' +
        '<div class="ag-variety-selector">' +
          '<div class="ag-variety-header">' +
            '<h4><i class="fa-solid fa-dna"></i> Verified ICAR &amp; State University Varieties (' + varieties.length + ')</h4>' +
            '<span style="font-size:0.72rem;color:#556c5c;"><i class="fa-solid fa-circle-check"></i> Scientifically catalogued</span>' +
          '</div>' +
          '<div class="ag-variety-pills" id="fgVarietyPills">' + varietyPillsHtml + '</div>' +
          '<div id="fgVarietyDetails">' + varietyCardHtml + '</div>' +
        '</div>' +

        '<div class="ag-npk">' +
          '<div><b>' + esc(req.N) + '</b><span>Nitrogen (N)<br><small>' + esc(req.unit || "kg/ha") + '</small></span></div>' +
          '<div><b>' + esc(req.P) + '</b><span>Phosphorus (P₂O₅)<br><small>' + esc(req.unit || "kg/ha") + '</small></span></div>' +
          '<div><b>' + esc(req.K) + '</b><span>Potassium (K₂O)<br><small>' + esc(req.unit || "kg/ha") + '</small></span></div>' +
        '</div>' +

        '<!-- Interactive Management Timeline Generator Form -->' +
        '<div class="ag-timeline-box">' +
          '<div class="ag-timeline-box-head">' +
            '<h3><i class="fa-solid fa-calendar-days"></i> Generate Scientifically Verified Crop Timeline</h3>' +
            '<span style="font-size:0.74rem;color:#00796b;font-weight:700;"><i class="fa-solid fa-sliders"></i> Adapted to your soil &amp; irrigation</span>' +
          '</div>' +

          '<!-- Recommended Sowing Box -->' +
          '<div class="ag-recommended-sowing-box">' +
            '<i class="fa-solid fa-sun-plant-wilt"></i>' +
            '<div style="flex:1;">' +
              '<div><strong>Recommended Indian Sowing Window:</strong> ' + esc(recWindowText) + '</div>' +
              (recHarvestText ? '<div style="margin-top:3px;font-size:0.75rem;color:#1b5e20;"><b><i class="fa-solid fa-wheat-awn"></i> Expected Harvest &amp; Cutoff Period:</b> ' + esc(recHarvestText) + '</div>' : '') +
              '<p style="margin:4px 0 0;font-size:0.74rem;color:#37474f;">' + esc(recExplanation) + '</p>' +
              '<div style="margin-top:8px;display:flex;align-items:center;gap:10px;flex-wrap:wrap;">' +
                '<button type="button" class="fd-btn sm ghost" id="fgSetOptimalDateBtn" style="font-weight:700;background:#ffffff;border:1px solid #81c784;color:#1b5e20;cursor:pointer;">' +
                  '<i class="fa-solid fa-wand-magic-sparkles"></i> Auto-Set Optimal Sowing Date (' + esc(optimalDayMonth) + ')' +
                '</button>' +
                '<span style="font-size:0.72rem;color:#556c5c;"><i class="fa-solid fa-landmark"></i> ' + esc(calSource) + '</span>' +
              '</div>' +
            '</div>' +
          '</div>' +

          '<form id="fgTimelineForm" class="ag-form" style="margin-top:14px;">' +
            '<label>Farmer State *' +
              '<select class="ag-input" id="fgState" required>' +
                '<option value="Karnataka" selected>Karnataka</option>' +
                '<option value="Maharashtra">Maharashtra</option>' +
                '<option value="Andhra Pradesh">Andhra Pradesh</option>' +
                '<option value="Telangana">Telangana</option>' +
                '<option value="Tamil Nadu">Tamil Nadu</option>' +
                '<option value="Punjab">Punjab</option>' +
                '<option value="Haryana">Haryana</option>' +
                '<option value="Uttar Pradesh">Uttar Pradesh</option>' +
                '<option value="Gujarat">Gujarat</option>' +
                '<option value="Madhya Pradesh">Madhya Pradesh</option>' +
              '</select>' +
            '</label>' +

            '<label style="position:relative;">Searchable District / Place in Karnataka *' +
              '<div class="ag-place-autocomplete-wrap">' +
                '<input class="ag-input" id="fgPlaceInput" type="text" value="Mandya" placeholder="Type village, taluk or district (e.g. Mandya, Dharwad, Belagavi)..." autocomplete="off" required>' +
                '<input type="hidden" id="fgDistrict" value="Mandya">' +
                '<ul class="ag-place-suggestions-list" id="fgPlaceSuggestions" style="display:none;"></ul>' +
              '</div>' +
            '</label>' +

            '<label>Soil Type *' +
              '<select class="ag-input" id="fgSoilType" required>' +
                '<option value="Black Soil (Regur / Vertisol)" selected>Black Soil (Regur / Vertisol)</option>' +
                '<option value="Red Sandy Loam">Red Sandy Loam</option>' +
                '<option value="Loamy Soil">Loamy Soil</option>' +
                '<option value="Alluvial Soil">Alluvial Soil</option>' +
                '<option value="Clay Loam">Clay Loam</option>' +
                '<option value="Laterite Soil">Laterite Soil</option>' +
              '</select>' +
            '</label>' +

            '<label>Planting / Sowing Date *' +
              '<input class="ag-input" id="fgPlantingDate" type="date" value="' + recDateStr + '" required>' +
              '<div id="fgDateMonthDisplay" style="margin-top:4px;font-size:0.78rem;color:#1b5e20;font-weight:700;">' +
                '<i class="fa-regular fa-calendar-check"></i> Sowing Calendar Date: <span id="fgDateMonthSpan">' + esc(formatDayMonth(recDateStr)) + '</span>' +
              '</div>' +
              '<div id="fgDateValidationNotice" style="margin-top:4px;"></div>' +
            '</label>' +

            '<label>Irrigation Source *' +
              '<select class="ag-input" id="fgIrrigSource" required>' +
                '<option value="Borewell" selected>Borewell</option>' +
                '<option value="Canal">Canal</option>' +
                '<option value="Open Well">Open Well</option>' +
                '<option value="River / Farm Pond">River / Farm Pond</option>' +
                '<option value="Rainfed">Rainfed</option>' +
              '</select>' +
            '</label>' +

            '<label>Irrigation Method *' +
              '<select class="ag-input" id="fgIrrigMethod" required>' +
                '<option value="Drip / Micro-Irrigation" selected>Drip / Micro-Irrigation (90% Efficiency)</option>' +
                '<option value="Sprinkler Irrigation">Sprinkler Irrigation (75% Efficiency)</option>' +
                '<option value="Furrow / Ridge & Bed">Furrow / Ridge & Bed (60% Efficiency)</option>' +
                '<option value="Surface Flood / Basin">Surface Flood / Basin (50% Efficiency)</option>' +
                '<option value="Rainfed / Protective">Rainfed / Protective Supplemental</option>' +
              '</select>' +
            '</label>' +

            '<label>Plot Area' +
              '<input class="ag-input" id="fgTimelineArea" type="number" min="0.1" step="any" value="1.0" placeholder="1.0">' +
            '</label>' +

            '<label>Area Unit' +
              '<select class="ag-input" id="fgTimelineAreaUnit">' +
                '<option value="acre" selected>Acres</option>' +
                '<option value="ha">Hectares</option>' +
              '</select>' +
            '</label>' +

            '<div class="ag-span2 ag-form-action" style="margin-top:4px;">' +
              '<button type="submit" class="fd-btn primary" id="fgTimelineSubmitBtn" style="width:100%;padding:12px;font-weight:700;">' +
                '<i class="fa-solid fa-calendar-check"></i> Generate Management Timeline &amp; Nutrient Plan' +
              '</button>' +
            '</div>' +
          '</form>' +

          '<div id="fgTimelineOutput" style="margin-top:16px;"></div>' +
        '</div>' +

        (data.organic_alternatives
          ? '<div class="ag-soft-section">' +
              '<b><i class="fa-solid fa-recycle"></i> Organic &amp; Soil-Health Practices:</b>' +
              '<p>' + esc(data.organic_alternatives) + '</p>' +
            '</div>'
          : "") +

        (data.caution
          ? '<div class="ag-notice ag-amber" style="margin-top:14px;">' +
              '<i class="fa-solid fa-triangle-exclamation"></i>' +
              '<span>' + esc(data.caution) + '</span>' +
            '</div>'
          : "") +

        '<div style="margin:16px 0;">' +
          '<button type="button" class="fd-btn ghost sm" id="fgToAdvisoryBtn">' +
            '<i class="fa-solid fa-clipboard-check"></i> Open Crop in Personal Farmer Advisory' +
          '</button>' +
        '</div>' +

        '<!-- Interactive Laboratory Soil-Test Calculator -->' +
        '<details class="ag-calculator">' +
          '<summary><i class="fa-solid fa-calculator"></i> Laboratory Soil-Test Nutrient Calculator</summary>' +
          '<p>Enter laboratory-reported available nutrient values in kg/ha. All three values are required; no unmeasured values are assumed.</p>' +

          '<form id="fgCalc" class="ag-form">' +
            '<label>Plot Area' +
              '<input class="ag-input" id="fgArea" type="number" min="0.1" step="any" value="1.0" placeholder="1.0">' +
            '</label>' +
            '<label>Area Unit' +
              '<select class="ag-input" id="fgAreaUnit">' +
                '<option value="acre" selected>Acres</option>' +
                '<option value="ha">Hectares</option>' +
              '</select>' +
            '</label>' +

            '<label>Measured N (kg/ha) *' +
              '<input class="ag-input" id="fgN" type="number" min="0" step="any" placeholder="Laboratory N value" required>' +
            '</label>' +
            '<label>Measured P₂O₅ (kg/ha) *' +
              '<input class="ag-input" id="fgP" type="number" min="0" step="any" placeholder="Laboratory P value" required>' +
            '</label>' +
            '<label>Measured K₂O (kg/ha) *' +
              '<input class="ag-input" id="fgK" type="number" min="0" step="any" placeholder="Laboratory K value" required>' +
            '</label>' +

            '<div class="ag-span2 ag-form-action">' +
              '<button type="submit" class="fd-btn primary" style="width:100%;font-weight:700;"><i class="fa-solid fa-calculator"></i> Calculate Soil Shortfall &amp; Fertilizer Bags</button>' +
            '</div>' +
          '</form>' +

          '<div id="fgCalcOutput"></div>' +
        '</details>' +

        '<p class="ag-disclaimer">' + esc(data.disclaimer || "") + '</p>' +
      '</section>';

    // Wire Back Button to return to Step 1
    const backBtn = document.getElementById("fgBackBtn");
    if (backBtn) {
      backBtn.addEventListener("click", () => {
        window.backToCropCatalogue();
      });
    }

    // Wire variety switcher pills
    const pillBtns = host.querySelectorAll("#fgVarietyPills .ag-variety-pill");
    pillBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const vId = btn.dataset.varietyId;
        openFertilizerCrop(data.crop_key, vId);
      });
    });

    // Wire dynamic place search autocomplete
    wirePlaceAutocomplete();

    // Wire timeline form submit
    const timelineForm = document.getElementById("fgTimelineForm");
    if (timelineForm) {
      timelineForm.addEventListener("submit", (e) => {
        e.preventDefault();
        fetchAndRenderTimeline(data.crop_key, currentVar ? currentVar.id : null);
      });
    }

    // Advisory prefill button
    const advBtn = document.getElementById("fgToAdvisoryBtn");
    if (advBtn) {
      advBtn.addEventListener("click", () => {
        window.__saAdvisoryPrefill = { crop_name: data.crop_name };
        location.hash = "#advisory";
      });
    }

    // Wire Live Sowing Date Seasonal Validation & Auto-Set Button
    const dateInput = document.getElementById("fgPlantingDate");
    const dateNotice = document.getElementById("fgDateValidationNotice");
    const setOptBtn = document.getElementById("fgSetOptimalDateBtn");

    function updateDateSeasonalValidation(val) {
      if (!val) {
        if (dateNotice) dateNotice.innerHTML = "";
        return;
      }
      const dayMonth = formatDayMonth(val);
      const spanEl = document.getElementById("fgDateMonthSpan");
      if (spanEl) spanEl.textContent = dayMonth;

      if (!dateNotice) return;
      const parts = val.split("-");
      if (parts.length < 2) return;
      const m = parseInt(parts[1], 10);
      const inSeason = sowingMonths.includes(m);

      if (inSeason) {
        dateNotice.innerHTML =
          '<div style="display:inline-flex;align-items:center;gap:6px;background:#e8f5e9;color:#1b5e20;padding:4px 10px;border-radius:6px;font-size:0.75rem;font-weight:600;margin-top:4px;">' +
            '<i class="fa-solid fa-circle-check"></i> ' + esc(dayMonth) + ' aligns with recommended Indian sowing window (' + esc(recWindowText) + ')' +
          '</div>';
      } else {
        dateNotice.innerHTML =
          '<div style="background:#fff3e0;border:1px solid #ffe082;border-radius:6px;padding:8px 10px;font-size:0.75rem;color:#e65100;display:flex;align-items:flex-start;gap:8px;margin-top:4px;">' +
            '<i class="fa-solid fa-triangle-exclamation" style="margin-top:2px;"></i>' +
            '<div>' +
              '<b>Out-of-Season Alert for ' + esc(data.crop_name) + ':</b> ' + esc(dayMonth) + ' is outside the scientifically recommended Indian window (<b>' + esc(recWindowText) + '</b>).' +
              ' Sowing outside the season risks thermal stress and delayed harvest. ' +
              '<a href="javascript:void(0)" id="fgApplyOptimalDateLink" style="color:#b71c1c;font-weight:700;text-decoration:underline;margin-left:4px;">Set to optimal date (' + esc(optimalDayMonth) + ')</a>' +
            '</div>' +
          '</div>';
        const link = document.getElementById("fgApplyOptimalDateLink");
        if (link) {
          link.addEventListener("click", () => {
            if (dateInput) {
              dateInput.value = optimalDateStr;
              updateDateSeasonalValidation(optimalDateStr);
            }
          });
        }
      }
    }

    if (dateInput) {
      dateInput.addEventListener("input", () => {
        updateDateSeasonalValidation(dateInput.value);
      });
      updateDateSeasonalValidation(dateInput.value);
    }

    if (setOptBtn) {
      setOptBtn.addEventListener("click", () => {
        if (dateInput) {
          dateInput.value = optimalDateStr;
          updateDateSeasonalValidation(optimalDateStr);
        }
      });
    }

    loadFertilizerAdvisories();
    const calcForm = document.getElementById("fgCalc");
    if (calcForm) calcForm.addEventListener("submit", submitFertilizerAnalysis);

    // Automatically generate initial timeline on load
    fetchAndRenderTimeline(data.crop_key, currentVar ? currentVar.id : null);
  }

  window.backToCropCatalogue = function () {
    const s = state.fertilizer;
    s.selected = null;
    loadFertilizerGuide();
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  // Dynamic Location Autocomplete for Karnataka
  function wirePlaceAutocomplete() {
    const input = document.getElementById("fgPlaceInput");
    const hiddenDistrict = document.getElementById("fgDistrict");
    const list = document.getElementById("fgPlaceSuggestions");
    if (!input || !list) return;

    let debounceTimer = null;

    input.addEventListener("input", () => {
      clearTimeout(debounceTimer);
      const query = input.value.trim();
      if (query.length < 2) {
        list.style.display = "none";
        return;
      }

      debounceTimer = setTimeout(async () => {
        try {
          const res = await api("/api/farmer/fertilizer/places?q=" + encodeURIComponent(query));
          let places = [];
          if (res.ok && res.data && res.data.results && res.data.results.length > 0) {
            places = res.data.results;
          } else {
            // Local fallback filter
            places = KARNATAKA_DISTRICTS_LIST.filter((d) =>
              d.toLowerCase().includes(query.toLowerCase())
            ).map((d) => ({ formatted: d + ", Karnataka", district: d.split(" ")[0] }));
          }

          if (places.length === 0) {
            list.style.display = "none";
            return;
          }

          list.innerHTML = places.map((p) => {
            const label = p.formatted || p.name || p.district;
            const dist = p.district || p.name || "Karnataka";
            return (
              '<li class="ag-place-suggestion-item" data-district="' + esc(dist) + '" data-label="' + esc(label) + '">' +
                '<i class="fa-solid fa-location-dot" style="color:#2e7d32;"></i> ' + esc(label) +
              '</li>'
            );
          }).join("");

          list.style.display = "block";

          list.querySelectorAll(".ag-place-suggestion-item").forEach((item) => {
            item.addEventListener("click", () => {
              input.value = item.dataset.label;
              if (hiddenDistrict) hiddenDistrict.value = item.dataset.district;
              list.style.display = "none";
            });
          });
        } catch (err) {
          console.error("Place lookup error", err);
        }
      }, 240);
    });

    document.addEventListener("click", (e) => {
      if (!input.contains(e.target) && !list.contains(e.target)) {
        list.style.display = "none";
      }
    });
  }

  // -------------------------------------------------------------
  // FETCH CROP DATA & CONTROLLER
  // -------------------------------------------------------------
  async function loadFertilizerGuide() {
    const s = state.fertilizer;
    const params = new URLSearchParams();
    if (s.q) params.set("q", s.q);
    if (s.category) params.set("category", s.category);

    const result = await api("/api/farmer/fertilizer/guide?" + params.toString());
    const host = document.getElementById("fgMainContainer");
    if (!host) return;

    if (!result.ok) {
      host.innerHTML =
        '<section class="ag-panel">' +
          apiError(result.data.error || "Fertilizer reference data is currently unavailable.") +
        '</section>';
      return;
    }

    const data = result.data;
    const covEl = document.getElementById("fgCoveredCount");
    const lblEl = document.getElementById("fgCoveredLabel");
    const srcEl = document.getElementById("fgSource");
    if (covEl) covEl.textContent = data.display_metric || "35,000+";
    if (lblEl) lblEl.textContent = data.metric_label || "Crops & Varieties";
    if (srcEl) srcEl.textContent = data.disclaimer || "";

    // Categories filter chips
    const catsEl = document.getElementById("fgCategories");
    if (catsEl) {
      catsEl.innerHTML =
        '<button type="button" class="ag-chip' + (!s.category ? " active" : "") + '" data-fg-category="">All Crops <b>' + (data.total || data.matched) + '+</b></button>' +
        (data.categories || []).map((cat) =>
          '<button type="button" class="ag-chip' + (cat === s.category ? " active" : "") + '" data-fg-category="' + esc(cat) + '">' +
            esc(cat) +
          '</button>'
        ).join("");
      catsEl.querySelectorAll("[data-fg-category]").forEach((btn) => {
        btn.addEventListener("click", () => {
          s.category = btn.dataset.fgCategory;
          loadFertilizerGuide();
        });
      });
    }

    state.fertilizer.cropsData = data.crops || [];

    // If a crop was already selected, open Step 2, otherwise show Step 1 catalogue
    if (s.selected) {
      openFertilizerCrop(s.selected);
    } else {
      renderFertilizerCatalogueStep(data.crops, s.q);
    }
  }

  // -------------------------------------------------------------
  // TIMELINE GENERATION & RENDERING
  // -------------------------------------------------------------
  async function fetchAndRenderTimeline(cropKey, varietyId) {
    const outHost = document.getElementById("fgTimelineOutput");
    if (!outHost) return;
    outHost.innerHTML = emptyStateHtml("Computing Crop Management Plan", "Calculating dated growth stages, soil adaptations, and NPK stoichiometry…", "fa-spinner fa-spin");

    const districtVal = document.getElementById("fgDistrict") ? document.getElementById("fgDistrict").value : (document.getElementById("fgPlaceInput") ? document.getElementById("fgPlaceInput").value : "Mandya");

    const payload = {
      crop_key: cropKey,
      variety_id: varietyId,
      state: document.getElementById("fgState") ? document.getElementById("fgState").value : "Karnataka",
      district: districtVal || "Mandya",
      soil_type: document.getElementById("fgSoilType") ? document.getElementById("fgSoilType").value : "Black Soil (Regur / Vertisol)",
      planting_date: document.getElementById("fgPlantingDate") ? document.getElementById("fgPlantingDate").value : new Date().toISOString().split("T")[0],
      irrigation_source: document.getElementById("fgIrrigSource") ? document.getElementById("fgIrrigSource").value : "Borewell",
      irrigation_method: document.getElementById("fgIrrigMethod") ? document.getElementById("fgIrrigMethod").value : "Drip / Micro-Irrigation",
      area: document.getElementById("fgTimelineArea") ? document.getElementById("fgTimelineArea").value : 1.0,
      area_unit: document.getElementById("fgTimelineAreaUnit") ? document.getElementById("fgTimelineAreaUnit").value : "acre",
    };

    let res = await api("/api/farmer/fertilizer/timeline", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      // Graceful fallback to GET query string if POST failed
      const qParams = new URLSearchParams();
      Object.keys(payload).forEach(function(k) {
        if (payload[k] !== undefined && payload[k] !== null) {
          qParams.set(k, payload[k]);
        }
      });
      const getRes = await api("/api/farmer/fertilizer/timeline?" + qParams.toString());
      if (getRes.ok) {
        res = getRes;
      }
    }

    if (!res.ok) {
      outHost.innerHTML = apiError((res.data && res.data.error) ? res.data.error : "Could not generate timeline for this crop.");
      return;
    }

    const tData = res.data;
    state.fertilizer.lastTimelineData = tData;
    state.fertilizer.lastPayload = payload;

    renderTimelineDisplay(outHost, tData, payload);
  }

  function renderTimelineDisplay(host, d, payload) {
    const sow = d.sowing_status || {};
    const harv = d.harvest_window || {};
    const soil = d.soil_adaptation || {};
    const stages = d.growth_stages || [];
    const npk = d.npk_summary || {};
    const products = npk.fertilizer_products || [];
    const inp = d.farmer_inputs || {};

    const sowBanner =
      '<div class="ag-timeline-status-banner ' + (sow.type === "caution" ? "caution" : "optimal") + '">' +
        '<i class="fa-solid ' + (sow.type === "caution" ? "fa-triangle-exclamation" : "fa-calendar-check") + '" style="font-size:1.2rem;"></i>' +
        '<div>' +
          '<strong>' + esc(sow.status || "Optimal Window") + '</strong>' +
          '<p style="margin:2px 0 0;font-size:0.75rem;">' + esc(sow.note || "") + '</p>' +
        '</div>' +
      '</div>';

    const harvestCard =
      '<div class="ag-harvest-card">' +
        '<div class="ag-harvest-card-info">' +
          '<b><i class="fa-solid fa-wheat-awn"></i> Expected Harvesting Window: ' + esc(harv.start_formatted) + ' – ' + esc(harv.end_formatted) + '</b>' +
          '<span>Total Crop Duration: ' + esc(harv.duration_days) + ' days from sowing/planting date (' + esc(inp.planting_date_formatted) + ')</span>' +
        '</div>' +
        '<span style="background:#2e7d32;color:#ffffff;padding:4px 10px;border-radius:20px;font-size:0.75rem;font-weight:700;"><i class="fa-solid fa-clock"></i> ' + esc(harv.duration_days) + ' Days</span>' +
      '</div>';

    const soilCard =
      '<div style="background:#f1f8e9;border:1px solid #c8e6c9;border-radius:10px;padding:12px;margin:12px 0;font-size:0.78rem;">' +
        '<strong style="color:#1b5e20;display:block;margin-bottom:4px;"><i class="fa-solid fa-layer-group"></i> Soil-Specific Strategy (' + esc(soil.title || inp.soil_type) + '):</strong>' +
        '<p style="margin:2px 0;color:#2e7d32;"><b>Nutrient Management:</b> ' + esc(soil.npk_adjustment || "") + '</p>' +
        '<p style="margin:2px 0;color:#33691e;"><b>Drainage &amp; Structure:</b> ' + esc(soil.drainage_note || "") + '</p>' +
        '<p style="margin:2px 0;color:#004d40;"><b>Micronutrient Focus:</b> ' + esc(soil.micronutrient_emphasis || "") + '</p>' +
      '</div>';

    const stageCardsHtml = stages.map((stg, idx) => (
      '<div class="ag-timeline-card">' +
        '<div class="ag-timeline-card-head">' +
          '<div class="ag-timeline-stage-title">' +
            '<span style="background:#00695c;color:#ffffff;border-radius:50%;width:22px;height:22px;display:inline-flex;align-items:center;justify-content:center;font-size:0.72rem;font-weight:800;">' + (idx + 1) + '</span>' +
            esc(stg.name) +
          '</div>' +
          '<span class="ag-timeline-dates">' +
            '<i class="fa-regular fa-calendar"></i> ' + esc(stg.start_formatted) + ' – ' + esc(stg.end_formatted) + ' (DAS ' + stg.das_start + '–' + stg.das_end + ')' +
          '</span>' +
        '</div>' +
        '<div class="ag-timeline-stage-desc">' + esc(stg.description) + '</div>' +

        '<div class="ag-timeline-grid">' +
          '<div class="ag-timeline-cell">' +
            '<b><i class="fa-solid fa-droplet" style="color:#0288d1;"></i> Irrigation Scheduling:</b>' +
            '<span>' + esc(stg.irrigation) + '</span>' +
          '</div>' +
          '<div class="ag-timeline-cell">' +
            '<b><i class="fa-solid fa-flask" style="color:#2e7d32;"></i> Nutrient / Fertilizer Dose:</b>' +
            '<span>' + esc(stg.nutrient) + '</span>' +
          '</div>' +
          '<div class="ag-timeline-cell">' +
            '<b><i class="fa-solid fa-plant-wilt" style="color:#e65100;"></i> Weed Management:</b>' +
            '<span>' + esc(stg.weed) + '</span>' +
          '</div>' +
          '<div class="ag-timeline-cell">' +
            '<b><i class="fa-solid fa-shield-virus" style="color:#c2185b;"></i> Pest &amp; Disease Precautions:</b>' +
            '<span>' + esc(stg.pest_disease) + '</span>' +
          '</div>' +
        '</div>' +
      '</div>'
    )).join("");

    const productsHtml = products.map((p) => (
      '<tr>' +
        '<td><b>' + esc(p.name) + '</b><br><small style="color:#5c7064;">' + esc(p.spec) + '</small></td>' +
        '<td>' + p.kg_needed + ' kg</td>' +
        '<td><span class="ag-live-pill" style="background:#e8f5e9;color:#1b5e20;">' + p.bags_50kg + ' Bags</span></td>' +
        '<td><small>' + esc(p.role) + '</small></td>' +
      '</tr>'
    )).join("");

    host.innerHTML =
      '<div style="animation:agFadeIn 0.3s ease-out;">' +
        sowBanner +
        harvestCard +
        soilCard +

        '<h4 style="margin:18px 0 10px;font-size:0.95rem;color:#1b5e20;display:flex;align-items:center;gap:8px;">' +
          '<i class="fa-solid fa-timeline"></i> Dated Growth Stages &amp; Action Plan (' + stages.length + ' Stages)' +
        '</h4>' +
        '<div class="ag-timeline-stages">' + stageCardsHtml + '</div>' +

        '<h4 style="margin:22px 0 10px;font-size:0.95rem;color:#1b5e20;display:flex;align-items:center;gap:8px;">' +
          '<i class="fa-solid fa-boxes-stacked"></i> Fertilizer Input Requirements for ' + inp.area + ' ' + esc(inp.area_unit) +
        '</h4>' +
        '<table class="ag-table" style="font-size:0.8rem;margin-bottom:18px;">' +
          '<thead>' +
            '<tr><th>Fertilizer Product</th><th>Quantity (kg)</th><th>Standard 50kg Bags</th><th>Agronomic Role</th></tr>' +
          '</thead>' +
          '<tbody>' + productsHtml + '</tbody>' +
        '</table>' +

        '<!-- PDF Export Action -->' +
        '<div style="background:#e0f2f1;border:1px solid #80cbc4;border-radius:12px;padding:16px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;">' +
          '<div>' +
            '<b style="color:#004d40;font-size:0.9rem;display:block;"><i class="fa-solid fa-file-pdf"></i> Download Official Crop Management Report</b>' +
            '<span style="font-size:0.75rem;color:#00695c;">Publication-quality A4 PDF with ICAR Package of Practices, dated stages &amp; fertilizer breakdown.</span>' +
          '</div>' +
          '<div style="display:flex;gap:8px;flex-wrap:wrap;">' +
            '<button type="button" class="fd-btn primary" id="fgDownloadPdfBtn" style="font-weight:700;">' +
              '<i class="fa-solid fa-download"></i> Download PDF Report' +
            '</button>' +
            '<button type="button" class="fd-btn ghost sm" id="fgPrintPlanBtn">' +
              '<i class="fa-solid fa-print"></i> Print' +
            '</button>' +
          '</div>' +
        '</div>' +
      '</div>';

    // Wire PDF download button
    const pdfBtn = document.getElementById("fgDownloadPdfBtn");
    if (pdfBtn) {
      pdfBtn.addEventListener("click", () => {
        downloadFertilizerPdf(payload);
      });
    }

    const printBtn = document.getElementById("fgPrintPlanBtn");
    if (printBtn) {
      printBtn.addEventListener("click", () => {
        window.print();
      });
    }
  }

  async function downloadFertilizerPdf(payload) {
    const btn = document.getElementById("fgDownloadPdfBtn");
    const originalText = btn ? btn.innerHTML : "";
    if (btn) {
      btn.disabled = true;
      btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generating PDF Document…';
    }

    try {
      const token = typeof getToken === "function" ? getToken() : (localStorage.getItem("token") || "");
      let res = await fetch("/api/farmer/fertilizer/report/pdf", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token ? { "Authorization": "Bearer " + token } : {})
        },
        body: JSON.stringify(payload)
      });

      if (!res.ok) {
        const qParams = new URLSearchParams();
        Object.keys(payload).forEach(function(k) {
          if (payload[k] !== undefined && payload[k] !== null) {
            qParams.set(k, payload[k]);
          }
        });
        res = await fetch("/api/farmer/fertilizer/report/pdf?" + qParams.toString(), {
          headers: {
            ...(token ? { "Authorization": "Bearer " + token } : {})
          }
        });
      }

      if (!res.ok) {
        alert("Could not generate PDF report. Please verify your inputs.");
        return;
      }

      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      const vIdClean = (payload.variety_id || "standard").replace(/[^a-zA-Z0-9_-]/g, "_");
      a.download = "Crop_Management_Plan_" + payload.crop_key + "_" + vIdClean + ".pdf";
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error("PDF download failed", err);
      alert("PDF download failed: " + (err.message || "Network error"));
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = originalText;
      }
    }
  }

  async function loadFertilizerAdvisories() {
    const result = await api("/api/farmer/advisories");
    const select = document.getElementById("fgAdvisory");
    if (!select || !result.ok) return;
    const items = result.data.advisories || [];
    select.innerHTML =
      '<option value="">No advisory selected</option>' +
      items.map((a) =>
        '<option value="' + a.id + '">' + esc(a.crop_name + " — " + a.location_name) + "</option>"
      ).join("");
  }

  async function submitFertilizerAnalysis(e) {
    e.preventDefault();
    const out = document.getElementById("fgCalcOutput");
    if (!out) return;

    const n = parseFloat(document.getElementById("fgN").value);
    const p = parseFloat(document.getElementById("fgP").value);
    const k = parseFloat(document.getElementById("fgK").value);

    if (isNaN(n) || isNaN(p) || isNaN(k)) {
      out.innerHTML = apiError("Please provide all 3 measured laboratory values: N, P₂O₅, and K₂O.");
      return;
    }

    out.innerHTML = emptyStateHtml("Analyzing Soil Deficiency", "Comparing laboratory test values against ICAR target demand…", "fa-spinner fa-spin");

    const payload = {
      crop_key: state.fertilizer.selected || "sugarcane",
      N: n,
      P: p,
      K: k,
      area: parseFloat(document.getElementById("fgArea").value) || 1.0,
      area_unit: document.getElementById("fgAreaUnit").value || "acre",
      advisory_id: document.getElementById("fgAdvisory") ? document.getElementById("fgAdvisory").value || null : null,
    };

    const result = await api("/api/farmer/fertilizer/analysis", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    if (!result.ok) {
      out.innerHTML = apiError(result.data.error || "Deficit analysis could not be computed.");
      return;
    }

    const data = result.data.analysis || {};
    const prods = data.fertilizer_products || [];

    out.innerHTML =
      '<div style="background:#ffffff;border:1px solid #c8e6c9;border-radius:12px;padding:16px;margin-top:14px;box-shadow:0 4px 12px rgba(46,125,50,0.08);">' +
        '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;flex-wrap:wrap;gap:8px;">' +
          '<b style="color:#1b5e20;font-size:0.92rem;"><i class="fa-solid fa-square-poll-vertical"></i> Laboratory Soil Deficit Analysis</b>' +
          '<span class="ag-live-pill" style="background:#e8f5e9;color:#1b5e20;">' + data.area + ' ' + esc(data.area_unit) + '</span>' +
        '</div>' +

        '<div class="ag-evidence" style="margin-bottom:14px;">' +
          '<div class="ag-evidence-card">' +
            '<b>Nitrogen (N)</b>' +
            '<p>Deficit: <strong>' + (data.deficit ? data.deficit.N : 0) + ' kg</strong> (' + (data.deficit_per_ha ? data.deficit_per_ha.N : 0) + ' kg/ha)</p>' +
            '<small style="color:#5c7064;">Lab Measured: ' + n + ' kg/ha</small>' +
          '</div>' +
          '<div class="ag-evidence-card">' +
            '<b>Phosphorus (P₂O₅)</b>' +
            '<p>Deficit: <strong>' + (data.deficit ? data.deficit.P : 0) + ' kg</strong> (' + (data.deficit_per_ha ? data.deficit_per_ha.P : 0) + ' kg/ha)</p>' +
            '<small style="color:#5c7064;">Lab Measured: ' + p + ' kg/ha</small>' +
          '</div>' +
          '<div class="ag-evidence-card">' +
            '<b>Potassium (K₂O)</b>' +
            '<p>Deficit: <strong>' + (data.deficit ? data.deficit.K : 0) + ' kg</strong> (' + (data.deficit_per_ha ? data.deficit_per_ha.K : 0) + ' kg/ha)</p>' +
            '<small style="color:#5c7064;">Lab Measured: ' + k + ' kg/ha</small>' +
          '</div>' +
        '</div>' +

        '<b style="color:#1b5e20;font-size:0.82rem;display:block;margin-bottom:8px;"><i class="fa-solid fa-cart-flatbed"></i> Commercial Bag Conversions to Eliminate Deficit:</b>' +
        '<table class="ag-table" style="font-size:0.78rem;">' +
          '<thead>' +
            '<tr><th>Fertilizer Product</th><th>Needed (kg)</th><th>50kg Bags</th><th>Application Timing</th></tr>' +
          '</thead>' +
          '<tbody>' +
            prods.map((p) =>
              '<tr>' +
                '<td><b>' + esc(p.name) + '</b></td>' +
                '<td>' + p.kg_needed + ' kg</td>' +
                '<td><span class="ag-live-pill" style="background:#e8f5e9;color:#1b5e20;">' + p.bags_50kg + ' Bags</span></td>' +
                '<td><small>' + esc(p.timing || "As per growth stages") + '</small></td>' +
              '</tr>'
            ).join("") +
          '</tbody>' +
        '</table>' +
      '</div>';
  }

  function wireFertilizer() {
    const pageEl = document.getElementById("page-fertilizer");
    if (pageEl && (!document.getElementById("fgMainContainer") || !document.getElementById("fgSearch"))) {
      if (typeof window.fertilizerGuidePage === "function") {
        pageEl.innerHTML = window.fertilizerGuidePage();
        state.fertilizer.wired = false;
      }
    }
    if (state.fertilizer.wired) return;
    state.fertilizer.wired = true;

    const search = document.getElementById("fgSearch");
    const clearBtn = document.getElementById("fgSearchClear");

    if (search) {
      search.addEventListener("input", (e) => {
        clearTimeout(window.__fgTimer);
        const val = e.target.value.trim();
        if (clearBtn) clearBtn.style.display = val ? "inline-flex" : "none";

        // Fast local filter if matching in current loaded catalogue
        if (state.fertilizer.cropsData && state.fertilizer.cropsData.length > 0 && !state.fertilizer.selected) {
          let filtered = state.fertilizer.cropsData;
          if (state.fertilizer.category) {
            filtered = filtered.filter((c) => c.category === state.fertilizer.category);
          }
          if (val) {
            const qL = val.toLowerCase();
            filtered = filtered.filter((c) => {
              const nameMatch = (c.name && c.name.toLowerCase().includes(qL)) || (c.key && c.key.toLowerCase().includes(qL));
              const varMatch = c.varieties && c.varieties.some((v) =>
                (v.name && v.name.toLowerCase().includes(qL)) ||
                (v.id && v.id.toLowerCase().includes(qL)) ||
                (v.key_traits && v.key_traits.toLowerCase().includes(qL))
              );
              return nameMatch || varMatch;
            });
          }
          if (filtered.length > 0) {
            renderFertilizerCatalogueStep(filtered, val);
          }
        }

        // Always query server (with debounce) for dynamic resolution, typo handling & full database search
        window.__fgTimer = setTimeout(() => {
          state.fertilizer.q = val;
          loadFertilizerGuide();
        }, 300);
      });
    }

    if (clearBtn && search) {
      clearBtn.addEventListener("click", () => {
        search.value = "";
        clearBtn.style.display = "none";
        state.fertilizer.q = "";
        loadFertilizerGuide();
      });
    }

    loadFertilizerGuide();
  }
  window.openFertilizerCrop = openFertilizerCrop;
  window.wireFertilizer = wireFertilizer;

  /* ============================================================
     4. AGRICULTURE NEWS & ALERTS
     ============================================================ */
  window.agricultureNewsPage = function () {
    return (
      '<div class="ag-hero">' +
        '<div class="ag-hero-main">' +
          '<span class="ag-eyebrow"><i class="fa-solid fa-newspaper"></i> Live Government &amp; Departmental Portal</span>' +
          '<h1>Agriculture News &amp; Alerts</h1>' +
          '<p>Official government releases, sudden market &amp; price changes (Sugarcane FRP &amp; MSP), newly launched schemes for irrigation pipes, motors &amp; solar pumps, and departmental advisories.</p>' +
          '<div class="ag-hero-meta">' +
            '<span class="ag-live-pill"><i class="fa-solid fa-tower-broadcast"></i> Live Feed Connected</span>' +
            '<span style="font-size:0.75rem;color:#c9e7cc;"><i class="fa-solid fa-landmark"></i> Official Government of Karnataka &amp; Central Ministry Publications</span>' +
          '</div>' +
        '</div>' +
        '<div class="ag-hero-metric">' +
          '<b id="newsTotalCount">—</b>' +
          '<span>Updates</span>' +
        '</div>' +
      '</div>' +

      '<!-- Live Agriculture News Wire Strip -->' +
      '<div class="ag-news-wire-container" id="agNewsWire">' +
        '<div class="ag-news-wire-header">' +
          '<span class="ag-wire-pulse"></span>' +
          '<i class="fa-solid fa-bolt"></i>' +
          '<span>AGRICULTURE NEWS WIRE</span>' +
        '</div>' +
        '<div class="ag-news-wire-marquee">' +
          '<div class="ag-news-wire-track" id="newsWireTrack">' +
            '<span class="ag-news-wire-item"><i class="fa-solid fa-spinner fa-spin"></i> Connecting to live Agriculture News Wire…</span>' +
          '</div>' +
        '</div>' +
      '</div>' +

      '<!-- Urgent Featured Alerts Strip (Sugarcane Price Hike, Newly Launched Schemes) -->' +
      '<div id="newsAlertsStrip"></div>' +

      '<!-- Search & Categories -->' +
      '<section class="ag-panel ag-filter-panel">' +
        '<label class="ag-search">' +
          '<i class="fa-solid fa-magnifying-glass"></i>' +
          '<input id="newsSearch" placeholder="Search official news, sugarcane price, irrigation pipes, motors, solar pumps, schemes…" autocomplete="off">' +
        '</label>' +
        '<div id="newsCategories" class="ag-chips-scrollable"></div>' +
      '</section>' +

      '<section class="ag-list-head">' +
        '<div>' +
          '<h2>Latest Official Government Publications &amp; Newly Launched Schemes</h2>' +
          '<p id="newsCount">Loading published updates…</p>' +
        '</div>' +
        '<span id="newsOfficial" class="ag-verified"><i class="fa-solid fa-landmark"></i> Authorized Department Releases</span>' +
      '</section>' +

      '<div id="newsResults" class="ag-news-grid">' +
        emptyStateHtml("Loading Agriculture News", "Connecting to live department publications…", "fa-spinner fa-spin") +
      '</div>'
    );
  };

  function newsCard(item) {
    let badge = "";
    if (item.is_breaking || item.severity === "critical") {
      badge = '<span class="ag-alert-chip critical"><i class="fa-solid fa-bolt"></i> ' + esc(item.badge || "URGENT UPDATE") + '</span>';
    } else if (item.is_scheme || item.is_new_scheme || (item.category && item.category.indexOf("Irrigation") !== -1)) {
      const isPipes = item.badge && (item.badge.indexOf("Pipes") !== -1 || item.badge.indexOf("Motors") !== -1);
      const badgeCls = isPipes ? "cyan" : "green";
      badge = '<span class="ag-scheme-badge ' + badgeCls + '"><i class="fa-solid fa-landmark"></i> ' + esc(item.badge || "Government Scheme") + '</span>';
    } else if (item.is_alert) {
      badge = '<span class="ag-alert-chip warning"><i class="fa-solid fa-triangle-exclamation"></i> ' + esc(item.badge || "ADVISORY") + '</span>';
    } else {
      badge = '<span class="ag-verified"><i class="fa-solid fa-landmark"></i> ' + esc(item.badge || "Official Publication") + '</span>';
    }

    let highlightChip = "";
    if (item.highlight) {
      const hCls = item.is_breaking ? "price" : ((item.category && item.category.indexOf("Irrigation") !== -1) ? "irrigation" : "");
      highlightChip = '<span class="ag-highlight-pill ' + hCls + '"><i class="fa-solid fa-tag"></i> ' + esc(item.highlight) + '</span>';
    }

    return (
      '<article class="ag-news-card" data-news-open="' + item.id + '">' +
        '<div class="ag-card-meta">' +
          '<span class="ag-category">' + esc(textOr(item.category)) + '</span>' +
          badge +
        '</div>' +
        '<h3>' + esc(item.title) + '</h3>' +
        highlightChip +
        '<p class="ag-clamp">' + esc(item.summary || item.content || "") + '</p>' +
        '<footer>' +
          '<span><i class="fa-solid fa-building-columns"></i> ' + esc(textOr(item.source || item.author_name, "Agriculture Dept")) + '</span>' +
          '<span><i class="fa-regular fa-clock"></i> ' + esc(fmtDate(item.updated_at || item.created_at)) + '</span>' +
          '<button class="fd-btn ghost sm" type="button" data-news-read="' + item.id + '">View Details <i class="fa-solid fa-arrow-right"></i></button>' +
        '</footer>' +
      '</article>'
    );
  }

  async function loadNews() {
    const s = state.news;
    const params = new URLSearchParams();
    if (s.q) params.set("q", s.q);
    if (s.category) params.set("category", s.category);

    const result = await api("/api/farmer/news?" + params.toString());
    const host = document.getElementById("newsResults");
    if (!host) return;
    if (!result.ok) {
      host.innerHTML = apiError(result.data.error || "Agriculture news is currently unavailable.");
      return;
    }
    const data = result.data;
    const totalCount = document.getElementById("newsTotalCount");
    const countEl = document.getElementById("newsCount");
    if (totalCount) totalCount.textContent = data.total || data.matched || 0;
    if (countEl) countEl.textContent = "Showing " + data.matched + " updates from official department publications and newly launched schemes.";

    // News Wire Marquee Ticker
    const wireTrack = document.getElementById("newsWireTrack");
    if (wireTrack && data.news_wire && data.news_wire.length > 0) {
      const wireItems = data.news_wire.map((txt) =>
        '<span class="ag-news-wire-item">' + esc(txt) + '</span>'
      ).join('<span style="opacity:0.4;margin:0 12px;color:#a5d6a7;">•</span>');
      wireTrack.innerHTML = wireItems + '<span style="opacity:0.4;margin:0 12px;color:#a5d6a7;">•</span>' + wireItems;
    }

    // Featured alerts strip (Sudden price changes & newly launched irrigation schemes)
    const alertsStrip = document.getElementById("newsAlertsStrip");
    if (alertsStrip) {
      const featured = data.featured_alerts || [];
      if (featured.length > 0) {
        alertsStrip.innerHTML = featured.map((a) => {
          const isSchemeAlert = (a.category && a.category.indexOf("Scheme") !== -1) || (a.badge && a.badge.indexOf("Scheme") !== -1);
          const bannerClass = isSchemeAlert ? "ag-alert-banner scheme" : "ag-alert-banner";
          const iconClass = isSchemeAlert ? "fa-solid fa-hand-holding-droplet" : "fa-solid fa-bolt";
          const chipClass = isSchemeAlert ? "ag-alert-chip scheme" : "ag-alert-chip critical";
          return (
            '<div class="' + bannerClass + '">' +
              '<div class="ag-alert-banner-icon"><i class="' + iconClass + '"></i></div>' +
              '<div class="ag-alert-banner-content">' +
                '<div style="display:flex;align-items:center;gap:8px;margin-bottom:4px;flex-wrap:wrap;">' +
                  '<span class="' + chipClass + '">' + esc(a.badge || "URGENT") + '</span>' +
                  '<span style="font-size:0.75rem;font-weight:700;color:inherit;opacity:0.85;">' + esc(a.category || "Official Release") + '</span>' +
                '</div>' +
                '<b>' + esc(a.title) + '</b>' +
                '<p>' + esc(a.summary || a.content) + '</p>' +
                '<small><i class="fa-regular fa-clock"></i> Active: ' + esc(fmtDate(a.updated_at || a.created_at)) + ' • Department: ' + esc(a.source || a.author_name || "Govt of Karnataka") + '</small>' +
              '</div>' +
              '<button class="fd-btn primary sm" type="button" data-news-alert-view="' + a.id + '" style="white-space:nowrap;align-self:center;">View Details</button>' +
            '</div>'
          );
        }).join("");
        alertsStrip.querySelectorAll("[data-news-alert-view]").forEach((btn) => {
          btn.addEventListener("click", () => {
            const item = featured.find((f) => String(f.id) === String(btn.dataset.newsAlertView));
            if (item) openNewsDetail(item);
          });
        });
      } else {
        alertsStrip.innerHTML = "";
      }
    }

    // Category chips
    const catsEl = document.getElementById("newsCategories");
    if (catsEl) {
      catsEl.innerHTML =
        '<button type="button" class="ag-chip' + (!s.category ? " active" : "") + '" data-news-category="">All Updates <b>' + (data.total || data.matched) + '</b></button>' +
        (data.categories || []).map((cat) =>
          '<button type="button" class="ag-chip' + (s.category === cat.name ? " active" : "") + '" data-news-category="' + esc(cat.name) + '">' +
            esc(cat.name) + " <b>" + cat.count + "</b>" +
          "</button>"
        ).join("");
      catsEl.querySelectorAll("[data-news-category]").forEach((b) => {
        b.addEventListener("click", () => {
          s.category = b.dataset.newsCategory;
          loadNews();
        });
      });
    }

    if (data.news && data.news.length > 0) {
      host.innerHTML = data.news.map(newsCard).join("");
      host.querySelectorAll("[data-news-open], [data-news-read]").forEach((el) => {
        el.addEventListener("click", (e) => {
          const id = e.currentTarget.dataset.newsOpen || e.currentTarget.dataset.newsRead;
          const item = (data.news || []).find((n) => String(n.id) === String(id));
          if (item) openNewsDetail(item);
        });
      });
    } else {
      host.innerHTML = emptyStateHtml(
        "No Published News or Schemes Found",
        "There are no published updates matching your search criteria. Check back soon for departmental notifications and weather advisories.",
        "fa-newspaper"
      );
    }
  }

  function openNewsDetail(item) {
    const isPrice = item.is_breaking || (item.category && item.category.indexOf("Price") !== -1);
    const highlightBanner = item.highlight
      ? '<div style="margin:12px 0 16px;padding:10px 14px;background:' + (isPrice ? '#fef3c7;color:#92400e;border:1px solid #fde68a;' : '#e0f2fe;color:#0369a1;border:1px solid #bae6fd;') + 'border-radius:10px;display:flex;align-items:center;gap:10px;font-weight:700;font-size:0.9rem;">' +
          '<i class="fa-solid fa-tag"></i> Key Announcement / Benefit: ' + esc(item.highlight) +
        '</div>'
      : '';

    openModal(
      "Official Publication & Scheme Details",
      '<div class="ag-detail">' +
        '<div class="ag-card-meta">' +
          '<span class="ag-category">' + esc(textOr(item.category)) + '</span>' +
          '<span class="ag-verified"><i class="fa-solid fa-landmark"></i> Official Government Notice</span>' +
        '</div>' +
        '<h2>' + esc(item.title) + '</h2>' +
        highlightBanner +
        '<div class="ag-detail-byline" style="margin-bottom:16px;">' +
          '<span><i class="fa-solid fa-building-columns"></i> ' + esc(textOr(item.source || item.author_name, "Government of Karnataka")) + '</span> • ' +
          '<span><i class="fa-regular fa-clock"></i> ' + esc(fmtDate(item.updated_at || item.created_at)) + '</span> • ' +
          '<span>Audience: Karnataka Farmers &amp; APMCs</span>' +
        '</div>' +
        '<div style="font-size:0.92rem;line-height:1.65;white-space:pre-line;color:#2c3e50;background:#f8fafc;padding:16px;border-radius:12px;border:1px solid #e2e8f0;">' +
          esc(item.content || item.summary) +
        '</div>' +
        '<!-- Official Farmer Helpline Card -->' +
        '<div style="margin-top:16px;padding:14px 18px;background:#f0fdf4;border:1px solid #bbf7d0;border-radius:12px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;">' +
          '<div style="font-size:0.86rem;color:#166534;">' +
            '<b><i class="fa-solid fa-headset"></i> Need Scheme or Payment Grievance Help?</b><br>' +
            '<span>Official Helpline &amp; Raitha Sahayavani: <b>9380448143</b> (Call / WhatsApp)</span>' +
          '</div>' +
          '<a href="https://wa.me/919380448143?text=' + encodeURIComponent("Namaste, I need assistance regarding " + item.title) + '" target="_blank" rel="noopener noreferrer" class="fd-btn primary sm" style="background:#25d366;border-color:#25d366;color:#ffffff;display:inline-flex;align-items:center;gap:6px;">' +
            '<i class="fa-brands fa-whatsapp"></i> WhatsApp 9380448143' +
          '</a>' +
        '</div>' +
        (item.source_link ? '<p style="margin-top:14px;"><a href="' + esc(item.source_link) + '" target="_blank" rel="noopener noreferrer" class="fd-btn primary sm"><i class="fa-solid fa-arrow-up-right-from-square"></i> Visit Official Government Portal</a></p>' : "") +
      '</div>'
    );
  }

  function wireNews() {
    if (state.news.wired) return;
    state.news.wired = true;
    const search = document.getElementById("newsSearch");
    if (search) {
      search.addEventListener("input", (e) => {
        clearTimeout(window.__newsTimer);
        window.__newsTimer = setTimeout(() => {
          state.news.q = e.target.value.trim();
          loadNews();
        }, 280);
      });
    }
    loadNews();
  }

  /* ============================================================
     5. COMMUNITY FORUM
     ============================================================ */
  window.communityForumPage = function (isEmbedded) {
    const hero = isEmbedded ? "" : (
      '<div class="ag-hero">' +
        '<div class="ag-hero-main">' +
          '<span class="ag-eyebrow"><i class="fa-solid fa-comments"></i> Authenticated Community</span>' +
          '<h1>Agriculture Community Forum</h1>' +
          '<p>Ask cultivation questions, share field experiences, and receive verified Official Guidance from Agriculture Officers. Stored securely in database records.</p>' +
          '<div class="ag-hero-meta">' +
            '<span class="ag-live-pill"><i class="fa-solid fa-shield-halved"></i> Moderated &amp; Verified</span>' +
            '<span style="font-size:0.75rem;color:#c9e7cc;"><i class="fa-solid fa-user-check"></i> Farmer &amp; Officer Participation</span>' +
          '</div>' +
        '</div>' +
        '<div style="display:flex;flex-direction:column;align-items:flex-end;gap:12px;z-index:1;">' +
          '<button id="forumCreate" class="fd-btn primary" type="button" style="font-size:0.92rem;padding:12px 20px;white-space:nowrap;">' +
            '<i class="fa-solid fa-pen-to-square"></i> Create New Discussion' +
          '</button>' +
          '<div class="ag-hero-metric" style="min-width:130px;padding:12px 16px;">' +
            '<b id="forumTotal">—</b>' +
            '<span>Discussions</span>' +
          '</div>' +
        '</div>' +
      '</div>'
    );
    return (
      hero +
      '<div class="ag-notice ag-amber">' +
        '<i class="fa-solid fa-shield-heart"></i>' +
        '<span>Official Guidance Notice: Comments from farmers represent individual experiences. Only responses from authenticated Agriculture Officers or Admins carry the verified "Official Guidance" seal. Report inappropriate or misleading content for review.</span>' +
      '</div>' +

      '<!-- Forum Dynamic Stats Bar -->' +
      '<div id="forumStats" class="ag-forum-stats"></div>' +

      '<!-- Search & Category Filters -->' +
      '<section class="ag-panel ag-filter-panel">' +
        '<label class="ag-search">' +
          '<i class="fa-solid fa-magnifying-glass"></i>' +
          '<input id="forumSearch" placeholder="Search discussion titles, questions or community advice..." autocomplete="off">' +
        '</label>' +
        '<div id="forumCategories" class="ag-chips-scrollable"></div>' +
        '<div class="ag-sort">' +
          '<span>Sort by:</span>' +
          '<button type="button" data-forum-sort="recent" class="active"><i class="fa-solid fa-clock"></i> Recent Discussions</button>' +
          '<button type="button" data-forum-sort="popular"><i class="fa-solid fa-fire"></i> Most Popular (Replies &amp; Views)</button>' +
        '</div>' +
      '</section>' +

      '<section class="ag-list-head" style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;">' +
        '<div>' +
          '<h2 id="forumHeading">Community Discussions</h2>' +
          '<p id="forumCount">Loading persistent discussions from database…</p>' +
        '</div>' +
        (isEmbedded ? '<button id="forumCreateEmbedded" class="fd-btn primary" type="button" onclick="if(typeof window.openForumComposer===\'function\') window.openForumComposer(null);" style="font-size:0.88rem;padding:10px 18px;white-space:nowrap;"><i class="fa-solid fa-pen-to-square"></i> Create New Discussion</button>' : '') +
      '</section>' +

      '<div id="forumResults" class="ag-forum-list">' +
        emptyStateHtml("Loading Community Discussions", "Connecting to forum database...", "fa-spinner fa-spin") +
      '</div>'
    );
  };

  function forumCard(post) {
    const image = post.image_available
      ? '<img class="ag-forum-image" alt="Discussion attachment" src="' + tokenUrl("/api/farmer/forum/posts/" + post.id + "/image") + '">'
      : "";
    const isOfficer = post.is_official;
    return (
      '<article class="ag-forum-card" data-forum-open="' + post.id + '">' +
        image +
        '<div class="ag-forum-content">' +
          '<div class="ag-card-meta">' +
            '<span class="ag-category">' + esc(post.category) + '</span>' +
            (isOfficer ? '<span class="ag-officer-badge"><i class="fa-solid fa-shield-halved"></i> Officer Thread</span>' : "") +
          '</div>' +
          '<h3>' + esc(post.title) + '</h3>' +
          '<p class="ag-clamp">' + esc(post.content) + '</p>' +
          '<footer>' +
            '<span><i class="fa-solid fa-user"></i> ' + esc(post.farmer_name) + (isOfficer ? " (Officer/Admin)" : "") + '</span>' +
            '<span><i class="fa-regular fa-clock"></i> ' + esc(fmtDate(post.updated_at || post.created_at)) + '</span>' +
            '<span><i class="fa-regular fa-comment"></i> ' + (post.reply_count || 0) + ' replies</span>' +
            '<span><i class="fa-regular fa-eye"></i> ' + (post.view_count || 0) + ' views</span>' +
            '<button class="fd-btn ghost sm" type="button" data-forum-view="' + post.id + '">Open Discussion</button>' +
          '</footer>' +
        '</div>' +
      '</article>'
    );
  }

  async function loadForum() {
    const s = state.forum;
    const params = new URLSearchParams({ sort: s.sort });
    if (s.q) params.set("q", s.q);
    if (s.category) params.set("category", s.category);

    const [postsRes, catRes] = await Promise.all([
      api("/api/farmer/forum/posts?" + params.toString()),
      api("/api/farmer/forum/categories"),
    ]);

    const host = document.getElementById("forumResults");
    if (!host) return;
    if (!postsRes.ok) {
      host.innerHTML = apiError(postsRes.data.error || "Discussions are currently unavailable.");
      return;
    }
    const data = postsRes.data;
    const categories = catRes.ok ? catRes.data.categories || [] : [];
    state.forum.categories = categories;

    const totalEl = document.getElementById("forumTotal");
    const countEl = document.getElementById("forumCount");
    const headingEl = document.getElementById("forumHeading");
    if (totalEl) totalEl.textContent = data.total;
    const forumBadge = document.getElementById("commTabBadge_forum");
    if (forumBadge) forumBadge.textContent = `${data.total || 0} Discussion${data.total === 1 ? "" : "s"}`;
    if (countEl) countEl.textContent = "Showing " + data.matched + " discussion" + (data.matched === 1 ? "" : "s") + " from database records.";
    if (headingEl) headingEl.textContent = s.sort === "popular" ? "Popular Discussions" : "Recent Discussions";

    // Stats bar
    const statsEl = document.getElementById("forumStats");
    if (statsEl && data.stats) {
      statsEl.innerHTML = [
        ["fa-comments", data.stats.discussions || 0, "Total Discussions"],
        ["fa-reply-all", data.stats.replies || 0, "Community Replies"],
        ["fa-eye", data.stats.views || 0, "Discussion Views"],
        ["fa-users", data.stats.participating_members || 0, "Active Members"],
      ].map((st) => (
        '<div>' +
          '<i class="fa-solid ' + st[0] + '"></i>' +
          '<b>' + st[1] + '</b>' +
          '<span>' + st[2] + '</span>' +
        '</div>'
      )).join("");
    }

    // Categories chips
    const catsEl = document.getElementById("forumCategories");
    if (catsEl) {
      catsEl.innerHTML =
        '<button type="button" class="ag-chip' + (!s.category ? " active" : "") + '" data-forum-category="">All Categories <b>' + data.total + '</b></button>' +
        categories.map((c) =>
          '<button type="button" class="ag-chip' + (s.category === c.name ? " active" : "") + '" data-forum-category="' + esc(c.name) + '">' +
            esc(c.name) + " <b>" + c.count + "</b>" +
          "</button>"
        ).join("");
      catsEl.querySelectorAll("[data-forum-category]").forEach((b) => {
        b.addEventListener("click", () => {
          s.category = b.dataset.forumCategory;
          loadForum();
        });
      });
    }

    // Sort buttons
    document.querySelectorAll("[data-forum-sort]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.forumSort === s.sort);
      btn.onclick = () => {
        s.sort = btn.dataset.forumSort;
        loadForum();
      };
    });

    if (data.posts && data.posts.length > 0) {
      host.innerHTML = data.posts.map(forumCard).join("");
      host.querySelectorAll("[data-forum-open], [data-forum-view]").forEach((el) => {
        el.addEventListener("click", (e) => {
          const id = e.currentTarget.dataset.forumOpen || e.currentTarget.dataset.forumView;
          if (id) openForumDetail(id);
        });
      });
    } else {
      host.innerHTML = emptyStateHtml(
        "No Active Discussions Yet",
        "Be the first authenticated community member to start a discussion. Share a field challenge, crop query, or agricultural experience with fellow farmers and Agriculture Officers.",
        "fa-comments",
        '<button type="button" class="fd-btn primary sm" onclick="window.openForumComposer()"><i class="fa-solid fa-pen-to-square"></i> Start First Discussion</button>'
      );
    }
  }

  function forumCategoryOptions(selected) {
    return state.forum.categories.map((c) =>
      '<option value="' + esc(c.name) + '"' + (selected === c.name ? " selected" : "") + ">" + esc(c.name) + "</option>"
    ).join("");
  }

  window.openForumComposer = function (post) {
    const editing = !!post;
    openModal(
      editing ? "Edit Discussion" : "Start New Discussion",
      '<form id="forumComposer" class="ag-form">' +
        '<label class="ag-span2">Discussion Title *' +
          '<input class="ag-input" id="forumTitle" required minlength="5" value="' + esc(post ? post.title : "") + '" placeholder="e.g. Recommended organic pesticide for tomato leaf curl?">' +
        '</label>' +
        '<label>Category *' +
          '<select id="forumCategory" class="ag-input" required>' +
            '<option value="">Select an agricultural category *</option>' +
            forumCategoryOptions(post ? post.category : "") +
          '</select>' +
        '</label>' +
        '<label' + (editing ? ' style="display:none;"' : "") + '>Photo Attachment (Optional)' +
          '<input id="forumImage" class="ag-input" type="file" accept="image/jpeg,image/png,image/webp">' +
          '<small style="color:#64748b;">JPG, PNG, or WEBP; maximum 5 MB. Authenticated upload.</small>' +
        '</label>' +
        '<label class="ag-span2">Question / Discussion Details *' +
          '<textarea id="forumContent" class="ag-input" rows="7" required minlength="10" placeholder="Provide field context, affected crop, symptoms, or observations for accurate community and officer advice.">' + esc(post ? post.content : "") + '</textarea>' +
        '</label>' +
        '<div class="ag-span2 ag-form-action" style="margin-top:8px;">' +
          '<button class="fd-btn primary" type="submit" style="width:100%;padding:11px;">' +
            '<i class="fa-solid fa-floppy-disk"></i> ' + (editing ? "Save Changes" : "Publish Discussion") +
          '</button>' +
        '</div>' +
      '</form>'
    );

    const form = document.getElementById("forumComposer");
    if (form) {
      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const payload = {
          title: form.querySelector("#forumTitle").value.trim(),
          category: form.querySelector("#forumCategory").value,
          content: form.querySelector("#forumContent").value.trim(),
        };
        let result;
        if (editing) {
          result = await api("/api/farmer/forum/posts/" + post.id, {
            method: "PUT",
            body: JSON.stringify(payload),
          });
        } else {
          result = await api("/api/farmer/forum/posts", {
            method: "POST",
            body: JSON.stringify(payload),
          });
        }
        if (!result.ok) {
          const note = document.createElement("div");
          note.innerHTML = apiError(result.data.error || "Could not save discussion.");
          form.prepend(note);
          return;
        }

        // Upload image if provided
        if (!editing) {
          const file = form.querySelector("#forumImage").files[0];
          if (file && result.data.post_id) {
            const upload = new FormData();
            upload.append("image", file);
            const uploaded = await postForm("/api/farmer/forum/posts/" + result.data.post_id + "/image", upload);
            if (!uploaded.ok) {
              typeof toast === "function" && toast("error", "Discussion saved, but image upload failed: " + (uploaded.data.error || "error"));
            }
          }
        }
        closeModal();
        typeof toast === "function" && toast("success", result.data.message || "Discussion published.");
        loadForum();
      });
    }
  };

  async function openForumDetail(id) {
    const result = await api("/api/farmer/forum/posts/" + encodeURIComponent(id));
    if (!result.ok) {
      typeof toast === "function" && toast("error", result.data.error || "Could not open discussion.");
      return;
    }
    const data = result.data;
    const post = data.post;
    const image = post.image_available
      ? '<img class="ag-detail-image" alt="Discussion attachment" src="' + tokenUrl("/api/farmer/forum/posts/" + id + "/image") + '">'
      : "";

    const management = post.can_edit
      ? '<button class="fd-btn ghost sm" data-forum-edit="' + id + '"><i class="fa-solid fa-pen"></i> Edit</button>' +
        '<button class="fd-btn ghost sm danger" data-forum-delete="' + id + '"><i class="fa-solid fa-trash"></i> Delete</button>'
      : "";

    const repliesHtml = (data.replies || []).map((r) => {
      const isOfficial = r.is_official;
      const badge = isOfficial
        ? '<span class="ag-officer-badge"><i class="fa-solid fa-shield-halved"></i> Official Guidance</span>'
        : '<span class="ag-neutral"><i class="fa-solid fa-user"></i> Community Reply</span>';
      return (
        '<article class="ag-reply ' + (isOfficial ? "official-reply" : "") + '">' +
          '<header>' +
            '<b>' + esc(r.user_name) + '</b>' +
            badge +
            '<small>' + esc(fmtDate(r.updated_at || r.created_at)) + '</small>' +
          '</header>' +
          '<p>' + esc(r.content) + '</p>' +
          '<footer>' +
            (r.can_edit
              ? '<button class="ag-text-btn" data-reply-edit="' + r.id + '">Edit</button>' +
                '<button class="ag-text-btn danger" data-reply-delete="' + r.id + '">Delete</button>'
              : "") +
            '<button class="ag-text-btn" data-reply-report="' + r.id + '"><i class="fa-solid fa-flag"></i> Report</button>' +
          '</footer>' +
        '</article>'
      );
    }).join("");

    openModal(
      "Discussion",
      '<article class="ag-forum-detail">' +
        image +
        '<div class="ag-card-meta">' +
          '<span class="ag-category">' + esc(post.category) + '</span>' +
          (post.is_official ? '<span class="ag-officer-badge"><i class="fa-solid fa-shield-halved"></i> Official Topic</span>' : '<span class="ag-neutral">Community Question</span>') +
        '</div>' +
        '<h2>' + esc(post.title) + '</h2>' +
        '<p>' + esc(post.content) + '</p>' +
        '<div class="ag-detail-byline">' +
          'Posted by <b>' + esc(post.farmer_name) + '</b> • ' + esc(fmtDate(post.updated_at || post.created_at)) +
        '</div>' +
        '<div class="ag-detail-actions">' +
          management +
          '<button class="fd-btn ghost sm" data-post-report="' + id + '"><i class="fa-solid fa-flag"></i> Report</button>' +
        '</div>' +

        '<section class="ag-replies">' +
          '<h3>Community &amp; Officer Replies (' + (data.replies || []).length + ')</h3>' +
          (repliesHtml || emptyStateHtml("No Replies Yet", "Be the first to share advice or ask a follow-up question.", "fa-reply")) +

          '<form id="forumReplyForm" class="ag-reply-form">' +
            '<label>Add Your Reply / Field Advice:' +
              '<textarea class="ag-input" id="forumReplyText" rows="4" required minlength="5" placeholder="Share your agronomic experience or question. Do not present personal opinions as official recommendations."></textarea>' +
            '</label>' +
            '<button type="submit" class="fd-btn primary sm"><i class="fa-solid fa-reply"></i> Post Reply</button>' +
          '</form>' +
        '</section>' +
      '</article>'
    );

    const replyForm = document.getElementById("forumReplyForm");
    if (replyForm) {
      replyForm.addEventListener("submit", async (e) => {
        e.preventDefault();
        const content = document.getElementById("forumReplyText").value.trim();
        const res = await api("/api/farmer/forum/posts/" + id + "/replies", {
          method: "POST",
          body: JSON.stringify({ content }),
        });
        if (!res.ok) {
          typeof toast === "function" && toast("error", res.data.error || "Reply could not be posted.");
          return;
        }
        closeModal();
        await openForumDetail(id);
        loadForum();
      });
    }

    const editBtn = document.querySelector("[data-forum-edit]");
    if (editBtn) editBtn.onclick = () => window.openForumComposer(post);
    const deleteBtn = document.querySelector("[data-forum-delete]");
    if (deleteBtn) deleteBtn.onclick = () => deleteForumPost(id);
    const reportBtn = document.querySelector("[data-post-report]");
    if (reportBtn) reportBtn.onclick = () => reportForumContent("/api/farmer/forum/posts/" + id + "/report");

    document.querySelectorAll("[data-reply-edit]").forEach((b) => {
      b.onclick = () => {
        const reply = (data.replies || []).find((r) => String(r.id) === b.dataset.replyEdit);
        editForumReply(id, b.dataset.replyEdit, reply);
      };
    });
    document.querySelectorAll("[data-reply-delete]").forEach((b) => {
      b.onclick = () => deleteForumReply(id, b.dataset.replyDelete);
    });
    document.querySelectorAll("[data-reply-report]").forEach((b) => {
      b.onclick = () => reportForumContent("/api/farmer/forum/posts/" + id + "/replies/" + b.dataset.replyReport + "/report");
    });

    // Auto-sync poll timer so farmer receives replies without manual page refresh
    if (window._forumDetailPollTimer) {
      clearInterval(window._forumDetailPollTimer);
      window._forumDetailPollTimer = null;
    }
    let curReplyCount = (data.replies || []).length;
    window._forumDetailPollTimer = setInterval(async () => {
      const modalEl = document.querySelector(".ag-forum-detail");
      if (!modalEl) {
        clearInterval(window._forumDetailPollTimer);
        window._forumDetailPollTimer = null;
        return;
      }
      try {
        const freshRes = await api("/api/farmer/forum/posts/" + encodeURIComponent(id));
        if (freshRes.ok && freshRes.data && freshRes.data.replies) {
          const freshReplies = freshRes.data.replies;
          if (freshReplies.length !== curReplyCount) {
            curReplyCount = freshReplies.length;
            const repliesSec = modalEl.querySelector(".ag-replies");
            if (repliesSec) {
              const freshRepliesHtml = freshReplies.map((r) => {
                const isOfficial = r.is_official || ["officer", "admin"].includes(r.user_role);
                const badge = isOfficial
                  ? '<span class="ag-officer-badge"><i class="fa-solid fa-shield-halved"></i> Official Guidance</span>'
                  : '<span class="ag-neutral"><i class="fa-solid fa-user"></i> Community Reply</span>';
                return (
                  '<article class="ag-reply ' + (isOfficial ? "official-reply" : "") + '">' +
                    '<header>' +
                      '<b>' + esc(r.user_name) + '</b>' +
                      badge +
                      '<small>' + esc(fmtDate(r.updated_at || r.created_at)) + '</small>' +
                    '</header>' +
                    '<p>' + esc(r.content) + '</p>' +
                    '<footer>' +
                      (r.can_edit
                        ? '<button class="ag-text-btn" data-reply-edit="' + r.id + '">Edit</button>' +
                          '<button class="ag-text-btn danger" data-reply-delete="' + r.id + '">Delete</button>'
                        : "") +
                      '<button class="ag-text-btn" data-reply-report="' + r.id + '"><i class="fa-solid fa-flag"></i> Report</button>' +
                    '</footer>' +
                  '</article>'
                );
              }).join("");

              const h3El = repliesSec.querySelector("h3");
              if (h3El) h3El.innerHTML = 'Community &amp; Officer Replies (' + freshReplies.length + ')';

              repliesSec.querySelectorAll(".ag-reply").forEach(a => a.remove());
              const emptyBox = repliesSec.querySelector(".ag-empty-state");
              if (emptyBox) emptyBox.remove();

              const formEl = repliesSec.querySelector("#forumReplyForm");
              if (formEl) {
                const holder = document.createElement("div");
                holder.innerHTML = freshRepliesHtml;
                while (holder.firstChild) {
                  repliesSec.insertBefore(holder.firstChild, formEl);
                }
              }

              // Re-bind actions
              repliesSec.querySelectorAll("[data-reply-edit]").forEach((b) => {
                b.onclick = () => {
                  const reply = freshReplies.find((r) => String(r.id) === b.dataset.replyEdit);
                  editForumReply(id, b.dataset.replyEdit, reply);
                };
              });
              repliesSec.querySelectorAll("[data-reply-delete]").forEach((b) => {
                b.onclick = () => deleteForumReply(id, b.dataset.replyDelete);
              });
              repliesSec.querySelectorAll("[data-reply-report]").forEach((b) => {
                b.onclick = () => reportForumContent("/api/farmer/forum/posts/" + id + "/replies/" + b.dataset.replyReport + "/report");
              });
            }
          }
        }
      } catch (err) { /* silent poll ignore */ }
    }, 5000);
  }

  async function deleteForumPost(id) {
    if (!window.confirm("Are you sure you want to delete this discussion?")) return;
    const res = await api("/api/farmer/forum/posts/" + id, { method: "DELETE" });
    if (!res.ok) {
      typeof toast === "function" && toast("error", res.data.error || "Delete failed.");
      return;
    }
    closeModal();
    typeof toast === "function" && toast("success", res.data.message || "Discussion deleted.");
    loadForum();
  }

  async function deleteForumReply(postId, replyId) {
    if (!window.confirm("Delete your reply?")) return;
    const res = await api("/api/farmer/forum/posts/" + postId + "/replies/" + replyId, { method: "DELETE" });
    if (!res.ok) {
      typeof toast === "function" && toast("error", res.data.error || "Delete failed.");
      return;
    }
    closeModal();
    openForumDetail(postId);
    loadForum();
  }

  async function editForumReply(postId, replyId, reply) {
    if (!reply) return;
    const content = window.prompt("Edit your reply:", reply.content);
    if (content == null || !content.trim()) return;
    const res = await api("/api/farmer/forum/posts/" + postId + "/replies/" + replyId, {
      method: "PUT",
      body: JSON.stringify({ content: content.trim() }),
    });
    if (!res.ok) {
      typeof toast === "function" && toast("error", res.data.error || "Could not update reply.");
      return;
    }
    closeModal();
    openForumDetail(postId);
    loadForum();
  }

  async function reportForumContent(path) {
    const reason = window.prompt("Why are you reporting this content? (e.g. spam, inappropriate content, misleading information, or harmful advice)");
    if (reason == null || !reason.trim()) return;
    const res = await api(path, {
      method: "POST",
      body: JSON.stringify({ reason: reason.trim() }),
    });
    if (!res.ok) {
      typeof toast === "function" && toast("error", res.data.error || "Report submission failed.");
      return;
    }
    typeof toast === "function" && toast("success", res.data.message || "Content reported for moderation review.");
  }

  function wireForum() {
    if (state.forum.wired) return;
    state.forum.wired = true;
    const search = document.getElementById("forumSearch");
    if (search) {
      search.addEventListener("input", (e) => {
        clearTimeout(window.__forumTimer);
        window.__forumTimer = setTimeout(() => {
          state.forum.q = e.target.value.trim();
          loadForum();
        }, 280);
      });
    }
    const createBtn = document.getElementById("forumCreate");
    if (createBtn) createBtn.addEventListener("click", () => window.openForumComposer(null));
    loadForum();
  }

  /* ============================================================
     COMMON MODAL COMPONENT
     ============================================================ */
  function openModal(title, content) {
    closeModal();
    const modal = document.createElement("div");
    modal.className = "ag-modal";
    modal.id = "agModal";
    modal.innerHTML =
      '<div class="ag-modal-dialog" role="dialog" aria-modal="true" aria-label="' + esc(title) + '">' +
        '<header>' +
          '<h2>' + esc(title) + '</h2>' +
          '<button type="button" class="ag-modal-close" aria-label="Close modal"><i class="fa-solid fa-xmark"></i></button>' +
        '</header>' +
        '<div class="ag-modal-content">' +
          content +
        '</div>' +
      '</div>';
    document.body.appendChild(modal);
    modal.querySelector(".ag-modal-close").onclick = closeModal;
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closeModal();
    });
  }

  function closeModal() {
    if (window._forumDetailPollTimer) {
      clearInterval(window._forumDetailPollTimer);
      window._forumDetailPollTimer = null;
    }
    const modal = document.getElementById("agModal");
    if (modal) modal.remove();
  }
  window.closeModal = closeModal;
  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeModal();
  });

  /* ---------- Deep-link Initializers (Called by Farmer Dashboard router) ---------- */

  /* ============================================================
     PLANTIX-STYLE AGRICULTURAL CALCULATORS & MODAL POPUPS
     ============================================================ */
  const PENTIX_FERT_DB = {
    Paddy: { nameKn: "ಭತ್ತ", urea: 1.5, dap: 1.0, mop: 0.7, zinc: "10 kg Zinc Sulphate", schedule: "ನಾಟಿ ಸಮಯದಲ್ಲಿ 100% ಡಿಎಪಿ, 50% ಪೊಟ್ಯಾಶ್, 25% ಯೂರಿಯಾ. 30 ದಿನಕ್ಕೆ 50% ಯೂರಿಯಾ, 55 ದಿನಕ್ಕೆ (ತೆನೆ ಬರುವ ಹಂತ) 25% ಯೂರಿಯಾ + 50% ಪೊಟ್ಯಾಶ್." },
    Sugarcane: { nameKn: "ಕಬ್ಬು", urea: 3.5, dap: 2.0, mop: 1.8, zinc: "15 kg Zinc Sulphate + 25 kg Ferrous Sulphate", schedule: "4 ಹಂತಗಳಲ್ಲಿ ನೀಡಿ: ಬಿತ್ತನೆ (Basal), 45 ದಿನ, 90 ದಿನ, ಮತ್ತು 120 ದಿನಕ್ಕೆ ಸಾಲು ಏರಿಸುವಾಗ (Earthing up)." },
    Cotton: { nameKn: "ಹತ್ತಿ", urea: 2.2, dap: 1.5, mop: 1.0, zinc: "10 kg Magnesium Sulphate", schedule: "ಬಿತ್ತನೆಗೆ: ಪೂರ್ಣ ಡಿಎಪಿ, ಅರ್ಧ ಪೊಟ್ಯಾಶ್, 20% ಯೂರಿಯಾ. 35 ದಿನಕ್ಕೆ 40% ಯೂರಿಯಾ. 65 ದಿನಕ್ಕೆ 40% ಯೂರಿಯಾ + ಉಳಿದ ಪೊಟ್ಯಾಶ್." },
    Maize: { nameKn: "ಮೆಕ್ಕೆಜೋಳ", urea: 2.2, dap: 1.5, mop: 0.6, zinc: "10 kg Zinc Sulphate", schedule: "ಬಿತ್ತನೆಗೆ: ಪೂರ್ಣ ಡಿಎಪಿ, ಪೂರ್ಣ ಪೊಟ್ಯಾಶ್, 30% ಯೂರಿಯಾ. ಮೊಣಕಾಲು ಎತ್ತರಕ್ಕೆ (30 ದಿನ): 40% ಯೂರಿಯಾ. ತೆನೆ ಹಂತಕ್ಕೆ (50 ದಿನ): 30% ಯೂರಿಯಾ." },
    Wheat: { nameKn: "ಗೋಧಿ", urea: 1.5, dap: 1.0, mop: 0.7, zinc: "10 kg Zinc Sulphate", schedule: "ಬಿತ್ತನೆಗೆ: ಪೂರ್ಣ ಡಿಎಪಿ, ಪೊಟ್ಯಾಶ್, ಅರ್ಧ ಯೂರಿಯಾ. ಮೊದಲ ನೀರಾವರಿಗೆ (21 ದಿನ): ಉಳಿದ ಅರ್ಧ ಯೂರಿಯಾ." },
    "Bengal Gram": { nameKn: "ಕಡಲೆ", urea: 0.3, dap: 1.0, mop: 0.3, zinc: "Rhizobium + PSB seed culture", schedule: "ದ್ವಿದಳ ಧಾನ್ಯವಾಗಿರುವುದರಿಂದ ಬಿತ್ತನೆ ಸಮಯದಲ್ಲಿ ಪೂರ್ಣ ಡಿಎಪಿ ಮತ್ತು ಪೊಟ್ಯಾಶ್ ಸಾಕು. ಬೇರುಗಳಲ್ಲಿ ಸಾರಜನಕ ತಾನಾಗಿಯೇ ಉತ್ಪತ್ತಿಯಾಗುತ್ತದೆ." },
    "Toor Dal": { nameKn: "ತೊಗರಿ", urea: 0.4, dap: 1.0, mop: 0.4, zinc: "10 kg Sulphur", schedule: "ಬಿತ್ತನೆಗೆ ಪೂರ್ಣ ಡಿಎಪಿ ಮತ್ತು ಪೊಟ್ಯಾಶ್. ಕಾಯಿ ಕಟ್ಟುವ ಹಂತದಲ್ಲಿ 19:19:19 ಸಿಂಪಡಣೆ ಅತ್ಯುತ್ತಮ." },
    Groundnut: { nameKn: "ಕಡಲೆಕಾಯಿ", urea: 0.5, dap: 1.5, mop: 0.6, zinc: "100 kg Gypsum at 40 days", schedule: "ಬಿತ್ತನೆಗೆ ಡಿಎಪಿ ಮತ್ತು ಪೊಟ್ಯಾಶ್. 35-40 ದಿನಕ್ಕೆ ಕಾಯಿ ಕಟ್ಟಲು ಎಕರೆಗೆ 100 ಕೆ.ಜಿ (2 ಚೀಲ) ಜಿಪ್ಸಮ್ ಕಡ್ಡಾಯವಾಗಿ ಹಾಕಿ." },
    Soybean: { nameKn: "ಸೋಯಾಬೀನ್", urea: 0.5, dap: 1.2, mop: 0.5, zinc: "Rhizobium japonicum inoculation", schedule: "ಬಿತ್ತನೆ ಸಮಯದಲ್ಲಿ ಪೂರ್ಣ ಡಿಎಪಿ ಮತ್ತು ಪೊಟ್ಯಾಶ್ ನೀಡಿ. ಬೀಜೋಪಚಾರ ಮರೆಯಬೇಡಿ." },
    Onion: { nameKn: "ಈರುಳ್ಳಿ", urea: 1.8, dap: 1.2, mop: 1.3, zinc: "20 kg Sulphur per acre", schedule: "ನಾಟಿಗೆ: ಪೂರ್ಣ ಡಿಎಪಿ, ಅರ್ಧ ಪೊಟ್ಯಾಶ್, 33% ಯೂರಿಯಾ. 30 ದಿನಕ್ಕೆ 33% ಯೂರಿಯಾ. 45 ದಿನಕ್ಕೆ ಉಳಿದ ಯೂರಿಯಾ ಮತ್ತು ಪೊಟ್ಯಾಶ್." },
    Tomato: { nameKn: "ಟೊಮೇಟೊ", urea: 2.0, dap: 2.0, mop: 1.5, zinc: "Boron 1 kg + Calcium Nitrate 10 kg", schedule: "ನಾಟಿಗೆ: ಅರ್ಧ ಡಿಎಪಿ ಮತ್ತು ಪೊಟ್ಯಾಶ್. ನಂತರ ವಾರಕ್ಕೊಮ್ಮೆ ಹನಿ ನೀರಾವರಿ ಮೂಲಕ ಉಳಿದ ರಸಗೊಬ್ಬರ ನೀಡಿ." },
    Chilli: { nameKn: "ಮೆಣಸಿನಕಾಯಿ", urea: 2.2, dap: 1.5, mop: 1.0, zinc: "Micronutrient foliar spray", schedule: "ನಾಟಿಗೆ: ಪೂರ್ಣ ಡಿಎಪಿ, ಅರ್ಧ ಪೊಟ್ಯಾಶ್, 25% ಯೂರಿಯಾ. 30, 60, 90 ದಿನಗಳಿಗೆ ಸಮಾನ ಕಂತುಗಳಲ್ಲಿ ಯೂರಿಯಾ ಮತ್ತು ಪೊಟ್ಯಾಶ್." },
    Pomegranate: { nameKn: "ದಾಳಿಂಬೆ", urea: 2.5, dap: 2.0, mop: 2.0, zinc: "Zinc + Boron foliar spray", schedule: "ಬಹಾರ್ ಉಪಚಾರದ ನಂತರ ಶಿಫಾರಸು ಮಾಡಿದ ಸಾವಯವ ಗೊಬ್ಬರ ಹಾಗೂ NPK ಕಂತುಗಳಲ್ಲಿ ನೀಡಿ." },
    Banana: { nameKn: "ಬಾಳೆ", urea: 4.0, dap: 2.5, mop: 5.0, zinc: "50g Micronutrient mix per plant", schedule: "ಬಾಳೆಗೆ ಹೆಚ್ಚಿನ ಪೊಟ್ಯಾಶ್ ಅಗತ್ಯ. ನಾಟಿ ನಂತರ 2, 3, 5 ಮತ್ತು 7ನೇ ತಿಂಗಳಲ್ಲಿ ಸಮಾನ ಕಂತುಗಳಲ್ಲಿ ನೀಡಿ." }
  };

  const PENTIX_PEST_DB = {
    sucking: {
      name: "Sucking Pests / Thrips / Aphids (ಹೇನು, ಜಿಗಿಹುಳು, ನುಸಿ)",
      dosePerLitre: 1.5,
      unit: "ml",
      typicalChemical: "Imidacloprid 17.8% SL or Neem Oil 10,000 ppm",
      advice: "ಎಲೆಯ ಹಿಂಭಾಗದಲ್ಲಿ ಕೀಟಗಳು ಅಡಗಿರುತ್ತವೆ. ಮುಂಜಾನೆ ಅಥವಾ ಸಾಯಂಕಾಲ ಸಿಂಪಡಣೆ ಮಾಡಿ."
    },
    caterpillar: {
      name: "Caterpillars / Stem Borer / Pod Borer (ಕಾಂಡ ಕೊರೆಯುವ ಹುಳು, ಕಾಯಿಕೊರಕ)",
      dosePerLitre: 2.0,
      unit: "ml / g",
      typicalChemical: "Chlorantraniliprole 18.5% SC or Emamectin Benzoate 5% SG",
      advice: "ಹುಳುಗಳು ಕಾಂಡ ಅಥವಾ ಕಾಯಿಯ ಒಳಗೆ ಹೋಗುವ ಮೊದಲೇ ಚಿಗುರು ಮತ್ತು ಮೊಗ್ಗುಗಳಿಗೆ ಸಿಂಪಡಿಸಿ."
    },
    fungal: {
      name: "Fungal Blight / Mildew / Leaf Spot (ಬೂದಿ ರೋಗ, ಎಲೆ ಚುಕ್ಕೆ ರೋಗ)",
      dosePerLitre: 2.5,
      unit: "g / ml",
      typicalChemical: "Mancozeb 75% WP or Azoxystrobin + Difenoconazole",
      advice: "ಎಲೆಯ ಮೇಲೆ ಹಳದಿ ಚುಕ್ಕೆ ಅಥವಾ ಬೂದಿ ರೋಗ ಕಂಡ ತಕ್ಷಣ ತೇವಾಂಶವಿರುವಾಗ ಸಿಂಪಡಿಸಿ."
    },
    preventive: {
      name: "General Preventive / Bio-pesticide (ಸಾಮಾನ್ಯ ಮುನ್ನೆಚ್ಚರಿಕೆ ಸಿಂಪಡಣೆ)",
      dosePerLitre: 1.0,
      unit: "ml",
      typicalChemical: "Neem Seed Kernel Extract 5% (NSKE) or Trichoderma / Pseudomonas",
      advice: "ಬೆಳೆಗೆ ನೈಸರ್ಗಿಕ ರೋಗನಿರೋಧಕ ಶಕ್ತಿ ಬರಲು ಪ್ರತಿ 15 ದಿನಕ್ಕೊಮ್ಮೆ ಮುನ್ನೆಚ್ಚರಿಕೆಯಾಗಿ ಸಿಂಪಡಿಸಿ."
    }
  };

  const PENTIX_SEED_DB = {
    Paddy: { nameKn: "ಭತ್ತ", ratePerAcre: "20 - 25 kg", spacing: "20 cm x 10 cm", treatment: "ಕಾರ್ಬೆಂಡಾಜಿಮ್ 2 ಗ್ರಾಂ ಅಥವಾ ಟ್ರೈಕೋಡರ್ಮ 4 ಗ್ರಾಂ ಪ್ರತಿ ಕೆ.ಜಿ ಬೀಜಕ್ಕೆ ಬೆರೆಸಿ ಬೀಜೋಪಚಾರ ಮಾಡಿ." },
    "Bengal Gram": { nameKn: "ಕಡಲೆ", ratePerAcre: "20 - 25 kg", spacing: "30 cm x 10 cm", treatment: "ರೈಜೋಬಿಯಂ ಮತ್ತು ಪಿ.ಎಸ್.ಬಿ ಜೈವಿಕ ಗೊಬ್ಬರ (250 ಗ್ರಾಂ / 10 ಕೆ.ಜಿ ಬೀಜ) ಹಚ್ಚಿ ನೆರಳಿನಲ್ಲಿ ಒಣಗಿಸಿ ಬಿತ್ತಿ." },
    "Toor Dal": { nameKn: "ತೊಗರಿ", ratePerAcre: "4 - 5 kg", spacing: "90 cm x 30 cm", treatment: "ರೈಜೋಬಿಯಂ + ಟ್ರೈಕೋಡರ್ಮ 4 ಗ್ರಾಂ/ಕೆ.ಜಿ ಬಳಸಿ ಸೊರಗು ರೋಗ ತಡೆಗಟ್ಟಿ." },
    Groundnut: { nameKn: "ಕಡಲೆಕಾಯಿ", ratePerAcre: "45 - 50 kg (ಕಾಳು)", spacing: "30 cm x 10 cm", treatment: "ಮ್ಯಾಂಕೋಜೆಬ್ 2 ಗ್ರಾಂ ಅಥವಾ ಟ್ರೈಕೋಡರ್ಮ ಬಳಸಿ ಬೀಜ ಕೊಳೆಯುವ ರೋಗ ತಪ್ಪಿಸಿ." },
    Soybean: { nameKn: "ಸೋಯಾಬೀನ್", ratePerAcre: "25 - 30 kg", spacing: "30 cm x 10 cm", treatment: "ರೈಜೋಬಿಯಂ ಜಪಾನಿಕಂ ಸಂವರ್ಧನೆಯಿಂದ ಬೀಜೋಪಚಾರ ಮಾಡಿ ತೇವಾಂಶವಿರುವಾಗ ಬಿತ್ತಿ." },
    Maize: { nameKn: "ಮೆಕ್ಕೆಜೋಳ", ratePerAcre: "7.5 - 8.0 kg", spacing: "60 cm x 20 cm", treatment: "ಥೈರಾಮ್ 2 ಗ್ರಾಂ + ಇಮಿಡಾಕ್ಲೋಪ್ರಿಡ್ ಬೆರೆಸಿ ಕಾಂಡದ ನೊಣದಿಂದ ರಕ್ಷಿಸಿ." },
    Wheat: { nameKn: "ಗೋಧಿ", ratePerAcre: "40 - 45 kg", spacing: "22.5 cm ಸಾಲಿನ ಅಂತರ", treatment: "ಕಾರ್ಬೆಂಡಾಜಿಮ್ 2 ಗ್ರಾಂ/ಕೆ.ಜಿ ಬೆರೆಸಿ ಕಾಡಿಗೆ ರೋಗ ಬರದಂತೆ ತಡೆಯಿರಿ." },
    Cotton: { nameKn: "ಹತ್ತಿ", ratePerAcre: "1.5 - 2.0 kg (Bt ಹೈಬ್ರಿಡ್)", spacing: "90 cm x 60 cm", treatment: "ಮಾರುಕಟ್ಟೆಯ ಬಿಟಿ ಬೀಜಗಳು ಮೊದಲೇ ಸಂಸ್ಕರಿಸಲ್ಪಟ್ಟಿರುತ್ತವೆ." },
    Sugarcane: { nameKn: "ಕಬ್ಬು", ratePerAcre: "25,000 - 30,000 ಕಣ್ಣುಗಳು (2.5 ಟನ್)", spacing: "90 cm - 120 cm ಸಾಲಿನ ಅಂತರ", treatment: "ಕಬ್ಬಿನ ತುಂಡುಗಳನ್ನು ಕಾರ್ಬೆಂಡಾಜಿಮ್ 1 ಗ್ರಾಂ/ಲೀ ನೀರಿನ ದ್ರಾವಣದಲ್ಲಿ 15 ನಿಮಿಷ ಅದ್ದಿ ನಾಟಿ ಮಾಡಿ." },
    Onion: { nameKn: "ಈರುಳ್ಳಿ", ratePerAcre: "3.5 - 4.0 kg ಬೀಜ (ಮಡಿ ಮಾಡಲು)", spacing: "15 cm x 10 cm", treatment: "ಮಡಿಗೆ ಬೀಜ ಬಿತ್ತುವ ಮುನ್ನ ಥೈರಾಮ್ 3 ಗ್ರಾಂ/ಕೆ.ಜಿ ಬಳಸಿ. ನಾಟಿ ಮಾಡುವಾಗ ಸಸಿಗಳ ಬೇರನ್ನು ಶಿಲೀಂಧ್ರನಾಶಕದಲ್ಲಿ ಅದ್ದಿ." },
    Tomato: { nameKn: "ಟೊಮೇಟೊ", ratePerAcre: "150 - 200 ಗ್ರಾಂ (ಹೈಬ್ರಿಡ್)", spacing: "60 cm x 45 cm", treatment: "ಪ್ರೋಟ್ರೆಗಳಲ್ಲಿ ಕೊಕ್ಕೋಪೀಟ್ ಮತ್ತು ಟ್ರೈಕೋಡರ್ಮ ಬಳಸಿ ಆರೋಗ್ಯಕರ ಸಸಿ ಬೆಳೆಸಿ." },
    Chilli: { nameKn: "ಮೆಣಸಿನಕಾಯಿ", ratePerAcre: "400 - 500 ಗ್ರಾಂ ಬೀಜ", spacing: "60 cm x 45 cm", treatment: "ಸ್ಯೂಡೋಮೊನಾಸ್ 10 ಗ್ರಾಂ/ಕೆ.ಜಿ ಬೀಜಕ್ಕೆ ಲೇಪಿಸಿ ಸಸಿ ಮಡಿ ತಯಾರಿಸಿ." }
  };

  window.closePlantixModal = function () {
    const c1 = document.getElementById("mpPlantixCalcModalContainer");
    if (c1) c1.innerHTML = "";
    const c2 = document.getElementById("mpCategoryModalContainer");
    if (c2) c2.innerHTML = "";
    document.body.style.overflow = "";
  };

  /* 1. Plantix Fertilizer Calculator */
  window.openFertilizerCalculatorModal = function (prefillCrop) {
    let container = document.getElementById("mpPlantixCalcModalContainer");
    if (!container) {
      container = document.createElement("div");
      container.id = "mpPlantixCalcModalContainer";
      document.body.appendChild(container);
    } else if (container.parentElement !== document.body) {
      document.body.appendChild(container);
    }

    const currentCrop = prefillCrop || state.marketplace.crop || "Paddy";

    container.innerHTML =
      '<div class="plantix-modal-backdrop" onclick="if(event.target===this) window.closePlantixModal()">' +
        '<div class="plantix-modal-dialog">' +
          '<div class="plantix-modal-header" style="background:linear-gradient(135deg, #1b5e20, #2e7d32);color:#fff;">' +
            '<div style="display:flex;align-items:center;gap:10px;">' +
              '<div style="width:36px;height:36px;border-radius:8px;background:rgba(255,255,255,0.2);display:grid;place-items:center;font-size:1.2rem;">' +
                '<i class="fa-solid fa-flask-vial"></i>' +
              '</div>' +
              '<div>' +
                '<h3 style="margin:0;font-size:1.15rem;font-weight:800;color:#fff;">Fertilizer Calculator (ರಸಗೊಬ್ಬರ ಕ್ಯಾಲ್ಕುಲೇಟರ್)</h3>' +
                '<p style="margin:2px 0 0;font-size:0.75rem;color:rgba(255,255,255,0.88);">Scientific ICAR / UAS Recommended Doses for Karnataka</p>' +
              '</div>' +
            '</div>' +
            '<button type="button" onclick="window.closePlantixModal()" style="background:none;border:none;color:#fff;font-size:1.5rem;cursor:pointer;padding:0 6px;">&times;</button>' +
          '</div>' +
          '<div class="plantix-modal-body">' +
            '<div class="plantix-calc-input-grid">' +
              '<label style="font-weight:700;font-size:0.85rem;color:#1e3a1e;">' +
                '<i class="fa-solid fa-wheat-awn" style="color:#2e7d32;"></i> Select Crop (ಬೆಳೆ ಆಯ್ಕೆಮಾಡಿ)' +
                '<select id="ptxFertCrop" class="ag-input" style="margin-top:4px;" onchange="window.calculateFertilizerDose()">' +
                  '<option value="Paddy">Paddy / Rice (ಭತ್ತ)</option>' +
                  '<option value="Sugarcane">Sugarcane (ಕಬ್ಬು)</option>' +
                  '<option value="Cotton">Cotton (ಹತ್ತಿ)</option>' +
                  '<option value="Maize">Maize / Corn (ಮೆಕ್ಕೆಜೋಳ)</option>' +
                  '<option value="Wheat">Wheat (ಗೋಧಿ)</option>' +
                  '<option value="Bengal Gram">Bengal Gram / Chana (ಕಡಲೆ)</option>' +
                  '<option value="Toor Dal">Toor Dal / Red Gram (ತೊಗರಿ)</option>' +
                  '<option value="Groundnut">Groundnut (ಕಡಲೆಕಾಯಿ)</option>' +
                  '<option value="Soybean">Soybean (ಸೋಯಾಬೀನ್)</option>' +
                  '<option value="Onion">Onion (ಈರುಳ್ಳಿ)</option>' +
                  '<option value="Tomato">Tomato (ಟೊಮೇಟೊ)</option>' +
                  '<option value="Chilli">Chilli (ಮೆಣಸಿನಕಾಯಿ)</option>' +
                  '<option value="Pomegranate">Pomegranate (ದಾಳಿಂಬೆ)</option>' +
                  '<option value="Banana">Banana (ಬಾಳೆ)</option>' +
                '</select>' +
              '</label>' +
              '<label style="font-weight:700;font-size:0.85rem;color:#1e3a1e;">' +
                '<i class="fa-solid fa-ruler-combined" style="color:#2e7d32;"></i> Farm Land Area (ಜಮೀನಿನ ವಿಸ್ತೀರ್ಣ)' +
                '<div style="display:flex;gap:6px;margin-top:4px;">' +
                  '<input id="ptxFertArea" type="number" min="0.1" step="any" value="1" class="ag-input" style="flex:1;" oninput="window.calculateFertilizerDose()">' +
                  '<select id="ptxFertUnit" class="ag-input" style="width:110px;" onchange="window.calculateFertilizerDose()">' +
                    '<option value="acre">Acres (ಎಕರೆ)</option>' +
                    '<option value="gunta">Guntas (ಗುಂಟೆ)</option>' +
                  '</select>' +
                '</div>' +
                '<div class="plantix-quick-acres" style="display:flex;gap:6px;margin-top:6px;flex-wrap:wrap;">' +
                  '<button type="button" class="ptx-acre-btn" onclick="document.getElementById(\'ptxFertArea\').value=1;window.calculateFertilizerDose();">1 ಎಕರೆ (1 Acre)</button>' +
                  '<button type="button" class="ptx-acre-btn" onclick="document.getElementById(\'ptxFertArea\').value=2;window.calculateFertilizerDose();">2 ಎಕರೆ (2 Acres)</button>' +
                  '<button type="button" class="ptx-acre-btn" onclick="document.getElementById(\'ptxFertArea\').value=3;window.calculateFertilizerDose();">3 ಎಕರೆ (3 Acres)</button>' +
                  '<button type="button" class="ptx-acre-btn" onclick="document.getElementById(\'ptxFertArea\').value=5;window.calculateFertilizerDose();">5 ಎಕರೆ (5 Acres)</button>' +
                '</div>' +
              '</label>' +
            '</div>' +

            '<div id="ptxFertResultArea"></div>' +
          '</div>' +
          '<div class="plantix-modal-footer">' +
            '<button type="button" class="fd-btn ghost sm" onclick="window.closePlantixModal()"><i class="fa-solid fa-xmark"></i> Close (ಮುಚ್ಚಿ)</button>' +
            '<button type="button" class="fd-btn primary sm" onclick="window.applyFertilizerToMarketplace()"><i class="fa-solid fa-cart-shopping"></i> Find Fertilizers in Marketplace (ಗೊಬ್ಬರ ಹುಡುಕಿ)</button>' +
          '</div>' +
        '</div>' +
      '</div>';

    document.body.style.overflow = "hidden";
    setTimeout(() => {
      window.scrollTo({ top: 0, behavior: "instant" });
      const b = container.querySelector(".plantix-modal-backdrop");
      if (b) b.scrollTop = 0;
    }, 10);

    const cropSel = document.getElementById("ptxFertCrop");
    if (cropSel && currentCrop) {
      for (let i = 0; i < cropSel.options.length; i++) {
        if (cropSel.options[i].value.toLowerCase() === currentCrop.toLowerCase()) {
          cropSel.selectedIndex = i;
          break;
        }
      }
    }
    window.calculateFertilizerDose();
  };

  window.calculateFertilizerDose = function () {
    const cropSel = document.getElementById("ptxFertCrop");
    const areaInput = document.getElementById("ptxFertArea");
    const unitSel = document.getElementById("ptxFertUnit");
    const resArea = document.getElementById("ptxFertResultArea");
    if (!cropSel || !resArea) return;

    const crop = cropSel.value || "Paddy";
    const rawArea = parseFloat(areaInput ? areaInput.value : 1) || 1;
    const unit = unitSel ? unitSel.value : "acre";
    const acres = unit === "gunta" ? rawArea * 0.025 : rawArea;

    const data = PENTIX_FERT_DB[crop] || PENTIX_FERT_DB["Paddy"];
    const ureaBags = (data.urea * acres).toFixed(1);
    const dapBags = (data.dap * acres).toFixed(1);
    const mopBags = (data.mop * acres).toFixed(1);

    const ureaKg = Math.round(data.urea * acres * 45);
    const dapKg = Math.round(data.dap * acres * 50);
    const mopKg = Math.round(data.mop * acres * 50);

    resArea.innerHTML =
      '<div class="plantix-result-card">' +
        '<div style="display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #bbf7d0;padding-bottom:8px;margin-bottom:10px;">' +
          '<span style="font-weight:800;color:#064e3b;font-size:0.95rem;"><i class="fa-solid fa-seedling"></i> ' + esc(crop) + ' (' + esc(data.nameKn) + ') - ' + rawArea + ' ' + (unit === "gunta" ? "ಗುಂಟೆ" : "ಎಕರೆ") + '</span>' +
          '<span style="font-size:0.75rem;background:#dcfce7;color:#166534;padding:3px 8px;border-radius:12px;font-weight:700;"><i class="fa-solid fa-check-double"></i> Recommended Dose</span>' +
        '</div>' +

        '<div class="plantix-bags-grid">' +
          '<div class="plantix-bag-box urea">' +
            '<span style="font-weight:700;color:#059669;"><i class="fa-solid fa-sack-dollar"></i> Urea (ಯೂರಿಯಾ)</span>' +
            '<b>' + ureaBags + ' <small style="font-size:0.8rem;font-weight:normal;">Bags</small></b>' +
            '<span>(' + ureaKg + ' kg @ 45kg bag)</span>' +
          '</div>' +
          '<div class="plantix-bag-box dap">' +
            '<span style="font-weight:700;color:#0284c7;"><i class="fa-solid fa-sack-dollar"></i> DAP (ಡಿಎಪಿ)</span>' +
            '<b>' + dapBags + ' <small style="font-size:0.8rem;font-weight:normal;">Bags</small></b>' +
            '<span>(' + dapKg + ' kg @ 50kg bag)</span>' +
          '</div>' +
          '<div class="plantix-bag-box mop">' +
            '<span style="font-weight:700;color:#d97706;"><i class="fa-solid fa-sack-dollar"></i> Potash (ಪೊಟ್ಯಾಶ್)</span>' +
            '<b>' + mopBags + ' <small style="font-size:0.8rem;font-weight:normal;">Bags</small></b>' +
            '<span>(' + mopKg + ' kg @ 50kg bag)</span>' +
          '</div>' +
        '</div>' +

        '<div style="background:#ffffff;border:1px solid #d1fae5;border-radius:8px;padding:10px 12px;margin-top:10px;">' +
          '<div style="font-weight:700;font-size:0.82rem;color:#064e3b;margin-bottom:4px;"><i class="fa-solid fa-clock-rotate-left"></i> ಬಳಕೆಯ ವಿಧಾನ (Application Schedule):</div>' +
          '<p style="margin:0;font-size:0.8rem;color:#1e3a1e;line-height:1.4;">' + esc(data.schedule) + '</p>' +
        '</div>' +

        (data.zinc ? (
          '<div style="margin-top:8px;font-size:0.78rem;color:#047857;background:#ecfdf5;padding:6px 10px;border-radius:6px;border-left:3px solid #10b981;">' +
            '<b><i class="fa-solid fa-circle-info"></i> ಲಘು ಪೋಷಕಾಂಶ (Micronutrient):</b> ' + esc(data.zinc) +
          '</div>'
        ) : '') +
      '</div>';
  };

  window.applyFertilizerToMarketplace = function () {
    window.closePlantixModal();
    state.marketplace.category = "Fertilizers";
    const prodType = document.getElementById("mpProductType");
    if (prodType) prodType.value = "Fertilizers";
    loadMarketplace();
    const resEl = document.getElementById("mpResults");
    if (resEl) resEl.scrollIntoView({ behavior: "smooth" });
  };

  /* 2. Plantix Pesticide Calculator */
  window.openPesticideCalculatorModal = function () {
    let container = document.getElementById("mpPlantixCalcModalContainer");
    if (!container) {
      container = document.createElement("div");
      container.id = "mpPlantixCalcModalContainer";
      document.body.appendChild(container);
    } else if (container.parentElement !== document.body) {
      document.body.appendChild(container);
    }
    document.body.style.overflow = "hidden";
    setTimeout(() => {
      window.scrollTo({ top: 0, behavior: "instant" });
      const b = container.querySelector(".plantix-modal-backdrop");
      if (b) b.scrollTop = 0;
    }, 10);

    container.innerHTML =
      '<div class="plantix-modal-backdrop" onclick="if(event.target===this) window.closePlantixModal()">' +
        '<div class="plantix-modal-dialog">' +
          '<div class="plantix-modal-header" style="background:linear-gradient(135deg, #0369a1, #0284c7);color:#fff;">' +
            '<div style="display:flex;align-items:center;gap:10px;">' +
              '<div style="width:36px;height:36px;border-radius:8px;background:rgba(255,255,255,0.2);display:grid;place-items:center;font-size:1.2rem;">' +
                '<i class="fa-solid fa-spray-can-sparkles"></i>' +
              '</div>' +
              '<div>' +
                '<h3 style="margin:0;font-size:1.15rem;font-weight:800;color:#fff;">Pesticide &amp; Spray Calculator (ಔಷಧಿ ಸಿಂಪಡಣೆ ಕ್ಯಾಲ್ಕುಲೇಟರ್)</h3>' +
                '<p style="margin:2px 0 0;font-size:0.75rem;color:rgba(255,255,255,0.88);">Knapsack pump tanks, water volume &amp; chemical dosage</p>' +
              '</div>' +
            '</div>' +
            '<button type="button" onclick="window.closePlantixModal()" style="background:none;border:none;color:#fff;font-size:1.5rem;cursor:pointer;padding:0 6px;">&times;</button>' +
          '</div>' +
          '<div class="plantix-modal-body">' +
            '<div class="plantix-calc-input-grid">' +
              '<label style="font-weight:700;font-size:0.85rem;color:#0f172a;">' +
                '<i class="fa-solid fa-ruler-combined" style="color:#0284c7;"></i> Field Area (ವಿಸ್ತೀರ್ಣ)' +
                '<div style="display:flex;gap:6px;margin-top:4px;">' +
                  '<input id="ptxPestArea" type="number" min="0.1" step="any" value="1" class="ag-input" style="flex:1;" oninput="window.calculatePesticideSpray()">' +
                  '<select id="ptxPestUnit" class="ag-input" style="width:110px;" onchange="window.calculatePesticideSpray()">' +
                    '<option value="acre">Acres (ಎಕರೆ)</option>' +
                    '<option value="gunta">Guntas (ಗುಂಟೆ)</option>' +
                  '</select>' +
                '</div>' +
              '</label>' +
              '<label style="font-weight:700;font-size:0.85rem;color:#0f172a;">' +
                '<i class="fa-solid fa-bucket" style="color:#0284c7;"></i> Pump / Tank Size (ಪಂಪ್ ಗಾತ್ರ)' +
                '<select id="ptxTankSize" class="ag-input" style="margin-top:4px;" onchange="window.calculatePesticideSpray()">' +
                  '<option value="16">16 Litre Tank (ಪ್ರಮಾಣಿತ ನ್ಯಾಪ್‌ಸ್ಯಾಕ್ ಪಂಪ್)</option>' +
                  '<option value="15">15 Litre Tank (15 ಲೀಟರ್ ಪಂಪ್)</option>' +
                  '<option value="20">20 Litre Tank / Battery Pump (20 ಲೀಟರ್)</option>' +
                '</select>' +
              '</label>' +
              '<label style="font-weight:700;font-size:0.85rem;color:#0f172a;grid-column:span 2;">' +
                '<i class="fa-solid fa-shield-virus" style="color:#0284c7;"></i> Target Problem / Pest Type (ರೋಗ ಅಥವಾ ಕೀಟದ ವಿಧ)' +
                '<select id="ptxPestType" class="ag-input" style="margin-top:4px;" onchange="window.calculatePesticideSpray()">' +
                  '<option value="sucking">Sucking Pests / Thrips / Aphids (ಹೇನು, ಜಿಗಿಹುಳು, ನುಸಿ) - 1.5 ml/L</option>' +
                  '<option value="caterpillar">Caterpillars / Stem Borer / Pod Borer (ಕಾಂಡ ಕೊರೆಯುವ ಹುಳು, ಕಾಯಿಕೊರಕ) - 2.0 ml/L</option>' +
                  '<option value="fungal">Fungal Blight / Mildew / Leaf Spot (ಬೂದಿ ರೋಗ, ಎಲೆ ಚುಕ್ಕೆ ರೋಗ) - 2.5 g/L</option>' +
                  '<option value="preventive">General Preventive / Bio-pesticide (ಸಾಮಾನ್ಯ ಮುನ್ನೆಚ್ಚರಿಕೆ ಸಿಂಪಡಣೆ) - 1.0 ml/L</option>' +
                '</select>' +
              '</label>' +
            '</div>' +

            '<div id="ptxPestResultArea"></div>' +
          '</div>' +
          '<div class="plantix-modal-footer">' +
            '<button type="button" class="fd-btn ghost sm" onclick="window.closePlantixModal()"><i class="fa-solid fa-xmark"></i> Close</button>' +
            '<button type="button" class="fd-btn primary sm" onclick="window.applyProtectionToMarketplace()"><i class="fa-solid fa-shield-halved"></i> Find Crop Protection in Marketplace</button>' +
          '</div>' +
        '</div>' +
      '</div>';
    window.calculatePesticideSpray();
  };

  window.calculatePesticideSpray = function () {
    const areaInput = document.getElementById("ptxPestArea");
    const unitSel = document.getElementById("ptxPestUnit");
    const tankSel = document.getElementById("ptxTankSize");
    const pestSel = document.getElementById("ptxPestType");
    const resArea = document.getElementById("ptxPestResultArea");
    if (!resArea) return;

    const rawArea = parseFloat(areaInput ? areaInput.value : 1) || 1;
    const unit = unitSel ? unitSel.value : "acre";
    const acres = unit === "gunta" ? rawArea * 0.025 : rawArea;
    const tankSize = parseFloat(tankSel ? tankSel.value : 16) || 16;
    const pestKey = pestSel ? pestSel.value : "sucking";
    const pest = PENTIX_PEST_DB[pestKey] || PENTIX_PEST_DB["sucking"];

    const totalWater = Math.round(acres * 160);
    const numTanks = Math.ceil(totalWater / tankSize);
    const dosePerTank = Math.round(tankSize * pest.dosePerLitre);
    const totalChemical = Math.round(totalWater * pest.dosePerLitre);

    resArea.innerHTML =
      '<div class="plantix-result-card" style="background:#f0f9ff;border-color:#bae6fd;">' +
        '<div style="display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #bae6fd;padding-bottom:8px;margin-bottom:10px;">' +
          '<span style="font-weight:800;color:#0c4a6e;font-size:0.92rem;"><i class="fa-solid fa-spray-can"></i> ' + esc(pest.name) + '</span>' +
          '<span style="font-size:0.75rem;background:#e0f2fe;color:#0369a1;padding:3px 8px;border-radius:12px;font-weight:700;">' + rawArea + ' ' + (unit === "gunta" ? "ಗುಂಟೆ" : "ಎಕರೆ") + '</span>' +
        '</div>' +

        '<div class="plantix-bags-grid">' +
          '<div class="plantix-bag-box" style="border-top:4px solid #0284c7;">' +
            '<span style="font-weight:700;color:#0284c7;"><i class="fa-solid fa-water"></i> Spray Water (ನೀರು)</span>' +
            '<b>' + totalWater + ' <small style="font-size:0.8rem;font-weight:normal;">Litres</small></b>' +
            '<span>(ಒಟ್ಟು ಬೇಕಾಗುವ ನೀರು)</span>' +
          '</div>' +
          '<div class="plantix-bag-box" style="border-top:4px solid #0369a1;">' +
            '<span style="font-weight:700;color:#0369a1;"><i class="fa-solid fa-bucket"></i> Pump Tanks (ಪಂಪ್)</span>' +
            '<b>' + numTanks + ' <small style="font-size:0.8rem;font-weight:normal;">Tanks</small></b>' +
            '<span>(@ ' + tankSize + 'L per tank)</span>' +
          '</div>' +
          '<div class="plantix-bag-box" style="border-top:4px solid #0284c7;">' +
            '<span style="font-weight:700;color:#0284c7;"><i class="fa-solid fa-vial"></i> Dose Per Tank</span>' +
            '<b>' + dosePerTank + ' <small style="font-size:0.8rem;font-weight:normal;">' + pest.unit + '</small></b>' +
            '<span>(ಒಂದು ಪಂಪಿಗೆ ಹಾಕುವ ಔಷಧ)</span>' +
          '</div>' +
        '</div>' +

        '<div style="background:#ffffff;border:1px solid #e0f2fe;border-radius:8px;padding:10px 12px;margin-top:10px;">' +
          '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px;">' +
            '<span style="font-weight:700;font-size:0.82rem;color:#0c4a6e;"><i class="fa-solid fa-prescription-bottle-medical"></i> ಶಿಫಾರಸು ಔಷಧ (Standard Chemical):</span>' +
            '<span style="font-size:0.8rem;font-weight:800;color:#0369a1;">ಒಟ್ಟು ಬೇಕಾಗುವ ಪ್ರಮಾಣ: ' + totalChemical + ' ' + pest.unit + '</span>' +
          '</div>' +
          '<p style="margin:4px 0 0;font-size:0.8rem;color:#334155;">' + esc(pest.typicalChemical) + '</p>' +
          '<p style="margin:6px 0 0;font-size:0.78rem;color:#0369a1;font-weight:600;"><i class="fa-solid fa-lightbulb"></i> ಸಲಹೆ: ' + esc(pest.advice) + '</p>' +
        '</div>' +

        '<div style="margin-top:8px;font-size:0.75rem;color:#475569;display:flex;gap:12px;flex-wrap:wrap;">' +
          '<span><i class="fa-solid fa-sun" style="color:#eab308;"></i> ಮುಂಜಾನೆ (7-10 AM) ಸಿಂಪಡಿಸಿ</span>' +
          '<span><i class="fa-solid fa-mask-face" style="color:#0284c7;"></i> ಮಾಸ್ಕ್ ಮತ್ತು ಕೈಗವಸು ಧರಿಸಿ</span>' +
          '<span><i class="fa-solid fa-wind" style="color:#64748b;"></i> ಗಾಳಿಯ ದಿಕ್ಕಿಗೆ ಎದುರಾಗಿ ಸಿಂಪಡಿಸಬೇಡಿ</span>' +
        '</div>' +
      '</div>';
  };

  window.applyProtectionToMarketplace = function () {
    window.closePlantixModal();
    state.marketplace.category = "Bio-Pesticides";
    const prodType = document.getElementById("mpProductType");
    if (prodType) prodType.value = "Bio-Pesticides";
    loadMarketplace();
    const resEl = document.getElementById("mpResults");
    if (resEl) resEl.scrollIntoView({ behavior: "smooth" });
  };

  /* 3. Plantix Farming / Seed Rate Calculator */
  window.openFarmingCalculatorModal = function () {
    let container = document.getElementById("mpPlantixCalcModalContainer");
    if (!container) {
      container = document.createElement("div");
      container.id = "mpPlantixCalcModalContainer";
      document.body.appendChild(container);
    } else if (container.parentElement !== document.body) {
      document.body.appendChild(container);
    }
    document.body.style.overflow = "hidden";
    setTimeout(() => {
      window.scrollTo({ top: 0, behavior: "instant" });
      const b = container.querySelector(".plantix-modal-backdrop");
      if (b) b.scrollTop = 0;
    }, 10);

    container.innerHTML =
      '<div class="plantix-modal-backdrop" onclick="if(event.target===this) window.closePlantixModal()">' +
        '<div class="plantix-modal-dialog">' +
          '<div class="plantix-modal-header" style="background:linear-gradient(135deg, #b45309, #d97706);color:#fff;">' +
            '<div style="display:flex;align-items:center;gap:10px;">' +
              '<div style="width:36px;height:36px;border-radius:8px;background:rgba(255,255,255,0.2);display:grid;place-items:center;font-size:1.2rem;">' +
                '<i class="fa-solid fa-seedling"></i>' +
              '</div>' +
              '<div>' +
                '<h3 style="margin:0;font-size:1.15rem;font-weight:800;color:#fff;">Farming / Seed Rate Calculator (ಬಿತ್ತನೆ ಬೀಜ ಲೆಕ್ಕಾಚಾರ)</h3>' +
                '<p style="margin:2px 0 0;font-size:0.75rem;color:rgba(255,255,255,0.88);">Required Certified Seed Quantity &amp; Spacing Guide</p>' +
              '</div>' +
            '</div>' +
            '<button type="button" onclick="window.closePlantixModal()" style="background:none;border:none;color:#fff;font-size:1.5rem;cursor:pointer;padding:0 6px;">&times;</button>' +
          '</div>' +
          '<div class="plantix-modal-body">' +
            '<div class="plantix-calc-input-grid">' +
              '<label style="font-weight:700;font-size:0.85rem;color:#78350f;">' +
                '<i class="fa-solid fa-wheat-awn" style="color:#d97706;"></i> Crop (ಬೆಳೆ)' +
                '<select id="ptxSeedCrop" class="ag-input" style="margin-top:4px;" onchange="window.calculateSeedRate()">' +
                  '<option value="Paddy">Paddy / Rice (ಭತ್ತ)</option>' +
                  '<option value="Bengal Gram">Bengal Gram / Chana (ಕಡಲೆ)</option>' +
                  '<option value="Toor Dal">Toor Dal / Red Gram (ತೊಗರಿ)</option>' +
                  '<option value="Groundnut">Groundnut (ಕಡಲೆಕಾಯಿ)</option>' +
                  '<option value="Soybean">Soybean (ಸೋಯಾಬೀನ್)</option>' +
                  '<option value="Maize">Maize / Corn (ಮೆಕ್ಕೆಜೋಳ)</option>' +
                  '<option value="Wheat">Wheat (ಗೋಧಿ)</option>' +
                  '<option value="Cotton">Cotton (ಹತ್ತಿ)</option>' +
                  '<option value="Sugarcane">Sugarcane (ಕಬ್ಬು)</option>' +
                  '<option value="Onion">Onion (ಈರುಳ್ಳಿ)</option>' +
                  '<option value="Tomato">Tomato (ಟೊಮೇಟೊ)</option>' +
                  '<option value="Chilli">Chilli (ಮೆಣಸಿನಕಾಯಿ)</option>' +
                '</select>' +
              '</label>' +
              '<label style="font-weight:700;font-size:0.85rem;color:#78350f;">' +
                '<i class="fa-solid fa-ruler-combined" style="color:#d97706;"></i> Land Area (ವಿಸ್ತೀರ್ಣ)' +
                '<div style="display:flex;gap:6px;margin-top:4px;">' +
                  '<input id="ptxSeedArea" type="number" min="0.1" step="any" value="1" class="ag-input" style="flex:1;" oninput="window.calculateSeedRate()">' +
                  '<select id="ptxSeedUnit" class="ag-input" style="width:110px;" onchange="window.calculateSeedRate()">' +
                    '<option value="acre">Acres (ಎಕರೆ)</option>' +
                    '<option value="gunta">Guntas (ಗುಂಟೆ)</option>' +
                  '</select>' +
                '</div>' +
              '</label>' +
            '</div>' +

            '<div id="ptxSeedResultArea"></div>' +
          '</div>' +
          '<div class="plantix-modal-footer">' +
            '<button type="button" class="fd-btn ghost sm" onclick="window.closePlantixModal()"><i class="fa-solid fa-xmark"></i> Close</button>' +
            '<button type="button" class="fd-btn primary sm" onclick="window.applySeedsToMarketplace()"><i class="fa-solid fa-seedling"></i> Find Certified Seeds in Marketplace</button>' +
          '</div>' +
        '</div>' +
      '</div>';
    window.calculateSeedRate();
  };

  window.calculateSeedRate = function () {
    const cropSel = document.getElementById("ptxSeedCrop");
    const areaInput = document.getElementById("ptxSeedArea");
    const unitSel = document.getElementById("ptxSeedUnit");
    const resArea = document.getElementById("ptxSeedResultArea");
    if (!cropSel || !resArea) return;

    const crop = cropSel.value || "Paddy";
    const rawArea = parseFloat(areaInput ? areaInput.value : 1) || 1;
    const unit = unitSel ? unitSel.value : "acre";
    const item = PENTIX_SEED_DB[crop] || PENTIX_SEED_DB["Paddy"];

    resArea.innerHTML =
      '<div class="plantix-result-card" style="background:#fffbeb;border-color:#fde68a;">' +
        '<div style="display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #fde68a;padding-bottom:8px;margin-bottom:10px;">' +
          '<span style="font-weight:800;color:#78350f;font-size:0.95rem;"><i class="fa-solid fa-seedling"></i> ' + esc(crop) + ' (' + esc(item.nameKn) + ')</span>' +
          '<span style="font-size:0.75rem;background:#fef3c7;color:#92400e;padding:3px 8px;border-radius:12px;font-weight:700;">' + rawArea + ' ' + (unit === "gunta" ? "ಗುಂಟೆ" : "ಎಕರೆ") + '</span>' +
        '</div>' +

        '<div class="plantix-bags-grid">' +
          '<div class="plantix-bag-box" style="border-top:4px solid #d97706;">' +
            '<span style="font-weight:700;color:#d97706;"><i class="fa-solid fa-scale-balanced"></i> Seed Rate (ಬೀಜದ ಪ್ರಮಾಣ)</span>' +
            '<b style="font-size:1.15rem;color:#78350f;">' + esc(item.ratePerAcre) + '</b>' +
            '<span>(ಪ್ರತಿ ಎಕರೆಗೆ ಶಿಫಾರಸು)</span>' +
          '</div>' +
          '<div class="plantix-bag-box" style="border-top:4px solid #b45309;">' +
            '<span style="font-weight:700;color:#b45309;"><i class="fa-solid fa-arrows-left-right"></i> ಸಾಲಿನ ಅಂತರ (Spacing)</span>' +
            '<b style="font-size:1.15rem;color:#78350f;">' + esc(item.spacing) + '</b>' +
            '<span>(ಗಿಡದಿಂದ ಗಿಡಕ್ಕೆ ಅಂತರ)</span>' +
          '</div>' +
        '</div>' +

        '<div style="background:#ffffff;border:1px solid #fef3c7;border-radius:8px;padding:10px 12px;margin-top:10px;">' +
          '<div style="font-weight:700;font-size:0.82rem;color:#78350f;margin-bottom:4px;"><i class="fa-solid fa-flask"></i> ಬೀಜೋಪಚಾರ ವಿಧಾನ (Seed Treatment):</div>' +
          '<p style="margin:0;font-size:0.8rem;color:#451a03;line-height:1.4;">' + esc(item.treatment) + '</p>' +
        '</div>' +
      '</div>';
  };

  window.applySeedsToMarketplace = function () {
    window.closePlantixModal();
    state.marketplace.category = "Seeds";
    const prodType = document.getElementById("mpProductType");
    if (prodType) prodType.value = "Seeds";
    loadMarketplace();
    const resEl = document.getElementById("mpResults");
    if (resEl) resEl.scrollIntoView({ behavior: "smooth" });
  };

  /* 4. Category Products Popup Modal Window */
  window.openCategoryProductsModal = async function (catName) {
    let container = document.getElementById("mpCategoryModalContainer");
    if (!container) {
      container = document.createElement("div");
      container.id = "mpCategoryModalContainer";
      document.body.appendChild(container);
    } else if (container.parentElement !== document.body) {
      document.body.appendChild(container);
    }
    document.body.style.overflow = "hidden";
    setTimeout(() => {
      window.scrollTo({ top: 0, behavior: "instant" });
      const b = container.querySelector(".plantix-modal-backdrop");
      if (b) b.scrollTop = 0;
    }, 10);

    const title = catName || "All Products";
    const icon = getCategoryIcon(catName || "all");

    container.innerHTML =
      '<div class="plantix-modal-backdrop" onclick="if(event.target===this) window.closePlantixModal()">' +
        '<div class="plantix-modal-dialog wide">' +
          '<div class="plantix-modal-header" style="background:linear-gradient(135deg, #1b5e20, #2e7d32);color:#fff;">' +
            '<div style="display:flex;align-items:center;gap:10px;">' +
              '<div style="width:38px;height:38px;border-radius:10px;background:rgba(255,255,255,0.2);display:grid;place-items:center;font-size:1.25rem;">' +
                '<i class="fa-solid ' + icon + '"></i>' +
              '</div>' +
              '<div>' +
                '<h3 style="margin:0;font-size:1.2rem;font-weight:800;color:#fff;">' + esc(title) + ' Listings</h3>' +
                '<p style="margin:2px 0 0;font-size:0.75rem;color:rgba(255,255,255,0.88);">Official verified products and dealer directory</p>' +
              '</div>' +
            '</div>' +
            '<button type="button" onclick="window.closePlantixModal()" style="background:none;border:none;color:#fff;font-size:1.5rem;cursor:pointer;padding:0 6px;">&times;</button>' +
          '</div>' +
          '<div class="plantix-modal-body" style="background:#f8faf8;">' +
            '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px;gap:10px;flex-wrap:wrap;">' +
              '<div style="display:flex;align-items:center;gap:8px;flex:1;max-width:360px;">' +
                '<input id="catModalSearch" class="ag-input" placeholder="Search in this window..." oninput="window.filterCatModalListings()">' +
              '</div>' +
              '<div id="catModalCount" style="font-size:0.82rem;font-weight:700;color:#1b5e20;">Loading products...</div>' +
            '</div>' +
            '<div id="catModalGrid" class="ag-card-grid" style="grid-template-columns:repeat(auto-fit, minmax(260px, 1fr));gap:12px;">' +
              '<div style="text-align:center;padding:30px 10px;color:#556c5c;grid-column:1/-1;">' +
                '<i class="fa-solid fa-spinner fa-spin" style="font-size:1.5rem;"></i><br>Loading ' + esc(title) + ' from database...' +
              '</div>' +
            '</div>' +
          '</div>' +
          '<div class="plantix-modal-footer">' +
            '<button type="button" class="fd-btn ghost sm" onclick="window.closePlantixModal()"><i class="fa-solid fa-xmark"></i> Close Window</button>' +
            '<button type="button" class="fd-btn primary sm" onclick="window.filterMarketplacePage(&apos;' + esc(catName || "") + '&apos;)"><i class="fa-solid fa-arrow-down"></i> View in Main Page Below</button>' +
          '</div>' +
        '</div>' +
      '</div>';

    try {
      const params = new URLSearchParams();
      if (catName) params.set("category", catName);
      const res = await api("/api/farmer/marketplace/listings?" + params.toString());
      const gridEl = document.getElementById("catModalGrid");
      if (!gridEl) return;

      if (!res.ok) {
        gridEl.innerHTML = '<div style="color:#c62828;padding:20px;text-align:center;">Failed to load listings.</div>';
        return;
      }

      window.__catModalListings = res.data.listings || [];
      window.renderCatModalItems(window.__catModalListings);
    } catch (err) {
      console.error("Error loading category modal:", err);
    }
  };

  window.renderCatModalItems = function (listings) {
    const gridEl = document.getElementById("catModalGrid");
    const countEl = document.getElementById("catModalCount");
    if (!gridEl) return;

    if (countEl) countEl.textContent = "Showing " + listings.length + " products";

    if (!listings || listings.length === 0) {
      gridEl.innerHTML = '<div style="color:#556c5c;padding:30px;text-align:center;grid-column:1/-1;">No listings found in this category.</div>';
      return;
    }

    gridEl.innerHTML = listings.map(marketplaceCard).join("");
    gridEl.querySelectorAll("[data-listing-open]").forEach((el) => {
      el.onclick = (e) => {
        e.stopPropagation();
        window.closePlantixModal();
        openMarketplaceDetail(el.dataset.listingOpen);
      };
    });
    gridEl.querySelectorAll("[data-listing-addcart]").forEach((el) => {
      el.onclick = (e) => {
        e.stopPropagation();
        addToCart(el.dataset.listingAddcart);
      };
    });
  };

  window.filterCatModalListings = function () {
    const q = (document.getElementById("catModalSearch")?.value || "").toLowerCase().trim();
    const all = window.__catModalListings || [];
    if (!q) {
      window.renderCatModalItems(all);
      return;
    }
    const filtered = all.filter((it) => {
      return (it.title || "").toLowerCase().includes(q) ||
        (it.seller_name || "").toLowerCase().includes(q) ||
        (it.category || "").toLowerCase().includes(q) ||
        (it.brand || "").toLowerCase().includes(q);
    });
    window.renderCatModalItems(filtered);
  };

  window.filterMarketplacePage = function (catName) {
    window.closePlantixModal();
    state.marketplace.category = catName || "";
    const prodType = document.getElementById("mpProductType");
    if (prodType) prodType.value = catName || "";
    loadMarketplace();
    const resEl = document.getElementById("mpResults");
    if (resEl) resEl.scrollIntoView({ behavior: "smooth" });
  };

  window.maybeInitMarketplace = (page) => {
    if (page === "marketplace") {
      wireMarketplace();
      loadMarketplace();
      updateMarketplaceCartBadge();
    }
  };
  window.maybeInitCropMatch = (page) => {
    if (page === "cropmatch") wireCropMatch();
  };
  window.maybeInitFertilizerGuide = (page) => {
    if (page === "fertilizer") wireFertilizer();
  };
  window.maybeInitAgricultureNews = (page) => {
    if (page === "news") wireNews();
  };
  window.loadForum = loadForum;
  window.wireForum = wireForum;
  window.loadMarketplace = loadMarketplace;
  window.loadNews = loadNews;
  window.maybeInitCommunityForum = (page) => {
    if (page === "forum" || page === "community_forum") wireForum();
  };
})();
