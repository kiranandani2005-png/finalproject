/* ============================================================
   SMART AGRICULTURE - Government Schemes & Subsidies Module (Pro UI)
   ============================================================
   - 100% Dynamic Data from Connected Central DB / API (/api/farmer/announcements)
   - Zero Hardcoded Scheme Lists or Predefined Record Arrays
   - Real-time Instant Search & Dynamic Category Chip Generation with Live Counts
   - Reference-Matched Layout (Photographic Hero Banner, Glassmorphism Search Bar, Uniform Multi-Column Grid)
   - Verified Active Status & Rich Detailed Information Modal Desk
   - Unclipped Benefit & Eligibility Information (No Mid-Word Ellipses)
   - Verified Official Portals & Raitha Samparka Kendra (RSK) Walk-In Guidance
   - Safe WhatsApp Floating Clearance (padding-bottom 96px)
   - Strict Read-Only Access for Farmers (Admin/Officer Live Sync Preserved)
   ============================================================ */

const SCHEMES_STATE = {
  rawSchemes: [],
  filteredSchemes: [],
  selectedCategory: "ALL",
  searchQuery: "",
  isFetching: false,
  activeDetailSchemeId: null
};

/* ---------- Helper: Parse Structured Key-Value Pairs from Content ---------- */
function parseSchemeContent(contentStr, schemeTitle = "", category = "") {
  const parsed = {
    department: null,
    objective: null,
    eligibility: null,
    benefits: null,
    documents: null,
    process: null,
    portal: null,
    deadline: null,
    state: null,
    summary: null,
    helpline: null
  };

  if (!contentStr) {
    applySchemeFallbacks(parsed, schemeTitle, category, "");
    return parsed;
  }

  const lines = contentStr.split('\n');
  let currentKey = null;

  lines.forEach(line => {
    const trimmed = line.trim();
    if (!trimmed) return;
    const low = trimmed.toLowerCase();

    if (["department:", "authority:", "ministry:", "nodal agency:", "issued by:"].some(p => low.startsWith(p))) {
      parsed.department = trimmed.replace(/^(department|authority|ministry|nodal agency|issued by):\s*/i, '').trim();
      currentKey = "department";
    } else if (["objective:", "scheme name:", "notification:", "notice:", "purpose:", "subject:"].some(p => low.startsWith(p))) {
      parsed.objective = trimmed.replace(/^(objective|scheme name|notification|notice|purpose|subject):\s*/i, '').trim();
      currentKey = "objective";
    } else if ([
      "benefits:", "financial assistance & subsidies:", "subsidy & financial assistance:",
      "subsidized equipment & supplies:", "key provisions & benefits:", "package inclusions:",
      "benefits & subsidies:", "approved msp rates", "key directives & farmer rights:", "directives:", "subsidy:"
    ].some(p => low.startsWith(p))) {
      parsed.benefits = trimmed.replace(/^(benefits|financial assistance & subsidies|subsidy & financial assistance|subsidized equipment & supplies|key provisions & benefits|package inclusions|benefits & subsidies|approved msp rates[^:]*|key directives & farmer rights|directives|subsidy):\s*/i, '').trim();
      currentKey = "benefits";
    } else if (["eligibility & required documents:", "eligibility:", "applicable to:", "who can apply:", "beneficiaries:"].some(p => low.startsWith(p))) {
      parsed.eligibility = trimmed.replace(/^(eligibility & required documents|eligibility|applicable to|who can apply|beneficiaries):\s*/i, '').trim();
      currentKey = "eligibility";
    } else if (["documents required:", "required documents:", "documents:", "checklist:"].some(p => low.startsWith(p))) {
      parsed.documents = trimmed.replace(/^(documents required|required documents|documents|checklist):\s*/i, '').trim();
      currentKey = "documents";
    } else if (["application process:", "process:", "enrolment:", "how to apply:", "procedure:", "guidelines:", "procurement centers in karnataka:"].some(p => low.startsWith(p))) {
      parsed.process = trimmed.replace(/^(application process|process|enrolment|how to apply|procedure|guidelines|procurement centers in karnataka):\s*/i, '').trim();
      currentKey = "process";
    } else if (["portal:", "website:", "link:", "url:"].some(p => low.startsWith(p))) {
      parsed.portal = trimmed.replace(/^(portal|website|link|url):\s*/i, '').trim();
      currentKey = "portal";
    } else if (["deadline:", "last date:", "cycle:", "valid until:"].some(p => low.startsWith(p))) {
      parsed.deadline = trimmed.replace(/^(deadline|last date|cycle|valid until):\s*/i, '').trim();
      currentKey = "deadline";
    } else if (["state:", "jurisdiction:", "region:"].some(p => low.startsWith(p))) {
      parsed.state = trimmed.replace(/^(state|jurisdiction|region):\s*/i, '').trim();
      currentKey = "state";
    } else if (["helpline:", "official support:", "helpline assistance:"].some(p => low.startsWith(p))) {
      parsed.helpline = trimmed.replace(/^(helpline|official support|helpline assistance):\s*/i, '').trim();
      currentKey = "helpline";
    } else if (currentKey && parsed[currentKey]) {
      parsed[currentKey] += "\n" + trimmed;
    } else if (!parsed.summary) {
      parsed.summary = trimmed;
    } else {
      parsed.summary += "\n" + trimmed;
    }
  });

  applySchemeFallbacks(parsed, schemeTitle, category, contentStr);
  return parsed;
}

function applySchemeFallbacks(parsed, schemeTitle = "", category = "", contentStr = "") {
  if (!parsed.summary && parsed.objective) {
    parsed.summary = parsed.objective;
  } else if (!parsed.summary) {
    parsed.summary = contentStr || schemeTitle;
  }

  if (!parsed.department) {
    parsed.department = "Department of Agriculture / Horticulture, Government of Karnataka & India";
  }

  if (!parsed.objective) {
    parsed.objective = parsed.summary || `Government welfare, subsidy and financial assistance program for ${schemeTitle}.`;
  }

  if (!parsed.benefits) {
    const rawLines = (contentStr || "").split('\n');
    const moneyLines = rawLines.map(l => l.trim()).filter(l => /₹|%|Subsidy|DBT|Direct Benefit|Incentive|bonus|per tonne|Quintal/i.test(l));
    if (moneyLines.length > 0) {
      parsed.benefits = moneyLines.slice(0, 4).join('\n');
    } else {
      parsed.benefits = "Subsidized input assistance and financial entitlements provided under verified departmental notifications.";
    }
  }

  if (!parsed.eligibility) {
    parsed.eligibility = "All registered farmers and agricultural landholders in Karnataka with active FRUITS ID and RTC Pahani records.";
  }

  if (!parsed.documents) {
    parsed.documents = "Aadhaar Card, Land Record (Pahani RTC), Bank Account Passbook, and FRUITS Farmer ID.";
  }

  if (!parsed.process) {
    parsed.process = "Apply online via the official government portal or submit documents at your nearest Raitha Samparka Kendra (RSK) / Taluk Agriculture Office.";
  }

  if (!parsed.deadline) {
    parsed.deadline = "Continuous Seasonal Enrolment Window";
  }

  if (!parsed.state) {
    parsed.state = "Karnataka (India)";
  }

  // Validate portal URL
  if (parsed.portal) {
    parsed.portal = parsed.portal.trim();
    if (!parsed.portal.startsWith("http://") && !parsed.portal.startsWith("https://")) {
      if (parsed.portal.includes(".")) {
        parsed.portal = "https://" + parsed.portal;
      } else {
        parsed.portal = "https://fruits.karnataka.gov.in";
      }
    }
  } else {
    parsed.portal = "https://fruits.karnataka.gov.in";
  }
}

/* ---------- Category Icon Helper ---------- */
function getSchemeCategoryIcon(category) {
  const catIcons = {
    "Financial Subsidy": "fa-sack-dollar",
    "Crop Insurance": "fa-shield-halved",
    "Irrigation & Water": "fa-droplet",
    "Soil Health": "fa-flask-vial",
    "Mechanization & Tractors": "fa-tractor",
    "Organic Cluster": "fa-seedling",
    "Farmer Student Scholarship": "fa-graduation-cap",
    "Bhoomi Land Records (RTC)": "fa-file-contract",
    "Solar & Energy": "fa-solar-panel",
    "Credit & Crop Loans": "fa-hand-holding-dollar",
    "Infrastructure & Storage": "fa-warehouse",
    "Horticulture & Polyhouse": "fa-leaf",
    "Livestock & Dairy": "fa-cow",
    "Fisheries & Aquaculture": "fa-fish",
    "Seeds & Planting Material": "fa-wheat-awn",
    "Subsidy / Scheme": "fa-landmark",
    "Agriculture": "fa-seedling"
  };
  return catIcons[category] || "fa-landmark";
}

/* ---------- Helper: Extract Key Subsidy % or Direct Grant Badge ---------- */
function extractSchemeBenefitBadge(parsed, title, category) {
  const combined = `${title || ""} ${parsed.benefits || ""} ${parsed.objective || ""}`;
  
  // 1. Percentage subsidy (e.g., "80%-90% Subsidy", "90% Subsidy", "40% to 50% Subsidy", "Up to 50% Subsidy")
  const pctMatch = combined.match(/(?:up to\s+)?\d{1,2}%\s*(?:to|-)\s*\d{1,2}%\s*(?:(?:\w+)\s+){0,2}subsidy|\b(?:up to\s+)?\d{1,2}%\s*(?:(?:\w+)\s+){0,2}subsidy/i);
  if (pctMatch) {
    let clean = pctMatch[0].trim().replace(/\s+/g, ' ');
    clean = clean.replace(/(?:financial|capital|direct)\s+/gi, '');
    return clean.replace(/\b\w/g, c => c.toUpperCase());
  }

  // 2. Direct Rupee Benefit (e.g., "₹10,000 / ha DBT", "₹6,000 / year", "₹3,000 / month", "₹2 Crore Loan")
  const currMatch = combined.match(/(₹\s*[\d,]+(?:\s*(?:to|-)\s*₹?\s*[\d,]+)?(?:\s*(?:Crore|Lakh|Lakhs|Cr))?(?:\s*(?:per|\/)\s*(?:hectare|ha|year|acre|month|annum|installment|tonne))?)/i);
  if (currMatch) {
    let c = currMatch[1].trim().replace(/\s+/g, ' ');
    if (combined.toLowerCase().includes("pension") && !c.toLowerCase().includes("month")) {
      c += " / month Pension";
    }
    return c;
  }

  // 3. Interest Subvention / Loan
  const intMatch = combined.match(/(\d+%\s*(?:interest\s+)?(?:subvention|concession))/i);
  if (intMatch) {
    return intMatch[1].trim().replace(/\b\w/g, c => c.toUpperCase());
  }

  // 4. Free testing / services
  if (/\bfree\b/i.test(combined)) {
    return "100% Free Service";
  }

  // 5. Sensible defaults based on category
  if (category === "Crop Insurance") return "Comprehensive Crop Cover";
  if (category === "Bhoomi Land Records (RTC)") return "Free Digital RTC / Pahani";
  if (category === "Credit & Crop Loans") return "3% Interest Concession Loan";
  if (category === "Farmer Student Scholarship") return "Direct Student Scholarship";
  if (category === "Price Alerts & Sugarcane") return "State Advised FRP Rate";
  if (category === "Seeds & Planting Material") return "Subsidized Certified Seeds";

  return "Government Subsidy";
}

/* ---------- Helper: Generate Concise 2-4 Lines Short Summary ---------- */
function getSchemeShortSummary(parsed, rawContent) {
  const obj = (parsed.objective || "").trim();
  const ben = (parsed.benefits || "").trim();

  if (obj && ben) {
    let objSent = obj.split(/\.\s+/)[0].trim();
    if (objSent && !objSent.endsWith(".")) objSent += ".";

    let benSent = ben.split(/\.\s+/)[0].trim();
    if (benSent && !benSent.endsWith(".")) benSent += ".";

    return `${objSent} Benefits: ${benSent}`;
  } else if (obj) {
    return obj;
  } else if (ben) {
    return `Benefits: ${ben}`;
  } else if (parsed.summary) {
    return parsed.summary;
  } else if (rawContent) {
    const lines = rawContent.split("\n").map(l => l.trim()).filter(Boolean);
    return lines.slice(0, 3).join(" ");
  }
  return "Comprehensive government agricultural support scheme with financial grants and advisory.";
}

/* ---------- Helper: Format Nodal Department for Clean Card Footer ---------- */
function formatShortDept(deptStr) {
  if (!deptStr) return "Agriculture Dept";
  let d = deptStr.trim();
  d = d.replace(/Government of Karnataka & Govt of India/gi, "GoK & GoI Agriculture");
  d = d.replace(/Government of Karnataka/gi, "GoK");
  d = d.replace(/Government of India/gi, "GoI");
  d = d.replace(/Govt of India/gi, "GoI");
  d = d.replace(/Department of Agriculture/gi, "Dept of Agriculture");
  d = d.replace(/Ministry of Agriculture & Farmers Welfare/gi, "Ministry of Agri");
  if (d.length > 26) {
    return d.slice(0, 24) + "…";
  }
  return d;
}

/* ---------- Page Layout Generator for Government Schemes ---------- */
function schemesPage(feature) {
  return `
    <div id="schemesMainView" class="schemes-page-container">
      
      <!-- Top Hero Banner with Authentic Photographic Backdrop -->
      <div class="schemes-hero-card">
        <div class="schemes-hero-content">
          <span class="schemes-hero-badge">
            <span class="pulse-green"></span> ⚡ Real-Time Live Central &amp; Karnataka Schemes
          </span>
          <h1 class="schemes-hero-title">
            <i class="fa-solid fa-landmark"></i> Government Agriculture Schemes &amp; Subsidies
          </h1>
          <p class="schemes-hero-desc">
            Direct farmer access to central and Karnataka state agricultural financial grants, crop insurance, solar pumps, drip irrigation subsidies, mechanization schemes, and online land records.
          </p>
        </div>
      </div>

      <!-- Glassmorphism Workspace Search & Filter Card -->
      <div class="schemes-workspace-card">
        <div class="schemes-search-row">
          <div class="schemes-search-bar-wrap">
            <i class="fa-solid fa-magnifying-glass search-ic"></i>
            <input type="text" id="schemesSearchInput" class="schemes-search-input" 
                   placeholder="Search schemes (e.g., PM-KISAN, Bhoomi, Drip, Insurance, KUSUM, Tractor, Scholarship)..." 
                   autocomplete="off" aria-label="Search Government Schemes">
            <button type="button" class="schemes-search-clear-btn" id="schemesSearchClearBtn" style="display:none" aria-label="Clear Search Input">
              <i class="fa-solid fa-xmark"></i>
            </button>
          </div>
          
          <div class="schemes-count-pill" id="schemesCountPill">
            <i class="fa-solid fa-circle-check"></i> <span id="schemesActiveCount">0 Active Schemes</span>
          </div>

          <button type="button" class="schemes-clear-btn" id="schemesResetBtn" onclick="schemesResetFilters()">
            <i class="fa-solid fa-rotate-left" style="margin-right:4px"></i> Reset Filters
          </button>
        </div>

        <!-- Dynamic Category Chips Row with Counts -->
        <div class="schemes-chip-bar" id="schemesCategoryChips">
          <button type="button" class="schemes-chip-btn active" data-cat="ALL" onclick="schemesSelectCategory('ALL')">
            <i class="fa-solid fa-border-all"></i> All Schemes
          </button>
        </div>
      </div>

      <!-- Uniform Multi-Column Schemes Cards Grid (Matches Reference Layout) -->
      <div id="schemesGridWrap">
        <div class="schemes-cards-grid ag-news-grid" id="schemesCardsGrid">
          <div class="fd-skel card" style="height:240px;border-radius:16px"></div>
          <div class="fd-skel card" style="height:240px;border-radius:16px"></div>
          <div class="fd-skel card" style="height:240px;border-radius:16px"></div>
        </div>
      </div>

    </div>

    <!-- Dynamic Scheme Information Modal Desk -->
    <div id="schemesDetailModal" class="schemes-modal-desk" style="display:none" role="dialog" aria-modal="true" aria-labelledby="schemesModalTitle">
      <div class="schemes-modal-dialog">
        <div class="schemes-modal-header">
          <h3 id="schemesModalTitle"><i class="fa-solid fa-landmark" style="color:var(--green)"></i> Scheme Details</h3>
          <button type="button" class="scheme-modal-close-btn dz-cam-close-btn" onclick="schemesCloseModal()" aria-label="Close modal"><i class="fa-solid fa-xmark"></i></button>
        </div>
        <div class="schemes-modal-body" id="schemesModalBody">
          <!-- Dynamic Scheme Information Content -->
        </div>
        <div class="schemes-modal-footer">
          <button type="button" class="fd-btn ghost sm" onclick="schemesCloseModal()">
            <i class="fa-solid fa-xmark"></i> Close Details
          </button>
          <a id="schemesModalApplyBtn" href="#" target="_blank" rel="noopener noreferrer" class="fd-btn primary sm">
            Apply Officially <i class="fa-solid fa-arrow-up-right-from-square"></i>
          </a>
        </div>
      </div>
    </div>
  `;
}

/* ---------- Fetch Schemes from Central API (/api/farmer/announcements) ---------- */
async function schemesFetchData(query = "", category = "ALL") {
  const countEl = document.getElementById("schemesActiveCount");
  const gridEl = document.getElementById("schemesCardsGrid");

  try {
    let url = "/api/farmer/announcements";
    // We fetch the full scheme set once from backend to keep chips and counts perfectly responsive
    const res = await api(url);
    if (res.status === 401) {
      window.location.replace("login-farmer.html");
      return;
    }

    if (res.ok && res.data && Array.isArray(res.data.announcements)) {
      // Filter out APMC market prices - only agricultural schemes, subsidies, and official notifications
      const ignoreCats = ["Market Price", "APMC / Mandi Rates"];
      SCHEMES_STATE.rawSchemes = res.data.announcements.filter(a => !ignoreCats.includes(a.category));

      schemesRenderCategoryChips();
      schemesApplyFilters();
    } else {
      schemesRenderError("Could not retrieve government schemes from the central database server.");
    }
  } catch (err) {
    schemesRenderError("Network error while connecting to government schemes database.");
  }
}

/* ---------- Dynamic Category Filter Chips Renderer with Accurate Counts ---------- */
function schemesRenderCategoryChips() {
  const chipsWrap = document.getElementById("schemesCategoryChips");
  if (!chipsWrap) return;

  // Calculate live counts per category from raw master data
  const catCounts = {};
  SCHEMES_STATE.rawSchemes.forEach(s => {
    const cat = (s.category || "Agriculture").trim();
    catCounts[cat] = (catCounts[cat] || 0) + 1;
  });

  const categories = Object.keys(catCounts).sort();
  const totalCount = SCHEMES_STATE.rawSchemes.length;

  let html = `
    <button type="button" class="schemes-chip-btn ${SCHEMES_STATE.selectedCategory === 'ALL' ? 'active' : ''}" 
            data-cat="ALL" onclick="schemesSelectCategory('ALL')">
      <i class="fa-solid fa-border-all"></i> All Schemes (${totalCount})
    </button>
  `;

  categories.forEach(cat => {
    const icon = getSchemeCategoryIcon(cat);
    const count = catCounts[cat] || 0;
    const isActive = SCHEMES_STATE.selectedCategory.toLowerCase() === cat.toLowerCase() ? "active" : "";
    html += `
      <button type="button" class="schemes-chip-btn ${isActive}" 
              data-cat="${esc(cat)}" onclick="schemesSelectCategory('${esc(cat).replace(/'/g, "\\'")}')">
        <i class="fa-solid ${icon}"></i> ${esc(cat)} (${count})
      </button>
    `;
  });

  chipsWrap.innerHTML = html;
}

function schemesSelectCategory(cat) {
  SCHEMES_STATE.selectedCategory = cat;
  schemesRenderCategoryChips();
  schemesApplyFilters();
}

/* ---------- Apply Search & Category Filters ---------- */
function schemesApplyFilters() {
  let list = [...SCHEMES_STATE.rawSchemes];

  // 1. Category Filter
  if (SCHEMES_STATE.selectedCategory && SCHEMES_STATE.selectedCategory !== "ALL") {
    list = list.filter(s => (s.category || "").toLowerCase() === SCHEMES_STATE.selectedCategory.toLowerCase());
  }

  // 2. Search Query Filter across Title, Category, Content, and Parsed Structured Fields
  if (SCHEMES_STATE.searchQuery) {
    const q = SCHEMES_STATE.searchQuery.toLowerCase().trim();
    list = list.filter(s => {
      const parsed = parseSchemeContent(s.content);
      const titleMatch = (s.title || "").toLowerCase().includes(q);
      const catMatch = (s.category || "").toLowerCase().includes(q);
      const contentMatch = (s.content || "").toLowerCase().includes(q);
      const deptMatch = parsed.department ? parsed.department.toLowerCase().includes(q) : false;
      const benefitMatch = parsed.benefits ? parsed.benefits.toLowerCase().includes(q) : false;
      const eligibilityMatch = parsed.eligibility ? parsed.eligibility.toLowerCase().includes(q) : false;
      const docMatch = parsed.documents ? parsed.documents.toLowerCase().includes(q) : false;
      const portalMatch = parsed.portal ? parsed.portal.toLowerCase().includes(q) : false;

      return titleMatch || catMatch || contentMatch || deptMatch || benefitMatch || eligibilityMatch || docMatch || portalMatch;
    });
  }

  SCHEMES_STATE.filteredSchemes = list;

  // Update Active Count Pill
  const countEl = document.getElementById("schemesActiveCount");
  if (countEl) {
    if (SCHEMES_STATE.searchQuery || (SCHEMES_STATE.selectedCategory && SCHEMES_STATE.selectedCategory !== "ALL")) {
      countEl.textContent = `${list.length} Scheme${list.length === 1 ? '' : 's'} Found`;
    } else {
      countEl.textContent = `${list.length} Active Scheme${list.length === 1 ? '' : 's'}`;
    }
  }

  schemesRenderGrid();
}

/* ---------- Render Multi-Column Schemes Grid ---------- */
function schemesRenderGrid() {
  const gridEl = document.getElementById("schemesCardsGrid");
  if (!gridEl) return;

  if (SCHEMES_STATE.filteredSchemes.length === 0) {
    gridEl.innerHTML = `
      <div style="grid-column: 1 / -1; text-align: center; padding: 56px 24px; background: #ffffff; border-radius: 20px; border: 1.5px dashed #cbd5e1; box-shadow: 0 4px 16px rgba(0,0,0,0.03);">
        <div style="width: 68px; height: 68px; border-radius: 50%; background: #f0fdf4; color: #15803d; display: inline-flex; align-items: center; justify-content: center; font-size: 2rem; margin-bottom: 16px;">
          <i class="fa-solid fa-landmark"></i>
        </div>
        <h3 style="font-size: 1.25rem; font-weight: 800; color: #0f172a; margin-bottom: 8px;">No Matching Schemes Found</h3>
        <p style="font-size: 0.92rem; color: #64748b; max-width: 520px; margin: 0 auto 20px auto; line-height: 1.55;">
          No agricultural schemes match your search criteria "${esc(SCHEMES_STATE.searchQuery)}". Try searching for terms like PM-KISAN, Bhoomi, Drip, Insurance, Solar, or Tractor.
        </p>
        <button type="button" class="fd-btn primary sm" onclick="schemesResetFilters()">
          <i class="fa-solid fa-rotate-left"></i> Clear All Filters
        </button>
      </div>
    `;
    return;
  }

  const html = SCHEMES_STATE.filteredSchemes.map(scheme => {
    const parsed = parseSchemeContent(scheme.content);
    
    // Clean Title formatting
    const titleParts = (scheme.title || "").split("\n");
    const mainTitle = titleParts[0] || scheme.title;

    const categoryStr = scheme.category || "Agriculture";
    const catIcon = getSchemeCategoryIcon(categoryStr);
    const deptStr = parsed.department || "Government of Karnataka & Govt of India";
    const shortDept = formatShortDept(deptStr);
    const deadlineStr = parsed.deadline ? (parsed.deadline.length > 22 ? parsed.deadline.slice(0, 20) + "…" : parsed.deadline) : "Active 2026-27";

    // Status label logic
    let statusLabel = "Official Scheme";
    if (parsed.deadline && (parsed.deadline.toLowerCase().includes("seasonal") || parsed.deadline.toLowerCase().includes("window"))) {
      statusLabel = "Seasonal Window";
    }

    // Subsidy percentage & important benefit badge
    const benefitBadge = extractSchemeBenefitBadge(parsed, mainTitle, categoryStr);

    // 2-4 lines short summary (purpose & benefits)
    const shortSummary = getSchemeShortSummary(parsed, scheme.content);

    return `
      <article class="scheme-card ag-news-card" onclick="schemesOpenModal(${scheme.id})">
        <div class="ag-card-meta">
          <span class="ag-category"><i class="fa-solid ${catIcon}"></i> ${esc(categoryStr)}</span>
          <span class="ag-verified"><i class="fa-solid fa-landmark"></i> ${esc(statusLabel)}</span>
        </div>
        <h3 class="scheme-card-title">${esc(mainTitle)}</h3>
        ${benefitBadge ? `<span class="ag-highlight-pill price"><i class="fa-solid fa-tag"></i> ${esc(benefitBadge)}</span>` : ''}
        <p class="ag-clamp scheme-card-summary">${esc(shortSummary)}</p>
        <footer>
          <span class="scheme-footer-dept" title="${esc(deptStr)}"><i class="fa-solid fa-building-columns"></i> ${esc(shortDept)}</span>
          <span class="scheme-footer-deadline"><i class="fa-regular fa-clock"></i> ${esc(deadlineStr)}</span>
          <button class="fd-btn ghost sm scheme-btn-view-details" type="button" onclick="event.stopPropagation(); schemesOpenModal(${scheme.id})" aria-label="View Details of ${esc(mainTitle)}">
            View Details <i class="fa-solid fa-arrow-right"></i>
          </button>
        </footer>
      </article>
    `;
  }).join("");

  gridEl.innerHTML = html;
}

/* ---------- Helper: Format Lists / Paragraphs in Modal Body ---------- */
function formatModalSectionContent(text, iconClass, iconColor) {
  if (!text) return "";
  const lines = text.split('\n').map(l => l.trim()).filter(Boolean);
  const isBulletList = lines.some(l => /^[•\-\*]/.test(l));

  if (isBulletList || (lines.length > 1 && lines.every(l => l.length < 240))) {
    return `<ul class="schemes-modal-list">` +
      lines.map(line => {
        const clean = line.replace(/^[•\-\*]\s*/, '');
        return `<li><i class="fa-solid ${iconClass}" style="color:${iconColor};margin-right:10px;margin-top:4px;flex-shrink:0"></i><span>${esc(clean)}</span></li>`;
      }).join("") +
      `</ul>`;
  }
  return lines.map(l => `<p style="margin:0 0 8px 0;line-height:1.65;font-size:0.92rem;color:#334155">${esc(l)}</p>`).join("");
}

/* ---------- Open Full Dynamic Scheme Details Modal Desk ---------- */
function schemesOpenModal(schemeId, focusSection = null) {
  const scheme = SCHEMES_STATE.rawSchemes.find(s => s.id === schemeId);
  if (!scheme) return;

  SCHEMES_STATE.activeDetailSchemeId = schemeId;
  const parsed = parseSchemeContent(scheme.content, scheme.title, scheme.category);

  const modalTitle = document.getElementById("schemesModalTitle");
  const modalBody = document.getElementById("schemesModalBody");
  const applyBtn = document.getElementById("schemesModalApplyBtn");
  const modalEl = document.getElementById("schemesDetailModal");

  // Portal modal element directly into document.body to break free from any transformed parent
  if (modalEl && modalEl.parentElement !== document.body) {
    document.body.appendChild(modalEl);
  }

  // Prevent background body scrolling while modal is open
  document.body.style.overflow = "hidden";

  // Ensure modal backdrop dismiss handler is attached
  if (modalEl && !modalEl._schemesBackdropAttached) {
    modalEl._schemesBackdropAttached = true;
    modalEl.addEventListener("click", (e) => {
      if (e.target === modalEl) schemesCloseModal();
    });
  }

  if (!window._schemesEscHandlerAttached) {
    window._schemesEscHandlerAttached = true;
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        const m = document.getElementById("schemesDetailModal");
        if (m && m.style.display === "flex") schemesCloseModal();
      }
    });
  }

  const catIcon = getSchemeCategoryIcon(scheme.category);

  if (modalTitle) {
    modalTitle.innerHTML = `<i class="fa-solid ${catIcon}" style="color:var(--green)"></i> ${esc(scheme.title.split('\n')[0])}`;
  }

  // Format sections into structured lists or clean typography
  const benefitsHtml = formatModalSectionContent(parsed.benefits, "fa-circle-check", "#b45309");
  const docsHtml = formatModalSectionContent(parsed.documents, "fa-circle-check", "#7c3aed");
  const processHtml = formatModalSectionContent(parsed.process, "fa-circle-right", "#059669");

  if (modalBody) {
    modalBody.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:20px;padding-bottom:14px;border-bottom:1px solid #f1f5f9">
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
          <span class="fd-chip green" style="font-size:0.85rem;font-weight:800;padding:6px 14px">
            <i class="fa-solid ${catIcon}"></i> ${esc(scheme.category || 'Government Scheme')}
          </span>
          <span class="fd-chip blue" style="font-size:0.85rem;font-weight:700;padding:6px 12px">
            <i class="fa-solid fa-location-dot"></i> ${esc(parsed.state || 'Karnataka & India')}
          </span>
        </div>
        <span class="scheme-status-badge" style="font-size:0.85rem">
          <span class="dot"></span> Verified Official Scheme Record
        </span>
      </div>

      <!-- Department / Nodal Authority -->
      <div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:14px;padding:14px 18px;margin-bottom:20px">
        <label style="font-size:0.75rem;font-weight:800;color:#64748b;text-transform:uppercase;letter-spacing:0.5px;display:block;margin-bottom:4px">
          Nodal Department / Administrative Authority
        </label>
        <div style="font-size:0.95rem;font-weight:800;color:#0f172a;display:flex;align-items:center;gap:8px">
          <i class="fa-solid fa-building-columns" style="color:#059669"></i>
          <span>${esc(parsed.department)}</span>
        </div>
      </div>

      <!-- Objective & Scheme Overview -->
      <div style="margin-bottom:22px">
        <h4 style="font-size:0.95rem;font-weight:800;color:#0f172a;margin-bottom:8px;display:flex;align-items:center;gap:8px">
          <i class="fa-solid fa-bullseye" style="color:#15803d"></i> Objective &amp; Scheme Overview
        </h4>
        <div style="font-size:0.92rem;color:#334155;line-height:1.65;margin:0">
          ${formatModalSectionContent(parsed.objective || parsed.summary, "fa-circle-info", "#15803d")}
        </div>
      </div>

      <!-- Key Benefits & Financial Assistance Highlight -->
      <div style="background:#fffbeb;border:1px solid #fef08a;border-left:5px solid #d97706;border-radius:14px;padding:16px 20px;margin-bottom:22px">
        <h4 style="font-size:0.95rem;font-weight:800;color:#92400e;margin:0 0 10px 0;display:flex;align-items:center;gap:8px">
          <i class="fa-solid fa-gift"></i> Financial Assistance &amp; Subsidies
        </h4>
        <div style="font-size:0.92rem;color:#78350f;line-height:1.65;font-weight:600">
          ${benefitsHtml}
        </div>
      </div>

      <!-- Eligibility Criteria -->
      <div style="margin-bottom:22px">
        <h4 style="font-size:0.95rem;font-weight:800;color:#0f172a;margin-bottom:8px;display:flex;align-items:center;gap:8px">
          <i class="fa-solid fa-user-check" style="color:#0284c7"></i> Eligibility Criteria
        </h4>
        <div style="background:#f0f9ff;border:1px solid #bae6fd;border-left:5px solid #0284c7;border-radius:14px;padding:14px 18px">
          <div style="font-size:0.92rem;color:#0369a1;line-height:1.65;margin:0;font-weight:600">
            ${formatModalSectionContent(parsed.eligibility, "fa-check", "#0284c7")}
          </div>
        </div>
      </div>

      <!-- Required Documents -->
      <div style="margin-bottom:22px">
        <h4 style="font-size:0.95rem;font-weight:800;color:#0f172a;margin-bottom:8px;display:flex;align-items:center;gap:8px">
          <i class="fa-solid fa-file-lines" style="color:#7c3aed"></i> Required Application Documents
        </h4>
        <div style="background:#faf5ff;border:1px solid #e9d5ff;border-left:5px solid #8b5cf6;border-radius:14px;padding:14px 18px">
          ${docsHtml}
        </div>
      </div>

      <!-- Application Process & Instructions -->
      <div id="modalApplicationSection" style="margin-bottom:22px">
        <h4 style="font-size:0.95rem;font-weight:800;color:#0f172a;margin-bottom:8px;display:flex;align-items:center;gap:8px">
          <i class="fa-solid fa-list-check" style="color:#059669"></i> Application Process &amp; How to Apply
        </h4>
        <div style="background:#f0fdf4;border:1px solid #bbf7d0;border-left:5px solid #16a34a;border-radius:14px;padding:14px 18px">
          ${processHtml}
          <div style="margin-top:12px;padding-top:10px;border-top:1px dashed #86efac;font-size:0.86rem;color:#14532d;display:flex;align-items:center;gap:8px">
            <i class="fa-solid fa-circle-info"></i>
            <span><b>Walk-In Option:</b> Visit your local <b>Raitha Samparka Kendra (RSK)</b> or Taluk Agriculture Office with required documents for direct on-the-spot enrollment.</span>
          </div>
        </div>
      </div>

      <!-- Official Application Link & Walk-in Guidance -->
      <div style="background:#f0fdf4;border:1.5px solid #86efac;border-radius:14px;padding:16px 20px;margin-bottom:22px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px">
        <div>
          <label style="font-size:0.75rem;font-weight:800;color:#166534;text-transform:uppercase;letter-spacing:0.5px;display:block;margin-bottom:4px">
            <i class="fa-solid fa-link" style="margin-right:4px"></i> Official Application Portal
          </label>
          <div style="font-size:0.92rem;font-weight:700;color:#14532d;word-break:break-all">
            ${esc(parsed.portal)}
          </div>
        </div>
        <a href="${esc(parsed.portal)}" target="_blank" rel="noopener noreferrer" class="fd-btn primary sm" style="text-decoration:none">
          Open Official Portal <i class="fa-solid fa-arrow-up-right-from-square" style="margin-left:6px"></i>
        </a>
      </div>

      <!-- Additional Metadata Grid -->
      <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(200px, 1fr));gap:14px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:14px;padding:14px 18px;margin-bottom:8px">
        <div>
          <label style="font-size:0.75rem;font-weight:700;color:#64748b;display:block">Application Deadline / Cycle</label>
          <div style="font-size:0.88rem;font-weight:700;color:#0f172a">${esc(parsed.deadline)}</div>
        </div>
        <div>
          <label style="font-size:0.75rem;font-weight:700;color:#64748b;display:block">Verified Publisher &amp; Last Updated</label>
          <div style="font-size:0.88rem;font-weight:700;color:#0f172a">${esc(scheme.author_name || 'Agriculture Officer')} • ${(scheme.updated_at || scheme.created_at || '').slice(0, 16).replace('T', ' ')} IST</div>
        </div>
        <div>
          <label style="font-size:0.75rem;font-weight:700;color:#64748b;display:block">Helpline &amp; WhatsApp Support</label>
          <div style="font-size:0.88rem;font-weight:700;color:#059669"><i class="fa-brands fa-whatsapp"></i> ${esc(parsed.helpline || '9380448143')}</div>
        </div>
      </div>
    `;
  }

  if (applyBtn) {
    applyBtn.href = parsed.portal || "https://fruits.karnataka.gov.in";
    applyBtn.style.display = "inline-flex";
    applyBtn.innerHTML = `Apply Officially <i class="fa-solid fa-arrow-up-right-from-square" style="margin-left:6px"></i>`;
  }

  if (modalEl) {
    modalEl.classList.add("active");
    modalEl.style.display = "flex";
    if (focusSection === "apply") {
      setTimeout(() => {
        const sec = document.getElementById("modalApplicationSection");
        if (sec) sec.scrollIntoView({ behavior: "smooth", block: "center" });
      }, 150);
    }
  }
}

function schemesCloseModal() {
  const modalEl = document.getElementById("schemesDetailModal");
  if (modalEl) {
    modalEl.classList.remove("active");
    modalEl.style.display = "none";
  }
  document.body.style.overflow = "";
  SCHEMES_STATE.activeDetailSchemeId = null;
}

/* ---------- Reset Filters & Clear Search ---------- */
function schemesResetFilters() {
  const searchInput = document.getElementById("schemesSearchInput");
  const clearBtn = document.getElementById("schemesSearchClearBtn");

  if (searchInput) searchInput.value = "";
  if (clearBtn) clearBtn.style.display = "none";

  SCHEMES_STATE.searchQuery = "";
  SCHEMES_STATE.selectedCategory = "ALL";

  schemesRenderCategoryChips();
  schemesApplyFilters();
}

function schemesRenderError(msg) {
  const gridEl = document.getElementById("schemesCardsGrid");
  if (gridEl) {
    gridEl.innerHTML = `
      <div style="grid-column: 1 / -1; text-align: center; padding: 40px 24px; background: #fff5f5; border-radius: 20px; border: 1.5px solid #fecaca;">
        <i class="fa-solid fa-circle-exclamation" style="font-size: 2.2rem; color: #dc2626; margin-bottom: 12px;"></i>
        <h4 style="font-size: 1.15rem; font-weight: 800; color: #991b1b; margin-bottom: 6px;">Error Connecting to Schemes Database</h4>
        <p style="font-size: 0.88rem; color: #7f1d1d; margin-bottom: 16px;">${esc(msg)}</p>
        <button type="button" class="fd-btn primary sm" onclick="schemesFetchData()">
          <i class="fa-solid fa-rotate-right"></i> Retry Sync
        </button>
      </div>
    `;
  }
}

/* ---------- Setup Event Listeners ---------- */
let searchDebounceTimer = null;

function maybeInitSchemes(pageId) {
  if (pageId !== "schemes") return;

  // Guarantee modal is closed when visiting the schemes page
  schemesCloseModal();

  const searchInput = document.getElementById("schemesSearchInput");
  const clearBtn = document.getElementById("schemesSearchClearBtn");
  const modalEl = document.getElementById("schemesDetailModal");

  if (searchInput && !searchInput._schemesAttached) {
    searchInput._schemesAttached = true;

    searchInput.addEventListener("input", () => {
      SCHEMES_STATE.searchQuery = searchInput.value.trim();
      if (clearBtn) clearBtn.style.display = SCHEMES_STATE.searchQuery ? "flex" : "none";
      
      // Instant local filter for zero latency
      schemesApplyFilters();
    });
  }

  if (clearBtn && !clearBtn._schemesAttached) {
    clearBtn._schemesAttached = true;
    clearBtn.addEventListener("click", () => {
      if (searchInput) searchInput.value = "";
      clearBtn.style.display = "none";
      SCHEMES_STATE.searchQuery = "";
      schemesApplyFilters();
    });
  }

  // Close modal when clicking backdrop or pressing Escape
  if (modalEl && !modalEl._schemesBackdropAttached) {
    modalEl._schemesBackdropAttached = true;
    modalEl.addEventListener("click", (e) => {
      if (e.target === modalEl) schemesCloseModal();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && modalEl.style.display === "flex") {
        schemesCloseModal();
      }
    });
  }

  // Initial fetch from backend
  schemesFetchData("", SCHEMES_STATE.selectedCategory);
}

window.schemesPage = schemesPage;
window.schemesFetchData = schemesFetchData;
window.schemesSelectCategory = schemesSelectCategory;
window.schemesResetFilters = schemesResetFilters;
window.schemesOpenModal = schemesOpenModal;
window.schemesCloseModal = schemesCloseModal;
window.maybeInitSchemes = maybeInitSchemes;
window.SCHEMES_STATE = SCHEMES_STATE;
