/* ============================================================
   ADMIN DASHBOARD
   - Complete system-level access & visibility.
   - Shows exactly WHO (Officer/Admin) added or updated WHAT,
     and the exact date & time (audit log).
   - Manages users (approve / suspend / delete) and all records.
   - Credentials/password hashes are never displayed.
   ============================================================ */
const user = requireRole("admin");
if (user) {
  document.getElementById("userName").textContent = user.name;
  let currentRows = [];

  function toast(type, msg) {
    const t = document.getElementById("toast");
    t.className = "toast show " + type;
    t.innerHTML = '<i class="fa-solid ' + (type === "success" ? "fa-circle-check" : "fa-circle-exclamation") + '"></i> ' + msg;
    setTimeout(() => t.className = "toast", 3000);
  }
  function esc(s) { const d = document.createElement("div"); d.textContent = s == null ? "" : s; return d.innerHTML; }
  function fmt(ts) { return ts ? ts.replace("T", " ").slice(0, 19) : ""; }

  async function loadStats() {
    const { ok, data } = await api("/api/admin/stats");
    if (!ok) return;
    document.getElementById("statCards").innerHTML = [
      ["fa-users", data.users_total, "Total Users", "var(--admin)"],
      ["fa-tractor", data.farmers, "Farmers", "var(--farmer)"],
      ["fa-landmark", data.officers, "Officers", "#1e88e5"],
      ["fa-hourglass-half", data.pending_officers, "Pending Officers", "#f57f17"],
      ["fa-database", data.info_total, "Info Records", "#00897b"],
      ["fa-bullhorn", data.farmer_facing, "Farmer-Facing", "var(--farmer)"],
      ["fa-clipboard-list", data.audit_events, "Audit Events", "#6d4c41"]
    ].map(x => '<div class="stat-card"><i class="fa-solid ' + x[0] + '" style="color:' + x[3] + '"></i>' +
      '<div class="num">' + x[1] + '</div><div class="lbl">' + x[2] + '</div></div>').join("");
  }

  async function loadInfo() {
    const { ok, status, data } = await api("/api/admin/info");
    if (status === 401) { window.location.replace("admin-login"); return; }
    const rows = (ok && data.info) ? data.info : [];
    const tbody = document.getElementById("infoRows");
    if (!tbody) return;
    tbody.innerHTML = rows.length === 0
      ? '<tr><td colspan="9" style="text-align:center;color:var(--muted);padding:24px">No information records in the database yet.</td></tr>'
      : rows.map(r =>
        '<tr><td><strong>' + esc(r.title) + '</strong></td>' +
        '<td>' + esc(r.category) + '</td>' +
        '<td><span class="badge ' + r.audience + '">' + r.audience + '</span></td>' +
        '<td><span class="badge ' + (r.status === "published" ? "published" : "pending") + '">' + r.status + '</span></td>' +
        '<td>' + esc(r.created_by_name) + ' <span class="badge ' + r.created_by_role + '">' + r.created_by_role + '</span></td>' +
        '<td>' + esc(fmt(r.created_at)) + '</td>' +
        '<td>' + (r.updated_by_name ? esc(r.updated_by_name) + ' <span class="badge ' + r.updated_by_role + '">' + r.updated_by_role + '</span>' : '—') + '</td>' +
        '<td>' + (r.updated_at ? esc(fmt(r.updated_at)) : '—') + '</td>' +
        '<td><div class="action-btns">' +
        '<button class="mini-btn edit" onclick="startEdit(' + r.id + ')"><i class="fa-solid fa-pen"></i></button>' +
        '<button class="mini-btn del" onclick="removeInfo(' + r.id + ')"><i class="fa-solid fa-trash"></i></button>' +
        '</div></td></tr>').join("");

  async function loadUsers() {
    const { ok, data } = await api("/api/admin/users");
    if (!ok) return;
    const rows = data.users || [];
    document.getElementById("userRows").innerHTML = rows.map(u =>
      '<tr><td>' + u.id + '</td>' +
      '<td><span class="badge ' + u.role + '">' + u.role + '</span></td>' +
      '<td><strong>' + esc(u.name) + '</strong></td>' +
      '<td>' + esc(u.email) + '</td>' +
      '<td>' + esc(u.phone || '—') + '</td>' +
      '<td><span class="badge ' + (u.approved ? "ok" : "pending") + '">' + (u.approved ? "Active" : "Pending") + '</span></td>' +
      '<td>' + esc(fmt(u.created_at)) + '</td>' +
      '<td><div class="action-btns">' +
      (u.role !== "admin"
        ? '<button class="mini-btn ok" onclick="toggleUser(' + u.id + ',' + (u.approved ? 0 : 1) + ')">' + (u.approved ? '<i class="fa-solid fa-pause"></i> Suspend' : '<i class="fa-solid fa-check"></i> Approve') + '</button>' +
          '<button class="mini-btn del" onclick="deleteUser(' + u.id + ')"><i class="fa-solid fa-trash"></i></button>'
        : '<span style="color:var(--muted);font-size:.75rem">Protected</span>') +
      '</div></td></tr>').join("");
  }

  async function loadAudit() {
    const { ok, data } = await api("/api/admin/audit");
    if (!ok) return;
    const rows = data.audit || [];
    document.getElementById("auditRows").innerHTML = rows.length === 0
      ? '<tr><td colspan="6" style="text-align:center;color:var(--muted);padding:24px">No changes recorded yet.</td></tr>'
      : rows.map(a =>
        '<tr><td style="white-space:nowrap">' + esc(fmt(a.timestamp)) + '</td>' +
        '<td><strong>' + esc(a.user_name) + '</strong></td>' +
        '<td><span class="badge ' + a.user_role + '">' + a.user_role + '</span></td>' +
        '<td>' + esc(a.action) + '</td>' +
        '<td>' + esc(a.entity) + (a.entity_id ? ' #' + a.entity_id : '') + '</td>' +
        '<td>' + esc(a.details || '') + '</td></tr>').join("");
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
      const { ok, data } = await api(id ? "/api/admin/info/" + id : "/api/admin/info", {
        method: id ? "PUT" : "POST", body: JSON.stringify(payload)
      });
      if (ok) { toast("success", data.message); resetForm(); loadInfo(); loadStats(); loadAudit(); }
      else toast("error", data.error || "Failed to save.");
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
    const { ok, data } = await api("/api/admin/info/" + id, { method: "DELETE" });
    if (ok) { toast("success", data.message); loadInfo(); loadStats(); loadAudit(); }
    else toast("error", data.error || "Delete failed.");
  };

  window.toggleUser = async function (id, approved) {
    const { ok, data } = await api("/api/admin/users/" + id + "/approval", { method: "POST", body: JSON.stringify({ approved: !!approved }) });
    if (ok) { toast("success", data.message); loadUsers(); loadStats(); loadAudit(); }
    else toast("error", data.error || "Action failed.");
  };

  window.deleteUser = async function (id) {
    if (!confirm("Delete this user permanently?")) return;
    const { ok, data } = await api("/api/admin/users/" + id, { method: "DELETE" });
    if (ok) { toast("success", data.message); loadUsers(); loadStats(); loadAudit(); }
    else toast("error", data.error || "Delete failed.");
  };

  function resetForm() {
    document.getElementById("editId").value = "";
    form.reset();
    document.querySelector('input[name="audience"][value="farmer"]').checked = true;
    document.getElementById("formTitle").textContent = "Add Agricultural Information (Admin)";
    document.getElementById("cancelEdit").style.display = "none";
  }
  document.getElementById("cancelEdit").addEventListener("click", resetForm);

  /* ---- Admin-only: create Officer/Admin account + auto welcome email ---- */
  document.getElementById("createAccountForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = document.getElementById("accName").value.trim();
    const role = document.getElementById("accRole").value;
    const email = document.getElementById("accEmail").value.trim();
    const phone = document.getElementById("accPhone").value.trim();
    const password = document.getElementById("accPassword").value.trim();
    if (name.length < 3 || !isEmail(email) || password && password.length < 6) {
      toast("error", "Please check the fields (name min 3 chars, valid Gmail, password min 6)."); return;
    }
    const { ok, data } = await api("/api/admin/accounts", {
      method: "POST",
      body: JSON.stringify({ role, name, email, phone, password })
    });
    if (ok) {
      toast("success", data.message + " " + data.email_detail);
      e.target.reset();
      loadUsers(); loadStats(); loadAudit();
    } else {
      toast("error", data.error || "Account creation failed.");
    }
  });

  loadStats(); loadInfo(); loadUsers(); loadAudit();
  setInterval(() => { loadInfo(); loadUsers(); loadAudit(); loadStats(); }, 15000);

  async function logout() {
    try { await api("/api/logout", { method: "POST" }); } catch (e) {}
    clearSession();
    window.location.replace("admin-login");
  }
  window.logout = logout;
}

/* ---------- Quick Access Dynamic Feature View Handler ---------- */
const DASH_FEATURES_DEF = [
  { id: "community_forum", name: "Community & Advisory Forum", icon: "fa-users-line", color: "#1b5e20", desc: "Oversee farmer inquiries, reply as Administrator, manage threads and discussions", blurb: "Unified officer advisory desk & interactive agricultural community discussions." },
  { id: "community_farmer", name: "Community & Advisory Forum", icon: "fa-users-line", color: "#1b5e20", desc: "Oversee farmer inquiries, reply as Administrator, manage threads and discussions", blurb: "Unified officer advisory desk & interactive agricultural community discussions." },
  { id: "marketplace", name: "Agri Store", icon: "fa-store", color: "#2e7d32", desc: "Buy & sell produce directly, no middlemen", blurb: "List your crops, browse buyer listings and trade directly with fair prices." },
  { id: "cropmatch", name: "Crop Advisor", icon: "fa-wand-magic-sparkles", color: "#6a1b9a", desc: "Best crop suggestions for your field", blurb: "Smart recommendations of suitable crops based on advisories published by agriculture experts." },
  { id: "fertilizer", name: "Fertilizer Guide", icon: "fa-flask-vial", color: "#00838f", desc: "Right fertilizer, right quantity, right time", blurb: "Official fertilizer dosage and nutrient management guidance from the department." },
  { id: "disease", name: "Disease Detector", icon: "fa-camera", color: "#c62828", desc: "Identify crop diseases from photos", type: "disease" },
  { id: "mandi", name: "APMC / Mandi Rates", icon: "fa-chart-line", color: "#e65100", desc: "Live market prices for your produce", type: "mandi" },
  { id: "schemes", name: "Government Schemes", icon: "fa-landmark", color: "#1565c0", desc: "Subsidies & schemes for farmers", type: "schemes" },
  { id: "weather", name: "Weather", icon: "fa-cloud-sun-rain", color: "#0277bd", desc: "Forecasts & farming weather alerts", blurb: "Weather forecasts and alerts important for sowing, irrigation and harvesting." },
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
  if (typeof window.renderStaffManagementModule === "function") {
    window.renderStaffManagementModule(id, "admin");
    return;
  }
  const f = DASH_FEATURES_DEF.find(x => x.id === id);
  if (!f) return;
  const box = document.getElementById("moduleView");
  if (!box) return;

  let bodyHtml = "";
  if (f.id === "schemes" && typeof window.schemesPage === "function") {
    bodyHtml = window.schemesPage(f);
  } else if (f.id === "community_farmer" && typeof window.staffCommunityFarmerPage === "function") {
    bodyHtml = window.staffCommunityFarmerPage("admin");
  } else if (f.id === "marketplace" && typeof window.staffMarketplacePage === "function") {
    bodyHtml = window.staffMarketplacePage();
  } else if (f.id === "forum" && typeof window.staffForumPage === "function") {
    bodyHtml = window.staffForumPage(true);
  } else if (f.id === "mandi" && typeof window.mandiPage === "function") {
    bodyHtml = window.mandiPage(f);
  } else if (f.id === "disease" && typeof window.diseasePage === "function") {
    bodyHtml = window.diseasePage(f);
  } else if (f.id === "advisory" && typeof window.adminAdvisoryPage === "function") {
    bodyHtml = window.adminAdvisoryPage(f);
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

  if (f.id === "schemes" && typeof window.maybeInitSchemes === "function") {
    window.maybeInitSchemes("schemes");
  } else if (f.id === "schemes" && typeof window.initSchemesModule === "function") {
    window.initSchemesModule();
  }
  if (f.id === "mandi" && typeof window.mandiInitPage === "function") {
    window.mandiInitPage();
  }
  if (f.id === "disease" && typeof window.dzInitPage === "function") {
    window.dzInitPage();
  }
  if (f.id === "advisory" && typeof window.adminAdvisoryInit === "function") {
    window.adminAdvisoryInit();
  }
  if (f.id === "community_farmer" && typeof window.initStaffCommunityFarmer === "function") {
    window.initStaffCommunityFarmer("admin");
  }
  if (f.id === "marketplace" && typeof window.initStaffMarketplace === "function") {
    window.initStaffMarketplace();
  }
  if (f.id === "forum" && typeof window.initAdminForum === "function") {
    window.initAdminForum();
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

  }
