/**
 * SMART AGRICULTURE - COMMUNITY FARMER MODULE
 * ============================================
 * Direct, role-enforced agricultural communication and advisory desk connecting
 * Farmers, Agriculture Officers, and System Administrators.
 * 
 * Works identically across:
 * - Farmer Dashboard (dedicated sidebar module)
 * - Officer Dashboard (Quick Access feature view)
 * - Admin Dashboard (Quick Access feature view)
 */

(function () {
  'use strict';

  let _cfRole = 'farmer';
  let _cfConversations = [];
  let _cfActiveConvId = null;
  let _cfPollTimer = null;
  let _cfIsStaff = false;

  const CATEGORIES = [
    'Crop Health & Pest Issues',
    'Fertilizer & Soil Management',
    'Weather Impact & Risk',
    'Government Schemes & Subsidies',
    'Mandi & Pricing Advice',
    'Irrigation & Water Planning',
    'Seed & Variety Selection',
    'General Farming Practice'
  ];

  function esc(s) {
    if (s == null) return '';
    const d = document.createElement('div');
    d.textContent = s;
    return d.innerHTML;
  }

  function fmt(ts) {
    if (!ts) return '—';
    try {
      const d = new Date(ts.replace(' ', 'T'));
      if (isNaN(d.getTime())) return ts.slice(0, 16);
      return d.toLocaleDateString('en-IN', {
        day: 'numeric',
        month: 'short',
        hour: '2-digit',
        minute: '2-digit'
      });
    } catch (e) {
      return ts.slice(0, 16);
    }
  }

  function statusBadge(status) {
    const s = (status || 'open').toLowerCase();
    const map = {
      open: { label: 'Open Question', bg: '#fee2e2', color: '#991b1b', icon: 'fa-circle-dot' },
      in_progress: { label: 'In Progress', bg: '#fef3c7', color: '#92400e', icon: 'fa-spinner fa-spin' },
      answered: { label: 'Officer Answered', bg: '#e0f2fe', color: '#075985', icon: 'fa-reply' },
      waiting_for_farmer: { label: 'Waiting for Farmer', bg: '#f3e8ff', color: '#6b21a8', icon: 'fa-clock' },
      resolved: { label: 'Resolved', bg: '#dcfce7', color: '#166534', icon: 'fa-circle-check' },
      closed: { label: 'Closed', bg: '#f1f5f9', color: '#475569', icon: 'fa-lock' }
    };
    const b = map[s] || map.open;
    return `<span class="comm-status-pill" style="background:${b.bg};color:${b.color};border:1px solid ${b.color}33;">
      <i class="fa-solid ${b.icon}"></i> ${b.label}
    </span>`;
  }

  function roleBadge(role) {
    const r = (role || 'farmer').toLowerCase();
    if (r === 'admin') {
      return '<span class="comm-role-badge admin"><i class="fa-solid fa-shield-halved"></i> Administrator</span>';
    } else if (r === 'officer') {
      return '<span class="comm-role-badge officer"><i class="fa-solid fa-user-tie"></i> Agriculture Officer</span>';
    }
    return '<span class="comm-role-badge farmer"><i class="fa-solid fa-wheat-awn"></i> Farmer</span>';
  }

  /* -------------------------------------------------------------
   * CSS INJECTION (Idempotent)
   * ------------------------------------------------------------- */
  function injectStyles() {
    if (document.getElementById('community-farmer-styles')) return;
    const style = document.createElement('style');
    style.id = 'community-farmer-styles';
    style.textContent = `
      .comm-wrap {
        display: flex;
        flex-direction: column;
        gap: 20px;
        font-family: inherit;
        color: #1e293b;
      }
      .comm-hero {
        background: linear-gradient(135deg, #1b5e20 0%, #2e7d32 60%, #388e3c 100%);
        color: #fff;
        padding: 24px 28px;
        border-radius: 16px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        flex-wrap: wrap;
        box-shadow: 0 10px 25px rgba(27, 94, 32, 0.15);
      }
      .comm-hero h2 {
        font-size: 1.6rem;
        font-weight: 800;
        margin: 0 0 6px 0;
        display: flex;
        align-items: center;
        gap: 12px;
      }
      .comm-hero p {
        margin: 0;
        opacity: 0.92;
        font-size: 0.92rem;
        max-width: 650px;
        line-height: 1.45;
      }
      .comm-hero-btn {
        background: #fff;
        color: #1b5e20;
        font-weight: 700;
        border: none;
        padding: 12px 22px;
        border-radius: 10px;
        font-size: 0.95rem;
        cursor: pointer;
        display: inline-flex;
        align-items: center;
        gap: 8px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.12);
        transition: all 0.2s;
      }
      .comm-hero-btn:hover {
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
      }
      
      .comm-stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
        gap: 14px;
      }
      .comm-stat-card {
        background: #fff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 14px 18px;
        display: flex;
        align-items: center;
        gap: 14px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.03);
      }
      .comm-stat-icon {
        width: 44px;
        height: 44px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.25rem;
      }
      .comm-stat-val {
        font-size: 1.35rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.2;
      }
      .comm-stat-lbl {
        font-size: 0.78rem;
        color: #64748b;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.4px;
      }

      /* Toolbar & Search */
      .comm-toolbar {
        background: #fff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 14px 18px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 14px;
        flex-wrap: wrap;
      }
      .comm-filter-tabs {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
      }
      .comm-tab-btn {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        padding: 7px 14px;
        border-radius: 8px;
        font-size: 0.82rem;
        font-weight: 700;
        color: #475569;
        cursor: pointer;
        display: inline-flex;
        align-items: center;
        gap: 6px;
        transition: all 0.2s;
      }
      .comm-tab-btn.active {
        background: #1b5e20;
        color: #fff;
        border-color: #1b5e20;
      }
      .comm-search-wrap {
        position: relative;
        flex: 1;
        min-width: 240px;
        max-width: 380px;
      }
      .comm-search-wrap input {
        width: 100%;
        padding: 8px 14px 8px 36px;
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        font-size: 0.88rem;
        outline: none;
      }
      .comm-search-wrap i {
        position: absolute;
        left: 12px;
        top: 50%;
        transform: translateY(-50%);
        color: #94a3b8;
      }

      /* Master-Detail Split Workspace */
      .comm-workspace {
        display: grid;
        grid-template-columns: 360px 1fr;
        gap: 20px;
        min-height: 600px;
      }
      @media (max-width: 900px) {
        .comm-workspace {
          grid-template-columns: 1fr;
        }
      }

      .comm-list-col {
        background: #fff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        display: flex;
        flex-direction: column;
        overflow: hidden;
        height: 660px;
      }
      .comm-list-header {
        padding: 14px 18px;
        border-bottom: 1px solid #f1f5f9;
        font-weight: 700;
        font-size: 0.92rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #f8fafc;
      }
      .comm-conv-cards {
        flex: 1;
        overflow-y: auto;
        padding: 10px;
        display: flex;
        flex-direction: column;
        gap: 8px;
      }

      /* Single Conversation Card */
      .comm-card {
        padding: 14px;
        border-radius: 10px;
        border: 1px solid #f1f5f9;
        background: #fff;
        cursor: pointer;
        transition: all 0.2s;
        display: flex;
        flex-direction: column;
        gap: 8px;
        position: relative;
      }
      .comm-card:hover {
        border-color: #cbd5e1;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
      }
      .comm-card.active {
        border-color: #1b5e20;
        background: #f0fdf4;
        box-shadow: 0 4px 12px rgba(27, 94, 32, 0.08);
      }
      .comm-card-unread-dot {
        position: absolute;
        top: 12px;
        right: 12px;
        width: 10px;
        height: 10px;
        background: #ef4444;
        border-radius: 50%;
        box-shadow: 0 0 6px rgba(239, 68, 68, 0.6);
      }
      .comm-card-title {
        font-weight: 700;
        font-size: 0.92rem;
        color: #0f172a;
        line-height: 1.35;
        margin-right: 14px;
      }
      .comm-card-meta {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
        font-size: 0.74rem;
        color: #64748b;
      }
      .comm-card-meta span {
        display: inline-flex;
        align-items: center;
        gap: 4px;
      }
      .comm-card-preview {
        font-size: 0.8rem;
        color: #475569;
        line-height: 1.4;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
      }

      /* Thread View Column */
      .comm-detail-col {
        background: #fff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        display: flex;
        flex-direction: column;
        overflow: hidden;
        height: 660px;
      }
      .comm-thread-header {
        padding: 16px 20px;
        border-bottom: 1px solid #e2e8f0;
        background: #f8fafc;
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .comm-thread-top {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 12px;
      }
      .comm-thread-subject {
        font-size: 1.15rem;
        font-weight: 800;
        color: #0f172a;
        margin: 0;
        line-height: 1.35;
      }
      .comm-thread-actions {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-shrink: 0;
      }
      .comm-thread-meta-bar {
        display: flex;
        align-items: center;
        gap: 14px;
        flex-wrap: wrap;
        font-size: 0.8rem;
        color: #64748b;
      }

      /* Messages Stream */
      .comm-messages-stream {
        flex: 1;
        overflow-y: auto;
        padding: 20px;
        display: flex;
        flex-direction: column;
        gap: 16px;
        background: #fcfdfc;
      }

      /* Message Cards */
      .comm-msg-card {
        max-width: 85%;
        border-radius: 14px;
        padding: 14px 18px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
        position: relative;
        line-height: 1.5;
        font-size: 0.9rem;
      }
      .comm-msg-card.farmer {
        align-self: flex-start;
        background: #ffffff;
        border: 1px solid #d1fae5;
        border-left: 4px solid #10b981;
      }
      .comm-msg-card.officer {
        align-self: flex-end;
        background: #f0fdf4;
        border: 1px solid #bbf7d0;
        border-right: 4px solid #16a34a;
      }
      .comm-msg-card.admin {
        align-self: flex-end;
        background: #f5f3ff;
        border: 1px solid #ddd6fe;
        border-right: 4px solid #7c3aed;
      }
      .comm-msg-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        margin-bottom: 6px;
      }
      .comm-msg-author {
        font-weight: 700;
        font-size: 0.88rem;
        display: flex;
        align-items: center;
        gap: 8px;
      }
      .comm-msg-time {
        font-size: 0.74rem;
        color: #94a3b8;
      }
      .comm-msg-text {
        white-space: pre-wrap;
        color: #334155;
        word-break: break-word;
      }
      .comm-attachment-box {
        margin-top: 10px;
        padding: 10px;
        background: rgba(0,0,0,0.03);
        border-radius: 8px;
        border: 1px solid rgba(0,0,0,0.06);
      }
      .comm-attachment-img {
        max-width: 100%;
        max-height: 240px;
        border-radius: 8px;
        cursor: pointer;
        display: block;
        transition: transform 0.2s;
      }
      .comm-attachment-img:hover {
        transform: scale(1.02);
      }

      /* Badges */
      .comm-status-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
        white-space: nowrap;
      }
      .comm-role-badge {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.72rem;
        font-weight: 700;
      }
      .comm-role-badge.farmer { background: #dcfce7; color: #166534; }
      .comm-role-badge.officer { background: #dbeafe; color: #1e40af; }
      .comm-role-badge.admin { background: #f3e8ff; color: #6b21a8; }

      /* Composer */
      .comm-composer-box {
        padding: 14px 18px;
        border-top: 1px solid #e2e8f0;
        background: #fff;
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .comm-composer-textarea {
        width: 100%;
        min-height: 72px;
        max-height: 140px;
        resize: vertical;
        padding: 10px 14px;
        border: 1px solid #cbd5e1;
        border-radius: 10px;
        font-family: inherit;
        font-size: 0.9rem;
        outline: none;
      }
      .comm-composer-textarea:focus {
        border-color: #1b5e20;
        box-shadow: 0 0 0 3px rgba(27, 94, 32, 0.1);
      }
      .comm-composer-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
      }
      .comm-attach-btn {
        background: #f1f5f9;
        border: 1px solid #cbd5e1;
        color: #475569;
        padding: 8px 14px;
        border-radius: 8px;
        cursor: pointer;
        font-size: 0.82rem;
        font-weight: 600;
        display: inline-flex;
        align-items: center;
        gap: 6px;
      }
      .comm-send-btn {
        background: #1b5e20;
        color: #fff;
        border: none;
        padding: 9px 20px;
        border-radius: 8px;
        cursor: pointer;
        font-size: 0.88rem;
        font-weight: 700;
        display: inline-flex;
        align-items: center;
        gap: 8px;
        transition: all 0.2s;
      }
      .comm-send-btn:hover {
        background: #2e7d32;
      }

      /* Feedback Widget Card */
      .comm-feedback-box {
        margin: 12px 20px;
        background: #fdfaf0;
        border: 1px solid #fde68a;
        border-radius: 12px;
        padding: 16px;
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .comm-stars-row {
        display: flex;
        gap: 8px;
        font-size: 1.4rem;
        color: #f59e0b;
        cursor: pointer;
      }

      /* Modal */
      .comm-modal-overlay {
        position: fixed;
        inset: 0;
        background: rgba(15, 23, 42, 0.6);
        backdrop-filter: blur(3px);
        z-index: 1050;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 16px;
      }
      .comm-modal-card {
        background: #fff;
        border-radius: 16px;
        width: 100%;
        max-width: 580px;
        max-height: 90vh;
        overflow-y: auto;
        box-shadow: 0 20px 40px rgba(0,0,0,0.2);
        display: flex;
        flex-direction: column;
      }
      .comm-modal-header {
        padding: 18px 24px;
        border-bottom: 1px solid #f1f5f9;
        display: flex;
        align-items: center;
        justify-content: space-between;
      }
      .comm-modal-header h3 {
        margin: 0;
        font-size: 1.25rem;
        font-weight: 800;
        color: #0f172a;
      }
      .comm-modal-body {
        padding: 20px 24px;
        display: flex;
        flex-direction: column;
        gap: 16px;
      }
      .comm-modal-footer {
        padding: 16px 24px;
        border-top: 1px solid #f1f5f9;
        display: flex;
        justify-content: flex-end;
        gap: 12px;
        background: #f8fafc;
        border-bottom-left-radius: 16px;
        border-bottom-right-radius: 16px;
      }
      .comm-form-group {
        display: flex;
        flex-direction: column;
        gap: 6px;
      }
      .comm-form-group label {
        font-size: 0.82rem;
        font-weight: 700;
        color: #334155;
      }
      .comm-form-input, .comm-form-select, .comm-form-textarea {
        padding: 10px 12px;
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        font-family: inherit;
        font-size: 0.88rem;
        outline: none;
      }
      .comm-form-input:focus, .comm-form-select:focus, .comm-form-textarea:focus {
        border-color: #1b5e20;
      }
    `;
    document.head.appendChild(style);
  }

  /* -------------------------------------------------------------
   * API CALL WRAPPER (Shares token with existing auth)
   * ------------------------------------------------------------- */
  async function callApi(url, options = {}) {
    if (typeof window.api === 'function') {
      return await window.api(url, options);
    }
    const token = (typeof window.getToken === 'function') ? window.getToken() : localStorage.getItem('token');
    const isFormData = (typeof FormData !== 'undefined') && (options.body instanceof FormData);
    const headers = options.headers ? { ...options.headers } : {};
    if (token && !headers['Authorization']) headers['Authorization'] = 'Bearer ' + token;
    if (!isFormData && !headers['Content-Type']) {
      headers['Content-Type'] = 'application/json';
    } else if (isFormData) {
      delete headers['Content-Type'];
      delete headers['content-type'];
    }
    const res = await fetch(url, { ...options, headers });
    const isJson = (res.headers.get('content-type') || '').includes('application/json');
    const data = isJson ? await res.json() : null;
    return { ok: res.ok, status: res.status, data };
  }

  function showToast(type, msg) {
    if (typeof window.toast === 'function') {
      window.toast(type, msg);
    } else {
      alert((type === 'error' ? '❌ ' : '✅ ') + msg);
    }
  }

  /* -------------------------------------------------------------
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
  };

  /* -------------------------------------------------------------
   * RENDER STAFF (OFFICER / ADMIN) HTML
   * ------------------------------------------------------------- */
  window.staffCommunityFarmerPage = function (role) {
    _cfRole = role || 'officer';
    _cfIsStaff = true;
    injectStyles();

    return `
      <div class="comm-wrap" id="commStaffWrap">
        <!-- Hero Banner -->
        <div class="comm-hero" style="background: linear-gradient(135deg, ${role === 'admin' ? '#4a148c 0%, #6a1b9a 60%, #7b1fa2 100%' : '#1b5e20 0%, #2e7d32 60%, #388e3c 100%'})">
          <div>
            <h2><i class="fa-solid fa-users-line"></i> Community Farmer Advisory Desk (${role === 'admin' ? 'Admin Hub' : 'Officer Console'})</h2>
            <p>Review incoming inquiries submitted by farmers across districts. Provide verified agronomic recommendations, resolve queries, manage conversation statuses, and review farmer feedback.</p>
          </div>
          <div>
            <span class="comm-role-badge ${role}" style="font-size:0.85rem;padding:6px 14px;">
              <i class="fa-solid ${role === 'admin' ? 'fa-shield-halved' : 'fa-user-tie'}"></i> Active as ${role === 'admin' ? 'Administrator' : 'Agriculture Officer'}
            </span>
          </div>
        </div>

        <!-- Metrics Grid -->
        <div class="comm-stats-grid" id="commStaffStatsGrid">
          <div class="comm-stat-card">
            <div class="comm-stat-icon" style="background:#e8f5e9;color:#2e7d32"><i class="fa-solid fa-inbox"></i></div>
            <div>
              <div class="comm-stat-val" id="commStaffStatTotal">0</div>
              <div class="comm-stat-lbl">Total Queries</div>
            </div>
          </div>
          <div class="comm-stat-card">
            <div class="comm-stat-icon" style="background:#fee2e2;color:#991b1b"><i class="fa-solid fa-circle-exclamation"></i></div>
            <div>
              <div class="comm-stat-val" id="commStaffStatOpen">0</div>
              <div class="comm-stat-lbl">Awaiting Response</div>
            </div>
          </div>
          <div class="comm-stat-card">
            <div class="comm-stat-icon" style="background:#e0f2fe;color:#0369a1"><i class="fa-solid fa-reply"></i></div>
            <div>
              <div class="comm-stat-val" id="commStaffStatAnswered">0</div>
              <div class="comm-stat-lbl">Answered Queries</div>
            </div>
          </div>
          <div class="comm-stat-card">
            <div class="comm-stat-icon" style="background:#fef3c7;color:#d97706"><i class="fa-solid fa-star"></i></div>
            <div>
              <div class="comm-stat-val" id="commStaffStatRating">5.0 ★</div>
              <div class="comm-stat-lbl">Farmer Satisfaction</div>
            </div>
          </div>
        </div>

        <!-- Staff Toolbar -->
        <div class="comm-toolbar">
          <div class="comm-filter-tabs" id="commStaffFilterTabs">
            <button type="button" class="comm-tab-btn active" data-status="all" onclick="commStaffSetStatusFilter('all')">All Inquiries</button>
            <button type="button" class="comm-tab-btn" data-status="open" onclick="commStaffSetStatusFilter('open')"><i class="fa-solid fa-circle-dot" style="color:#ef4444"></i> Pending Response</button>
            <button type="button" class="comm-tab-btn" data-status="in_progress" onclick="commStaffSetStatusFilter('in_progress')"><i class="fa-solid fa-clock" style="color:#d97706"></i> In Progress</button>
            <button type="button" class="comm-tab-btn" data-status="answered" onclick="commStaffSetStatusFilter('answered')"><i class="fa-solid fa-reply" style="color:#0284c7"></i> Answered</button>
            <button type="button" class="comm-tab-btn" data-status="resolved" onclick="commStaffSetStatusFilter('resolved')"><i class="fa-solid fa-circle-check" style="color:#16a34a"></i> Resolved</button>
          </div>
          <div class="comm-search-wrap">
            <i class="fa-solid fa-magnifying-glass"></i>
            <input type="text" id="commStaffSearchInput" placeholder="Search by farmer name, crop, subject…" oninput="commStaffOnSearchChange()">
          </div>
        </div>

        <!-- Split Workspace -->
        <div class="comm-workspace">
          <div class="comm-list-col">
            <div class="comm-list-header">
              <span><i class="fa-solid fa-list"></i> Farmer Support Inquiries</span>
              <span id="commStaffListCount" style="font-size:0.78rem;color:#64748b;">0 items</span>
            </div>
            <div class="comm-conv-cards" id="commStaffCardsList">
              <div style="text-align:center;padding:40px;color:#64748b;">
                <i class="fa-solid fa-spinner fa-spin" style="font-size:1.5rem;color:#1b5e20;"></i>
                <p style="margin-top:10px;font-size:0.88rem;">Loading inquiries…</p>
              </div>
            </div>
          </div>

          <div class="comm-detail-col" id="commStaffDetailCol">
            <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%;text-align:center;padding:40px;color:#64748b;">
              <div style="width:64px;height:64px;border-radius:50%;background:#e0f2fe;display:flex;align-items:center;justify-content:center;color:#0284c7;font-size:1.8rem;margin-bottom:14px;">
                <i class="fa-solid fa-user-check"></i>
              </div>
              <h4 style="color:#0f172a;margin:0 0 8px 0;font-size:1.1rem;">Select a Farmer Inquiry</h4>
              <p style="max-width:320px;font-size:0.86rem;margin:0;line-height:1.4;">Click any farmer inquiry from the list to review their problem description, attached crop photos, and submit verified agricultural guidance.</p>
            </div>
          </div>
        </div>
      </div>

      <div id="commModalHost"></div>
      <div id="commLightboxHost"></div>
    `;
  };

  /* -------------------------------------------------------------
   * INITIALIZERS
   * ------------------------------------------------------------- */
  window.maybeInitCommunityFarmer = function (page) {
    if (page !== 'community_farmer') return;
    _cfRole = 'farmer';
    _cfIsStaff = false;
    commLoadConversations();
    commStartPolling();
  };

  window.initStaffCommunityFarmer = function (role) {
    _cfRole = role || 'officer';
    _cfIsStaff = true;
    commStaffLoadConversations();
    commStaffLoadStats();
    commStartPolling();
  };

  function commStartPolling() {
    if (_cfPollTimer) clearInterval(_cfPollTimer);
    _cfPollTimer = setInterval(() => {
      if (_cfIsStaff) {
        commStaffLoadConversations(true);
        if (_cfActiveConvId) commStaffLoadThread(_cfActiveConvId, true);
      } else {
        commLoadConversations(true);
        if (_cfActiveConvId) commLoadThread(_cfActiveConvId, true);
      }
    }, 6000);
  }

  /* -------------------------------------------------------------
   * FARMER DATA LOADING & RENDERING
   * ------------------------------------------------------------- */
  let _cfCurrentStatusFilter = 'all';
  let _cfSearchTimeout = null;

  window.commSetStatusFilter = function (status) {
    _cfCurrentStatusFilter = status;
    document.querySelectorAll('#commFilterTabs .comm-tab-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.status === status);
    });
    commLoadConversations();
  };

  window.commOnSearchChange = function () {
    clearTimeout(_cfSearchTimeout);
    _cfSearchTimeout = setTimeout(() => commLoadConversations(), 300);
  };

  async function commLoadConversations(silent = false) {
    const listEl = document.getElementById('commCardsList');
    if (!listEl) return;

    const q = (document.getElementById('commSearchInput')?.value || '').trim();
    const url = `/api/community/conversations?status=${encodeURIComponent(_cfCurrentStatusFilter)}&search=${encodeURIComponent(q)}`;

    const res = await callApi(url);
    if (!res.ok) {
      if (!silent) listEl.innerHTML = `<div style="text-align:center;padding:30px;color:#dc2626;"><i class="fa-solid fa-triangle-exclamation"></i> Could not load inquiries.</div>`;
      return;
    }

    _cfConversations = res.data.conversations || [];
    renderFarmerStats();
    renderFarmerCardsList();
  }

  function renderFarmerStats() {
    const total = _cfConversations.length;
    const open = _cfConversations.filter(c => c.status === 'open' || c.status === 'in_progress').length;
    const answered = _cfConversations.filter(c => c.status === 'answered').length;
    const resolved = _cfConversations.filter(c => c.status === 'resolved').length;

    const elTotal = document.getElementById('commStatTotal');
    const elOpen = document.getElementById('commStatOpen');
    const elAnswered = document.getElementById('commStatAnswered');
    const elResolved = document.getElementById('commStatResolved');

    if (elTotal) elTotal.textContent = total;
    if (elOpen) elOpen.textContent = open;
    if (elAnswered) elAnswered.textContent = answered;
    if (elResolved) elResolved.textContent = resolved;

    const countEl = document.getElementById('commListCount');
    if (countEl) countEl.textContent = `${total} inquir${total === 1 ? 'y' : 'ies'}`;

    const badgeEl = document.getElementById('commTabBadge_advisory');
    if (badgeEl) badgeEl.textContent = `${total} Inquir${total === 1 ? 'y' : 'ies'}`;
  }

  function renderFarmerCardsList() {
    const listEl = document.getElementById('commCardsList');
    if (!listEl) return;

    if (_cfConversations.length === 0) {
      listEl.innerHTML = `
        <div style="text-align:center;padding:40px 20px;color:#64748b;">
          <i class="fa-solid fa-seedling" style="font-size:2rem;color:#1b5e20;margin-bottom:12px;"></i>
          <h4 style="margin:0 0 6px 0;color:#0f172a;font-size:1rem;">No Inquiries Yet</h4>
          <p style="margin:0;font-size:0.84rem;line-height:1.4;">Click <b>"Ask an Agriculture Officer"</b> to submit your first question about crop health, pests, or fertilizers.</p>
        </div>
      `;
      return;
    }

    listEl.innerHTML = _cfConversations.map(c => `
      <div class="comm-card ${c.id === _cfActiveConvId ? 'active' : ''}" onclick="commSelectConversation(${c.id})">
        ${c.farmer_unread ? '<div class="comm-card-unread-dot" title="New message from officer"></div>' : ''}
        <div class="comm-card-title">${esc(c.subject)}</div>
        <div class="comm-card-meta">
          <span><i class="fa-solid fa-tag"></i> ${esc(c.category)}</span>
          ${c.crop_name ? `<span><i class="fa-solid fa-wheat-awn"></i> ${esc(c.crop_name)}</span>` : ''}
        </div>
        <div class="comm-card-preview">${esc(c.last_message_preview || 'No messages yet.')}</div>
        <div style="display:flex;align-items:center;justify-content:space-between;margin-top:4px;">
          ${statusBadge(c.status)}
          <span style="font-size:0.72rem;color:#94a3b8;"><i class="fa-regular fa-clock"></i> ${fmt(c.last_message_at)}</span>
        </div>
      </div>
    `).join('');
  }

  window.commSelectConversation = function (convId) {
    _cfActiveConvId = convId;
    renderFarmerCardsList();
    commLoadThread(convId);
  };

  async function commLoadThread(convId, silent = false) {
    const detailEl = document.getElementById('commDetailCol');
    if (!detailEl) return;

    if (!silent) {
      detailEl.innerHTML = `
        <div style="display:flex;align-items:center;justify-content:center;height:100%;color:#1b5e20;">
          <i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;"></i>
        </div>
      `;
    }

    const res = await callApi(`/api/community/conversations/${convId}`);
    if (!res.ok) {
      if (!silent) {
        detailEl.innerHTML = `<div style="padding:30px;color:#dc2626;text-align:center;">Could not load conversation thread.</div>`;
      }
      return;
    }

    const { conversation, messages, feedback, advisory } = res.data;

    // Build thread view
    detailEl.innerHTML = `
      <!-- Header -->
      <div class="comm-thread-header">
        <div class="comm-thread-top">
          <div>
            <h3 class="comm-thread-subject">${esc(conversation.subject)}</h3>
            <div class="comm-thread-meta-bar" style="margin-top:6px;">
              <span><i class="fa-solid fa-tag"></i> ${esc(conversation.category)}</span>
              ${conversation.crop_name ? `<span><i class="fa-solid fa-wheat-awn"></i> Crop: <b>${esc(conversation.crop_name)}</b></span>` : ''}
              <span><i class="fa-solid fa-location-dot"></i> ${esc(conversation.farmer_location)}</span>
              <span><i class="fa-regular fa-clock"></i> Started: ${fmt(conversation.created_at)}</span>
            </div>
          </div>
          <div class="comm-thread-actions">
            ${statusBadge(conversation.status)}
            ${conversation.status !== 'resolved' && conversation.status !== 'closed' ? `
              <button type="button" class="comm-tab-btn" style="background:#dcfce7;color:#166534;border-color:#86efac;" onclick="commMarkResolved(${conversation.id})">
                <i class="fa-solid fa-check-double"></i> Mark Resolved
              </button>
            ` : ''}
          </div>
        </div>

        <!-- Assigned Officer Bar -->
        <div style="background:#f1f5f9;border-radius:8px;padding:8px 12px;font-size:0.8rem;display:flex;align-items:center;justify-content:space-between;color:#475569;">
          <span>
            <i class="fa-solid fa-user-shield" style="color:#1b5e20;"></i> 
            <b>Assigned Expert:</b> ${conversation.assigned_officer_name ? esc(conversation.assigned_officer_name) : '<i style="color:#64748b">Awaiting Officer Assignment</i>'}
          </span>
          <span><i class="fa-solid fa-phone" style="color:#1b5e20;"></i> Helpline: <a href="tel:9380448143" style="color:#1b5e20;text-decoration:none;font-weight:700;">9380448143</a></span>
        </div>
      </div>

      <!-- Messages Stream -->
      <div class="comm-messages-stream" id="commMsgStream">
        ${messages.map(m => `
          <div class="comm-msg-card ${m.sender_role}">
            <div class="comm-msg-header">
              <div class="comm-msg-author">
                <span>${esc(m.sender_name)}</span>
                ${roleBadge(m.sender_role)}
              </div>
              <span class="comm-msg-time">${fmt(m.created_at)}</span>
            </div>
            <div class="comm-msg-text">${esc(m.message_text)}</div>
            ${m.image_path ? `
              <div class="comm-attachment-box">
                <div style="font-size:0.75rem;color:#64748b;margin-bottom:6px;"><i class="fa-solid fa-paperclip"></i> Attachment (${esc(m.document_name || 'Evidence Image')})</div>
                <img src="/api/community/attachments/${encodeURIComponent(m.image_path)}?token=${encodeURIComponent(localStorage.getItem('token') || '')}" 
                     class="comm-attachment-img" 
                     alt="Attachment" 
                     onclick="commOpenLightbox(this.src)">
              </div>
            ` : ''}
          </div>
        `).join('')}
      </div>

      <!-- Feedback Review Card (If resolved or feedback present) -->
      ${renderFeedbackWidget(conversation, feedback)}

      <!-- Reply Composer -->
      <div class="comm-composer-box">
        <textarea id="commReplyText" class="comm-composer-textarea" placeholder="Type your follow-up reply or question for the Agriculture Officer…"></textarea>
        <div class="comm-composer-bar">
          <div>
            <input type="file" id="commReplyFile" accept="image/*,.pdf" style="display:none;" onchange="commOnReplyFileChosen(this)">
            <button type="button" class="comm-attach-btn" onclick="document.getElementById('commReplyFile').click()">
              <i class="fa-solid fa-paperclip"></i> <span id="commReplyFileLabel">Attach Leaf / Soil Photo</span>
            </button>
          </div>
          <button type="button" class="comm-send-btn" onclick="commSendReply(${conversation.id})">
            <i class="fa-solid fa-paper-plane"></i> Send Reply
          </button>
        </div>
      </div>
    `;

    // Scroll to bottom of message stream
    const stream = document.getElementById('commMsgStream');
    if (stream) stream.scrollTop = stream.scrollHeight;
  }

  function renderFeedbackWidget(conv, feedback) {
    if (feedback) {
      return `
        <div class="comm-feedback-box">
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <b style="color:#92400e;font-size:0.88rem;"><i class="fa-solid fa-award"></i> Your Feedback & Rating on this Advice</b>
            <span style="color:#d97706;font-weight:800;font-size:1.1rem;">${'★'.repeat(feedback.rating)}${'☆'.repeat(5 - feedback.rating)} (${feedback.rating}/5)</span>
          </div>
          ${feedback.feedback_text ? `<p style="margin:0;font-size:0.85rem;color:#78350f;line-height:1.4;">"${esc(feedback.feedback_text)}"</p>` : ''}
          <div style="font-size:0.72rem;color:#b45309;"><i class="fa-regular fa-calendar-check"></i> Feedback recorded on ${fmt(feedback.created_at)}</div>
        </div>
      `;
    }

    // If conversation is answered or resolved, offer feedback submission
    if (conv.status === 'answered' || conv.status === 'resolved') {
      return `
        <div class="comm-feedback-box" id="commFeedbackPromptBox">
          <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;">
            <div>
              <b style="color:#92400e;font-size:0.9rem;"><i class="fa-solid fa-star"></i> How was the guidance from the Agriculture Officer?</b>
              <p style="margin:2px 0 0 0;font-size:0.8rem;color:#b45309;">Rate your experience to help the Agriculture Department improve support.</p>
            </div>
            <div class="comm-stars-row" id="commStarsRow">
              <span onclick="commSetRating(1)">★</span>
              <span onclick="commSetRating(2)">★</span>
              <span onclick="commSetRating(3)">★</span>
              <span onclick="commSetRating(4)">★</span>
              <span onclick="commSetRating(5)">★</span>
            </div>
          </div>
          <div id="commFeedbackInputWrap" style="display:none;margin-top:8px;">
            <input type="text" id="commFeedbackTextInput" class="comm-form-input" style="width:100%;margin-bottom:8px;" placeholder="Optional comment (e.g. Recommended treatment resolved the leaf curl in 3 days)">
            <button type="button" class="comm-send-btn" style="background:#d97706;" onclick="commSubmitFeedback(${conv.id})">
              <i class="fa-solid fa-check"></i> Submit Rating & Feedback
            </button>
          </div>
        </div>
      `;
    }

    return '';
  }

  let _selectedRating = 5;
  window.commSetRating = function (stars) {
    _selectedRating = stars;
    const row = document.getElementById('commStarsRow');
    if (row) {
      const spans = row.querySelectorAll('span');
      spans.forEach((s, idx) => {
        s.style.color = (idx < stars) ? '#f59e0b' : '#cbd5e1';
      });
    }
    const inputWrap = document.getElementById('commFeedbackInputWrap');
    if (inputWrap) inputWrap.style.display = 'block';
  };

  window.commSubmitFeedback = function (convId) {
    const text = (document.getElementById('commFeedbackTextInput')?.value || '').trim();
    callApi(`/api/community/conversations/${convId}/feedback`, {
      method: 'POST',
      body: JSON.stringify({ rating: _selectedRating, feedback_text: text })
    }).then(res => {
      if (res.ok) {
        showToast('success', 'Thank you! Your feedback has been recorded.');
        commLoadConversations();
        commLoadThread(convId);
      } else {
        showToast('error', res.data?.error || 'Could not submit feedback.');
      }
    });
  };

  window.commMarkResolved = function (convId) {
    callApi(`/api/community/conversations/${convId}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status: 'resolved' })
    }).then(res => {
      if (res.ok) {
        showToast('success', 'Discussion marked as resolved.');
        commLoadConversations();
        commLoadThread(convId);
      } else {
        showToast('error', res.data?.error || 'Could not update status.');
      }
    });
  };

  window.commOnReplyFileChosen = function (input) {
    const label = document.getElementById('commReplyFileLabel');
    if (label) {
      label.textContent = input.files[0] ? `Attached: ${input.files[0].name.slice(0, 18)}…` : 'Attach Leaf / Soil Photo';
    }
  };

  window.commSendReply = async function (convId) {
    const textEl = document.getElementById('commReplyText');
    const fileEl = document.getElementById('commReplyFile');
    const text = (textEl?.value || '').trim();

    if (!text) {
      showToast('error', 'Please enter your message.');
      return;
    }

    const fd = new FormData();
    fd.append('message', text);
    if (fileEl && fileEl.files[0]) {
      fd.append('attachment', fileEl.files[0]);
    }

    const res = await callApi(`/api/community/conversations/${convId}/messages`, {
      method: 'POST',
      body: fd
    });

    if (res.ok) {
      if (textEl) textEl.value = '';
      if (fileEl) fileEl.value = '';
      const label = document.getElementById('commReplyFileLabel');
      if (label) label.textContent = 'Attach Leaf / Soil Photo';
      showToast('success', 'Reply posted successfully.');
      commLoadConversations(true);
      commLoadThread(convId, true);
    } else {
      showToast('error', res.data?.error || 'Could not send reply.');
    }
  };

  /* -------------------------------------------------------------
   * NEW QUESTION MODAL (FARMER)
   * ------------------------------------------------------------- */
  window.commOpenNewQuestionModal = function () {
    const host = document.getElementById('commModalHost');
    if (!host) return;

    host.innerHTML = `
      <div class="comm-modal-overlay" id="commNewModalOverlay">
        <div class="comm-modal-card">
          <div class="comm-modal-header">
            <h3><i class="fa-solid fa-circle-question" style="color:#1b5e20;"></i> Ask an Agriculture Officer</h3>
            <button type="button" class="comm-tab-btn" onclick="commCloseModal()"><i class="fa-solid fa-xmark"></i></button>
          </div>
          <div class="comm-modal-body">
            <div class="comm-form-group">
              <label>Question Title / Subject *</label>
              <input type="text" id="commNewSubject" class="comm-form-input" placeholder="e.g., Yellow spots on tomato leaves after heavy rainfall" required>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
              <div class="comm-form-group">
                <label>Problem Category</label>
                <select id="commNewCategory" class="comm-form-select">
                  ${CATEGORIES.map(cat => `<option value="${cat}">${cat}</option>`).join('')}
                </select>
              </div>
              <div class="comm-form-group">
                <label>Crop / Plant Name</label>
                <input type="text" id="commNewCrop" class="comm-form-input" placeholder="e.g., Tomato, Cotton, Rice">
              </div>
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
              <div class="comm-form-group" style="position:relative;">
                <label>Location / Taluk / Village</label>
                <input type="text" id="commNewLocation" class="comm-form-input" placeholder="e.g., Dharwad, Karnataka" autocomplete="off">
                <div id="commNewLocResults" class="smart-place-dropdown" style="display:none;position:absolute;top:100%;left:0;right:0;z-index:9999;"></div>
              </div>
              <div class="comm-form-group">
                <label>Urgency Level</label>
                <select id="commNewPriority" class="comm-form-select">
                  <option value="normal">Normal Priority</option>
                  <option value="high">High - Rapid Spreading</option>
                  <option value="urgent">Urgent - Crop Loss Risk</option>
                </select>
              </div>
            </div>
            <div class="comm-form-group">
              <label>Detailed Question / Symptoms *</label>
              <textarea id="commNewMessage" class="comm-form-textarea" style="min-height:90px;" placeholder="Describe what you observed: when did it start, how many plants are affected, what pesticides or fertilizers were applied recently?" required></textarea>
            </div>
            <div class="comm-form-group">
              <label>Attach Crop Photo / Soil Report (Optional)</label>
              <input type="file" id="commNewAttachment" accept="image/*,.pdf" class="comm-form-input">
              <small style="color:#64748b;font-size:0.75rem;"><i class="fa-solid fa-circle-info"></i> JPG, PNG, WEBP or PDF up to 10MB. Clear close-ups of leaves or stems help officers diagnose accurately.</small>
            </div>
          </div>
          <div class="comm-modal-footer">
            <button type="button" class="comm-tab-btn" onclick="commCloseModal()">Cancel</button>
            <button type="button" class="comm-send-btn" id="commNewSubmitBtn" onclick="commSubmitNewQuestion()">
              <i class="fa-solid fa-paper-plane"></i> Submit to Officers
            </button>
          </div>
        </div>
      </div>
    `;

    const locInp = document.getElementById("commNewLocation");
    const locBox = document.getElementById("commNewLocResults");
    if (locInp && locBox && window.SmartAgriPlaces && window.SmartAgriPlaces.attach) {
      window.SmartAgriPlaces.attach({
        input: locInp,
        dropdown: locBox,
        formatValue: (item) => `${item.name}${item.location_detail ? " — " + item.location_detail : ""}`,
        onSelect: () => {}
      });
    }
  };

  window.commCloseModal = function () {
    const host = document.getElementById('commModalHost');
    if (host) host.innerHTML = '';
  };

  window.commSubmitNewQuestion = async function () {
    const subject = (document.getElementById('commNewSubject')?.value || '').trim();
    const category = document.getElementById('commNewCategory')?.value || 'Crop Health & Pest Issues';
    const crop_name = (document.getElementById('commNewCrop')?.value || '').trim();
    const location = (document.getElementById('commNewLocation')?.value || '').trim();
    const priority = document.getElementById('commNewPriority')?.value || 'normal';
    const message = (document.getElementById('commNewMessage')?.value || '').trim();
    const fileEl = document.getElementById('commNewAttachment');

    if (!subject || subject.length < 3) {
      showToast('error', 'Please enter a valid subject title (at least 3 characters).');
      return;
    }
    if (!message || message.length < 5) {
      showToast('error', 'Please provide a detailed question description (at least 5 characters).');
      return;
    }

    const btn = document.getElementById('commNewSubmitBtn');
    if (btn) {
      btn.disabled = true;
      btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Submitting…';
    }

    const fd = new FormData();
    fd.append('subject', subject);
    fd.append('category', category);
    fd.append('crop_name', crop_name);
    fd.append('farming_location', location);
    fd.append('priority', priority);
    fd.append('message', message);
    if (fileEl && fileEl.files[0]) {
      fd.append('attachment', fileEl.files[0]);
    }

    try {
      const res = await callApi('/api/community/conversations', {
        method: 'POST',
        body: fd
      });

      if (res.ok) {
        showToast('success', 'Your question was submitted to Agriculture Officers.');
        commCloseModal();
        if (typeof commLoadConversations === 'function') {
          commLoadConversations();
        }
        if (res.data?.conversation_id && typeof commSelectConversation === 'function') {
          commSelectConversation(res.data.conversation_id);
        }
      } else {
        showToast('error', res.data?.error || 'Could not submit question.');
        if (btn) {
          btn.disabled = false;
          btn.innerHTML = '<i class="fa-solid fa-paper-plane"></i> Submit to Officers';
        }
      }
    } catch (err) {
      console.error('Submission error:', err);
      showToast('error', 'Network error while submitting question. Please try again.');
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = '<i class="fa-solid fa-paper-plane"></i> Submit to Officers';
      }
    }
  };

  /* -------------------------------------------------------------
   * STAFF (OFFICER / ADMIN) DATA LOADING & ACTIONS
   * ------------------------------------------------------------- */
  let _cfStaffStatusFilter = 'all';

  window.commStaffSetStatusFilter = function (status) {
    _cfStaffStatusFilter = status;
    document.querySelectorAll('#commStaffFilterTabs .comm-tab-btn').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.status === status);
    });
    commStaffLoadConversations();
  };

  window.commStaffOnSearchChange = function () {
    clearTimeout(_cfSearchTimeout);
    _cfSearchTimeout = setTimeout(() => commStaffLoadConversations(), 300);
  };

  async function commStaffLoadStats() {
    const res = await callApi('/api/community/stats');
    if (res.ok && res.data?.stats) {
      const s = res.data.stats;
      const t = document.getElementById('commStaffStatTotal');
      const o = document.getElementById('commStaffStatOpen');
      const a = document.getElementById('commStaffStatAnswered');
      const r = document.getElementById('commStaffStatRating');
      if (t) t.textContent = s.total_conversations;
      if (o) o.textContent = s.open_questions;
      if (a) a.textContent = s.answered;
      if (r) r.textContent = `${s.average_rating} ★`;
    }
  }

  async function commStaffLoadConversations(silent = false) {
    const listEl = document.getElementById('commStaffCardsList');
    if (!listEl) return;

    const q = (document.getElementById('commStaffSearchInput')?.value || '').trim();
    const url = `/api/community/conversations?status=${encodeURIComponent(_cfStaffStatusFilter)}&search=${encodeURIComponent(q)}`;

    const res = await callApi(url);
    if (!res.ok) {
      if (!silent) listEl.innerHTML = `<div style="text-align:center;padding:30px;color:#dc2626;">Could not load farmer inquiries.</div>`;
      return;
    }

    _cfConversations = res.data.conversations || [];
    const countEl = document.getElementById('commStaffListCount');
    if (countEl) countEl.textContent = `${_cfConversations.length} inquiries`;

    renderStaffCardsList();
  }

  function renderStaffCardsList() {
    const listEl = document.getElementById('commStaffCardsList');
    if (!listEl) return;

    if (_cfConversations.length === 0) {
      listEl.innerHTML = `
        <div style="text-align:center;padding:40px 20px;color:#64748b;">
          <i class="fa-solid fa-inbox" style="font-size:2rem;color:#0284c7;margin-bottom:12px;"></i>
          <h4 style="margin:0 0 6px 0;color:#0f172a;font-size:1rem;">No Farmer Inquiries</h4>
          <p style="margin:0;font-size:0.84rem;">There are no inquiries matching this filter.</p>
        </div>
      `;
      return;
    }

    listEl.innerHTML = _cfConversations.map(c => `
      <div class="comm-card ${c.id === _cfActiveConvId ? 'active' : ''}" onclick="commStaffSelectConversation(${c.id})">
        ${c.staff_unread ? '<div class="comm-card-unread-dot" title="Unread farmer query"></div>' : ''}
        <div class="comm-card-title">${esc(c.subject)}</div>
        <div class="comm-card-meta">
          <span><i class="fa-solid fa-user"></i> <b>${esc(c.farmer_name)}</b></span>
          <span><i class="fa-solid fa-location-dot"></i> ${esc(c.farmer_location)}</span>
          ${c.crop_name ? `<span><i class="fa-solid fa-wheat-awn"></i> ${esc(c.crop_name)}</span>` : ''}
        </div>
        <div class="comm-card-preview">${esc(c.last_message_preview || 'No messages yet.')}</div>
        <div style="display:flex;align-items:center;justify-content:space-between;margin-top:4px;">
          ${statusBadge(c.status)}
          <span style="font-size:0.72rem;color:#94a3b8;"><i class="fa-regular fa-clock"></i> ${fmt(c.last_message_at)}</span>
        </div>
      </div>
    `).join('');
  }

  window.commStaffSelectConversation = function (convId) {
    _cfActiveConvId = convId;
    renderStaffCardsList();
    commStaffLoadThread(convId);
  };

  async function commStaffLoadThread(convId, silent = false) {
    const detailEl = document.getElementById('commStaffDetailCol');
    if (!detailEl) return;

    if (!silent) {
      detailEl.innerHTML = `
        <div style="display:flex;align-items:center;justify-content:center;height:100%;color:#1b5e20;">
          <i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;"></i>
        </div>
      `;
    }

    const res = await callApi(`/api/community/conversations/${convId}`);
    if (!res.ok) {
      if (!silent) {
        detailEl.innerHTML = `<div style="padding:30px;color:#dc2626;text-align:center;">Could not load inquiry thread.</div>`;
      }
      return;
    }

    const { conversation, messages, feedback } = res.data;

    detailEl.innerHTML = `
      <!-- Header with Farmer info & Controls -->
      <div class="comm-thread-header">
        <div class="comm-thread-top">
          <div>
            <h3 class="comm-thread-subject">${esc(conversation.subject)}</h3>
            <div class="comm-thread-meta-bar" style="margin-top:6px;">
              <span><i class="fa-solid fa-user"></i> Farmer: <b>${esc(conversation.farmer_name)}</b></span>
              <span><i class="fa-solid fa-phone"></i> ${esc(conversation.farmer_phone)}</span>
              <span><i class="fa-solid fa-location-dot"></i> ${esc(conversation.farmer_location)}</span>
              ${conversation.crop_name ? `<span><i class="fa-solid fa-wheat-awn"></i> Crop: <b>${esc(conversation.crop_name)}</b></span>` : ''}
            </div>
          </div>
          <div class="comm-thread-actions">
            <!-- Status selector -->
            <select id="commStaffStatusSelect" class="comm-form-select" style="padding:6px 10px;font-size:0.8rem;" onchange="commStaffUpdateStatus(${conversation.id}, this.value)">
              <option value="open" ${conversation.status === 'open' ? 'selected' : ''}>Status: Open</option>
              <option value="in_progress" ${conversation.status === 'in_progress' ? 'selected' : ''}>Status: In Progress</option>
              <option value="answered" ${conversation.status === 'answered' ? 'selected' : ''}>Status: Answered</option>
              <option value="waiting_for_farmer" ${conversation.status === 'waiting_for_farmer' ? 'selected' : ''}>Status: Waiting for Farmer</option>
              <option value="resolved" ${conversation.status === 'resolved' ? 'selected' : ''}>Status: Resolved</option>
              <option value="closed" ${conversation.status === 'closed' ? 'selected' : ''}>Status: Closed</option>
            </select>

            <!-- Cascading Delete Button (Officer / Admin) -->
            <button type="button" class="comm-tab-btn" style="background:#fee2e2;color:#991b1b;border-color:#fca5a5;" onclick="commStaffDeleteConversation(${conversation.id})" title="Permanently delete conversation">
              <i class="fa-solid fa-trash"></i> Delete
            </button>
          </div>
        </div>

        <div style="background:#f1f5f9;border-radius:8px;padding:8px 12px;font-size:0.8rem;display:flex;align-items:center;justify-content:space-between;color:#475569;">
          <span><i class="fa-solid fa-tags" style="color:#1b5e20;"></i> <b>Category:</b> ${esc(conversation.category)}</span>
          <span><i class="fa-regular fa-clock"></i> Submitted: ${fmt(conversation.created_at)}</span>
        </div>
      </div>

      <!-- Messages Stream -->
      <div class="comm-messages-stream" id="commStaffMsgStream">
        ${messages.map(m => `
          <div class="comm-msg-card ${m.sender_role}">
            <div class="comm-msg-header">
              <div class="comm-msg-author">
                <span>${esc(m.sender_name)}</span>
                ${roleBadge(m.sender_role)}
              </div>
              <span class="comm-msg-time">${fmt(m.created_at)}</span>
            </div>
            <div class="comm-msg-text">${esc(m.message_text)}</div>
            ${m.image_path ? `
              <div class="comm-attachment-box">
                <div style="font-size:0.75rem;color:#64748b;margin-bottom:6px;"><i class="fa-solid fa-paperclip"></i> Photo Evidence (${esc(m.document_name || 'Attached File')})</div>
                <img src="/api/community/attachments/${encodeURIComponent(m.image_path)}?token=${encodeURIComponent(localStorage.getItem('token') || '')}" 
                     class="comm-attachment-img" 
                     alt="Attachment" 
                     onclick="commOpenLightbox(this.src)">
              </div>
            ` : ''}
          </div>
        `).join('')}
      </div>

      <!-- Farmer Feedback Card if submitted -->
      ${feedback ? `
        <div class="comm-feedback-box" style="margin:12px 20px;">
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <b style="color:#92400e;font-size:0.88rem;"><i class="fa-solid fa-star"></i> Farmer Feedback & Rating</b>
            <span style="color:#d97706;font-weight:800;font-size:1.1rem;">${'★'.repeat(feedback.rating)}${'☆'.repeat(5 - feedback.rating)} (${feedback.rating}/5)</span>
          </div>
          ${feedback.feedback_text ? `<p style="margin:0;font-size:0.85rem;color:#78350f;line-height:1.4;">"${esc(feedback.feedback_text)}"</p>` : ''}
          <div style="font-size:0.72rem;color:#b45309;"><i class="fa-regular fa-calendar-check"></i> Submitted on ${fmt(feedback.created_at)}</div>
        </div>
      ` : ''}

      <!-- Officer / Admin Reply Composer -->
      <div class="comm-composer-box">
        <textarea id="commStaffReplyText" class="comm-composer-textarea" placeholder="Type verified agricultural advisory, diagnosis, treatment, or recommended dosage for the farmer…"></textarea>
        <div class="comm-composer-bar">
          <div style="display:flex;align-items:center;gap:10px;">
            <input type="file" id="commStaffReplyFile" accept="image/*,.pdf" style="display:none;" onchange="commOnStaffReplyFileChosen(this)">
            <button type="button" class="comm-attach-btn" onclick="document.getElementById('commStaffReplyFile').click()">
              <i class="fa-solid fa-paperclip"></i> <span id="commStaffReplyFileLabel">Attach Document / Guide</span>
            </button>
            <select id="commStaffNextStatus" class="comm-form-select" style="padding:6px 10px;font-size:0.8rem;">
              <option value="answered">Mark Answered</option>
              <option value="waiting_for_farmer">Waiting for Farmer</option>
              <option value="resolved">Mark Resolved</option>
            </select>
          </div>
          <button type="button" class="comm-send-btn" onclick="commStaffSendReply(${conversation.id})">
            <i class="fa-solid fa-paper-plane"></i> Send Official Advisory
          </button>
        </div>
      </div>
    `;

    const stream = document.getElementById('commStaffMsgStream');
    if (stream) stream.scrollTop = stream.scrollHeight;
  }

  window.commOnStaffReplyFileChosen = function (input) {
    const label = document.getElementById('commStaffReplyFileLabel');
    if (label) {
      label.textContent = input.files[0] ? `Attached: ${input.files[0].name.slice(0, 18)}…` : 'Attach Document / Guide';
    }
  };

  window.commStaffSendReply = async function (convId) {
    const textEl = document.getElementById('commStaffReplyText');
    const fileEl = document.getElementById('commStaffReplyFile');
    const statusEl = document.getElementById('commStaffNextStatus');
    const text = (textEl?.value || '').trim();
    const nextStatus = statusEl?.value || 'answered';

    if (!text) {
      showToast('error', 'Please enter your advisory message.');
      return;
    }

    const fd = new FormData();
    fd.append('message', text);
    fd.append('status', nextStatus);
    if (fileEl && fileEl.files[0]) {
      fd.append('attachment', fileEl.files[0]);
    }

    const res = await callApi(`/api/community/conversations/${convId}/messages`, {
      method: 'POST',
      body: fd
    });

    if (res.ok) {
      if (textEl) textEl.value = '';
      if (fileEl) fileEl.value = '';
      const label = document.getElementById('commStaffReplyFileLabel');
      if (label) label.textContent = 'Attach Document / Guide';
      showToast('success', 'Official guidance sent to farmer.');
      commStaffLoadConversations(true);
      commStaffLoadThread(convId, true);
      commStaffLoadStats();
    } else {
      showToast('error', res.data?.error || 'Could not send advisory.');
    }
  };

  window.commStaffUpdateStatus = function (convId, newStatus) {
    callApi(`/api/community/conversations/${convId}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status: newStatus })
    }).then(res => {
      if (res.ok) {
        showToast('success', `Status updated to ${newStatus}.`);
        commStaffLoadConversations(true);
        commStaffLoadStats();
      } else {
        showToast('error', res.data?.error || 'Could not update status.');
      }
    });
  };

  window.commStaffDeleteConversation = function (convId) {
    if (!confirm('Are you sure you want to permanently delete this farmer conversation? All messages, attachments, and feedback will be removed.')) {
      return;
    }

    callApi(`/api/community/conversations/${convId}`, {
      method: 'DELETE'
    }).then(res => {
      if (res.ok) {
        showToast('success', 'Conversation deleted successfully.');
        _cfActiveConvId = null;
        commStaffLoadConversations();
        commStaffLoadStats();
        const detailEl = document.getElementById('commStaffDetailCol');
        if (detailEl) {
          detailEl.innerHTML = `
            <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;height:100%;text-align:center;padding:40px;color:#64748b;">
              <i class="fa-solid fa-trash-can" style="font-size:2rem;color:#94a3b8;margin-bottom:12px;"></i>
              <h4 style="margin:0;color:#0f172a;">Inquiry Deleted</h4>
              <p style="margin:6px 0 0 0;font-size:0.86rem;">Select another inquiry from the list.</p>
            </div>
          `;
        }
      } else {
        showToast('error', res.data?.error || 'Could not delete conversation.');
      }
    });
  };

  /* -------------------------------------------------------------
   * LIGHTBOX ATTACHMENT VIEWER
   * ------------------------------------------------------------- */
  window.commOpenLightbox = function (src) {
    const host = document.getElementById('commLightboxHost') || document.body;
    let lb = document.getElementById('commLightboxOverlay');
    if (!lb) {
      lb = document.createElement('div');
      lb.id = 'commLightboxOverlay';
      lb.className = 'comm-modal-overlay';
      lb.style.cursor = 'zoom-out';
      lb.onclick = () => lb.remove();
      host.appendChild(lb);
    }
    lb.innerHTML = `
      <div style="position:relative;max-width:90vw;max-height:90vh;display:flex;align-items:center;justify-content:center;" onclick="event.stopPropagation()">
        <img src="${src}" style="max-width:90vw;max-height:90vh;border-radius:12px;box-shadow:0 25px 50px rgba(0,0,0,0.5);">
        <button type="button" style="position:absolute;top:-16px;right:-16px;background:#fff;border:none;border-radius:50%;width:36px;height:36px;font-size:1.1rem;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,0.2);" onclick="document.getElementById('commLightboxOverlay').remove()">
          <i class="fa-solid fa-xmark"></i>
        </button>
      </div>
    `;
  };

})();
