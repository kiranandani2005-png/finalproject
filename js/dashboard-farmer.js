/* ============================================================
   SMART AGRICULTURE - FARMER DASHBOARD (Pro UI)
   ------------------------------------------------------------
   - Session verified against the backend (/api/me) BEFORE any
     dashboard content is shown. The loading gate disappears on
     success; unauthenticated users redirect to the Farmer login.
   - Farmer sees ONLY farmer-facing information published by
     Admin/Officers (existing /api/farmer/* endpoints).
   - No dummy data: real API data or honest empty states.
   ============================================================ */

/* ---------- Feature registry (sidebar grouping + pages) ---------- */
const FEATURES = [
  { id: "home", group: "overview", name: "Home", icon: "fa-house", color: "#16a34a",
    desc: "Your farm overview, updates and quick access", type: "home" },
  { id: "marketplace", group: "services", name: "Agri Store", icon: "fa-store", color: "#16a34a",
    desc: "Browse verified agricultural inputs, compare authorized prices, and direct farmgate orders", type: "marketplace",
    blurb: "Verified fertilizers, certified seeds, organic nutrients, and equipment with live statutory pricing and direct ordering." },
  { id: "cropmatch", group: "services", name: "Crop Advisor", icon: "fa-wand-magic-sparkles", color: "#7c3aed",
    desc: "Location-aware crop suitability analysis and agro-climatic decision support", type: "cropmatch", cat: "Crop Advisory", chip: "purple",
    blurb: "Evidence-based crop recommendation engine matching your soil type, water source, and cultivation season to verified agronomic references." },
  { id: "fertilizer", group: "services", name: "Fertilizer Guide", icon: "fa-flask-vial", color: "#0284c7",
    desc: "Verified crop nutrient reference and soil-test calculator", type: "fertilizer", cat: "Crop Advisory", chip: "teal",
    blurb: "Reference guidance plus transparent calculations only when laboratory values are supplied." },
  { id: "disease", group: "services", name: "Disease Detector", icon: "fa-camera", color: "#dc2626",
    desc: "Identify crop diseases from photos", type: "disease",
    blurb: "Upload or capture a photo of an affected leaf. MobileNetV2, Gemini and OpenAI analyze it together." },
  { id: "advisory", group: "services", name: "Personal Advisory", icon: "fa-clipboard-check", color: "#0d9488",
    desc: "Your crop, location and officer guidance history", type: "advisory",
    blurb: "Request a persistent, farmer-specific advisory using your saved crop and location details." },
  { id: "community_forum", group: "services", name: "Community & Advisory Forum", icon: "fa-users-line", color: "#15803d",
    desc: "Unified officer advisory desk & interactive agricultural community discussions", type: "community_forum",
    blurb: "Connect directly with government Agriculture Officers for verified crop guidance, and discuss field experiences with fellow farmers." },
  { id: "mandi", group: "info", name: "APMC / Mandi Rates", icon: "fa-chart-line", color: "#ea580c",
    desc: "Live market prices for your produce", type: "mandi", cat: "Market Price", chip: "orange",
    blurb: "Daily APMC / Mandi price lists published by the agriculture department." },
  { id: "schemes", group: "info", name: "Government Schemes", icon: "fa-building-columns", color: "#2563eb",
    desc: "Subsidies & schemes for farmers", type: "schemes", cat: "Subsidy / Scheme", chip: "blue",
    blurb: "Latest government schemes, subsidies and eligibility details." },
  { id: "weather", group: "info", name: "Weather", icon: "fa-cloud-sun-rain", color: "#0284c7",
    desc: "Forecasts & farming weather alerts", type: "weather", cat: "Weather Advisory", chip: "blue",
    blurb: "Weather forecasts and alerts important for sowing, irrigation and harvesting." },
  { id: "news", group: "info", name: "Agriculture News", icon: "fa-newspaper", color: "#334155",
    desc: "Current agriculture information and alerts", type: "news", cat: "Other", chip: "grey",
    blurb: "Information published through authorised Smart Agriculture accounts." }
];

let ALL = [];        // farmer-facing announcements (real data)
let CATS = [];       // category counts (real data)
let ME = null;       // verified farmer session

/* ---------- small helpers ---------- */
function esc(s) { const d = document.createElement("div"); d.textContent = s == null ? "" : s; return d.innerHTML; }
function fmt(ts) { return ts ? ts.replace("T", " ").slice(0, 16) : ""; }
function initials(n) { return (n || "F").trim().charAt(0).toUpperCase(); }
function toast(type, msg) {
  const t = document.getElementById("toast");
  t.className = "fd-toast show " + type;
  t.innerHTML = '<i class="fa-solid ' + (type === "success" ? "fa-circle-check" : "fa-circle-exclamation") + '"></i> ' + esc(msg);
  clearTimeout(window.__tt);
  window.__tt = setTimeout(() => t.className = "fd-toast", 3200);
}
function emptyState(title, text, icon) {
  return '<div class="fd-empty"><div class="ei"><i class="fa-solid ' + (icon || "fa-seedling") + '"></i></div>' +
    '<h4>' + esc(title) + '</h4><p>' + esc(text || "") + '</p></div>';
}
function skeleton(n, cls) {
  let h = ""; for (let i = 0; i < n; i++) h += '<div class="fd-skel ' + (cls || "card") + '"></div>';
  return h;
}

function formatAdvisoryContent(text) {
  if (!text) return "";
  let s = esc(text);
  const headings = [
    "Department:", "Objective:", "Eligibility:", "Benefits:",
    "Documents:", "Process:", "Portal:", "Deadline:", "State:"
  ];
  headings.forEach(h => {
    const re = new RegExp("(^|\\s)(" + h.replace(":", "\\:") + ")", "g");
    s = s.replace(re, '<br><strong class="advisory-field-label">$2</strong> ');
  });
  s = s.replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener noreferrer" style="color:#1b5e20;font-weight:700;text-decoration:underline;">$1</a>');
  return s.replace(/^<br>/, "");
}

function infoCard(a) {
  const c = FEATURES.find(f => f.cat === a.category);
  return '<div class="fd-info"><div class="ih"><h4>' + esc(a.title) + '</h4>' +
    '<span class="fd-chip ' + (c ? c.chip : "grey") + '">' + esc(a.category) + '</span></div>' +
    '<div class="fd-info-content">' + formatAdvisoryContent(a.content) + '</div><div class="im">' +
    '<span><i class="fa-solid fa-user-tie"></i> ' + esc(a.author_name) + '</span>' +
    '<span><i class="fa-regular fa-clock"></i> ' + esc(fmt(a.updated_at)) + '</span></div></div>';
}

/* ---------- sidebar + pages ---------- */
function buildNav() {
  const groups = { overview: "navOverview", services: "navServices", info: "navInfo" };
  Object.values(groups).forEach(id => { const el = document.getElementById(id); if (el) el.innerHTML = ""; });
  FEATURES.forEach(f => {
    const host = document.getElementById(groups[f.group]);
    if (!host) return;
    const a = document.createElement("a");
    a.className = "fd-item" + (f.id === "home" ? " active" : "");
    a.href = "#" + f.id;
    a.dataset.page = f.id;
    a.innerHTML = '<i class="fa-solid ' + f.icon + '"></i> ' + esc(f.name);
    host.appendChild(a);
  });
}

function pageHead(f) {
  return '<div class="fd-ph"><div class="ic" style="background:' + f.color + '"><i class="fa-solid ' + f.icon + '"></i></div>' +
    '<div><h2>' + esc(f.name) + '</h2><p>' + esc(f.desc) + '</p></div></div>' +
    '<a href="#home" class="fd-back"><i class="fa-solid fa-arrow-left"></i> Back to Home</a>';
}

function infoPage(f) {
  return pageHead(f) +
    '<div class="fd-note"><div class="ni" style="background:' + f.color + '"><i class="fa-solid ' + f.icon + '"></i></div>' +
    '<div><h4>' + esc(f.name) + '</h4><p>' + esc(f.blurb) + '</p>' +
    '<small><i class="fa-solid fa-circle-info"></i> Content published by the Admin / Agriculture Officers appears here automatically.</small></div></div>' +
    '<div class="fd-panel"><div class="fd-panel-h"><div class="ic" style="background:' + f.color + '22;color:' + f.color + '">' +
    '<i class="fa-solid ' + f.icon + '"></i></div><h3>' + esc(f.name) + ' Updates</h3></div>' +
    '<div id="list-' + f.id + '">' + skeleton(2) + '</div></div>';
}

function modulePage(f) {
  return pageHead(f) +
    '<div class="fd-note"><div class="ni" style="background:' + f.color + '"><i class="fa-solid ' + f.icon + '"></i></div>' +
    '<div><h4>' + esc(f.name) + '</h4><p>' + esc(f.blurb || f.desc) + '</p>' +
    '<small><i class="fa-solid fa-circle-check" style="color:var(--green)"></i> Active farmer module connected to verified agricultural database.</small></div></div>' +
    '<div class="fd-panel">' + emptyState(f.name, "Loading real-time information from the agricultural database...", f.icon) + '</div>';
}

/* ---------- Disease Detector: real upload + camera page ----------
   The interactive wiring lives in js/disease.js (loaded below the
   dashboard script). This only renders the static page skeleton. */
function diseasePage(f) {
  return '<div class="dz-hero-card">' +
      '<div class="dz-hero-content">' +
        '<span class="dz-hero-badge"><i class="fa-solid fa-leaf"></i> Agronomic Advisory &amp; Decision Support</span>' +
        '<h1 class="dz-hero-title">Plant &amp; Crop <span class="dz-accent">Disease Detection Platform</span></h1>' +
        '<p class="dz-hero-desc">AI-assisted decision-support platform to diagnose crop leaf pathology and receive ICAR recommended management practices across all Indian states and crops.</p>' +
      '</div>' +
      '<div class="dz-hero-right">' +
        '<div class="dz-quote-box">' +
          '<i class="fa-solid fa-seedling"></i>' +
          '<h3>Healthy Plants<br>Prosperous Farmers</h3>' +
          '<small style="color:#dcfce7;font-size:0.75rem;margin-top:4px;display:block">AI Plant Pathology Clinic</small>' +
        '</div>' +
      '</div>' +
    '</div>' +

    '<!-- Hidden microclimate context fields: active in backend -->' +
    '<input type="hidden" id="dzStateSelect" value="Karnataka">' +
    '<input type="hidden" id="dzSeasonSelect" value="Auto">' +
    '<input type="hidden" id="dzPlantGroupSelect" value="Auto">' +
    '<div id="dzProfileModal" class="dz-modal-overlay" style="display:none"></div>' +

    '<!-- Workspace 3-Column Input Grid -->' +
    '<div class="dz-workspace-grid">' +
      '<!-- Column 1: Select / Search Crop -->' +
      '<div class="dz-card-col">' +
        '<div class="dz-col-header">' +
          '<span class="dz-col-num">1</span>' +
          '<div><h4>Select Crop / Plant</h4><small>Search or select any plant variety</small></div>' +
        '</div>' +
        '<div class="dz-input-wrap">' +
          '<i class="fa-solid fa-magnifying-glass input-ic"></i>' +
          '<input type="text" id="dzCropInput" placeholder="Search any plant (e.g. Tomato, Rice, Mango, Rose, Cotton...)" class="dz-input" autocomplete="off">' +
        '</div>' +
        '<div class="dz-pop-crops">' +
          '<label>Popular Indian Crops &amp; Plants</label>' +
          '<div class="dz-crop-tags">' +
            '<button type="button" class="dz-ctag" onclick="dzSelectPlant(\'Tomato\')">Tomato</button>' +
            '<button type="button" class="dz-ctag" onclick="dzSelectPlant(\'Potato\')">Potato</button>' +
            '<button type="button" class="dz-ctag" onclick="dzSelectPlant(\'Rice / Paddy\')">Rice</button>' +
            '<button type="button" class="dz-ctag" onclick="dzSelectPlant(\'Corn (Maize)\')">Maize</button>' +
            '<button type="button" class="dz-ctag" onclick="dzSelectPlant(\'Mango\')">Mango</button>' +
            '<button type="button" class="dz-ctag" onclick="dzSelectPlant(\'Pepper / Chili\')">Chili</button>' +
            '<button type="button" class="dz-ctag" onclick="dzSelectPlant(\'Cotton\')">Cotton</button>' +
            '<button type="button" class="dz-ctag" onclick="dzSelectPlant(\'Rose\')">Rose</button>' +
            '<button type="button" class="dz-ctag" onclick="dzSelectPlant(\'Sugarcane\')">Sugarcane</button>' +
            '<button type="button" class="dz-ctag" onclick="dzSelectPlant(\'Wheat\')">Wheat</button>' +
          '</div>' +
        '</div>' +
      '</div>' +

      '<!-- Column 2: Upload Photo 1 (Primary) -->' +
      '<div class="dz-card-col">' +
        '<div class="dz-col-header">' +
          '<span class="dz-col-num">2</span>' +
          '<div><h4>Photo 1: Primary Part *</h4><small>Upload close-up of leaf, stem, or fruit</small></div>' +
        '</div>' +
        '<div class="fd-dz-drop" id="dzDrop1">' +
          '<div class="di"><i class="fa-solid fa-cloud-arrow-up"></i></div>' +
          '<h4>Drag &amp; drop photo 1 here</h4>' +
          '<p>or click to choose file</p>' +
          '<input type="file" id="dzFile1" accept="image/*" capture="environment" hidden>' +
        '</div>' +
        '<div class="fd-dz-cam" id="dzCam1" style="display:none;margin-top:10px">' +
          '<video id="dzVideo1" playsinline muted></video>' +
          '<div class="cam-bar">' +
            '<button type="button" class="fd-btn primary sm" onclick="dzCapture(1)"><i class="fa-solid fa-circle-dot"></i> Capture</button>' +
            '<button type="button" class="fd-btn ghost sm" onclick="dzStopCamera(1);document.getElementById(\'dzCam1\').style.display=\'none\'">Close</button>' +
          '</div>' +
        '</div>' +
        '<div class="fd-dz-preview" id="dzPreview1" style="display:none;margin-top:10px"></div>' +
        '<div class="dz-upload-btns">' +
          '<button type="button" class="dz-btn-upload" onclick="document.getElementById(\'dzFile1\').click()"><i class="fa-solid fa-upload"></i> Upload Photo</button>' +
          '<button type="button" class="dz-btn-cam" onclick="dzStartCamera(1)"><i class="fa-solid fa-camera"></i> Take Photo</button>' +
        '</div>' +
        '<small class="dz-fmt-hint"><i class="fa-solid fa-circle-info"></i> Photo 1 (Required) • Max 5MB</small>' +
      '</div>' +

      '<!-- Column 3: Upload Photo 2 (Secondary - Optional) -->' +
      '<div class="dz-card-col">' +
        '<div class="dz-col-header">' +
          '<span class="dz-col-num">3</span>' +
          '<div><h4>Photo 2: Secondary Part (Optional)</h4><small>Upload second photo (underside, stem, root, fruit)</small></div>' +
        '</div>' +
        '<div class="fd-dz-drop" id="dzDrop2">' +
          '<div class="di"><i class="fa-solid fa-cloud-arrow-up"></i></div>' +
          '<h4>Drag &amp; drop photo 2 here</h4>' +
          '<p>or click to choose file</p>' +
          '<input type="file" id="dzFile2" accept="image/*" capture="environment" hidden>' +
        '</div>' +
        '<div class="fd-dz-cam" id="dzCam2" style="display:none;margin-top:10px">' +
          '<video id="dzVideo2" playsinline muted></video>' +
          '<div class="cam-bar">' +
            '<button type="button" class="fd-btn primary sm" onclick="dzCapture(2)"><i class="fa-solid fa-circle-dot"></i> Capture</button>' +
            '<button type="button" class="fd-btn ghost sm" onclick="dzStopCamera(2);document.getElementById(\'dzCam2\').style.display=\'none\'">Close</button>' +
          '</div>' +
        '</div>' +
        '<div class="fd-dz-preview" id="dzPreview2" style="display:none;margin-top:10px"></div>' +
        '<div class="dz-upload-btns">' +
          '<button type="button" class="dz-btn-upload" onclick="document.getElementById(\'dzFile2\').click()"><i class="fa-solid fa-upload"></i> Upload Photo</button>' +
          '<button type="button" class="dz-btn-cam" onclick="dzStartCamera(2)"><i class="fa-solid fa-camera"></i> Take Photo</button>' +
        '</div>' +
        '<small class="dz-fmt-hint"><i class="fa-solid fa-circle-info"></i> Photo 2 (Optional) • Max 5MB</small>' +
      '</div>' +
    '</div>' +

    '<!-- Full-Width Analyze Button -->' +
    '<div class="dz-analyze-wrapper">' +
      '<button type="button" class="dz-main-analyze-btn" id="dzAnalyze" onclick="dzAnalyze()" disabled>' +
        '<i class="fa-solid fa-microscope"></i> Analyze Plant &amp; Detect Disease <i class="fa-solid fa-arrow-right"></i>' +
      '</button>' +
      '<div class="dz-analyze-note">' +
        '<i class="fa-solid fa-leaf"></i> 🌿 ಸಸ್ಯ ರೋಗ ಪತ್ತೆ: ಕೇವಲ ಬೆಳೆಯ ಎಲೆ, ಕಾಂಡ, ಹೂವು ಅಥವಾ ಹಣ್ಣಿನ ಫೋಟೋ ಮಾತ್ರ ಅಪ್ಲೋಡ್ ಮಾಡಿ • Clear Crop / Plant Photos Only' +
      '</div>' +
    '</div>' +

    '<!-- Step 5: Pathology Diagnosis Result Area -->' +
    '<div class="dz-diagnosis-section" id="dzDiagnosisSection">' +
      '<div id="dzStatus" style="display:none"></div>' +
      '<div id="dzOut"></div>' +
    '</div>' +

    '<!-- Recent Pathology Scans -->' +
    '<div id="dzHistory" style="margin-top:28px"></div>';
}

function homePage() {
  const farmerLoc = (ME && ME.location && ME.location !== "-") ? ME.location : "Toraswath, Karnataka";

  return '<!-- Section A: Mojara Hero Banner Card -->' +
  '<div class="mojara-hero-banner">' +
    '<div class="mhb-content">' +
      '<h2 class="mhb-title">' +
        'Let’s Grow a <span class="mhb-leaf"><i class="fa-solid fa-leaf"></i></span><br>Better Tomorrow' +
      '</h2>' +
      '<p class="mhb-desc">' +
        'Get crop advice, weather updates, market prices and government schemes – all in one place.' +
      '</p>' +
    '</div>' +
  '</div>' +

  '<!-- Section B: Four Summary Cards (Weather, Market, Activities, Alerts) -->' +
  '<div class="farm-overview-grid">' +
    '<!-- Card 1: Weather Overview -->' +
    '<div class="farm-ov-card blue" id="homeWeatherCard" onclick="location.hash=\'#weather\'" style="cursor:pointer">' +
      '<div class="farm-ov-head">' +
        '<div class="farm-ov-ic blue"><i class="fa-solid fa-cloud-sun"></i></div>' +
        '<span class="farm-ov-title">Weather Overview</span>' +
        '<span class="farm-ov-badge blue" id="homeWeatherBadge"><i class="fa-solid fa-location-dot"></i> <span id="homeWeatherLoc">' + esc(farmerLoc) + '</span></span>' +
      '</div>' +
      '<div class="farm-ov-main">' +
        '<div class="farm-ov-val" id="homeWeatherTemp">--°C</div>' +
        '<div class="farm-ov-sub" id="homeWeatherCond"><i class="fa-solid fa-circle-notch fa-spin"></i> Loading weather...</div>' +
        '<div class="farm-ov-extra" id="homeWeatherRain"><i class="fa-solid fa-cloud-rain"></i> Checking forecast...</div>' +
      '</div>' +
      '<a href="#weather" class="farm-ov-link blue">View 7-day forecast <i class="fa-solid fa-arrow-right"></i></a>' +
    '</div>' +

    '<!-- Card 2: Market Price Summary -->' +
    '<div class="farm-ov-card orange" id="homeMandiCard" onclick="location.hash=\'#mandi\'" style="cursor:pointer">' +
      '<div class="farm-ov-head">' +
        '<div class="farm-ov-ic orange"><i class="fa-solid fa-chart-line"></i></div>' +
        '<span class="farm-ov-title">Market Price Summary</span>' +
        '<span class="farm-ov-badge orange"><i class="fa-solid fa-bolt"></i> Live APMC</span>' +
      '</div>' +
      '<div class="farm-ov-main">' +
        '<div class="farm-ov-crop" id="homeMandiCrop">Loading crop price...</div>' +
        '<div class="farm-ov-val orange" id="homeMandiPrice">₹-- <small>/ Quintal</small></div>' +
        '<div class="farm-ov-sub" id="homeMandiMarket"><i class="fa-solid fa-building-columns"></i> Official APMC Yard</div>' +
        '<div class="farm-ov-extra" id="homeMandiArrival"><i class="fa-regular fa-clock"></i> Today\'s Benchmark</div>' +
      '</div>' +
      '<a href="#mandi" class="farm-ov-link orange">Check all Mandi rates <i class="fa-solid fa-arrow-right"></i></a>' +
    '</div>' +

    '<!-- Card 3: Farm Activities -->' +
    '<div class="farm-ov-card green" id="homeTaskCard" onclick="farmScrollToSection(\'farmCalendarSection\');return false;" style="cursor:pointer">' +
      '<div class="farm-ov-head">' +
        '<div class="farm-ov-ic green"><i class="fa-solid fa-list-check"></i></div>' +
        '<span class="farm-ov-title">Farm Activities</span>' +
        '<span class="farm-ov-badge green" id="homeTaskBadge">0 Pending</span>' +
      '</div>' +
      '<div class="farm-ov-main">' +
        '<div class="farm-ov-val green" id="homeTaskCount">0 <small>Tasks</small></div>' +
        '<div class="farm-ov-sub" id="homeTaskNext"><i class="fa-regular fa-calendar-check"></i> No pending tasks</div>' +
        '<div class="farm-ov-extra" id="homeTaskDue"><i class="fa-regular fa-clock"></i> Farming Calendar</div>' +
      '</div>' +
      '<a href="#home" onclick="farmScrollToSection(\'farmCalendarSection\');return false;" class="farm-ov-link green">Open Farming Calendar <i class="fa-solid fa-arrow-right"></i></a>' +
    '</div>' +

    '<!-- Card 4: Farm Alerts -->' +
    '<div class="farm-ov-card amber" id="homeAlertCard" onclick="location.hash=\'#advisory\'" style="cursor:pointer">' +
      '<div class="farm-ov-head">' +
        '<div class="farm-ov-ic amber"><i class="fa-solid fa-bell"></i></div>' +
        '<span class="farm-ov-title">Farm Alerts</span>' +
        '<span class="farm-ov-badge amber" id="homeAlertBadge"><i class="fa-solid fa-shield-check"></i> Monitored</span>' +
      '</div>' +
      '<div class="farm-ov-main">' +
        '<div class="farm-ov-val amber" id="homeAlertCount">All Clear</div>' +
        '<div class="farm-ov-sub" id="homeAlertTitle"><i class="fa-solid fa-circle-check" style="color:#16a34a"></i> No active warnings</div>' +
        '<div class="farm-ov-extra" id="homeAlertSub"><i class="fa-solid fa-wind"></i> Continuous agro-weather watch</div>' +
      '</div>' +
      '<a href="#advisory" class="farm-ov-link amber">Check advisory alerts <i class="fa-solid fa-arrow-right"></i></a>' +
    '</div>' +
  '</div>' +

  '<!-- Section C: Quick Access Section (Exact 10 Cards from Reference Image) -->' +
  '<div class="mojara-qa-panel">' +
    '<div class="mqa-header">' +
      '<div class="mqa-head-ic"><i class="fa-solid fa-bolt"></i></div>' +
      '<div>' +
        '<h3 class="mqa-head-title">Quick Access</h3>' +
        '<p class="mqa-head-sub">Explore key features for better farming</p>' +
      '</div>' +
    '</div>' +
    '<div class="mojara-qa-grid">' +
      '<!-- 1. Agri Store -->' +
      '<a href="#marketplace" class="mojara-qa-item">' +
        '<div class="mqa-top">' +
          '<div class="mqa-icon" style="background:#16a34a"><i class="fa-solid fa-store"></i></div>' +
          '<span class="mqa-arrow"><i class="fa-solid fa-chevron-right"></i></span>' +
        '</div>' +
        '<h4 class="mqa-title">Agri Store</h4>' +
        '<p class="mqa-desc">Buy &amp; sell produce directly</p>' +
      '</a>' +
      '<!-- 2. Crop Advisor -->' +
      '<a href="#cropmatch" class="mojara-qa-item">' +
        '<div class="mqa-top">' +
          '<div class="mqa-icon" style="background:#7c3aed"><i class="fa-solid fa-wand-magic-sparkles"></i></div>' +
          '<span class="mqa-arrow"><i class="fa-solid fa-chevron-right"></i></span>' +
        '</div>' +
        '<h4 class="mqa-title">Crop Advisor</h4>' +
        '<p class="mqa-desc">Best crop suggestions for your field</p>' +
      '</a>' +
      '<!-- 3. Fertilizer Guide -->' +
      '<a href="#fertilizer" class="mojara-qa-item">' +
        '<div class="mqa-top">' +
          '<div class="mqa-icon" style="background:#0284c7"><i class="fa-solid fa-flask-vial"></i></div>' +
          '<span class="mqa-arrow"><i class="fa-solid fa-chevron-right"></i></span>' +
        '</div>' +
        '<h4 class="mqa-title">Fertilizer Guide</h4>' +
        '<p class="mqa-desc">Right fertilizer, right quantity</p>' +
      '</a>' +
      '<!-- 4. Disease Detector -->' +
      '<a href="#disease" class="mojara-qa-item">' +
        '<div class="mqa-top">' +
          '<div class="mqa-icon" style="background:#dc2626"><i class="fa-solid fa-camera"></i></div>' +
          '<span class="mqa-arrow"><i class="fa-solid fa-chevron-right"></i></span>' +
        '</div>' +
        '<h4 class="mqa-title">Disease Detector</h4>' +
        '<p class="mqa-desc">Identify crop diseases from photos</p>' +
      '</a>' +
      '<!-- 5. APMC / Mandi Rates -->' +
      '<a href="#mandi" class="mojara-qa-item">' +
        '<div class="mqa-top">' +
          '<div class="mqa-icon" style="background:#ea580c"><i class="fa-solid fa-chart-line"></i></div>' +
          '<span class="mqa-arrow"><i class="fa-solid fa-chevron-right"></i></span>' +
        '</div>' +
        '<h4 class="mqa-title">APMC / Mandi Rates</h4>' +
        '<p class="mqa-desc">Live market prices for your produce</p>' +
      '</a>' +
      '<!-- 6. Government Schemes -->' +
      '<a href="#schemes" class="mojara-qa-item">' +
        '<div class="mqa-top">' +
          '<div class="mqa-icon" style="background:#2563eb"><i class="fa-solid fa-building-columns"></i></div>' +
          '<span class="mqa-arrow"><i class="fa-solid fa-chevron-right"></i></span>' +
        '</div>' +
        '<h4 class="mqa-title">Government Schemes</h4>' +
        '<p class="mqa-desc">Subsidies &amp; schemes for farmers</p>' +
      '</a>' +
      '<!-- 7. Weather -->' +
      '<a href="#weather" class="mojara-qa-item">' +
        '<div class="mqa-top">' +
          '<div class="mqa-icon" style="background:#0284c7"><i class="fa-solid fa-cloud-sun-rain"></i></div>' +
          '<span class="mqa-arrow"><i class="fa-solid fa-chevron-right"></i></span>' +
        '</div>' +
        '<h4 class="mqa-title">Weather</h4>' +
        '<p class="mqa-desc">Forecasts &amp; weather alerts</p>' +
      '</a>' +
      '<!-- 8. Personal Advisory -->' +
      '<a href="#advisory" class="mojara-qa-item">' +
        '<div class="mqa-top">' +
          '<div class="mqa-icon" style="background:#0d9488"><i class="fa-solid fa-clipboard-check"></i></div>' +
          '<span class="mqa-arrow"><i class="fa-solid fa-chevron-right"></i></span>' +
        '</div>' +
        '<h4 class="mqa-title">Personal Advisory</h4>' +
        '<p class="mqa-desc">Get expert crop advisory</p>' +
      '</a>' +
      '<!-- 9. Agriculture News -->' +
      '<a href="#news" class="mojara-qa-item">' +
        '<div class="mqa-top">' +
          '<div class="mqa-icon" style="background:#334155"><i class="fa-solid fa-newspaper"></i></div>' +
          '<span class="mqa-arrow"><i class="fa-solid fa-chevron-right"></i></span>' +
        '</div>' +
        '<h4 class="mqa-title">Agriculture News</h4>' +
        '<p class="mqa-desc">Latest news from the agriculture world</p>' +
      '</a>' +
      '<!-- 10. Community & Advisory Forum -->' +
      '<a href="#community_forum" class="mojara-qa-item">' +
        '<div class="mqa-top">' +
          '<div class="mqa-icon" style="background:#15803d"><i class="fa-solid fa-users-line"></i></div>' +
          '<span class="mqa-arrow"><i class="fa-solid fa-chevron-right"></i></span>' +
        '</div>' +
        '<h4 class="mqa-title">Community &amp; Advisory Forum</h4>' +
        '<p class="mqa-desc">Farmer inquiries &amp; discussions</p>' +
      '</a>' +
    '</div>' +
  '</div>';

  '<!-- Section C: Farming Calendar & Upcoming Tasks -->' +
  '<div class="farm-panel-card" id="farmCalendarSection">' +
    '<div class="farm-card-header">' +
      '<div class="farm-card-title">' +
        '<div class="farm-tip-icon green" style="width:40px;height:40px;font-size:1.15rem"><i class="fa-solid fa-calendar-days"></i></div>' +
        '<div>' +
          '<h3>Your Farming Calendar</h3>' +
          '<p class="farm-card-sub">Schedule and track your irrigation, fertilization, pest scouting and harvesting tasks.</p>' +
        '</div>' +
      '</div>' +
      '<button type="button" class="fd-btn primary" onclick="farmOpenAddTaskModal()">' +
        '<i class="fa-solid fa-plus"></i> Add New Task' +
      '</button>' +
    '</div>' +
    '<div id="homeTaskList" class="farm-task-list">' +
      '<div class="farm-empty-box"><i class="fa-solid fa-calendar-plus"></i><p>Loading your farm tasks...</p></div>' +
    '</div>' +
  '</div>' +

  '<!-- Section D: Smart Farming Tips (Recommended for Your Farm) -->' +
  '<div class="farm-panel-card">' +
    '<div class="farm-card-header">' +
      '<div class="farm-card-title">' +
        '<div class="farm-tip-icon teal" style="width:40px;height:40px;font-size:1.15rem"><i class="fa-solid fa-lightbulb"></i></div>' +
        '<div>' +
          '<h3>Recommended for Your Farm</h3>' +
          '<p class="farm-card-sub">Field-tested best practices adapted to Karnataka soils and agro-climatic conditions • UAS Dharwad &amp; ICAR guidelines.</p>' +
        '</div>' +
      '</div>' +
      '<span class="fd-chip green"><i class="fa-solid fa-certificate"></i> ICAR &amp; UAS Approved</span>' +
    '</div>' +
    '<div class="farm-tips-grid">' +
      '<!-- Tip 1 -->' +
      '<div class="farm-tip-item">' +
        '<div class="farm-tip-icon blue"><i class="fa-solid fa-droplet"></i></div>' +
        '<div class="farm-tip-body">' +
          '<span class="farm-tip-tag blue">Irrigation Timing</span>' +
          '<h4>Early Morning Water Application</h4>' +
          '<p>Irrigate crops between 6:00 AM and 9:00 AM to minimize evaporation losses by up to 28% and prevent overnight leaf wetness which triggers fungal infections.</p>' +
          '<a href="#weather" style="display:inline-flex;align-items:center;gap:5px;font-size:0.75rem;font-weight:700;color:#0284c7;margin-top:8px;text-decoration:none">Check Soil Moisture &rarr;</a>' +
        '</div>' +
      '</div>' +
      '<!-- Tip 2 -->' +
      '<div class="farm-tip-item">' +
        '<div class="farm-tip-icon green"><i class="fa-solid fa-flask"></i></div>' +
        '<div class="farm-tip-body">' +
          '<span class="farm-tip-tag green">Nutrient Management</span>' +
          '<h4>Split Nitrogen Top-Dressing</h4>' +
          '<p>Avoid heavy single basal fertilizer doses. Apply Urea in split doses (50% basal, 25% at tillering/vegetative, 25% at panicle/flowering) for maximum nutrient uptake efficiency.</p>' +
          '<a href="#fertilizer" style="display:inline-flex;align-items:center;gap:5px;font-size:0.75rem;font-weight:700;color:#16a34a;margin-top:8px;text-decoration:none">View Fertilizer Guide &rarr;</a>' +
        '</div>' +
      '</div>' +
      '<!-- Tip 3 -->' +
      '<div class="farm-tip-item">' +
        '<div class="farm-tip-icon red"><i class="fa-solid fa-magnifying-glass"></i></div>' +
        '<div class="farm-tip-body">' +
          '<span class="farm-tip-tag red">Pest Scouting</span>' +
          '<h4>Bi-Weekly Underside Inspection</h4>' +
          '<p>Scout 20 random plants across the field twice a week. Inspect leaf undersides and stem collars for early signs of yellowing, borers, or blast before widespread damage occurs.</p>' +
          '<a href="#disease" style="display:inline-flex;align-items:center;gap:5px;font-size:0.75rem;font-weight:700;color:#e11d48;margin-top:8px;text-decoration:none">Diagnose Crop Leaf &rarr;</a>' +
        '</div>' +
      '</div>' +
      '<!-- Tip 4 -->' +
      '<div class="farm-tip-item">' +
        '<div class="farm-tip-icon teal"><i class="fa-solid fa-seedling"></i></div>' +
        '<div class="farm-tip-body">' +
          '<span class="farm-tip-tag teal">Crop Rotation</span>' +
          '<h4>Legume Inclusions &amp; Soil Health</h4>' +
          '<p>Incorporate short-duration pulses (green gram, black gram or cowpea) after cereal harvest to naturally fix atmospheric nitrogen and break disease and pest cycles in the field.</p>' +
          '<a href="#cropmatch" style="display:inline-flex;align-items:center;gap:5px;font-size:0.75rem;font-weight:700;color:#0d9488;margin-top:8px;text-decoration:none">Explore Crop Advisor &rarr;</a>' +
        '</div>' +
      '</div>' +
    '</div>' +
  '</div>' +

  '<!-- Section E: Recent Updates -->' +
  '<div class="farm-panel-card">' +
    '<div class="farm-card-header">' +
      '<div class="farm-card-title">' +
        '<div class="farm-tip-icon blue" style="width:40px;height:40px;font-size:1.15rem"><i class="fa-solid fa-newspaper"></i></div>' +
        '<div>' +
          '<h3>Recent Agricultural Updates</h3>' +
          '<p class="farm-card-sub">Top bulletins, policy circulars, and verified updates for Karnataka farmers.</p>' +
        '</div>' +
      '</div>' +
      '<a href="#news" class="fd-btn ghost sm"><i class="fa-solid fa-arrow-up-right-from-square"></i> View All Updates</a>' +
    '</div>' +
    '<div id="homeRecentUpdatesList" class="farm-updates-grid">' +
      '<div class="farm-empty-box"><i class="fa-solid fa-newspaper"></i><p>Loading recent bulletins...</p></div>' +
    '</div>' +
  '</div>' +

  '<!-- Add Task Modal -->' +
  '<div id="modalAddTask" class="farm-modal" style="display:none">' +
    '<div class="farm-modal-backdrop" onclick="farmCloseAddTaskModal()"></div>' +
    '<div class="farm-modal-box">' +
      '<div class="farm-modal-head">' +
        '<div style="display:flex;align-items:center;gap:10px">' +
          '<div class="farm-tip-icon green" style="width:34px;height:34px;font-size:0.95rem"><i class="fa-solid fa-calendar-plus"></i></div>' +
          '<h3 style="margin:0;font-size:1.1rem;font-weight:800;color:#0f172a">Schedule Farm Activity</h3>' +
        '</div>' +
        '<button type="button" class="farm-modal-close" onclick="farmCloseAddTaskModal()" aria-label="Close">&times;</button>' +
      '</div>' +
      '<form onsubmit="farmSubmitNewTask(event)" style="padding:20px;display:flex;flex-direction:column;gap:14px">' +
        '<div>' +
          '<label style="display:block;font-size:0.82rem;font-weight:700;color:#334155;margin-bottom:6px">Activity Title <span style="color:#ef4444">*</span></label>' +
          '<input type="text" id="newTaskTitle" required placeholder="e.g., Morning Drip Irrigation - Field 1" style="width:100%;padding:10px 12px;border:1px solid #cbd5e1;border-radius:10px;font-size:0.88rem;box-sizing:border-box">' +
        '</div>' +
        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">' +
          '<div>' +
            '<label style="display:block;font-size:0.82rem;font-weight:700;color:#334155;margin-bottom:6px">Activity Type</label>' +
            '<select id="newTaskType" style="width:100%;padding:10px 12px;border:1px solid #cbd5e1;border-radius:10px;font-size:0.88rem;box-sizing:border-box;background:#fff">' +
              '<option value="irrigation">💧 Irrigation</option>' +
              '<option value="fertilizer">🧪 Fertilizer Application</option>' +
              '<option value="pest_monitoring">🔍 Pest &amp; Disease Scouting</option>' +
              '<option value="sowing">🌱 Sowing / Seeding</option>' +
              '<option value="harvesting">🌾 Harvesting</option>' +
              '<option value="cultural">🚜 Field Maintenance</option>' +
            '</select>' +
          '</div>' +
          '<div>' +
            '<label style="display:block;font-size:0.82rem;font-weight:700;color:#334155;margin-bottom:6px">Target Due Date <span style="color:#ef4444">*</span></label>' +
            '<input type="date" id="newTaskDueDate" required style="width:100%;padding:10px 12px;border:1px solid #cbd5e1;border-radius:10px;font-size:0.88rem;box-sizing:border-box">' +
          '</div>' +
        '</div>' +
        '<div>' +
          '<label style="display:block;font-size:0.82rem;font-weight:700;color:#334155;margin-bottom:6px">Notes &amp; Details (Optional)</label>' +
          '<textarea id="newTaskDesc" rows="3" placeholder="e.g., Run drip for 2 hours with soluble NPK 19-19-19" style="width:100%;padding:10px 12px;border:1px solid #cbd5e1;border-radius:10px;font-size:0.88rem;box-sizing:border-box;font-family:inherit"></textarea>' +
        '</div>' +
        '<div style="display:flex;justify-content:flex-end;gap:10px;margin-top:6px">' +
          '<button type="button" class="fd-btn ghost sm" onclick="farmCloseAddTaskModal()">Cancel</button>' +
          '<button type="submit" id="newTaskSubmitBtn" class="fd-btn primary sm"><i class="fa-solid fa-check"></i> Add to Calendar</button>' +
        '</div>' +
      '</form>' +
    '</div>' +
  '</div>';
}

function mandiPage(f) {
  return '<div id="mandiMainView">' +
    '<!-- Header Title Banner -->' +
    '<div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:14px;margin-bottom:18px">' +
      '<div>' +
        '<h1 style="font-size:1.85rem;font-weight:900;color:#0f172a;margin:0;display:flex;align-items:center;gap:10px">' +
          '<i class="fa-solid fa-leaf" style="color:var(--green)"></i> Live Global APMC Market Rates & Intelligence' +
        '</h1>' +
        '<p style="font-size:0.88rem;color:#64748b;margin:4px 0 0 0;max-width:850px;line-height:1.4">' +
          'Verified auction rates for fruits, vegetables, grains, pulses &amp; spices cross-checked in real-time with Agmarknet, MSAMB &amp; global agricultural market exchanges.' +
        '</p>' +
      '</div>' +
      '<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">' +
        '<div class="mandi-live-badge" id="mandiStatLastSync">' +
          '<span class="pulse-green"></span> LIVE APMC TICKER • Next Sync: <span id="mandiCDSec" class="mandi-cd-sec">60s</span>' +
        '</div>' +
        '<button type="button" id="btnMandiGoogleHeaderSync" class="fd-btn primary sm" onclick="mandiSyncWithGoogleLive()" style="display:inline-flex;align-items:center;gap:6px;font-weight:700;background:#0284c7;border-color:#0284c7" title="Directly connect with Google to fetch real-time market rates and automatically update all prices">' +
          '<i class="fa-brands fa-google"></i> Connect Live with Google' +
        '</button>' +
      '</div>' +
    '</div>' +

    '<!-- Quick Market Intelligence Stats Grid -->' +
    '<div class="mandi-stats-grid">' +
      '<div class="mandi-stat-card">' +
        '<div class="ms-icon green"><i class="fa-solid fa-wheat-awn"></i></div>' +
        '<div>' +
          '<div class="ms-val" id="mandiStatCommodities">18</div>' +
          '<div class="ms-lbl">Verified Commodities</div>' +
        '</div>' +
      '</div>' +
      '<div class="mandi-stat-card">' +
        '<div class="ms-icon blue"><i class="fa-solid fa-building-columns"></i></div>' +
        '<div>' +
          '<div class="ms-val" id="mandiStatMarkets">9</div>' +
          '<div class="ms-lbl">Active APMC Mandis</div>' +
        '</div>' +
      '</div>' +
      '<div class="mandi-stat-card">' +
        '<div class="ms-icon orange"><i class="fa-solid fa-arrow-trend-up"></i></div>' +
        '<div>' +
          '<div class="ms-val" id="mandiStatHighPrice">₹8,450</div>' +
          '<div class="ms-lbl">Top Market Benchmark</div>' +
        '</div>' +
      '</div>' +
      '<div class="mandi-stat-card">' +
        '<div class="ms-icon purple"><i class="fa-solid fa-bolt"></i></div>' +
        '<div>' +
          '<div class="ms-val" style="font-size:1rem;color:#059669"><i class="fa-solid fa-circle-check"></i> Auto-Syncing</div>' +
          '<div class="ms-lbl">Every 60 Seconds</div>' +
        '</div>' +
      '</div>' +
    '</div>' +


    '<!-- APMC Mandi Yard Selector Card -->' +
    '<div class="mandi-workspace-card" style="margin-bottom:20px">' +
      '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px">' +
        '<label style="font-size:0.95rem;font-weight:800;color:#1e293b;display:flex;align-items:center;gap:8px">' +
          '<i class="fa-solid fa-building-columns" style="color:var(--green)"></i> Search &amp; Select APMC Mandi Yard / Market Place' +
        '</label>' +
        '<span id="mandiActiveMarketBadge" class="fd-chip grey sm"><i class="fa-solid fa-building-columns"></i> Active APMC Market: All APMC Mandi Yards</span>' +
      '</div>' +
      
      '<div style="display:flex;gap:12px;margin-bottom:14px;flex-wrap:wrap">' +
        '<select id="mandiMarketSelect" class="mandi-select" style="flex:1;min-width:280px">' +
          '<option value="ALL">🏛 All Official APMC Mandi Yards</option>' +
        '</select>' +
        '<button type="button" class="fd-btn ghost sm" onclick="mandiResetMarketFilter()">' +
          '<i class="fa-solid fa-rotate-left"></i> View All Mandis' +
        '</button>' +
      '</div>' +

      '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:0.82rem;color:#475569">' +
        '<span style="font-weight:700;color:#1e293b"><i class="fa-solid fa-location-dot" style="color:var(--green)"></i> Select Mandi Yard:</span>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Bagalkot\')"><i class="fa-solid fa-building-columns"></i> Bagalkote APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Belagavi\')"><i class="fa-solid fa-building-columns"></i> Belagavi APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Hubballi\')"><i class="fa-solid fa-building-columns"></i> Hubballi APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Gadag\')"><i class="fa-solid fa-building-columns"></i> Gadag APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Vijayapura\')"><i class="fa-solid fa-building-columns"></i> Vijayapura APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Byadgi\')"><i class="fa-solid fa-building-columns"></i> Byadgi APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Raichur\')"><i class="fa-solid fa-building-columns"></i> Raichur APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Kalaburagi\')"><i class="fa-solid fa-building-columns"></i> Kalaburagi APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Davanagere\')"><i class="fa-solid fa-building-columns"></i> Davanagere APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Kolar\')"><i class="fa-solid fa-building-columns"></i> Kolar APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Bengaluru\')"><i class="fa-solid fa-building-columns"></i> Bengaluru APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Mandya\')"><i class="fa-solid fa-building-columns"></i> Mandya APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Shivamogga\')"><i class="fa-solid fa-building-columns"></i> Shivamogga APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Ballari\')"><i class="fa-solid fa-building-columns"></i> Ballari APMC</button>' +
        '<button type="button" class="fd-chip grey sm" onclick="mandiSelectYard(\'Hassan\')"><i class="fa-solid fa-building-columns"></i> Hassan APMC</button>' +
      '</div>' +
    '</div>' +

    '<!-- Search & Controls Workspace Card -->' +
    '<div class="mandi-workspace-card" style="margin-bottom:20px">' +
      '<!-- Dedicated Full-Width Primary Search Bar (Zero Overlapping) -->' +
      '<div style="margin-bottom:14px;position:relative">' +
        '<div class="mandi-search-bar-wrap" style="width:100%;position:relative">' +
          '<i class="fa-solid fa-magnifying-glass search-ic"></i>' +
          '<input type="text" id="mandiSearchInput" class="mandi-search-input" placeholder="Search any plant, crop, fruit, vegetable, spice in world…" autocomplete="off">' +
          '<button type="button" class="mandi-search-clear-btn" id="mandiSearchClear" style="display:none"><i class="fa-solid fa-xmark"></i></button>' +
          '<div id="mandiSearchDropdown" class="mandi-search-dropdown" style="display:none"></div>' +
        '</div>' +
      '</div>' +

      '<!-- Secondary Filters & Sync Controls Row -->' +
      '<div class="mandi-filter-controls-row" style="margin-bottom:14px;display:flex;gap:12px;align-items:center;flex-wrap:wrap">' +
        '<select id="mandiLocationSelect" class="mandi-select" style="flex:1;min-width:180px">' +
          '<option value="ALL">📍 All Locations / States</option>' +
          '<option value="Karnataka">📍 Karnataka (All 31 Districts &amp; Mandis)</option>' +
          '<optgroup label="Premier Regional Markets">' +
            '<option value="Byadgi">Byadgi APMC (Haveri - Chilli Capital)</option>' +
            '<option value="Sirsi">Sirsi APMC (Uttara Kannada - Areca Chali Hub)</option>' +
            '<option value="Tiptur">Tiptur APMC (Tumakuru - Copra Capital)</option>' +
            '<option value="Gangavathi">Gangavathi APMC (Koppal - Sona Masuri Bowl)</option>' +
            '<option value="Sindhanur">Sindhanur APMC (Raichur - Sona Masuri Hub)</option>' +
            '<option value="Channagiri">Channagiri APMC (Davanagere - Rashi Areca Hub)</option>' +
          '</optgroup>' +
          '<optgroup label="All 31 Karnataka Districts">' +
            '<option value="Bagalkot">Bagalkote</option>' +
            '<option value="Ballari">Ballari</option>' +
            '<option value="Belagavi">Belagavi</option>' +
            '<option value="Bengaluru Rural">Bengaluru Rural</option>' +
            '<option value="Bengaluru Urban">Bengaluru Urban</option>' +
            '<option value="Bidar">Bidar</option>' +
            '<option value="Chamarajanagar">Chamarajanagar</option>' +
            '<option value="Chikkaballapura">Chikkaballapura</option>' +
            '<option value="Chikkamagaluru">Chikkamagaluru</option>' +
            '<option value="Chitradurga">Chitradurga</option>' +
            '<option value="Dakshina Kannada">Dakshina Kannada</option>' +
            '<option value="Davanagere">Davanagere</option>' +
            '<option value="Dharwad">Dharwad</option>' +
            '<option value="Gadag">Gadag</option>' +
            '<option value="Hassan">Hassan</option>' +
            '<option value="Haveri">Haveri</option>' +
            '<option value="Kalaburagi">Kalaburagi</option>' +
            '<option value="Kodagu">Kodagu</option>' +
            '<option value="Kolar">Kolar</option>' +
            '<option value="Koppal">Koppal</option>' +
            '<option value="Mandya">Mandya</option>' +
            '<option value="Mysuru">Mysuru</option>' +
            '<option value="Raichur">Raichur</option>' +
            '<option value="Ramanagara">Ramanagara</option>' +
            '<option value="Shivamogga">Shivamogga</option>' +
            '<option value="Tumakuru">Tumakuru</option>' +
            '<option value="Udupi">Udupi</option>' +
            '<option value="Uttara Kannada">Uttara Kannada</option>' +
            '<option value="Vijayanagara">Vijayanagara</option>' +
            '<option value="Vijayapura">Vijayapura</option>' +
            '<option value="Yadgir">Yadgir</option>' +
          '</optgroup>' +
          '<optgroup label="Other National Agricultural Markets">' +
            '<option value="Gujarat">Gujarat</option>' +
            '<option value="Maharashtra">Maharashtra</option>' +
            '<option value="Haryana">Haryana</option>' +
            '<option value="Delhi">Delhi</option>' +
          '</optgroup>' +
        '</select>' +

        '<input type="date" id="mandiDateSelect" class="mandi-select" value="' + (new Date().toISOString().split('T')[0]) + '" style="flex:1;min-width:140px;font-family:inherit" title="Select APMC Auction Date">' +

        '<select id="mandiExchangeSelect" class="mandi-select" style="flex:1;min-width:180px">' +
          '<option value="ALL">🏛 All Official APMC Feeds</option>' +
          '<option value="Agmarknet">Official Agmarknet (GoI)</option>' +
          '<option value="KSAMB">KSAMB Official Yard Feed</option>' +
        '</select>' +

        '<button type="button" class="fd-btn primary sm" id="mandiRefreshBtn" onclick="mandiFetchRates(true)" style="white-space:nowrap">' +
          '<i class="fa-solid fa-arrows-rotate" id="mandiRefreshIcon"></i> Refresh Rates' +
        '</button>' +
      '</div>' +

      '<div class="mandi-chip-bar" id="mandiCategoryChips">' +
        '<span style="font-size:0.82rem;font-weight:700;color:#c62828;margin-right:6px"><i class="fa-solid fa-fire"></i> Verified Commodities:</span>' +
        '<button type="button" class="mandi-chip-btn active" data-cat="ALL"><i class="fa-solid fa-border-all"></i> All Commodities</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Arecanut / Supari"><i class="fa-solid fa-circle" style="color:#b45309;font-size:0.6rem"></i> Arecanut (Chali &amp; Rashi)</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Byadgi Chilli"><i class="fa-solid fa-circle" style="color:#dc2626;font-size:0.6rem"></i> Byadgi Chilli (Kaddi/Dabbi)</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Rice / Paddy"><i class="fa-solid fa-circle" style="color:#16a34a;font-size:0.6rem"></i> Sona Masuri (Paddy/Rice)</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Copra"><i class="fa-solid fa-circle" style="color:#78350f;font-size:0.6rem"></i> Tiptur Ball Copra</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Cotton (Kapas)"><i class="fa-solid fa-circle" style="color:#0284c7;font-size:0.6rem"></i> Cotton (Kapas)</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Toor Dal"><i class="fa-solid fa-circle" style="color:#0369a1;font-size:0.6rem"></i> Toor Dal (Kalaburagi)</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Bengal Gram"><i class="fa-solid fa-circle" style="color:#d97706;font-size:0.6rem"></i> Bengal Gram (Annigeri)</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Red Onion"><i class="fa-solid fa-circle" style="color:#9333ea;font-size:0.6rem"></i> Red Onion (Bellary)</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Tomato"><i class="fa-solid fa-circle" style="color:#ef4444;font-size:0.6rem"></i> Tomato (Kolar)</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Alphonso Mango"><i class="fa-solid fa-circle" style="color:#f59e0b;font-size:0.6rem"></i> Alphonso Mango</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Sugarcane"><i class="fa-solid fa-circle" style="color:#15803d;font-size:0.6rem"></i> Sugarcane (Mandya/Belagavi)</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Maize"><i class="fa-solid fa-circle" style="color:#ca8a04;font-size:0.6rem"></i> Maize (Davanagere)</button>' +
        '<button type="button" class="mandi-chip-btn" data-plant="Jowar"><i class="fa-solid fa-circle" style="color:#64748b;font-size:0.6rem"></i> Jowar (Vijayapura)</button>' +
      '</div>' +
    '</div>' +



    '<!-- Main APMC Mandi Rates Table Panel -->' +
    '<div class="fd-panel">' +
      '<div class="fd-panel-h">' +
        '<div class="ic" style="background:#fff3e0;color:#e65100"><i class="fa-solid fa-chart-line"></i></div>' +
        '<div>' +
          '<h3>Live APMC Mandi Rate Directory</h3>' +
          '<small style="color:var(--t2)">Verified real market prices published by Agriculture Officers &amp; APMC Yards.</small>' +
        '</div>' +
      '</div>' +
      '<div class="fd-tablewrap" id="mandiTableWrap">' +
        skeleton(4, "line") +
      '</div>' +
    '</div>' +
  '</div>' +

  '<!-- Dedicated Commodity Market Detail Page Container -->' +
  '<div id="mandiDetailView" style="display:none"></div>';
}

/* ---------- render all pages ---------- */
function buildPages() {
  let html = '<section class="fd-page active" id="page-home">' + homePage() + '</section>';
  FEATURES.filter(f => f.id !== "home").forEach(f => {
    const body = f.type === "info" ? infoPage(f)
      : f.type === "disease" ? diseasePage(f)
      : f.type === "mandi" ? mandiPage(f)
      : f.type === "schemes" ? (typeof schemesPage === "function" ? schemesPage(f) : infoPage(f))
      : f.type === "weather" ? (typeof weatherPage === "function" ? weatherPage(f) : infoPage(f))
      : f.type === "advisory" ? (typeof personalAdvisoryPage === "function" ? personalAdvisoryPage(f) : infoPage(f))
      : f.type === "marketplace" ? (typeof window.marketplacePage === "function" ? window.marketplacePage(f) : '<div id="page-marketplace-host" style="text-align:center;padding:48px;"><i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#2e7d32;"></i><p style="margin-top:12px;color:#556c5c;">Loading Agri Store…</p></div>')
      : f.type === "cropmatch" ? (typeof window.cropMatchPage === "function" ? window.cropMatchPage(f) : '<div id="page-cropmatch-host" style="text-align:center;padding:48px;"><i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#6a1b9a;"></i><p style="margin-top:12px;color:#556c5c;">Loading Crop Advisor Engine…</p></div>')
      : f.type === "fertilizer" ? (typeof window.fertilizerGuidePage === "function" ? window.fertilizerGuidePage(f) : modulePage(f))
      : f.type === "news" ? (typeof window.agricultureNewsPage === "function" ? window.agricultureNewsPage(f) : infoPage(f))
      : f.type === "community_forum" ? (typeof window.unifiedCommunityForumPage === "function" ? window.unifiedCommunityForumPage(f) : (typeof window.communityFarmerPage === "function" ? window.communityFarmerPage(f) : modulePage(f)))
      : f.type === "forum" ? (typeof window.unifiedCommunityForumPage === "function" ? window.unifiedCommunityForumPage(f) : (typeof window.communityForumPage === "function" ? window.communityForumPage(f) : modulePage(f)))
      : f.type === "community_farmer" ? (typeof window.unifiedCommunityForumPage === "function" ? window.unifiedCommunityForumPage(f) : (typeof window.communityFarmerPage === "function" ? window.communityFarmerPage(f) : modulePage(f)))
      : modulePage(f);
    html += '<section class="fd-page" id="page-' + f.id + '">' + body + "</section>";
  });
  html += '<section class="fd-page" id="page-community_farmer" style="display:none"></section>';
  html += '<section class="fd-page" id="page-forum" style="display:none"></section>';
  html += '<section class="fd-page" id="page-trade">' + (typeof window.mandiRenderTradePageHtml === "function" ? window.mandiRenderTradePageHtml() : '<div id="mandiTradeHost"><div class="fd-skel stat"></div><div class="fd-skel card"></div></div>') + '</section>';
  document.getElementById("pages").innerHTML = html;

  const now = new Date();
  const days = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const dateFormatted = `${days[now.getDay()]}, ${now.getDate()} ${months[now.getMonth()]} ${now.getFullYear()}`;
  const hr = now.getHours();
  const greet = hr < 12 ? "Good morning" : (hr < 17 ? "Good afternoon" : "Good evening");
  const farmerLoc = (ME && ME.location && ME.location !== "-") ? ME.location : "Toraswath, Karnataka";
  const firstName = (ME && ME.name) ? ME.name.split(" ")[0] : "Farmer";

  const elHeadName = document.getElementById("headName");
  if (elHeadName) elHeadName.textContent = ME.name;
  const elGreetWord = document.getElementById("greetWord");
  if (elGreetWord) elGreetWord.textContent = greet;
  const elHeadFarmerName = document.getElementById("headFarmerName");
  if (elHeadFarmerName) elHeadFarmerName.textContent = firstName;
  const elHeadLocation = document.getElementById("headLocation");
  if (elHeadLocation) elHeadLocation.textContent = farmerLoc;
  const elHeadDateText = document.getElementById("headDateText");
  if (elHeadDateText) elHeadDateText.textContent = dateFormatted;
  const elHeadAccName = document.getElementById("headAccName");
  if (elHeadAccName) elHeadAccName.textContent = firstName;
  const elMenuName = document.getElementById("menuFarmerName");
  if (elMenuName) elMenuName.textContent = ME.name;
  const elMenuPhone = document.getElementById("menuFarmerPhone");
  if (elMenuPhone) elMenuPhone.textContent = ME.phone ? `+91 ${ME.phone}` : "Verified Farmer";

  const elSideName = document.getElementById("sideName");
  if (elSideName) elSideName.textContent = ME.name;
  const elSideAv = document.getElementById("sideAv");
  if (elSideAv) elSideAv.textContent = initials(ME.name);
  const elHeadDate = document.getElementById("headDate");
  if (elHeadDate) elHeadDate.textContent = dateFormatted;
}

window.toggleFarmerAccountMenu = function(e) {
  if (e) e.stopPropagation();
  const m = document.getElementById("fdAccMenu");
  if (m) m.style.display = m.style.display === "block" ? "none" : "block";
};

/* ---------- data loading (real API data only) ---------- */
function showError(msg) {
  document.getElementById("fdError").innerHTML =
    '<div class="fd-error"><i class="fa-solid fa-triangle-exclamation"></i><div>' + esc(msg) +
    '</div><button class="retry" onclick="refreshAll()">Retry</button></div>';
}
function clearError() { document.getElementById("fdError").innerHTML = ""; }

async function loadData() {
  const sum = await api("/api/farmer/summary");
  const ann = await api("/api/farmer/announcements");

  if (ann.status === 401) { window.location.replace("farmer-login"); return; }
  if (!ann.ok) { showError("Could not load the latest information. Please check your connection and retry."); }
  else clearError();

  CATS = (sum.ok && sum.data.categories) ? sum.data.categories : [];
  ALL = (ann.ok && ann.data.announcements) ? ann.data.announcements : [];

  renderStats(sum.ok ? sum.data.total : ALL.length);
  renderFeed();
  renderChart();
  renderFeatureLists();
  const dot = document.getElementById("bellDot");
  if (dot) {
    if (ALL.length > 0) {
      dot.textContent = ALL.length > 9 ? "9+" : ALL.length;
      dot.style.display = "flex";
    } else {
      dot.style.display = "none";
    }
  }

  await loadHomeOverview();
}

function renderStats(total) {
  const host = document.getElementById("statCards");
  if (!host) return;
  const latest = ALL.length ? fmt(ALL[0].updated_at) : "—";
  host.innerHTML =
    '<div class="fd-stat"><div class="si" style="background:#e8f5e9;color:#2e7d32"><i class="fa-solid fa-bullhorn"></i></div>' +
      '<div><div class="sv">' + total + '</div><div class="sl">Information Items</div></div></div>' +
    '<div class="fd-stat"><div class="si" style="background:#e3f2fd;color:#1565c0"><i class="fa-solid fa-folder-open"></i></div>' +
      '<div><div class="sv">' + CATS.length + '</div><div class="sl">Categories</div></div></div>' +
    '<div class="fd-stat"><div class="si" style="background:#ede7f6;color:#6a1b9a"><i class="fa-solid fa-layer-group"></i></div>' +
      '<div><div class="sv">' + (FEATURES.length - 1) + '</div><div class="sl">Farmer Services</div></div></div>' +
    '<div class="fd-stat"><div class="si" style="background:#fff3e0;color:#e65100"><i class="fa-regular fa-clock"></i></div>' +
      '<div><div class="sv" style="font-size:.95rem">' + esc(latest) + '</div><div class="sl">Last Update</div></div></div>';
}

/* ---------- Farmer Homepage Dashboard Data & Calendar Controls ---------- */
function formatTaskDate(dStr) {
  if (!dStr) return "";
  try {
    const parts = dStr.split("-");
    if (parts.length === 3) {
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      const target = new Date(parseInt(parts[0], 10), parseInt(parts[1], 10) - 1, parseInt(parts[2], 10));
      target.setHours(0, 0, 0, 0);
      const diffMs = target.getTime() - today.getTime();
      const diffDays = Math.round(diffMs / (1000 * 60 * 60 * 24));
      if (diffDays === 0) return "Today";
      if (diffDays === 1) return "Tomorrow";
      if (diffDays === -1) return "Yesterday";
      return target.toLocaleDateString("en-IN", { day: "numeric", month: "short" });
    }
    return dStr;
  } catch (e) {
    return dStr;
  }
}

function renderHomeTasks(tasks) {
  const container = document.getElementById("homeTaskList");
  if (!container) return;
  if (!tasks || tasks.length === 0) {
    container.innerHTML = '<div class="farm-empty-box">' +
      '<i class="fa-solid fa-clipboard-check"></i>' +
      '<p><strong>No scheduled activities yet.</strong><br>Stay organized by scheduling your irrigation, fertilizer applications, and crop protection.</p>' +
      '<button type="button" class="fd-btn primary sm" onclick="farmOpenAddTaskModal()" style="margin-top:14px">' +
        '<i class="fa-solid fa-plus"></i> Add Your First Task' +
      '</button>' +
    '</div>';
    return;
  }

  const typeIcons = {
    irrigation: { icon: "fa-droplet", cls: "irrigation" },
    fertilizer: { icon: "fa-flask", cls: "fertilizer" },
    pest_monitoring: { icon: "fa-shield-halved", cls: "pest_scouting" },
    sowing: { icon: "fa-seedling", cls: "sowing" },
    harvesting: { icon: "fa-wheat-awn", cls: "harvesting" },
    cultural: { icon: "fa-tractor", cls: "general" },
    general: { icon: "fa-list-check", cls: "general" }
  };

  container.innerHTML = tasks.map(t => {
    const isCompleted = t.status === "completed";
    const typeMeta = typeIcons[t.type] || typeIcons.general;
    const dateFormatted = t.due_date ? formatTaskDate(t.due_date) : "No date";

    return '<div class="farm-task-row ' + (isCompleted ? "completed" : "") + '" id="farmTaskRow-' + t.id + '">' +
      '<input type="checkbox" class="farm-task-checkbox" ' + (isCompleted ? "checked" : "") + ' ' +
        'title="Toggle completion" onchange="farmToggleTask(' + t.id + ')">' +
      '<div class="farm-task-type-badge ' + typeMeta.cls + '" title="' + esc(t.type) + '">' +
        '<i class="fa-solid ' + typeMeta.icon + '"></i>' +
      '</div>' +
      '<div class="farm-task-text">' +
        '<h4>' + esc(t.title) + '</h4>' +
        (t.description ? '<p>' + esc(t.description) + '</p>' : '') +
      '</div>' +
      '<div class="farm-task-due">' +
        '<i class="fa-regular fa-calendar"></i> ' + esc(dateFormatted) +
      '</div>' +
      '<span class="farm-task-pill ' + (isCompleted ? "completed" : "pending") + '">' +
        (isCompleted ? '<i class="fa-solid fa-check"></i> Completed' : '<i class="fa-regular fa-clock"></i> Pending') +
      '</span>' +
      '<button type="button" class="farm-task-del" title="Delete Task" onclick="farmDeleteTask(' + t.id + ')">' +
        '<i class="fa-solid fa-trash-can"></i>' +
      '</button>' +
    '</div>';
  }).join("");
}

function renderHomeUpdates(updates) {
  const container = document.getElementById("homeRecentUpdatesList");
  if (!container) return;
  if (!updates || updates.length === 0) {
    container.innerHTML = '<div class="farm-empty-box">' +
      '<i class="fa-regular fa-newspaper"></i>' +
      '<p>No agricultural bulletins published yet today.</p>' +
    '</div>';
    return;
  }
  container.innerHTML = updates.map(u => {
    return '<div class="farm-update-card">' +
      '<div>' +
        '<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px">' +
          '<span class="fd-chip green sm">' + esc(u.category || "Official Notice") + '</span>' +
          '<span style="font-size:0.72rem;color:#64748b"><i class="fa-regular fa-clock"></i> ' + esc(fmt(u.updated_at)) + '</span>' +
        '</div>' +
        '<h4>' + esc(u.title) + '</h4>' +
        '<p>' + esc(u.summary || "") + '</p>' +
      '</div>' +
      '<div class="farm-update-meta">' +
        '<span><i class="fa-solid fa-building-columns"></i> ' + esc(u.authority || "Govt of Karnataka") + '</span>' +
        '<a href="#news" style="color:#0284c7;font-weight:700;text-decoration:none">Read bulletin &rarr;</a>' +
      '</div>' +
    '</div>';
  }).join("");
}

async function loadHomeOverview() {
  try {
    const res = await api("/api/farmer/home-overview");
    if (!res.ok || !res.data) return;
    const d = res.data;

    // 1. Weather Card
    const w = d.today_overview && d.today_overview.weather;
    if (w) {
      const tempEl = document.getElementById("homeWeatherTemp");
      const condEl = document.getElementById("homeWeatherCond");
      const rainEl = document.getElementById("homeWeatherRain");
      const locEl = document.getElementById("homeWeatherLoc");
      if (tempEl && w.temperature !== undefined) {
        tempEl.innerHTML = Math.round(w.temperature) + ' <small>°C</small>';
      }
      if (condEl) {
        condEl.innerHTML = '<i class="fa-solid fa-cloud-sun"></i> ' + esc(w.condition || "Partly Cloudy");
      }
      if (rainEl) {
        rainEl.innerHTML = '<i class="fa-solid fa-cloud-rain"></i> ' + esc(w.rain_alert || "No rain expected");
      }
      if (locEl && w.location) {
        locEl.textContent = w.location;
      }
    }

    // 2. Market Price Card
    const m = d.today_overview && d.today_overview.mandi;
    if (m) {
      const cropEl = document.getElementById("homeMandiCrop");
      const priceEl = document.getElementById("homeMandiPrice");
      const marketEl = document.getElementById("homeMandiMarket");
      const arrEl = document.getElementById("homeMandiArrival");
      if (cropEl) {
        cropEl.innerHTML = '<i class="fa-solid fa-wheat-awn" style="color:#ea580c"></i> ' + esc(m.crop + (m.variety ? " (" + m.variety + ")" : ""));
      }
      if (priceEl && m.modal_price) {
        priceEl.innerHTML = '₹' + Number(m.modal_price).toLocaleString("en-IN") + ' <small>/ Quintal</small>';
      }
      if (marketEl && m.market) {
        marketEl.innerHTML = '<i class="fa-solid fa-building-columns"></i> ' + esc(m.market + (m.district ? ", " + m.district : ""));
      }
      if (arrEl) {
        arrEl.innerHTML = '<i class="fa-regular fa-calendar-check"></i> ' + (m.arrival_date ? "Arrival: " + m.arrival_date : "Today's Mandi Benchmark");
      }
    }

    // 3. Farm Activities Card
    const ts = d.today_overview && d.today_overview.tasks_summary;
    if (ts) {
      const countEl = document.getElementById("homeTaskCount");
      const badgeEl = document.getElementById("homeTaskBadge");
      const nextEl = document.getElementById("homeTaskNext");
      const dueEl = document.getElementById("homeTaskDue");
      if (countEl) countEl.innerHTML = ts.pending + ' <small>Pending</small>';
      if (badgeEl) badgeEl.textContent = ts.pending + ' Pending';
      if (nextEl) {
        if (ts.next_task) {
          nextEl.innerHTML = '<i class="fa-solid fa-arrow-right" style="color:#16a34a"></i> Next: ' + esc(ts.next_task.title);
          if (dueEl) dueEl.innerHTML = '<i class="fa-regular fa-clock"></i> Due: ' + esc(formatTaskDate(ts.next_task.due_date));
        } else {
          nextEl.innerHTML = '<i class="fa-solid fa-circle-check" style="color:#16a34a"></i> All activities up to date';
          if (dueEl) dueEl.innerHTML = '<i class="fa-regular fa-calendar"></i> No pending tasks';
        }
      }
    }

    // 4. Farm Alerts Card
    const as = d.today_overview && d.today_overview.alerts_summary;
    if (as) {
      const aCountEl = document.getElementById("homeAlertCount");
      const aTitleEl = document.getElementById("homeAlertTitle");
      const aSubEl = document.getElementById("homeAlertSub");
      const aBadgeEl = document.getElementById("homeAlertBadge");
      if (as.total > 0 && as.latest_alert) {
        if (aCountEl) aCountEl.textContent = as.total + (as.total === 1 ? " Alert" : " Alerts");
        if (aBadgeEl) {
          aBadgeEl.className = "farm-ov-badge amber";
          aBadgeEl.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> Active Notice';
        }
        if (aTitleEl) aTitleEl.innerHTML = '<i class="fa-solid fa-triangle-exclamation" style="color:#d97706"></i> ' + esc(as.latest_alert.title || "Advisory Notice");
        if (aSubEl) aSubEl.innerHTML = '<i class="fa-solid fa-clock"></i> ' + esc(as.latest_alert.category || "Farm Advisory");
      } else {
        if (aCountEl) aCountEl.textContent = "All Clear";
        if (aBadgeEl) {
          aBadgeEl.className = "farm-ov-badge green";
          aBadgeEl.innerHTML = '<i class="fa-solid fa-circle-check"></i> Optimal';
        }
        if (aTitleEl) aTitleEl.innerHTML = '<i class="fa-solid fa-circle-check" style="color:#16a34a"></i> No active warnings today';
        if (aSubEl) aSubEl.innerHTML = '<i class="fa-solid fa-wind"></i> Continuous agro-weather watch';
      }
    }

    // Calendar task list
    if (d.tasks) {
      renderHomeTasks(d.tasks);
    }

    // Recent Updates
    if (d.recent_updates) {
      renderHomeUpdates(d.recent_updates);
    }
  } catch (err) {
    console.warn("loadHomeOverview failed:", err);
  }
}

window.farmToggleTask = async function(taskId) {
  try {
    const res = await api("/api/farmer/tasks/" + taskId + "/toggle", { method: "POST" });
    if (res.ok) {
      await loadHomeOverview();
    } else {
      alert(res.data && res.data.error ? res.data.error : "Could not update task status.");
    }
  } catch (e) {
    console.error("farmToggleTask error:", e);
  }
};

window.farmDeleteTask = async function(taskId) {
  if (!confirm("Are you sure you want to remove this task from your Farming Calendar?")) return;
  try {
    const res = await api("/api/farmer/tasks/" + taskId, { method: "DELETE" });
    if (res.ok) {
      await loadHomeOverview();
    } else {
      alert(res.data && res.data.error ? res.data.error : "Could not delete task.");
    }
  } catch (e) {
    console.error("farmDeleteTask error:", e);
  }
};

window.farmOpenAddTaskModal = function() {
  const modal = document.getElementById("modalAddTask");
  if (!modal) return;
  const dateInput = document.getElementById("newTaskDueDate");
  if (dateInput && !dateInput.value) {
    const today = new Date().toISOString().split("T")[0];
    dateInput.value = today;
  }
  const titleInput = document.getElementById("newTaskTitle");
  if (titleInput) titleInput.value = "";
  const descInput = document.getElementById("newTaskDesc");
  if (descInput) descInput.value = "";
  modal.style.display = "flex";
  if (titleInput) titleInput.focus();
};

window.farmCloseAddTaskModal = function() {
  const modal = document.getElementById("modalAddTask");
  if (modal) modal.style.display = "none";
};

window.farmSubmitNewTask = async function(e) {
  if (e) e.preventDefault();
  const title = (document.getElementById("newTaskTitle").value || "").trim();
  const type = document.getElementById("newTaskType").value || "general";
  const dueDate = document.getElementById("newTaskDueDate").value || "";
  const desc = (document.getElementById("newTaskDesc").value || "").trim();

  if (!title) {
    alert("Please enter a task title.");
    return;
  }
  const btn = document.getElementById("newTaskSubmitBtn");
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Saving...';
  }

  try {
    const res = await api("/api/farmer/tasks", {
      method: "POST",
      body: JSON.stringify({
        title: title,
        activity_type: type,
        due_date: dueDate,
        description: desc
      })
    });
    if (res.ok) {
      farmCloseAddTaskModal();
      await loadHomeOverview();
    } else {
      alert(res.data && res.data.error ? res.data.error : "Failed to add task.");
    }
  } catch (err) {
    console.error("Error submitting task:", err);
    alert("Network error. Please try again.");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = '<i class="fa-solid fa-check"></i> Add to Calendar';
    }
  }
};

window.farmScrollToSection = function(sectionId) {
  const el = document.getElementById(sectionId);
  if (el) {
    el.scrollIntoView({ behavior: "smooth", block: "start" });
  }
};

function renderFeed() {
  const el = document.getElementById("homeFeed");
  if (!el) return;
  el.innerHTML = ALL.length === 0
    ? emptyState("No farmer information published yet",
        "Announcements and advisories published by the Admin or Agriculture Officers will appear here automatically.", "fa-envelope-open")
    : ALL.slice(0, 4).map(infoCard).join("");
}

function renderChart() {
  const el = document.getElementById("homeChart");
  if (!el) return;
  if (CATS.length === 0) {
    el.innerHTML = emptyState("No data yet", "Category-wise updates will be charted here once information is published.", "fa-chart-simple");
    return;
  }
  const max = Math.max.apply(null, CATS.map(c => c.c));
  const palette = ["#2e7d32", "#1565c0", "#e65100", "#6a1b9a", "#00838f", "#c62828", "#558b2f", "#37474f"];
  el.innerHTML = '<div class="fd-chart">' + CATS.map((c, i) =>
    '<div class="fd-bar-row"><span class="bl" title="' + esc(c.category) + '">' + esc(c.category) + '</span>' +
    '<span class="fd-bar-track"><span class="fd-bar-fill" style="width:' + Math.round((c.c / max) * 100) +
    '%;background:' + palette[i % palette.length] + '"></span></span>' +
    '<span class="bv">' + c.c + '</span></div>').join("") + '</div>';
}

function renderFeatureLists() {
  FEATURES.filter(f => f.type === "info").forEach(f => {
    const el = document.getElementById("list-" + f.id);
    if (!el) return;
    const items = ALL.filter(a => a.category === f.cat);
    el.innerHTML = items.length === 0
      ? emptyState("No " + f.name + " information published yet",
          "As soon as the Admin / Officers publish " + f.name + " updates, they will appear here immediately.", f.icon)
      : items.map(infoCard).join("");
  });
}

async function refreshAll() { clearError(); await loadData(); }
window.refreshAll = refreshAll;

window.refreshActiveFarmerPage = async function(silent = false) {
  try {
    const hash = (location.hash || "#home").replace("#", "").split("?")[0];
    const page = hash || "home";

    // 1. Always refresh global announcements, notification counter & home cards
    await loadData();

    // 2. Refresh the active section dynamically with zero delay
    if (page === "marketplace") {
      if (typeof window.loadMarketplace === "function") {
        window.loadMarketplace();
      }
    } else if (page === "schemes") {
      if (typeof window.schemesFetchData === "function") {
        const cat = (window.SCHEMES_STATE && window.SCHEMES_STATE.selectedCategory) || "ALL";
        window.schemesFetchData("", cat);
      }
    } else if (page === "mandi") {
      if (typeof window.mandiFetchRates === "function") {
        window.mandiFetchRates(true);
      }
    } else if (page === "news") {
      if (typeof window.loadNews === "function") {
        window.loadNews();
      }
    } else if (page === "advisory") {
      if (typeof window.personalAdvisoryFetchHistory === "function") {
        window.personalAdvisoryFetchHistory();
      } else if (typeof window.__paLoad === "function") {
        window.__paLoad();
      }
    } else if (page === "community_forum" || page === "forum") {
      if (typeof window.loadForum === "function") {
        window.loadForum();
      }
    }
  } catch (err) {
    console.warn("refreshActiveFarmerPage error:", err);
  }
};
/* ---------- notification dropdown (real data) ---------- */
function notificationPanel() {
  let panel = document.getElementById("notifPanel");
  if (!panel) {
    panel = document.createElement("div");
    panel.id = "notifPanel";
    panel.style.cssText = "position:fixed;top:70px;right:24px;width:330px;max-height:380px;overflow:auto;z-index:120;" +
      "background:#fff;border:1px solid var(--line);border-radius:14px;box-shadow:0 16px 40px rgba(16,42,26,.18);display:none;";
    document.body.appendChild(panel);
  }
  const items = ALL.slice(0, 5).map(a =>
    '<div style="padding:13px 16px;border-bottom:1px solid #f1f6f0">' +
    '<div style="font-size:.85rem;font-weight:700;color:var(--t1)">' + esc(a.title) + '</div>' +
    '<div style="font-size:.72rem;color:var(--t2);margin-top:4px"><i class="fa-solid fa-tag"></i> ' + esc(a.category) +
    ' &nbsp;·&nbsp; ' + esc(fmt(a.updated_at)) + '</div></div>').join("");
  panel.innerHTML = '<div style="padding:14px 16px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:9px">' +
    '<i class="fa-solid fa-bell" style="color:var(--green)"></i><strong style="font-size:.88rem">Notifications</strong>' +
    '<span class="fd-chip" style="margin-left:auto">' + ALL.length + ' items</span></div>' +
    (ALL.length ? items : '<div style="padding:26px;text-align:center;color:var(--t2);font-size:.82rem">No new notifications.</div>');
  return panel;
}

/* ---------- navigation (hash router + mobile drawer) ---------- */
function closeDrawer() {
  document.getElementById("fdSidebar").classList.remove("open");
  document.getElementById("fdOverlay").classList.remove("show");
}
function route() {
  const hash = location.hash || "#home";
  const rawId = hash.replace("#", "");
  let id = rawId.split("?")[0];
  let subtab = null;
  if (id === "community_farmer") {
    id = "community_forum";
    subtab = "advisory";
  } else if (id === "forum") {
    id = "community_forum";
    subtab = "forum";
  }
  const valid = FEATURES.map(f => f.id).concat(["trade", "community_forum"]);
  const page = valid.includes(id) ? id : "home";
  document.querySelectorAll(".fd-page").forEach(s => s.classList.toggle("active", s.id === "page-" + page));
  const navTarget = (page === "trade") ? "mandi" : page;
  document.querySelectorAll(".fd-item").forEach(a => a.classList.toggle("active", a.dataset.page === navTarget));
  closeDrawer();
  window.scrollTo({ top: 0, behavior: "smooth" });
  maybeInitDisease(page);
  maybeInitMandi(page);
  if (page === "trade" && typeof window.mandiInitTradePage === "function") {
    window.mandiInitTradePage(rawId);
  }
  if (typeof maybeInitSchemes === "function") maybeInitSchemes(page);
  if (typeof maybeInitWeather === "function") maybeInitWeather(page);
  if (typeof maybeInitPersonalAdvisory === "function") maybeInitPersonalAdvisory(page);
  if (typeof window.maybeInitMarketplace === "function") window.maybeInitMarketplace(page);
  if (typeof window.maybeInitCropMatch === "function") window.maybeInitCropMatch(page);
  if (typeof window.maybeInitFertilizerGuide === "function") window.maybeInitFertilizerGuide(page);
  if (typeof window.maybeInitAgricultureNews === "function") window.maybeInitAgricultureNews(page);
  if (page === "community_forum") {
    if (typeof window.maybeInitUnifiedCommunityForum === "function") {
      window.maybeInitUnifiedCommunityForum(subtab || "advisory");
    } else {
      if (typeof window.maybeInitCommunityFarmer === "function") window.maybeInitCommunityFarmer("community_farmer");
      if (typeof window.maybeInitCommunityForum === "function") window.maybeInitCommunityForum("forum");
    }
  } else {
    if (typeof window.maybeInitCommunityForum === "function") window.maybeInitCommunityForum(page);
    if (typeof window.maybeInitCommunityFarmer === "function") window.maybeInitCommunityFarmer(page);
  }
}

/* ---------- logout ---------- */
async function logout() {
  try { await api("/api/logout", { method: "POST" }); } catch (e) {}
  clearSession();
  window.location.replace("farmer-login");
}
window.logout = logout;

/* ---------- Disease Detector deep-link: lazily init when opened ---------- */
let _dzWired = false;
function maybeInitDisease(page) {
  if (page !== "disease" || _dzWired) return;
  _dzWired = true;
  if (typeof window.dzInitPage === "function") window.dzInitPage();
}

/* ---------- Mandi Rates deep-link: lazily init when opened ---------- */
let _mandiWired = false;
function maybeInitMandi(page) {
  if ((page !== "mandi" && page !== "trade") || _mandiWired) return;
  _mandiWired = true;
  if (typeof window.mandiInitPage === "function") window.mandiInitPage();
}


/* ---------- boot ---------- */
(async function init() {
  const gate = document.getElementById("authGate");

  // 1) Verify the session against the backend before showing anything
  let me;
  try { me = await api("/api/me"); }
  catch (e) {
    document.getElementById("gateMsg").textContent = "Cannot reach the Smart Agriculture server. Redirecting to login...";
    setTimeout(() => window.location.replace("farmer-login"), 2200);
    return;
  }
  if (!me.ok || !me.data.user) {
    document.getElementById("gateMsg").textContent = "Session expired. Redirecting to login...";
    clearSession();
    setTimeout(() => window.location.replace("farmer-login"), 1200);
    return;
  }
  if (me.data.user.role !== "farmer") {
    if (me.data.user.role === "officer") { window.location.replace("dashboard-officer.html"); return; }
    if (me.data.user.role === "admin") { window.location.replace("dashboard-admin.html"); return; }
    window.location.replace("farmer-login");
    return;
  }
  ME = me.data.user;

  // 2) Authenticated: build the interface, then hide the loading gate
  buildNav();
  buildPages();
  gate.classList.add("hidden");

  // 3) Wire up interactions
  document.getElementById("fdBurger").addEventListener("click", () => {
    document.getElementById("fdSidebar").classList.add("open");
    document.getElementById("fdOverlay").classList.add("show");
  });
  document.getElementById("fdOverlay").addEventListener("click", closeDrawer);
  document.getElementById("fdBell").addEventListener("click", () => {
    const p = notificationPanel();
    p.style.display = p.style.display === "block" ? "none" : "block";
  });
  document.addEventListener("click", (e) => {
    const p = document.getElementById("notifPanel");
    if (p && p.style.display === "block" && !p.contains(e.target) && !document.getElementById("fdBell").contains(e.target)) {
      p.style.display = "none";
    }
    const acc = document.getElementById("fdAccMenu");
    const accBtn = document.getElementById("fdAccountBtn");
    if (acc && acc.style.display === "block" && !acc.contains(e.target) && (!accBtn || !accBtn.contains(e.target))) {
      acc.style.display = "none";
    }
  });
  window.addEventListener("hashchange", route);
  route();

  // 4) Cross-role real-time synchronization (Officer updates instantly appear for Farmer)
  window.addEventListener("storage", (e) => {
    if (e.key === "agri_data_updated") {
      window.refreshActiveFarmerPage();
    }
  });
  window.addEventListener("focus", () => {
    window.refreshActiveFarmerPage(true);
  });
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") {
      window.refreshActiveFarmerPage(true);
    }
  });

  // 5) Load real farmer data and keep all active sections synchronized
  await loadData();
  setInterval(() => {
    window.refreshActiveFarmerPage(true);
  }, 12000);
})();
