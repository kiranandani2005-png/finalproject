import sys

def patch():
    path = "smart-agriculture/js/features-farmer.js"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Update communityForumPage
    old_func = '''  window.communityForumPage = function () {
    return (
      \'<div class="ag-hero">\' +
        \'<div class="ag-hero-main">\' +
          \'<span class="ag-eyebrow"><i class="fa-solid fa-comments"></i> Authenticated Community</span>\' +
          \'<h1>Agriculture Community Forum</h1>\' +
          \'<p>Ask cultivation questions, share field experiences, and receive verified Official Guidance from Agriculture Officers. Stored securely in database records.</p>\' +
          \'<div class="ag-hero-meta">\' +
            \'<span class="ag-live-pill"><i class="fa-solid fa-shield-halved"></i> Moderated &amp; Verified</span>\' +
            \'<span style="font-size:0.75rem;color:#c9e7cc;"><i class="fa-solid fa-user-check"></i> Farmer &amp; Officer Participation</span>\' +
          \'</div>\' +
        \'</div>\' +
        \'<div style="display:flex;flex-direction:column;align-items:flex-end;gap:12px;z-index:1;">\' +
          \'<button id="forumCreate" class="fd-btn primary" type="button" style="font-size:0.92rem;padding:12px 20px;white-space:nowrap;">\' +
            \'<i class="fa-solid fa-pen-to-square"></i> Create New Discussion\' +
          \'</button>\' +
          \'<div class="ag-hero-metric" style="min-width:130px;padding:12px 16px;">\' +
            \'<b id="forumTotal">—</b>\' +
            \'<span>Discussions</span>\' +
          \'</div>\' +
        \'</div>\' +
      \'</div>\' +

      \'<div class="ag-notice ag-amber">\' +
        \'<i class="fa-solid fa-shield-heart"></i>\' +
        \'<span>Official Guidance Notice: Comments from farmers represent individual experiences. Only responses from authenticated Agriculture Officers or Admins carry the verified "Official Guidance" seal. Report inappropriate or misleading content for review.</span>\' +
      \'</div>\' +

      \'<!-- Forum Dynamic Stats Bar -->\' +
      \'<div id="forumStats" class="ag-forum-stats"></div>\' +

      \'<!-- Search & Category Filters -->\' +
      \'<section class="ag-panel ag-filter-panel">\' +
        \'<label class="ag-search">\' +
          \'<i class="fa-solid fa-magnifying-glass"></i>\' +
          \'<input id="forumSearch" placeholder="Search discussion titles, questions or community advice..." autocomplete="off">\' +
        \'</label>\' +
        \'<div id="forumCategories" class="ag-chips-scrollable"></div>\' +
        \'<div class="ag-sort">\' +
          \'<span>Sort by:</span>\' +
          \'<button type="button" data-forum-sort="recent" class="active"><i class="fa-solid fa-clock"></i> Recent Discussions</button>\' +
          \'<button type="button" data-forum-sort="popular"><i class="fa-solid fa-fire"></i> Most Popular (Replies &amp; Views)</button>\' +
        \'</div>\' +
      \'</section>\' +

      \'<section class="ag-list-head">\' +
        \'<div>\' +
          \'<h2 id="forumHeading">Community Discussions</h2>\' +
          \'<p id="forumCount">Loading persistent discussions from database…</p>\' +
        \'</div>\' +
      \'</section>\' +

      \'<div id="forumResults" class="ag-forum-list">\' +
        emptyStateHtml("Loading Community Discussions", "Connecting to forum database...", "fa-spinner fa-spin") +
      \'</div>\'
    );
  };'''

    new_func = '''  window.communityForumPage = function (isEmbedded) {
    const hero = isEmbedded ? "" : (
      \'<div class="ag-hero">\' +
        \'<div class="ag-hero-main">\' +
          \'<span class="ag-eyebrow"><i class="fa-solid fa-comments"></i> Authenticated Community</span>\' +
          \'<h1>Agriculture Community Forum</h1>\' +
          \'<p>Ask cultivation questions, share field experiences, and receive verified Official Guidance from Agriculture Officers. Stored securely in database records.</p>\' +
          \'<div class="ag-hero-meta">\' +
            \'<span class="ag-live-pill"><i class="fa-solid fa-shield-halved"></i> Moderated &amp; Verified</span>\' +
            \'<span style="font-size:0.75rem;color:#c9e7cc;"><i class="fa-solid fa-user-check"></i> Farmer &amp; Officer Participation</span>\' +
          \'</div>\' +
        \'</div>\' +
        \'<div style="display:flex;flex-direction:column;align-items:flex-end;gap:12px;z-index:1;">\' +
          \'<button id="forumCreate" class="fd-btn primary" type="button" style="font-size:0.92rem;padding:12px 20px;white-space:nowrap;">\' +
            \'<i class="fa-solid fa-pen-to-square"></i> Create New Discussion\' +
          \'</button>\' +
          \'<div class="ag-hero-metric" style="min-width:130px;padding:12px 16px;">\' +
            \'<b id="forumTotal">—</b>\' +
            \'<span>Discussions</span>\' +
          \'</div>\' +
        \'</div>\' +
      \'</div>\'
    );
    return (
      hero +
      \'<div class="ag-notice ag-amber">\' +
        \'<i class="fa-solid fa-shield-heart"></i>\' +
        \'<span>Official Guidance Notice: Comments from farmers represent individual experiences. Only responses from authenticated Agriculture Officers or Admins carry the verified "Official Guidance" seal. Report inappropriate or misleading content for review.</span>\' +
      \'</div>\' +

      \'<!-- Forum Dynamic Stats Bar -->\' +
      \'<div id="forumStats" class="ag-forum-stats"></div>\' +

      \'<!-- Search & Category Filters -->\' +
      \'<section class="ag-panel ag-filter-panel">\' +
        \'<label class="ag-search">\' +
          \'<i class="fa-solid fa-magnifying-glass"></i>\' +
          \'<input id="forumSearch" placeholder="Search discussion titles, questions or community advice..." autocomplete="off">\' +
        \'</label>\' +
        \'<div id="forumCategories" class="ag-chips-scrollable"></div>\' +
        \'<div class="ag-sort">\' +
          \'<span>Sort by:</span>\' +
          \'<button type="button" data-forum-sort="recent" class="active"><i class="fa-solid fa-clock"></i> Recent Discussions</button>\' +
          \'<button type="button" data-forum-sort="popular"><i class="fa-solid fa-fire"></i> Most Popular (Replies &amp; Views)</button>\' +
        \'</div>\' +
      \'</section>\' +

      \'<section class="ag-list-head" style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;">\' +
        \'<div>\' +
          \'<h2 id="forumHeading">Community Discussions</h2>\' +
          \'<p id="forumCount">Loading persistent discussions from database…</p>\' +
        \'</div>\' +
        (isEmbedded ? \'<button id="forumCreateEmbedded" class="fd-btn primary" type="button" onclick="if(typeof window.openForumComposer===\\\'function\\\') window.openForumComposer(null);" style="font-size:0.88rem;padding:10px 18px;white-space:nowrap;"><i class="fa-solid fa-pen-to-square"></i> Create New Discussion</button>\' : \'\') +
      \'</section>\' +

      \'<div id="forumResults" class="ag-forum-list">\' +
        emptyStateHtml("Loading Community Discussions", "Connecting to forum database...", "fa-spinner fa-spin") +
      \'</div>\'
    );
  };'''

    # Normalize newlines
    c_norm = content.replace("\r\n", "\n")
    old_norm = old_func.replace("\r\n", "\n")
    new_norm = new_func.replace("\r\n", "\n")

    if old_norm in c_norm:
        c_norm = c_norm.replace(old_norm, new_norm)
        print("1. Replaced communityForumPage successfully.")
    else:
        print("1. FAILED to find old communityForumPage.")
        sys.exit(1)

    # 2. Update loadForum to update #commTabBadge_forum
    old_load = '''    const totalEl = document.getElementById("forumTotal");
    const countEl = document.getElementById("forumCount");
    const headingEl = document.getElementById("forumHeading");
    if (totalEl) totalEl.textContent = data.total;'''

    new_load = '''    const totalEl = document.getElementById("forumTotal");
    const countEl = document.getElementById("forumCount");
    const headingEl = document.getElementById("forumHeading");
    if (totalEl) totalEl.textContent = data.total;
    const forumBadge = document.getElementById("commTabBadge_forum");
    if (forumBadge) forumBadge.textContent = `${data.total || 0} Discussion${data.total === 1 ? "" : "s"}`;'''

    old_load_norm = old_load.replace("\r\n", "\n")
    new_load_norm = new_load.replace("\r\n", "\n")

    if old_load_norm in c_norm:
        c_norm = c_norm.replace(old_load_norm, new_load_norm)
        print("2. Replaced loadForum badge successfully.")
    else:
        print("2. FAILED to find loadForum.")
        sys.exit(1)

    # 3. Export wireForum & loadForum and update maybeInitCommunityForum
    old_exports = '''  window.maybeInitCommunityForum = (page) => {
    if (page === "forum") wireForum();
  };'''

    new_exports = '''  window.loadForum = loadForum;
  window.wireForum = wireForum;
  window.maybeInitCommunityForum = (page) => {
    if (page === "forum" || page === "community_forum") wireForum();
  };'''

    old_exports_norm = old_exports.replace("\r\n", "\n")
    new_exports_norm = new_exports.replace("\r\n", "\n")

    if old_exports_norm in c_norm:
        c_norm = c_norm.replace(old_exports_norm, new_exports_norm)
        print("3. Exported wireForum, loadForum, and updated maybeInitCommunityForum successfully.")
    else:
        print("3. FAILED to find maybeInitCommunityForum.")
        sys.exit(1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(c_norm)
    print("Done patching features-farmer.js")

if __name__ == "__main__":
    patch()
