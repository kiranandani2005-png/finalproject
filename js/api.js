/* ============================================
   SMART AGRICULTURE - API Client
   All frontend <-> backend communication.
   Token stored per-role so three roles never mix.
   ============================================ */
const API_BASE = (function() {
  if (typeof window !== "undefined" && window.location && window.location.origin) {
    if (window.location.protocol === "file:") return "http://127.0.0.1:5000";
    if (window.location.port === "5000") return window.location.origin;
    if (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") {
      return "http://127.0.0.1:5000";
    }
    return window.location.origin;
  }
  return "http://127.0.0.1:5000";
})();

function saveSession(token, user) {
  sessionStorage.setItem("sa_token", token);
  sessionStorage.setItem("sa_user", JSON.stringify(user));
  localStorage.setItem("sa_token_" + user.role, token);
  localStorage.setItem("sa_user_" + user.role, JSON.stringify(user));
}
function getToken() {
  let token = sessionStorage.getItem("sa_token");
  if (!token) {
    for (const r of ["farmer", "officer", "admin"]) {
      const lt = localStorage.getItem("sa_token_" + r);
      if (lt) {
        token = lt;
        sessionStorage.setItem("sa_token", lt);
        const lu = localStorage.getItem("sa_user_" + r);
        if (lu) sessionStorage.setItem("sa_user", lu);
        break;
      }
    }
  }
  return token;
}

function getSessionUser() {
  try {
    let u = JSON.parse(sessionStorage.getItem("sa_user") || "null");
    if (!u) {
      for (const r of ["farmer", "officer", "admin"]) {
        const lu = localStorage.getItem("sa_user_" + r);
        if (lu) {
          u = JSON.parse(lu);
          break;
        }
      }
    }
    return u;
  } catch (e) { return null; }
}

function clearSession() {
  const u = getSessionUser();
  sessionStorage.removeItem("sa_token");
  sessionStorage.removeItem("sa_user");
  if (u) { localStorage.removeItem("sa_token_" + u.role); localStorage.removeItem("sa_user_" + u.role); }
  ["farmer", "officer", "admin"].forEach((r) => {
    localStorage.removeItem("sa_token_" + r);
    localStorage.removeItem("sa_user_" + r);
  });
}

async function api(path, options = {}, retries = 1) {
  const isFormData = (typeof FormData !== "undefined") && (options.body instanceof FormData);
  const headers = {};
  if (!isFormData) {
    headers["Content-Type"] = "application/json";
  }
  if (options.headers) {
    Object.assign(headers, options.headers);
    if (isFormData) {
      delete headers["Content-Type"];
      delete headers["content-type"];
    }
  }
  const token = getToken();
  if (token && !headers["Authorization"]) headers["Authorization"] = "Bearer " + token;
  const targetUrl = (path.startsWith("http://") || path.startsWith("https://")) ? path : (API_BASE + path);
  try {
    const res = await fetch(targetUrl, { ...options, headers });
    let data = {};
    try {
      data = await res.json();
    } catch (e) {
      if (!res.ok) {
        data = { error: `Server returned HTTP ${res.status} (${res.statusText || 'Error'}).` };
      }
    }
    if (res.status === 401) { clearSession(); }
    return { ok: res.ok, status: res.status, data };
  } catch (netErr) {
    if (retries > 0) {
      await new Promise((r) => setTimeout(r, 350));
      return api(path, options, retries - 1);
    }
    console.error("Network / API Error:", netErr);
    return {
      ok: false,
      status: 0,
      data: { error: "Network connection error. Please ensure the backend server is running." }
    };
  }
}

function requireRole(role) {
  const user = getSessionUser();
  const token = getToken();
  if (!user || !token) {
    if (role === "admin") window.location.replace("admin-login");
    else if (role === "officer") window.location.replace("officer-login");
    else window.location.replace("farmer-login");
    return null;
  }
  if (user.role !== role) {
    // Cross-role dashboard access strictly blocked: redirect user to their own dashboard
    if (user.role === "admin") window.location.replace("dashboard-admin.html");
    else if (user.role === "officer") window.location.replace("dashboard-officer.html");
    else if (user.role === "farmer") window.location.replace("dashboard-farmer.html");
    else window.location.replace("farmer-login");
    return null;
  }
  return user;
}

function dashboardFor(role) { return "dashboard-" + role + ".html"; }


// =========================================================================
// UNIVERSAL WHATSAPP INTERCEPTOR & CLICK HANDLER (+91 93804 48143)
// Guarantees farmer connects directly to 9380448143 without stale cache
// =========================================================================
(function() {
  if (typeof window === "undefined" || typeof document === "undefined") return;
  const OFFICIAL_WA_URL = "https://wa.me/919380448143?text=" + encodeURIComponent("Hello Smart Agriculture Support, I need assistance.");

  function enforceWhatsAppLinks() {
    const anchors = document.querySelectorAll('a[href*="wa.me"], a.whatsapp-float, .whatsapp-float');
    anchors.forEach(a => {
      a.href = OFFICIAL_WA_URL;
      a.setAttribute('target', '_blank');
      a.setAttribute('rel', 'noopener noreferrer');
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", enforceWhatsAppLinks);
  } else {
    enforceWhatsAppLinks();
  }

  // Intercept any click in capture phase
  document.addEventListener('click', function(e) {
    const wa = e.target && e.target.closest && e.target.closest('a[href*="wa.me"], a.whatsapp-float, .whatsapp-float, [class*="whatsapp"]');
    if (wa) {
      e.preventDefault();
      e.stopPropagation();
      window.open(OFFICIAL_WA_URL, "_blank", "noopener,noreferrer");
      return false;
    }
  }, true);
})();
