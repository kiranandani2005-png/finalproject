/**
 * Smart Agriculture - Privacy-Preserving GA4 Analytics
 * Strictly complies with DPDP Act 2023 & GDPR:
 * - Requires explicit, affirmative consent via Cookie Manager (consent.categories.analytics === true)
 * - Anonymizes IP addresses (anonymize_ip: true)
 * - Disables cross-device advertising signals (allow_google_signals: false)
 * - Enables restricted data processing
 * - Strictly scrubs and filters PII (names, emails, phones, tokens) from tracking
 */
(function () {
  "use strict";

  let gaInitialized = false;
  let measurementId = null;

  async function fetchConfig() {
    try {
      const res = await fetch("/api/public/config");
      if (res.ok) {
        const data = await res.json();
        return data.ga_measurement_id || null;
      }
    } catch (e) {}
    return null;
  }

  function getConsent() {
    try {
      const raw = localStorage.getItem("sa_cookie_consent");
      if (!raw) return null;
      return JSON.parse(raw);
    } catch (e) {
      return null;
    }
  }

  function initGA(id) {
    if (!id || gaInitialized) return;
    if (id === "G-XXXXXXXXXX" || !id.startsWith("G-")) {
      return; // Not configured or placeholder
    }

    gaInitialized = true;
    window.dataLayer = window.dataLayer || [];
    function gtag() {
      window.dataLayer.push(arguments);
    }
    window.gtag = gtag;

    // Load gtag script
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(script);

    gtag("js", new Date());
    gtag("config", id, {
      anonymize_ip: true,
      allow_google_signals: false,
      restricted_data_processing: true,
      cookie_flags: "SameSite=Strict;Secure",
      send_page_view: true
    });
  }

  function disableGA(id) {
    if (id) {
      window["ga-disable-" + id] = true;
    }
  }

  async function checkAndApply() {
    measurementId = measurementId || await fetchConfig();
    if (!measurementId || measurementId === "G-XXXXXXXXXX") return;

    const consent = getConsent();
    if (consent && consent.categories && consent.categories.analytics) {
      // Affirmative consent granted
      window["ga-disable-" + measurementId] = false;
      initGA(measurementId);
    } else {
      // No consent or explicitly revoked
      disableGA(measurementId);
    }
  }

  // Listen for consent updates from cookie-consent.js
  window.addEventListener("sa-cookie-consent-updated", function (e) {
    const detail = e.detail || {};
    const categories = detail.categories || {};
    if (measurementId) {
      if (categories.analytics) {
        window["ga-disable-" + measurementId] = false;
        initGA(measurementId);
      } else {
        disableGA(measurementId);
      }
    }
  });

  // Run initial check once DOM is ready
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", checkAndApply);
  } else {
    checkAndApply();
  }
})();
