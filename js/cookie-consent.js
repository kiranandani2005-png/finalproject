/* ==========================================================================
   Smart Agriculture - Cookie & Storage Consent Management
   Strictly complies with DPDP Act, 2023 & global privacy best practices.
   - Essential storage: sa_token, sa_user (session authentication)
   - Functional: sa_cart, theme preferences
   - Analytics/Marketing: Disabled by default; requires affirmative consent.
   ========================================================================== */

(function () {
  "use strict";

  const STORAGE_KEY = "sa_cookie_consent";
  const CONSENT_VERSION = "v1.0";

  function getConsent() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (e) {
      return null;
    }
  }

  function saveConsent(status, categories) {
    const payload = {
      version: CONSENT_VERSION,
      timestamp: new Date().toISOString(),
      status: status, // 'all_accepted', 'essential_only', 'custom'
      categories: {
        essential: true, // Always locked on
        functional: !!categories.functional,
        analytics: !!categories.analytics,
        marketing: !!categories.marketing
      }
    };
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
    } catch (e) {}

    // Dispatch custom event for frontend components to listen to
    window.dispatchEvent(new CustomEvent("sa-cookie-consent-updated", { detail: payload }));

    // Send verifiable audit log to backend (DPDP Act Section 6 compliance)
    try {
      fetch("/api/privacy/consent-log", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          consent_type: "cookie_and_storage_consent",
          consent_version: CONSENT_VERSION,
          action: status,
          preferences: payload.categories
        })
      }).catch(function () {});
    } catch (e) {}

    hideBanner();
    closeModal();
  }

  function hideBanner() {
    const banner = document.getElementById("saCookieBanner");
    if (banner) banner.remove();
  }

  function renderBanner() {
    if (document.getElementById("saCookieBanner")) return;

    const banner = document.createElement("aside");
    banner.id = "saCookieBanner";
    banner.className = "cc-banner-wrap";
    banner.setAttribute("role", "region");
    banner.setAttribute("aria-label", "Cookie and Privacy Consent Preferences");

    banner.innerHTML = `
      <div class="cc-banner-content">
        <div class="cc-banner-text">
          <h3><i class="fa-solid fa-cookie-bite" style="color:#86efac;" aria-hidden="true"></i> Privacy &amp; Cookie Notice</h3>
          <p>
            We use strictly necessary browser storage to authenticate your farmer session, protect agricultural data, and secure marketplace transactions.
            Optional functional and performance storage can be customized. We never sell your personal information.
            Learn more in our <a href="cookie-policy.html">Cookie Policy</a> and <a href="privacy-policy.html">Privacy Policy</a>.
          </p>
        </div>
        <div class="cc-banner-actions">
          <button type="button" class="cc-btn cc-btn-accept" id="ccBtnAcceptAll">
            <i class="fa-solid fa-check" aria-hidden="true"></i> Accept All
          </button>
          <button type="button" class="cc-btn cc-btn-reject" id="ccBtnRejectNonEssential">
            Reject Non-Essential
          </button>
          <button type="button" class="cc-btn cc-btn-customize" id="ccBtnCustomize">
            <i class="fa-solid fa-sliders" aria-hidden="true"></i> Customize
          </button>
        </div>
      </div>
    `;

    document.body.appendChild(banner);

    document.getElementById("ccBtnAcceptAll").addEventListener("click", function () {
      saveConsent("all_accepted", { functional: true, analytics: true, marketing: false });
    });

    document.getElementById("ccBtnRejectNonEssential").addEventListener("click", function () {
      saveConsent("essential_only", { functional: false, analytics: false, marketing: false });
    });

    document.getElementById("ccBtnCustomize").addEventListener("click", function () {
      openModal();
    });
  }

  let lastActiveElement = null;

  function openModal() {
    closeModal();
    lastActiveElement = document.activeElement;

    const consent = getConsent() || {
      categories: { essential: true, functional: false, analytics: false, marketing: false }
    };

    const modal = document.createElement("div");
    modal.id = "saCookieModal";
    modal.className = "cc-modal-backdrop";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-labelledby", "ccModalTitle");

    modal.innerHTML = `
      <div class="cc-modal-dialog">
        <div class="cc-modal-head">
          <h3 id="ccModalTitle"><i class="fa-solid fa-shield-halved" style="color:#16a34a;" aria-hidden="true"></i> Privacy &amp; Storage Preferences</h3>
          <button type="button" class="cc-close-btn" id="ccModalCloseBtn" aria-label="Close preferences dialog">
            <i class="fa-solid fa-xmark" aria-hidden="true"></i>
          </button>
        </div>
        <div class="cc-modal-body">
          <p style="font-size:0.88rem;color:#475569;margin-top:0;margin-bottom:16px;">
            Under the Digital Personal Data Protection Act, 2023, you have the right to control how non-essential technologies are used.
            Configure your preferences below. You can change these preferences at any time via the <strong>Cookie Settings</strong> link in the footer.
          </p>

          <div class="cc-category-card">
            <div class="cc-cat-header">
              <span class="cc-cat-title">
                <i class="fa-solid fa-lock" style="color:#16a34a;" aria-hidden="true"></i>
                Strictly Necessary Storage
              </span>
              <span class="cc-badge-required">Always Active</span>
            </div>
            <p class="cc-cat-desc">
              Essential for platform security, user authentication (Farmer/Officer/Admin session tokens), and basic system functioning.
              Cannot be disabled as the application cannot function without them.
            </p>
          </div>

          <div class="cc-category-card">
            <div class="cc-cat-header">
              <span class="cc-cat-title">
                <i class="fa-solid fa-sliders" style="color:#0284c7;" aria-hidden="true"></i>
                Functional &amp; Farm Cart Storage
              </span>
              <label class="cc-switch-label">
                <input type="checkbox" id="ccCheckFunctional" ${consent.categories.functional ? "checked" : ""}>
                <span>Enable</span>
              </label>
            </div>
            <p class="cc-cat-desc">
              Preserves shopping cart items in the Direct Agriculture Marketplace, saves active location searches, and remembers interface customization.
            </p>
          </div>

          <div class="cc-category-card">
            <div class="cc-cat-header">
              <span class="cc-cat-title">
                <i class="fa-solid fa-chart-line" style="color:#d97706;" aria-hidden="true"></i>
                Performance &amp; Diagnostics
              </span>
              <label class="cc-switch-label">
                <input type="checkbox" id="ccCheckAnalytics" ${consent.categories.analytics ? "checked" : ""}>
                <span>Enable</span>
              </label>
            </div>
            <p class="cc-cat-desc">
              Anonymous technical diagnostics that help us detect server latency, improve crop recommendation responsiveness, and resolve software errors.
            </p>
          </div>

          <div class="cc-category-card">
            <div class="cc-cat-header">
              <span class="cc-cat-title">
                <i class="fa-solid fa-credit-card" style="color:#9333ea;" aria-hidden="true"></i>
                External Payment Services
              </span>
              <label class="cc-switch-label">
                <input type="checkbox" id="ccCheckMarketing" ${consent.categories.marketing ? "checked" : ""}>
                <span>Preload</span>
              </label>
            </div>
            <p class="cc-cat-desc">
              Allows preloading the Razorpay payment modal script for faster online checkout. If disabled, the payment script is only loaded when you explicitly click "Pay Online".
            </p>
          </div>
        </div>
        <div class="cc-modal-foot">
          <button type="button" class="cc-btn cc-btn-reject" id="ccModalRejectAllBtn">Reject Non-Essential</button>
          <button type="button" class="cc-btn-save" id="ccModalSaveBtn">Save My Preferences</button>
        </div>
      </div>
    `;

    document.body.appendChild(modal);

    const closeBtn = document.getElementById("ccModalCloseBtn");
    closeBtn.focus();

    closeBtn.addEventListener("click", closeModal);

    modal.addEventListener("click", function (e) {
      if (e.target === modal) closeModal();
    });

    document.addEventListener("keydown", handleKeyDown);

    document.getElementById("ccModalSaveBtn").addEventListener("click", function () {
      saveConsent("custom", {
        functional: document.getElementById("ccCheckFunctional").checked,
        analytics: document.getElementById("ccCheckAnalytics").checked,
        marketing: document.getElementById("ccCheckMarketing").checked
      });
    });

    document.getElementById("ccModalRejectAllBtn").addEventListener("click", function () {
      saveConsent("essential_only", { functional: false, analytics: false, marketing: false });
    });
  }

  function handleKeyDown(e) {
    if (e.key === "Escape") {
      closeModal();
    }
  }

  function closeModal() {
    const modal = document.getElementById("saCookieModal");
    if (modal) {
      document.removeEventListener("keydown", handleKeyDown);
      modal.remove();
      if (lastActiveElement && typeof lastActiveElement.focus === "function") {
        lastActiveElement.focus();
      }
    }
  }

  // Global helper accessible from any footer "Cookie Settings" link
  window.openCookieSettings = function () {
    openModal();
  };

  // Run on page load
  function init() {
    const consent = getConsent();
    if (!consent) {
      // Delay slightly for smooth page rendering without jarring layout shift
      setTimeout(renderBanner, 400);
    }

    // Load privacy-preserving analytics handler asynchronously
    if (!document.querySelector('script[src*="analytics.js"]')) {
      const s = document.createElement("script");
      s.src = "js/analytics.js";
      s.async = true;
      document.head.appendChild(s);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
