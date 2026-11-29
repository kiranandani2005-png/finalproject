import sys

def patch():
    path = "smart-agriculture/js/community-farmer.js"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Add subtab CSS to injectStyles
    css_target = """.comm-hero-btn:hover {
        background: #f1f8e9;
        transform: translateY(-2px);
      }"""

    css_addition = """.comm-hero-btn:hover {
        background: #f1f8e9;
        transform: translateY(-2px);
      }
      .comm-hero-btn.ghost {
        background: rgba(255, 255, 255, 0.18) !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.45) !important;
      }
      .comm-hero-btn.ghost:hover {
        background: rgba(255, 255, 255, 0.28) !important;
        transform: translateY(-2px);
      }
      .comm-subtab-bar {
        display: flex;
        gap: 12px;
        background: #ffffff;
        padding: 8px;
        border-radius: 14px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.03);
      }
      .comm-subtab-btn {
        flex: 1;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        padding: 12px 18px;
        border-radius: 10px;
        border: 2px solid transparent;
        background: #f8fafc;
        color: #475569;
        font-family: inherit;
        font-size: 0.95rem;
        font-weight: 700;
        cursor: pointer;
        transition: all 0.2s ease;
      }
      .comm-subtab-btn:hover {
        background: #f1f5f9;
        color: #1e293b;
      }
      .comm-subtab-btn.active {
        background: #e8f5e9;
        color: #1b5e20;
        border-color: #2e7d32;
        box-shadow: 0 2px 8px rgba(27, 94, 32, 0.12);
      }
      .comm-tab-badge {
        font-size: 0.75rem;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 12px;
        background: rgba(0,0,0,0.06);
        color: inherit;
      }
      .comm-subtab-btn.active .comm-tab-badge {
        background: #1b5e20;
        color: #ffffff;
      }
      .comm-subpane {
        display: flex;
        flex-direction: column;
        gap: 20px;
      }"""

    # 2. Add unifiedCommunityForumPage and sub-tab logic
    old_community_page = """  /* -------------------------------------------------------------
   * RENDER FARMER HTML SKELETON
   * ------------------------------------------------------------- */
  window.communityFarmerPage = function (f) {
    injectStyles();
    return `
      <div class="comm-wrap" id="commMainWrap">
        <!-- Hero Banner -->
        <div class="comm-hero">
          <div>
            <h2><i class="fa-solid fa-users-line"></i> Community Farmer Advisory Desk</h2>
            <p>Connect directly with government Agriculture Officers and agricultural experts. Ask questions about crop diseases, pest outbreaks, fertilizer dosages, mandi rates, or government schemes and receive prompt verified advice.</p>
          </div>
          <div>
            <button type="button" class="comm-hero-btn" onclick="commOpenNewQuestionModal()">
              <i class="fa-solid fa-plus-circle"></i> Ask an Agriculture Officer
            </button>
          </div>
        </div>

        <!-- Quick Stats -->
        <div class="comm-stats-grid" id="commStatsGrid">
          <div class="comm-stat-card">
            <div class="comm-stat-icon" style="background:#e8f5e9;color:#2e7d32"><i class="fa-solid fa-comments"></i></div>
            <div>
              <div class="comm-stat-val" id="commStatTotal">0</div>
              <div class="comm-stat-lbl">My Inquiries</div>
            </div>
          </div>
          <div class="comm-stat-card">
            <div class="comm-stat-icon" style="background:#fee2e2;color:#991b1b"><i class="fa-solid fa-clock-rotate-left"></i></div>
            <div>
              <div class="comm-stat-val" id="commStatOpen">0</div>
              <div class="comm-stat-lbl">Active / Open</div>
            </div>
          </div>
          <div class="comm-stat-card">
            <div class="comm-stat-icon" style="background:#e0f2fe;color:#0369a1"><i class="fa-solid fa-reply"></i></div>
            <div>
              <div class="comm-stat-val" id="commStatAnswered">0</div>
              <div class="comm-stat-lbl">Officer Replies</div>
            </div>
          </div>
          <div class="comm-stat-card">
            <div class="comm-stat-icon" style="background:#f0fdf4;color:#16a34a"><i class="fa-solid fa-circle-check"></i></div>
            <div>
              <div class="comm-stat-val" id="commStatResolved">0</div>
              <div class="comm-stat-lbl">Resolved Solutions</div>
            </div>
          </div>
        </div>

        <!-- Toolbar & Filter Tabs -->
        <div class="comm-toolbar">
          <div class="comm-filter-tabs" id="commFilterTabs">
            <button type="button" class="comm-tab-btn active" data-status="all" onclick="commSetStatusFilter('all')"><i class="fa-solid fa-list-check"></i> All Inquiries</button>
            <button type="button" class="comm-tab-btn" data-status="open" onclick="commSetStatusFilter('open')"><i class="fa-solid fa-circle-dot"></i> Open</button>
            <button type="button" class="comm-tab-btn" data-status="answered" onclick="commSetStatusFilter('answered')"><i class="fa-solid fa-reply"></i> Answered</button>
            <button type="button" class="comm-tab-btn" data-status="resolved" onclick="commSetStatusFilter('resolved')"><i class="fa-solid fa-circle-check"></i> Resolved</button>
          </div>
          <div class="comm-search-wrap">
            <i class="fa-solid fa-magnifying-glass"></i>
            <input type="text" id="commSearchInput" placeholder="Search your queries or crops…" oninput="commOnSearchChange()">
          </div>
        </div>

        <!-- Split Workspace: Cards List + Thread Details -->
        <div class="comm-workspace">
          <!-- Left: List -->
          <div class="comm-list-col">
            <div class="comm-list-header">
              <span><i class="fa-solid fa-inbox"></i> Your Discussions</span>
              <span id="commListCount" style="font-size:0.78rem;color:#64748b;">0 items</span>
            </div>
            <div class="comm-conv-cards" id="commCardsList">
              <div style="text-align:center;padding:40px;color:#64748b;">
                <i class="fa-solid fa-spinner fa-spin" style="font-size:1.5rem;color:#1b5e20;"></i>
                <p style="margin-top:10px;font-size:0.88rem;">Loading your discussions…</p>
              </div>
            </div>
          </div>

          <!-- Right: Active Thread -->
          <div class="comm-detail-col" id="commDetailCol">
            <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%;text-align:center;padding:40px;color:#64748b;">
              <div style="width:64px;height:64px;border-radius:50%;background:#e8f5e9;display:flex;align-items:center;justify-content:center;color:#1b5e20;font-size:1.8rem;margin-bottom:14px;">
                <i class="fa-solid fa-comments"></i>
              </div>
              <h4 style="color:#0f172a;margin:0 0 8px 0;font-size:1.1rem;">Select a Discussion</h4>
              <p style="max-width:320px;font-size:0.86rem;margin:0;line-height:1.4;">Click any question from the left list to read replies from Agriculture Officers, or click "Ask an Agriculture Officer" to submit a new question.</p>
            </div>
          </div>
        </div>
      </div>

      <!-- New Question Modal Container -->
      <div id="commModalHost"></div>
      <!-- Image Lightbox Modal Container -->
      <div id="commLightboxHost"></div>
    `;
  };"""

    new_community_page = """  /* -------------------------------------------------------------
   * RENDER UNIFIED FARMER COMMUNITY & ADVISORY FORUM HTML
   * ------------------------------------------------------------- */
  window.unifiedCommunityForumPage = function (f) {
    injectStyles();
    return `
      <div class="comm-wrap" id="commUnifiedWrap">
        <!-- Unified Hero Banner -->
        <div class="comm-hero">
          <div>
            <div style="display:inline-flex;align-items:center;gap:6px;font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;background:rgba(255,255,255,0.18);padding:4px 10px;border-radius:20px;margin-bottom:8px;">
              <i class="fa-solid fa-users-line"></i> Authenticated Government &amp; Community Network
            </div>
            <h2><i class="fa-solid fa-users-line"></i> Farmer Community &amp; Advisory Forum</h2>
            <p>Direct communication desk connecting Farmers, Agriculture Officers and Community Discussions. Get verified guidance from Agriculture Officers, submit inquiries with field photos, and share experiences with fellow farmers.</p>
          </div>
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;z-index:1;">
            <button type="button" class="comm-hero-btn" onclick="commOpenNewQuestionModal()">
              <i class="fa-solid fa-plus-circle"></i> Ask an Agriculture Officer
            </button>
            <button type="button" class="comm-hero-btn ghost" onclick="if(typeof window.openForumComposer==='function') window.openForumComposer(null);">
              <i class="fa-solid fa-pen-to-square"></i> Create New Discussion
            </button>
          </div>
        </div>

        <!-- Unified Sub-tab Switcher Bar -->
        <div class="comm-subtab-bar" id="commSubTabBar">
          <button type="button" class="comm-subtab-btn active" id="commTabBtn_advisory" onclick="switchUnifiedCommTab('advisory')">
            <i class="fa-solid fa-user-tie"></i> Official Officer Advisory Desk
            <span class="comm-tab-badge" id="commTabBadge_advisory">0 Inquiries</span>
          </button>
          <button type="button" class="comm-subtab-btn" id="commTabBtn_forum" onclick="switchUnifiedCommTab('forum')">
            <i class="fa-solid fa-comments"></i> Agriculture Community Forum
            <span class="comm-tab-badge" id="commTabBadge_forum">0 Discussions</span>
          </button>
        </div>

        <!-- Pane 1: Official Officer Advisory Desk -->
        <div id="commPane_advisory" class="comm-subpane" style="display:block;">
          <!-- Quick Stats -->
          <div class="comm-stats-grid" id="commStatsGrid">
            <div class="comm-stat-card">
              <div class="comm-stat-icon" style="background:#e8f5e9;color:#2e7d32"><i class="fa-solid fa-comments"></i></div>
              <div>
                <div class="comm-stat-val" id="commStatTotal">0</div>
                <div class="comm-stat-lbl">My Inquiries</div>
              </div>
            </div>
            <div class="comm-stat-card">
              <div class="comm-stat-icon" style="background:#fee2e2;color:#991b1b"><i class="fa-solid fa-clock-rotate-left"></i></div>
              <div>
                <div class="comm-stat-val" id="commStatOpen">0</div>
                <div class="comm-stat-lbl">Active / Open</div>
              </div>
            </div>
            <div class="comm-stat-card">
              <div class="comm-stat-icon" style="background:#e0f2fe;color:#0369a1"><i class="fa-solid fa-reply"></i></div>
              <div>
                <div class="comm-stat-val" id="commStatAnswered">0</div>
                <div class="comm-stat-lbl">Officer Replies</div>
              </div>
            </div>
            <div class="comm-stat-card">
              <div class="comm-stat-icon" style="background:#f0fdf4;color:#16a34a"><i class="fa-solid fa-circle-check"></i></div>
              <div>
                <div class="comm-stat-val" id="commStatResolved">0</div>
                <div class="comm-stat-lbl">Resolved Solutions</div>
              </div>
            </div>
          </div>

          <!-- Toolbar & Filter Tabs -->
          <div class="comm-toolbar">
            <div class="comm-filter-tabs" id="commFilterTabs">
              <button type="button" class="comm-tab-btn active" data-status="all" onclick="commSetStatusFilter('all')"><i class="fa-solid fa-list-check"></i> All Inquiries</button>
              <button type="button" class="comm-tab-btn" data-status="open" onclick="commSetStatusFilter('open')"><i class="fa-solid fa-circle-dot"></i> Open</button>
              <button type="button" class="comm-tab-btn" data-status="answered" onclick="commSetStatusFilter('answered')"><i class="fa-solid fa-reply"></i> Answered</button>
              <button type="button" class="comm-tab-btn" data-status="resolved" onclick="commSetStatusFilter('resolved')"><i class="fa-solid fa-circle-check"></i> Resolved</button>
            </div>
            <div class="comm-search-wrap">
              <i class="fa-solid fa-magnifying-glass"></i>
              <input type="text" id="commSearchInput" placeholder="Search your queries or crops…" oninput="commOnSearchChange()">
            </div>
          </div>

          <!-- Split Workspace: Cards List + Thread Details -->
          <div class="comm-workspace">
            <!-- Left: List -->
            <div class="comm-list-col">
              <div class="comm-list-header">
                <span><i class="fa-solid fa-inbox"></i> Your Inquiries</span>
                <span id="commListCount" style="font-size:0.78rem;color:#64748b;">0 items</span>
              </div>
              <div class="comm-conv-cards" id="commCardsList">
                <div style="text-align:center;padding:40px;color:#64748b;">
                  <i class="fa-solid fa-spinner fa-spin" style="font-size:1.5rem;color:#1b5e20;"></i>
                  <p style="margin-top:10px;font-size:0.88rem;">Loading your inquiries…</p>
                </div>
              </div>
            </div>

            <!-- Right: Active Thread -->
            <div class="comm-detail-col" id="commDetailCol">
              <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%;text-align:center;padding:40px;color:#64748b;">
                <div style="width:64px;height:64px;border-radius:50%;background:#e8f5e9;display:flex;align-items:center;justify-content:center;color:#1b5e20;font-size:1.8rem;margin-bottom:14px;">
                  <i class="fa-solid fa-comments"></i>
                </div>
                <h4 style="color:#0f172a;margin:0 0 8px 0;font-size:1.1rem;">Select an Inquiry</h4>
                <p style="max-width:320px;font-size:0.86rem;margin:0;line-height:1.4;">Click any question from the left list to read replies from Agriculture Officers, or click "Ask an Agriculture Officer" to submit a new question.</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Pane 2: Agriculture Community Forum -->
        <div id="commPane_forum" class="comm-subpane" style="display:none;">
          ${typeof window.communityForumPage === 'function' ? window.communityForumPage(true) : '<div id="forumResults">Loading Community Forum...</div>'}
        </div>
      </div>

      <!-- New Question Modal Container -->
      <div id="commModalHost"></div>
      <!-- Image Lightbox Modal Container -->
      <div id="commLightboxHost"></div>
    `;
  };

  // Keep communityFarmerPage alias for zero-regression
  window.communityFarmerPage = window.unifiedCommunityForumPage;

  /* -------------------------------------------------------------
   * SUB-TAB SWITCHER & UNIFIED INITIALIZER
   * ------------------------------------------------------------- */
  window.switchUnifiedCommTab = function (tab) {
    const pAdv = document.getElementById('commPane_advisory');
    const pFor = document.getElementById('commPane_forum');
    const btnAdv = document.getElementById('commTabBtn_advisory');
    const btnFor = document.getElementById('commTabBtn_forum');

    if (tab === 'forum') {
      if (pAdv) pAdv.style.display = 'none';
      if (pFor) pFor.style.display = 'block';
      if (btnAdv) btnAdv.classList.remove('active');
      if (btnFor) btnFor.classList.add('active');
      if (typeof window.wireForum === 'function') window.wireForum();
      if (typeof window.loadForum === 'function') window.loadForum();
    } else {
      if (pAdv) pAdv.style.display = 'block';
      if (pFor) pFor.style.display = 'none';
      if (btnAdv) btnAdv.classList.add('active');
      if (btnFor) btnFor.classList.remove('active');
      commLoadConversations(true);
    }
  };

  window.maybeInitUnifiedCommunityForum = function (initialTab) {
    _cfRole = 'farmer';
    _cfIsStaff = false;
    commLoadConversations();
    commStartPolling();
    if (typeof window.wireForum === 'function') window.wireForum();
    if (initialTab) {
      window.switchUnifiedCommTab(initialTab);
    }
  };"""

    # 3. Update renderFarmerStats to update #commTabBadge_advisory
    old_stats = """    const countEl = document.getElementById('commListCount');
    if (countEl) countEl.textContent = `${total} inquiry${total === 1 ? '' : 'ies'}`;"""

    new_stats = """    const countEl = document.getElementById('commListCount');
    if (countEl) countEl.textContent = `${total} inquir${total === 1 ? 'y' : 'ies'}`;

    const badgeEl = document.getElementById('commTabBadge_advisory');
    if (badgeEl) badgeEl.textContent = `${total} Inquir${total === 1 ? 'y' : 'ies'}`;"""

    # Normalize
    c_norm = content.replace("\r\n", "\n")
    css_target_norm = css_target.replace("\r\n", "\n")
    css_addition_norm = css_addition.replace("\r\n", "\n")
    old_community_page_norm = old_community_page.replace("\r\n", "\n")
    new_community_page_norm = new_community_page.replace("\r\n", "\n")
    old_stats_norm = old_stats.replace("\r\n", "\n")
    new_stats_norm = new_stats.replace("\r\n", "\n")

    if css_target_norm in c_norm:
        c_norm = c_norm.replace(css_target_norm, css_addition_norm, 1)
        print("1. Added subtab CSS.")
    else:
        print("1. FAILED to find CSS target.")
        sys.exit(1)

    if old_community_page_norm in c_norm:
        c_norm = c_norm.replace(old_community_page_norm, new_community_page_norm, 1)
        print("2. Replaced communityFarmerPage with unified page.")
    else:
        print("2. FAILED to find old community page.")
        sys.exit(1)

    if old_stats_norm in c_norm:
        c_norm = c_norm.replace(old_stats_norm, new_stats_norm, 1)
        print("3. Updated stats badge.")
    else:
        print("3. FAILED to find old stats.")
        sys.exit(1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(c_norm)
    print("Done patching community-farmer.js")

if __name__ == "__main__":
    patch()
