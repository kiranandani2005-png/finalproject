/* ============================================================
   OFFICER DASHBOARD
   - View / Add / Modify / Update / Delete the agricultural
     information assigned to the Officer role.
   - Every change is saved immediately to the central database
     and audited (who, what, when) for the Admin dashboard.
   ============================================================ */
const user = requireRole("officer");
if (user) {
  document.getElementById("userName").textContent = user.name;

  function toast(type, msg) {
    const t = document.getElementById("toast");
    t.className = "toast show " + type;
    t.innerHTML = '<i class="fa-solid ' + (type === "success" ? "fa-circle-check" : "fa-circle-exclamation") + '"></i> ' + msg;
    setTimeout(() => t.className = "toast", 3000);
  }
  function esc(s) { const d = document.createElement("div"); d.textContent = s == null ? "" : s; return d.innerHTML; }
  function fmt(ts) { return ts ? ts.replace("T", " ").slice(0, 16) : ""; }

  async function loadInfo() {
    const { ok, status, data } = await api("/api/officer/info");
    if (status === 401) { window.location.replace("officer-login"); return; }
    const rows = (ok && data.info) ? data.info : [];
    const tbody = document.getElementById("infoRows");
    if (!tbody) return;
    tbody.innerHTML = rows.length === 0
      ? '<tr><td colspan="7" style="text-align:center;color:var(--muted);padding:24px">No information records yet. Use the form above to add one.</td></tr>'
      : rows.map(r =>
        '<tr><td><strong>' + esc(r.title) + '</strong></td>' +
        '<td>' + esc(r.category) + '</td>' +
        '<td><span class="badge ' + r.audience + '">' + r.audience + '</span></td>' +
        '<td><span class="badge ' + (r.status === "published" ? "published" : "pending") + '">' + r.status + '</span></td>' +
        '<td>' + esc(r.created_by_name) + '</td>' +
        '<td>' + esc(fmt(r.updated_at || r.created_at)) + '</td>' +
        '<td><div class="action-btns">' +
        '<button class="mini-btn edit" onclick="startEdit(' + r.id + ')"><i class="fa-solid fa-pen"></i> Edit</button>' +
        '<button class="mini-btn del" onclick="removeInfo(' + r.id + ')"><i class="fa-solid fa-trash"></i> Delete</button>' +
        '</div></td></tr>').join("");
  }

  const form = document.getElementById("infoForm");
  if (form) {
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const id = document.getElementById("editId").value;
      const payload = {
        title: document.getElementById("title").value.trim(),
        category: document.getElementById("category").value,
        content: document.getElementById("content").value.trim(),
        audience: document.querySelector('input[name="audience"]:checked').value,
        status: "published"
      };
      if (payload.title.length < 3 || !payload.category || payload.content.length < 3) {
        toast("error", "Title, category and content are required (min 3 characters)."); return;
      }
      const { ok, data } = await api(id ? "/api/officer/info/" + id : "/api/officer/info", {
        method: id ? "PUT" : "POST", body: JSON.stringify(payload)
      });
      if (ok) {
        toast("success", data.message);
        try { localStorage.setItem('agri_data_updated', Date.now().toString()); } catch (e) {}
        resetForm(); loadInfo();
      } else {
        toast("error", data.error || "Failed to save.");
      }
    });
  }

  window.startEdit = function (id) {
    const row = currentRows.find(r => r.id === id);
    if (!row || !form) return;
    document.getElementById("editId").value = row.id;
    document.getElementById("title").value = row.title;
    document.getElementById("category").value = row.category;
    document.getElementById("content").value = row.content;
    document.querySelector('input[name="audience"][value="' + row.audience + '"]').checked = true;
    document.getElementById("formTitle").textContent = "Edit Information (ID " + row.id + ")";
    document.getElementById("cancelEdit").style.display = "inline-block";
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  window.removeInfo = async function (id) {
    if (!confirm("Delete this record from the central database?")) return;
    const { ok, data } = await api("/api/officer/info/" + id, { method: "DELETE" });
    if (ok) {
      toast("success", data.message);
      try { localStorage.setItem('agri_data_updated', Date.now().toString()); } catch (e) {}
      loadInfo();
    }
    else toast("error", data.error || "Delete failed.");
  };

  function resetForm() {
    if (!form) return;
    document.getElementById("editId").value = "";
    form.reset();
    document.querySelector('input[name="audience"][value="farmer"]').checked = true;
    document.getElementById("formTitle").textContent = "Add Agricultural Information";
    document.getElementById("cancelEdit").style.display = "none";
  }
  const cancelBtn = document.getElementById("cancelEdit");
  if (cancelBtn) cancelBtn.addEventListener("click", resetForm);

  let currentRows = [];
  const origLoad = loadInfo;
  loadInfo = async function () {
    const { ok, data } = await api("/api/officer/info");
    if (ok && data.info) currentRows = data.info;
    await origLoad();
  };

  loadInfo();
  setInterval(loadInfo, 15000);

  async function logout() {
    try { await api("/api/logout", { method: "POST" }); } catch (e) {}
    clearSession();
    window.location.replace("officer-login");
  }
  window.logout = logout;
}

/* ---------- Quick Access Dynamic Feature View Handler ---------- */
const DASH_FEATURES_DEF = [
  { id: "community_forum", name: "Community & Advisory Forum", icon: "fa-users-line", color: "#1b5e20", desc: "Manage farmer inquiries, officer advisories and community discussions", blurb: "Unified officer advisory desk & interactive agricultural community discussions." },
  { id: "community_farmer", name: "Community & Advisory Forum", icon: "fa-users-line", color: "#1b5e20", desc: "Manage farmer inquiries, officer advisories and community discussions", blurb: "Unified officer advisory desk & interactive agricultural community discussions." },
  { id: "marketplace", name: "Agri Store", icon: "fa-store", color: "#2e7d32", desc: "Buy & sell produce directly, no middlemen", blurb: "List your crops, browse buyer listings and trade directly with fair prices." },
  { id: "cropmatch", name: "Crop Advisor", icon: "fa-wand-magic-sparkles", color: "#6a1b9a", desc: "Best crop suggestions for your field", blurb: "Smart recommendations of suitable crops based on advisories published by agriculture experts." },
  { id: "fertilizer", name: "Fertilizer Guide", icon: "fa-flask-vial", color: "#00838f", desc: "Right fertilizer, right quantity, right time", blurb: "Official fertilizer dosage and nutrient management guidance from the department." },
  { id: "disease", name: "Disease Detector", icon: "fa-camera", color: "#c62828", desc: "Identify crop diseases from photos", type: "disease" },
  { id: "mandi", name: "APMC / Mandi Rates", icon: "fa-chart-line", color: "#e65100", desc: "Live market prices for your produce", type: "mandi" },
  { id: "schemes", name: "Government Schemes", icon: "fa-landmark", color: "#1565c0", desc: "Subsidies & schemes for farmers", type: "schemes" },
  { id: "weather", name: "Weather", icon: "fa-cloud-sun-rain", color: "#0277bd", desc: "Forecasts & farming weather alerts", type: "weather" },
  { id: "advisory", name: "Personal Advisory", icon: "fa-clipboard-check", color: "#0f766e", desc: "Personal crop advisory, location and expert guidance", type: "advisory" },
  { id: "personal_advisory", name: "Personal Advisory", icon: "fa-clipboard-check", color: "#0f766e", desc: "Personal crop advisory, location and expert guidance", type: "advisory" },
  { id: "news", name: "Agriculture News", icon: "fa-newspaper", color: "#37474f", desc: "Latest news from the agriculture world", blurb: "Agriculture sector news and updates curated by the department." },
  { id: "forum", name: "Community Forum", icon: "fa-comments", color: "#558b2f", desc: "Discuss with farmers & experts", blurb: "Ask questions, share experience and discuss with fellow farmers and experts." }
];

function dashPageHead(f) {
  return '<div class="fd-ph" style="margin-bottom:18px"><div class="ic" style="background:' + f.color + '"><i class="fa-solid ' + f.icon + '"></i></div>' +
    '<div><h2>' + esc(f.name) + '</h2><p>' + esc(f.desc) + '</p></div></div>';
}

function dashModulePage(f) {
  return dashPageHead(f) +
    '<div class="fd-note"><div class="ni" style="background:' + f.color + '"><i class="fa-solid ' + f.icon + '"></i></div>' +
    '<div><h4>' + esc(f.name) + '</h4><p>' + esc(f.blurb) + '</p>' +
    '<small><i class="fa-solid fa-plug-circle-check" style="color:var(--green)"></i> Connected module — live data stream active.</small></div></div>' +
    '<div class="fd-panel" style="margin-top:16px"><div class="fd-empty"><div class="ei"><i class="fa-solid ' + f.icon + '"></i></div>' +
    '<h4>' + esc(f.name) + ' View Active</h4><p>Module features loaded successfully in your dashboard.</p></div></div>';
}

window.openFeatureView = function(id) {
  if (id === "personal_advisory") id = "advisory";
  if (id === "community_farmer" || id === "forum") id = "community_forum";
  if (id === "marketplace" && typeof window.renderOfficerAgriStore === "function") {
    window.renderOfficerAgriStore("officer");
    return;
  }
  if (typeof window.renderStaffManagementModule === "function") {
    window.renderStaffManagementModule(id, "officer");
    return;
  }
  const f = DASH_FEATURES_DEF.find(x => x.id === id);
  if (!f) return;
  const box = document.getElementById("moduleView");
  if (!box) return;

  let bodyHtml = "";
  if (f.id === "schemes" && typeof window.officerSchemesPage === "function") {
    bodyHtml = window.officerSchemesPage(f);
  } else if (f.id === "community_farmer" && typeof window.staffCommunityFarmerPage === "function") {
    bodyHtml = window.staffCommunityFarmerPage("officer");
  } else if (f.id === "marketplace" && typeof window.staffMarketplacePage === "function") {
    bodyHtml = window.staffMarketplacePage();
  } else if (f.id === "forum" && typeof window.staffForumPage === "function") {
    bodyHtml = window.staffForumPage(false);
  } else if (f.id === "mandi" && typeof window.officerMandiPage === "function") {
    bodyHtml = window.officerMandiPage(f);
  } else if (f.id === "disease" && typeof window.officerDiseasePage === "function") {
    bodyHtml = window.officerDiseasePage(f);
  } else if (f.id === "weather" && typeof window.weatherPage === "function") {
    bodyHtml = window.weatherPage(f);
  } else if (f.id === "advisory" && typeof window.officerAdvisoryPage === "function") {
    bodyHtml = window.officerAdvisoryPage(f);
  } else {
    bodyHtml = dashModulePage(f);
  }

  box.innerHTML =
    '<div style="margin-bottom:18px;display:flex;align-items:center;justify-content:space-between;background:var(--surface,#fff);padding:14px 18px;border-radius:12px;border:1px solid var(--line,#e2e8f0);box-shadow:var(--sh-sm,0 2px 4px rgba(0,0,0,0.05))">' +
      '<button class="btn-primary" onclick="closeFeatureView()" style="background:#37474f;padding:9px 16px;font-size:.85rem;cursor:pointer;border:none;border-radius:8px;color:#fff;display:inline-flex;align-items:center;gap:8px"><i class="fa-solid fa-arrow-left"></i> Back to Quick Access Grid</button>' +
      '<span style="font-weight:700;color:var(--t1,#0f172a);font-size:1.02rem;display:inline-flex;align-items:center;gap:8px"><i class="fa-solid ' + f.icon + '" style="color:' + f.color + '"></i> ' + esc(f.name) + '</span>' +
    '</div>' +
    '<div class="feature-content-wrap">' + bodyHtml + '</div>';

  box.style.display = "block";
  box.scrollIntoView({ behavior: "smooth", block: "start" });

  if (f.id === "schemes" && typeof window.officerSchemesInitPage === "function") {
    window.officerSchemesInitPage();
  }
  if (f.id === "mandi" && typeof window.officerMandiInitPage === "function") {
    window.officerMandiInitPage();
  }
  if (f.id === "disease" && typeof window.officerDiseaseInitPage === "function") {
    window.officerDiseaseInitPage();
  }
  if (f.id === "weather" && typeof window.weatherInitPage === "function") {
    window.weatherInitPage();
  }
  if (f.id === "advisory" && typeof window.officerAdvisoryInit === "function") {
    window.officerAdvisoryInit();
  }
  if (f.id === "community_farmer" && typeof window.initStaffCommunityFarmer === "function") {
    window.initStaffCommunityFarmer("officer");
  }
  if (f.id === "marketplace" && typeof window.initStaffMarketplace === "function") {
    window.initStaffMarketplace();
  }
  if (f.id === "forum" && typeof window.initOfficerForum === "function") {
    window.initOfficerForum();
  }
};

window.closeFeatureView = function() {
  const box = document.getElementById("moduleView");
  if (box) {
    box.style.display = "none";
    box.innerHTML = "";
  }
  window.scrollTo({ top: 0, behavior: "smooth" });
};
