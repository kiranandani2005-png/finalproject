import sys

def patch():
    path = "smart-agriculture/js/dashboard-farmer.js"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Update FEATURES array
    old_features = """  { id: "forum", group: "info", name: "Community Forum", icon: "fa-comments", color: "#558b2f",
    desc: "Authenticated farmer discussion and official guidance", type: "forum",
    blurb: "Stored community discussions with clear Officer/Admin response labels and moderation." },
  { id: "community_farmer", group: "services", name: "Community Farmer", icon: "fa-users-line", color: "#1b5e20",
    desc: "Direct communication desk connecting Farmers, Agriculture Officers and Admins", type: "community_farmer",
    blurb: "Submit agricultural queries, track resolution with officers, share field photos, and get verified guidance." }"""

    new_features = """  { id: "community_forum", group: "services", name: "Community & Advisory Forum", icon: "fa-users-line", color: "#1b5e20",
    desc: "Unified officer advisory desk & interactive agricultural community discussions", type: "community_forum",
    blurb: "Connect directly with government Agriculture Officers for verified crop guidance, and discuss field experiences with fellow farmers." }"""

    # 2. Update buildPages
    old_build_pages = """      : f.type === "forum" ? (typeof window.communityForumPage === "function" ? window.communityForumPage(f) : modulePage(f))
      : f.type === "community_farmer" ? (typeof window.communityFarmerPage === "function" ? window.communityFarmerPage(f) : '<div id="page-community-farmer-host" style="text-align:center;padding:48px;"><i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#1b5e20;"></i><p style="margin-top:12px;color:#556c5c;">Loading Community Farmer Desk…</p></div>')
      : modulePage(f);
    html += '<section class="fd-page" id="page-' + f.id + '">' + body + "</section>";
  });
  html += '<section class="fd-page" id="page-trade">' + (typeof window.mandiRenderTradePageHtml === "function" ? window.mandiRenderTradePageHtml() : '<div id="mandiTradeHost"><div class="fd-skel stat"></div><div class="fd-skel card"></div></div>') + '</section>';"""

    new_build_pages = """      : f.type === "community_forum" ? (typeof window.unifiedCommunityForumPage === "function" ? window.unifiedCommunityForumPage(f) : (typeof window.communityFarmerPage === "function" ? window.communityFarmerPage(f) : modulePage(f)))
      : f.type === "forum" ? (typeof window.unifiedCommunityForumPage === "function" ? window.unifiedCommunityForumPage(f) : (typeof window.communityForumPage === "function" ? window.communityForumPage(f) : modulePage(f)))
      : f.type === "community_farmer" ? (typeof window.unifiedCommunityForumPage === "function" ? window.unifiedCommunityForumPage(f) : (typeof window.communityFarmerPage === "function" ? window.communityFarmerPage(f) : modulePage(f)))
      : modulePage(f);
    html += '<section class="fd-page" id="page-' + f.id + '">' + body + "</section>";
  });
  html += '<section class="fd-page" id="page-community_farmer" style="display:none"></section>';
  html += '<section class="fd-page" id="page-forum" style="display:none"></section>';
  html += '<section class="fd-page" id="page-trade">' + (typeof window.mandiRenderTradePageHtml === "function" ? window.mandiRenderTradePageHtml() : '<div id="mandiTradeHost"><div class="fd-skel stat"></div><div class="fd-skel card"></div></div>') + '</section>';"""

    # 3. Update route
    old_route = """function route() {
  const hash = location.hash || "#home";
  const rawId = hash.replace("#", "");
  const id = rawId.split("?")[0];
  const valid = FEATURES.map(f => f.id).concat(["trade"]);
  const page = valid.includes(id) ? id : "home";
  document.querySelectorAll(".fd-page").forEach(s => s.classList.toggle("active", s.id === "page-" + page));
  const navTarget = page === "trade" ? "mandi" : page;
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
  if (typeof window.maybeInitCommunityForum === "function") window.maybeInitCommunityForum(page);
  if (typeof window.maybeInitCommunityFarmer === "function") window.maybeInitCommunityFarmer(page);
}"""

    new_route = """function route() {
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
}"""

    # Normalize
    c_norm = content.replace("\r\n", "\n")
    old_features_norm = old_features.replace("\r\n", "\n")
    new_features_norm = new_features.replace("\r\n", "\n")
    old_build_pages_norm = old_build_pages.replace("\r\n", "\n")
    new_build_pages_norm = new_build_pages.replace("\r\n", "\n")
    old_route_norm = old_route.replace("\r\n", "\n")
    new_route_norm = new_route.replace("\r\n", "\n")

    if old_features_norm in c_norm:
        c_norm = c_norm.replace(old_features_norm, new_features_norm, 1)
        print("1. Replaced FEATURES entries.")
    else:
        print("1. FAILED to find old FEATURES.")
        sys.exit(1)

    if old_build_pages_norm in c_norm:
        c_norm = c_norm.replace(old_build_pages_norm, new_build_pages_norm, 1)
        print("2. Replaced buildPages entries.")
    else:
        print("2. FAILED to find old buildPages.")
        sys.exit(1)

    if old_route_norm in c_norm:
        c_norm = c_norm.replace(old_route_norm, new_route_norm, 1)
        print("3. Replaced route entries.")
    else:
        print("3. FAILED to find old route.")
        sys.exit(1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(c_norm)
    print("Done patching dashboard-farmer.js")

if __name__ == "__main__":
    patch()
