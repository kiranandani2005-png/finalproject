/* ============================================================
   SMART AGRICULTURE - OFFICER AGRI STORE & FERTILIZER MANAGEMENT
   ------------------------------------------------------------
   1. Primary Options: "Search Shops", "Add New Shop", and
      "Customer Orders & Notifications".
   2. Add New Shop: Full form with Shop Name, Place Name, Taluk,
      Owner Name, Contact Number, Optional Email & Shop Location.
   3. Search Shops: Search bar filtering by shop name or location;
      displays all saved shop info on selection.
   4. Selected Shop Workspace:
      - Shop Fertilizers & Stock (with Add New Fertilizer option,
        strictly compulsory photo, price, and stock inventory)
      - Customer Orders for this Shop (live orders, COD status,
        6-step progress tracking, delivery confirmation)
   5. Order Notifications & Processing:
      - Live notification banner & count badge for new farmer orders
      - Step-by-step 6-stage status updater:
        Order Placed -> Preparing -> Processing -> Shipped ->
        Out for Delivery -> Delivered
      - Cash on Delivery (COD) tracking & recording
      - Order history with exact timestamps
      - Automatic SQLite DB synchronization with Farmer Dashboard
   ============================================================ */

(function () {
  const OAS_STATE = {
    view: "search", // "search" | "add_shop" | "shop_detail" | "orders"
    shops: [],
    filteredShops: [],
    selectedShop: null,
    shopFertilizers: [],
    filteredFertilizers: [],
    searchQuery: "",
    fertSearchQuery: "",
    isAddingFertilizer: false,
    editingFertilizerId: null,
    role: "officer",

    // Order & Notification state
    orders: [],
    filteredOrders: [],
    orderSearchQuery: "",
    orderStatusFilter: "all",
    shopOrders: [],
    notifications: [],
    shopSubTab: "fertilizers", // "fertilizers" | "orders"
    activeModalOrderId: null,
    pollTimer: null,
    lastNotificationCount: 0
  };

  const ORDER_STATUS_STEPS = [
    { key: "Order Placed", label: "Order Placed", icon: "fa-clipboard-check", color: "#0284c7" },
    { key: "Preparing", label: "Preparing", icon: "fa-boxes-packing", color: "#4f46e5" },
    { key: "Processing", label: "Processing", icon: "fa-gears", color: "#7c3aed" },
    { key: "Shipped", label: "Shipped", icon: "fa-truck-fast", color: "#d97706" },
    { key: "Out for Delivery", label: "Out for Delivery", icon: "fa-route", color: "#ea580c" },
    { key: "Delivered", label: "Delivered", icon: "fa-circle-check", color: "#16a34a" }
  ];

  function esc(s) {
    const d = document.createElement("div");
    d.textContent = s == null ? "" : s;
    return d.innerHTML;
  }

  function fmtDate(ts) {
    if (!ts) return "—";
    return ts.replace("T", " ").slice(0, 16);
  }

  function notify(type, msg) {
    if (typeof toast === "function") {
      toast(type, msg);
    } else {
      alert((type === "success" ? "✓ " : "⚠ ") + msg);
    }
  }

  function triggerFarmerSync() {
    try {
      localStorage.setItem("agri_data_updated", Date.now().toString());
    } catch (e) {}
  }

  /* ---------- Fetch All Shops from Central Backend ---------- */
  async function fetchShops(query = "") {
    try {
      const url = "/api/officer/shops" + (query ? "?q=" + encodeURIComponent(query) : "");
      const res = await api(url);
      if (res.ok && res.data && Array.isArray(res.data.shops)) {
        OAS_STATE.shops = res.data.shops;
        applyShopFilter();
      } else {
        notify("error", (res.data && res.data.error) || "Failed to load shop directory.");
      }
    } catch (err) {
      console.error("fetchShops error:", err);
      notify("error", "Network error while connecting to shop directory.");
    }
  }

  function applyShopFilter() {
    const q = (OAS_STATE.searchQuery || "").toLowerCase().trim();
    if (!q) {
      OAS_STATE.filteredShops = [...OAS_STATE.shops];
    } else {
      OAS_STATE.filteredShops = OAS_STATE.shops.filter(s => {
        return (
          (s.shop_name || "").toLowerCase().includes(q) ||
          (s.place_name || "").toLowerCase().includes(q) ||
          (s.taluk || "").toLowerCase().includes(q) ||
          (s.owner_name || "").toLowerCase().includes(q) ||
          (s.shop_location || "").toLowerCase().includes(q) ||
          (s.contact_number || "").includes(q)
        );
      });
    }
    renderShopsGrid();
  }

  /* ---------- Fetch Fertilizers for Selected Shop ---------- */
  async function fetchShopFertilizers(shopId) {
    try {
      const res = await api(`/api/officer/shops/${shopId}/fertilizers`);
      if (res.ok && res.data && Array.isArray(res.data.fertilizers)) {
        OAS_STATE.shopFertilizers = res.data.fertilizers;
        if (res.data.shop) OAS_STATE.selectedShop = res.data.shop;
        applyFertilizerFilter();
      } else {
        notify("error", "Could not load fertilizer inventory for this shop.");
      }
    } catch (err) {
      console.error("fetchShopFertilizers error:", err);
      notify("error", "Network error loading shop fertilizers.");
    }
  }

  function applyFertilizerFilter() {
    const q = (OAS_STATE.fertSearchQuery || "").toLowerCase().trim();
    if (!q) {
      OAS_STATE.filteredFertilizers = [...OAS_STATE.shopFertilizers];
    } else {
      OAS_STATE.filteredFertilizers = OAS_STATE.shopFertilizers.filter(f => {
        return (
          (f.title || "").toLowerCase().includes(q) ||
          (f.brand || "").toLowerCase().includes(q) ||
          (f.category || "").toLowerCase().includes(q) ||
          (f.composition || "").toLowerCase().includes(q) ||
          (f.package_size || "").toLowerCase().includes(q)
        );
      });
    }
    renderFertilizersTable();
  }

  /* ---------- Fetch Orders & Notifications ---------- */
  async function fetchNotifications(isPoll = false) {
    try {
      const res = await api("/api/officer/marketplace/orders/notifications");
      if (res.ok && res.data && Array.isArray(res.data.notifications)) {
        const prevCount = OAS_STATE.notifications.length;
        OAS_STATE.notifications = res.data.notifications;

        // Check for new incoming orders
        if (isPoll && OAS_STATE.notifications.length > prevCount && prevCount > 0) {
          const newest = OAS_STATE.notifications[0];
          notify("success", `🔔 New Order #${newest.order_number} from ${newest.farmer_name} for ${newest.shop_name}!`);
        }

        updateNotificationUI();
      }
    } catch (err) {
      console.error("fetchNotifications error:", err);
    }
  }

  async function fetchAllOrders() {
    try {
      const res = await api("/api/officer/marketplace/orders");
      if (res.ok && res.data && Array.isArray(res.data.orders)) {
        OAS_STATE.orders = res.data.orders;
        applyOrderFilters();
      }
    } catch (err) {
      console.error("fetchAllOrders error:", err);
    }
  }

  async function fetchShopOrders(shopId) {
    try {
      const res = await api(`/api/officer/marketplace/orders?shop_id=${shopId}`);
      if (res.ok && res.data && Array.isArray(res.data.orders)) {
        OAS_STATE.shopOrders = res.data.orders;
        renderShopOrdersTable();
        const badge = document.getElementById("oasShopOrdersTabBadge");
        if (badge) badge.textContent = OAS_STATE.shopOrders.length;
      }
    } catch (err) {
      console.error("fetchShopOrders error:", err);
    }
  }

  function updateNotificationUI() {
    const badge = document.getElementById("oasOrdersBadge");
    if (badge) {
      const activeCount = OAS_STATE.notifications.filter(n => n.order_status !== "Delivered" && n.order_status !== "Cancelled").length;
      badge.textContent = activeCount;
    }

    renderNotificationBanner();
  }

  function renderNotificationBanner() {
    const bannerHost = document.getElementById("oasNotificationBannerHost");
    if (!bannerHost) return;

    if (!OAS_STATE.notifications || OAS_STATE.notifications.length === 0) {
      bannerHost.innerHTML = "";
      return;
    }

    // Filter to active orders or the most recent 1
    const pendingOrders = OAS_STATE.notifications.filter(n => n.order_status !== "Delivered" && n.order_status !== "Cancelled");
    const displayOrder = pendingOrders.length > 0 ? pendingOrders[0] : OAS_STATE.notifications[0];

    const isCod = displayOrder.payment_method === "cod";
    const codCollected = displayOrder.cash_collected === 1;

    bannerHost.innerHTML = `
      <div style="background:linear-gradient(135deg, #f0fdf4 0%, #ecfdf5 100%);border:1px solid #86efac;border-left:5px solid #16a34a;border-radius:12px;padding:14px 20px;margin-bottom:18px;display:flex;align-items:center;justify-content:space-between;gap:16px;box-shadow:0 3px 10px rgba(22,163,74,0.08);flex-wrap:wrap">
        <div style="display:flex;align-items:center;gap:14px">
          <div style="width:42px;height:42px;border-radius:10px;background:#16a34a;color:#fff;display:grid;place-items:center;font-size:1.2rem;box-shadow:0 4px 10px rgba(22,163,74,0.25)">
            <i class="fa-solid fa-bell"></i>
          </div>
          <div>
            <div style="font-size:0.75rem;font-weight:700;color:#15803d;text-transform:uppercase;letter-spacing:0.5px">
              Live Order Notification &bull; ${fmtDate(displayOrder.created_at)}
            </div>
            <div style="font-size:0.95rem;font-weight:800;color:#0f172a">
              Order <span style="color:#0284c7">#${esc(displayOrder.order_number)}</span>: <b>${esc(displayOrder.farmer_name)}</b> ordered <b>${displayOrder.quantity} ${esc(displayOrder.package_size || 'Bags')}</b> of <i>${esc(displayOrder.product_title)}</i>
            </div>
            <div style="font-size:0.82rem;color:#475569;margin-top:2px">
              <b>Dealer:</b> ${esc(displayOrder.shop_name)} &bull; <b>Total:</b> ₹${Number(displayOrder.total_amount).toLocaleString('en-IN')} (${isCod ? 'Cash on Delivery' : 'Online'}) &bull; 
              <span class="fd-chip sm ${getStatusBadgeClass(displayOrder.order_status)}" style="font-size:0.7rem;font-weight:700">${esc(displayOrder.order_status)}</span>
              ${isCod ? (codCollected ? '<span class="fd-chip green sm" style="font-size:0.7rem">✓ Cash Collected</span>' : '<span class="fd-chip amber sm" style="font-size:0.7rem">COD Pending</span>') : ''}
            </div>
          </div>
        </div>
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
          <button type="button" class="fd-btn primary sm" onclick="window.oasOpenShopOrder(${displayOrder.shop_id || 'null'}, ${displayOrder.order_id})" style="padding:8px 16px;font-weight:700;display:inline-flex;align-items:center;gap:6px">
            <i class="fa-solid fa-arrow-up-right-from-square"></i> Open Shop &amp; Process Order
          </button>
          <button type="button" class="fd-btn ghost sm" onclick="window.oasSwitchView('orders')" style="padding:8px 12px">
            View All (${OAS_STATE.notifications.length})
          </button>
        </div>
      </div>
    `;
  }

  function getStatusBadgeClass(status) {
    switch (status) {
      case "Order Placed": return "blue";
      case "Preparing": return "indigo";
      case "Processing": return "purple";
      case "Shipped": return "amber";
      case "Out for Delivery": return "orange";
      case "Delivered": return "green";
      case "Cancelled": return "red";
      default: return "grey";
    }
  }

  /* ---------- Main Component Render ---------- */
  window.renderOfficerAgriStore = function (role = "officer") {
    OAS_STATE.role = role;
    const host = document.getElementById("moduleView");
    if (!host) return;

    host.innerHTML = `
      <div class="oas-workspace-container" style="margin-bottom:28px">
        <!-- Top Navigation Bar -->
        <div style="margin-bottom:18px;display:flex;align-items:center;justify-content:space-between;background:var(--surface,#fff);padding:14px 20px;border-radius:12px;border:1px solid var(--line,#e2e8f0);box-shadow:var(--sh-sm,0 2px 4px rgba(0,0,0,0.05));flex-wrap:wrap;gap:12px">
          <button class="btn-primary" onclick="closeFeatureView()" style="background:#37474f;padding:9px 16px;font-size:.85rem;cursor:pointer;border:none;border-radius:8px;color:#fff;display:inline-flex;align-items:center;gap:8px">
            <i class="fa-solid fa-arrow-left"></i> Back to Quick Access Grid
          </button>
          <div style="display:flex;align-items:center;gap:10px">
            <span class="role-chip ${role}">${role.toUpperCase()} CONSOLE</span>
            <span style="font-weight:700;color:var(--t1,#0f172a);font-size:1.05rem;display:inline-flex;align-items:center;gap:8px">
              <i class="fa-solid fa-store" style="color:#2e7d32"></i> Agri Store &amp; Order Management
            </span>
          </div>
        </div>

        <!-- Live Notification Banner Host -->
        <div id="oasNotificationBannerHost"></div>

        <!-- Hero Header -->
        <div class="ag-panel" style="margin-bottom:20px;background:linear-gradient(135deg,#ffffff 0%,#f0fdf4 100%);border-left:5px solid #16a34a;padding:20px 24px">
          <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:20px;flex-wrap:wrap">
            <div style="display:flex;align-items:center;gap:16px">
              <div style="width:56px;height:56px;border-radius:14px;background:#16a34a;color:#fff;display:grid;place-items:center;font-size:1.6rem;box-shadow:0 8px 18px rgba(22,163,74,0.22)">
                <i class="fa-solid fa-store"></i>
              </div>
              <div>
                <h2 style="margin:0 0 4px 0;font-size:1.35rem;font-weight:800;color:#14532d">Agri Store: Fertilizer Dealers, Inventory &amp; Farmer Orders</h2>
                <p style="margin:0;font-size:.88rem;color:#4b5563">Register agricultural input shops, manage fertilizer stock with live farmer synchronization, and fulfill farmer orders step-by-step with Cash on Delivery tracking.</p>
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:10px">
              <button class="fd-btn ghost sm" onclick="window.oasRefreshData()" style="padding:8px 14px;font-size:0.82rem">
                <i class="fa-solid fa-arrows-rotate"></i> Refresh All Data
              </button>
            </div>
          </div>
        </div>

        <!-- Primary 3-Options Navigation Bar -->
        <div style="display:flex;gap:12px;margin-bottom:22px;border-bottom:2px solid #e2e8f0;padding-bottom:14px;flex-wrap:wrap">
          <button id="oasBtnOptionSearch" class="fd-btn ${OAS_STATE.view === 'search' ? 'primary' : 'ghost'}" onclick="window.oasSwitchView('search')" style="border-radius:24px;padding:9px 20px;font-weight:700;font-size:0.92rem;display:inline-flex;align-items:center;gap:8px">
            <i class="fa-solid fa-magnifying-glass"></i> Search Shops (<span id="oasShopCountBadge">0</span>)
          </button>
          <button id="oasBtnOptionAdd" class="fd-btn ${OAS_STATE.view === 'add_shop' ? 'primary' : 'ghost'}" onclick="window.oasSwitchView('add_shop')" style="border-radius:24px;padding:9px 20px;font-weight:700;font-size:0.92rem;display:inline-flex;align-items:center;gap:8px">
            <i class="fa-solid fa-plus"></i> Add New Shop
          </button>
          <button id="oasBtnOptionOrders" class="fd-btn ${OAS_STATE.view === 'orders' ? 'primary' : 'ghost'}" onclick="window.oasSwitchView('orders')" style="border-radius:24px;padding:9px 20px;font-weight:700;font-size:0.92rem;display:inline-flex;align-items:center;gap:8px">
            <i class="fa-solid fa-truck-ramp-box"></i> Customer Orders &amp; Notifications (<span id="oasOrdersBadge">0</span>)
          </button>
        </div>

        <!-- VIEW 1: SEARCH & SELECT SHOPS -->
        <div id="oasViewSearch" style="display:${OAS_STATE.view === 'search' ? 'block' : 'none'}">
          <div class="ag-panel" style="margin-bottom:18px;padding:16px 20px">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap">
              <div style="flex:1;min-width:280px;position:relative">
                <i class="fa-solid fa-magnifying-glass" style="position:absolute;left:14px;top:50%;transform:translateY(-50%);color:#64748b;font-size:0.95rem"></i>
                <input type="text" id="oasSearchInput" class="ag-input" placeholder="Search shops by Shop Name, Place Name, Taluk, Owner Name, or Contact Phone..." style="padding-left:42px;width:100%;font-size:0.92rem;border-radius:10px" oninput="window.oasHandleSearch(this.value)">
              </div>
              <button type="button" class="fd-btn primary sm" onclick="window.oasSwitchView('add_shop')" style="display:inline-flex;align-items:center;gap:6px">
                <i class="fa-solid fa-plus"></i> Register Another Shop
              </button>
            </div>
          </div>

          <!-- Shops Grid Host -->
          <div id="oasShopsGrid" class="oas-shops-grid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:18px">
            <div class="farm-empty-box" style="grid-column:1/-1"><i class="fa-solid fa-spinner fa-spin"></i><p>Loading registered shops directory...</p></div>
          </div>
        </div>

        <!-- VIEW 2: ADD NEW SHOP FORM -->
        <div id="oasViewAddShop" style="display:${OAS_STATE.view === 'add_shop' ? 'block' : 'none'}">
          <div class="ag-panel" style="max-width:860px;margin:0 auto;padding:24px 28px;box-shadow:0 10px 25px rgba(0,0,0,0.05);border-radius:16px">
            <div style="display:flex;align-items:center;gap:12px;margin-bottom:18px;border-bottom:1px solid #e2e8f0;padding-bottom:14px">
              <div style="width:42px;height:42px;border-radius:10px;background:#e8f5e9;color:#2e7d32;display:grid;place-items:center;font-size:1.2rem">
                <i class="fa-solid fa-shop"></i>
              </div>
              <div>
                <h3 style="margin:0;font-size:1.15rem;font-weight:800;color:#1e293b">Register New Agricultural Input Shop</h3>
                <p style="margin:0;font-size:0.83rem;color:#64748b">Enter authorized shop information. Once saved, you can immediately add fertilizer stocks and receive farmer orders.</p>
              </div>
            </div>

            <form id="oasAddShopForm" onsubmit="window.oasSubmitNewShop(event)">
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px">
                <!-- Shop Name -->
                <div class="ag-span2">
                  <label style="font-weight:700;font-size:0.85rem;color:#334155;margin-bottom:5px;display:block">
                    Shop Name <span style="color:#dc2626">*</span>
                  </label>
                  <input type="text" id="oasShopName" class="ag-input" required minlength="2" placeholder="e.g. Kisan Suvidha Agro Kendra Handigund" style="width:100%">
                </div>

                <!-- Shop Owner Name -->
                <div>
                  <label style="font-weight:700;font-size:0.85rem;color:#334155;margin-bottom:5px;display:block">
                    Shop Owner Name <span style="color:#dc2626">*</span>
                  </label>
                  <input type="text" id="oasOwnerName" class="ag-input" required minlength="2" placeholder="e.g. Basavaraj Patil" style="width:100%">
                </div>

                <!-- Contact Number -->
                <div>
                  <label style="font-weight:700;font-size:0.85rem;color:#334155;margin-bottom:5px;display:block">
                    Contact Number <span style="color:#dc2626">*</span>
                  </label>
                  <input type="tel" id="oasContactNumber" class="ag-input" required placeholder="e.g. +91 94801 23451" style="width:100%">
                </div>

                <!-- Place Name -->
                <div>
                  <label style="font-weight:700;font-size:0.85rem;color:#334155;margin-bottom:5px;display:block">
                    Place Name (Village / Town) <span style="color:#dc2626">*</span>
                  </label>
                  <input type="text" id="oasPlaceName" class="ag-input" required minlength="2" placeholder="e.g. Handigund" style="width:100%">
                </div>

                <!-- Taluk -->
                <div>
                  <label style="font-weight:700;font-size:0.85rem;color:#334155;margin-bottom:5px;display:block">
                    Taluk <span style="color:#dc2626">*</span>
                  </label>
                  <input type="text" id="oasTaluk" class="ag-input" required minlength="2" placeholder="e.g. Raibag" style="width:100%">
                </div>

                <!-- Optional Email -->
                <div>
                  <label style="font-weight:700;font-size:0.85rem;color:#334155;margin-bottom:5px;display:block">
                    Shop Email (Optional)
                  </label>
                  <input type="email" id="oasEmail" class="ag-input" placeholder="e.g. kisansuvidha@agri-dealers.kar.gov.in" style="width:100%">
                </div>

                <!-- District -->
                <div>
                  <label style="font-weight:700;font-size:0.85rem;color:#334155;margin-bottom:5px;display:block">
                    District
                  </label>
                  <input type="text" id="oasDistrict" class="ag-input" value="Belagavi" style="width:100%">
                </div>

                <!-- Shop Location / Full Address -->
                <div class="ag-span2">
                  <label style="font-weight:700;font-size:0.85rem;color:#334155;margin-bottom:5px;display:block">
                    Shop Location &amp; Physical Address <span style="color:#dc2626">*</span>
                  </label>
                  <textarea id="oasShopLocation" class="ag-input" required rows="2" placeholder="e.g. Main Market Road, Near APMC Sub-Yard, Handigund, Raibag Taluk, Belagavi - 591317" style="width:100%"></textarea>
                </div>
              </div>

              <div style="display:flex;justify-content:flex-end;gap:12px;margin-top:22px;border-top:1px solid #e2e8f0;padding-top:16px">
                <button type="button" class="fd-btn ghost sm" onclick="window.oasSwitchView('search')">Cancel</button>
                <button type="submit" id="oasSaveShopBtn" class="fd-btn primary" style="padding:10px 24px;font-weight:700;display:inline-flex;align-items:center;gap:8px">
                  <i class="fa-solid fa-floppy-disk"></i> Save Shop to Database
                </button>
              </div>
            </form>
          </div>
        </div>

        <!-- VIEW 3: SELECTED SHOP DETAILS & WORKSPACE (FERTILIZERS + SHOP ORDERS) -->
        <div id="oasViewShopDetail" style="display:${OAS_STATE.view === 'shop_detail' ? 'block' : 'none'}">
          <!-- Shop Info Card Host -->
          <div id="oasSelectedShopCardHost" style="margin-bottom:20px"></div>

          <!-- Shop Sub-Navigation Tabs -->
          <div style="display:flex;gap:10px;margin-bottom:18px;border-bottom:1px solid #e2e8f0;padding-bottom:10px;flex-wrap:wrap">
            <button id="oasSubTabFertBtn" class="fd-btn ${OAS_STATE.shopSubTab === 'fertilizers' ? 'primary' : 'ghost'} sm" onclick="window.oasSwitchShopSubTab('fertilizers')" style="font-weight:700;border-radius:20px;padding:7px 18px">
              <i class="fa-solid fa-flask"></i> Shop Fertilizers &amp; Stock (<span id="oasShopFertCount">0</span>)
            </button>
            <button id="oasSubTabOrdersBtn" class="fd-btn ${OAS_STATE.shopSubTab === 'orders' ? 'primary' : 'ghost'} sm" onclick="window.oasSwitchShopSubTab('orders')" style="font-weight:700;border-radius:20px;padding:7px 18px">
              <i class="fa-solid fa-boxes-packing"></i> Customer Orders for this Shop (<span id="oasShopOrdersTabBadge">0</span>)
            </button>
          </div>

          <!-- SUB-TAB 1: FERTILIZERS WORKSPACE -->
          <div id="oasShopFertilizersWrap" style="display:${OAS_STATE.shopSubTab === 'fertilizers' ? 'block' : 'none'}">
            <!-- Add Fertilizer Collapse Form Host -->
            <div id="oasAddFertilizerFormHost" style="display:none;margin-bottom:24px"></div>

            <!-- Fertilizers Table Host -->
            <div class="ag-panel" style="padding:20px 24px">
              <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;gap:14px;flex-wrap:wrap">
                <div>
                  <h3 style="margin:0 0 4px 0;font-size:1.15rem;font-weight:800;color:#0f172a;display:flex;align-items:center;gap:8px">
                    <i class="fa-solid fa-flask" style="color:#059669"></i> Authorized Fertilizer Inventory
                  </h3>
                  <p style="margin:0;font-size:0.82rem;color:#64748b">Verified stock saved here automatically displays in the Farmer Dashboard Agri Store.</p>
                </div>
                <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
                  <div style="position:relative;min-width:240px">
                    <i class="fa-solid fa-magnifying-glass" style="position:absolute;left:12px;top:50%;transform:translateY(-50%);color:#64748b;font-size:0.85rem"></i>
                    <input type="text" id="oasFertSearchInput" class="ag-input" placeholder="Search fertilizers in this shop..." style="padding-left:36px;font-size:0.83rem;width:100%" oninput="window.oasHandleFertSearch(this.value)">
                  </div>
                  <button type="button" class="fd-btn primary sm" onclick="window.oasToggleFertilizerForm(true)" style="padding:8px 16px;font-weight:700;display:inline-flex;align-items:center;gap:6px">
                    <i class="fa-solid fa-plus"></i> Add New Fertilizer
                  </button>
                </div>
              </div>

              <!-- Table Host -->
              <div id="oasFertilizersTableWrap"></div>
            </div>
          </div>

          <!-- SUB-TAB 2: SHOP ORDERS WORKSPACE -->
          <div id="oasShopOrdersWrap" style="display:${OAS_STATE.shopSubTab === 'orders' ? 'block' : 'none'}">
            <div class="ag-panel" style="padding:20px 24px">
              <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;gap:14px;flex-wrap:wrap">
                <div>
                  <h3 style="margin:0 0 4px 0;font-size:1.15rem;font-weight:800;color:#0f172a;display:flex;align-items:center;gap:8px">
                    <i class="fa-solid fa-boxes-packing" style="color:#0284c7"></i> Customer Orders for this Dealer
                  </h3>
                  <p style="margin:0;font-size:0.82rem;color:#64748b">Farmer purchase orders placed for products stocked at this shop. Track processing, delivery, and Cash on Delivery.</p>
                </div>
                <button type="button" class="fd-btn ghost sm" onclick="window.oasRefreshShopOrders()" style="display:inline-flex;align-items:center;gap:6px">
                  <i class="fa-solid fa-arrows-rotate"></i> Refresh Shop Orders
                </button>
              </div>

              <div id="oasShopOrdersTableHost"></div>
            </div>
          </div>
        </div>

        <!-- VIEW 4: ALL CUSTOMER ORDERS & NOTIFICATIONS -->
        <div id="oasViewOrders" style="display:${OAS_STATE.view === 'orders' ? 'block' : 'none'}">
          <!-- Summary Cards -->
          <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(210px, 1fr));gap:16px;margin-bottom:20px">
            <div class="ag-panel" style="padding:16px 20px;border-left:4px solid #0284c7;display:flex;align-items:center;gap:14px">
              <div style="width:46px;height:46px;border-radius:12px;background:#e0f2fe;color:#0284c7;display:grid;place-items:center;font-size:1.3rem">
                <i class="fa-solid fa-cart-shopping"></i>
              </div>
              <div>
                <div style="font-size:0.78rem;color:#64748b;font-weight:700;text-transform:uppercase">Total Orders</div>
                <div id="oasStatTotalOrders" style="font-size:1.45rem;font-weight:900;color:#0f172a">0</div>
              </div>
            </div>

            <div class="ag-panel" style="padding:16px 20px;border-left:4px solid #d97706;display:flex;align-items:center;gap:14px">
              <div style="width:46px;height:46px;border-radius:12px;background:#fef3c7;color:#d97706;display:grid;place-items:center;font-size:1.3rem">
                <i class="fa-solid fa-truck-fast"></i>
              </div>
              <div>
                <div style="font-size:0.78rem;color:#64748b;font-weight:700;text-transform:uppercase">Active &amp; In-Transit</div>
                <div id="oasStatActiveOrders" style="font-size:1.45rem;font-weight:900;color:#0f172a">0</div>
              </div>
            </div>

            <div class="ag-panel" style="padding:16px 20px;border-left:4px solid #16a34a;display:flex;align-items:center;gap:14px">
              <div style="width:46px;height:46px;border-radius:12px;background:#dcfce7;color:#16a34a;display:grid;place-items:center;font-size:1.3rem">
                <i class="fa-solid fa-circle-check"></i>
              </div>
              <div>
                <div style="font-size:0.78rem;color:#64748b;font-weight:700;text-transform:uppercase">Delivered</div>
                <div id="oasStatDeliveredOrders" style="font-size:1.45rem;font-weight:900;color:#0f172a">0</div>
              </div>
            </div>

            <div class="ag-panel" style="padding:16px 20px;border-left:4px solid #059669;display:flex;align-items:center;gap:14px">
              <div style="width:46px;height:46px;border-radius:12px;background:#ecfdf5;color:#059669;display:grid;place-items:center;font-size:1.3rem">
                <i class="fa-solid fa-money-bill-wave"></i>
              </div>
              <div>
                <div style="font-size:0.78rem;color:#64748b;font-weight:700;text-transform:uppercase">COD Collected</div>
                <div id="oasStatCodCollected" style="font-size:1.45rem;font-weight:900;color:#059669">₹0</div>
              </div>
            </div>
          </div>

          <!-- Orders Filter & Search Bar -->
          <div class="ag-panel" style="margin-bottom:18px;padding:16px 20px">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap">
              <div style="flex:1;min-width:280px;position:relative">
                <i class="fa-solid fa-magnifying-glass" style="position:absolute;left:14px;top:50%;transform:translateY(-50%);color:#64748b;font-size:0.95rem"></i>
                <input type="text" id="oasOrderSearchInput" class="ag-input" placeholder="Search orders by Order #, Farmer Name, Phone, Shop Name, or Product..." style="padding-left:42px;width:100%;font-size:0.92rem;border-radius:10px" oninput="window.oasHandleOrderSearch(this.value)">
              </div>
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                <button type="button" class="fd-btn ${OAS_STATE.orderStatusFilter === 'all' ? 'primary' : 'ghost'} sm" onclick="window.oasFilterOrderStatus('all')">All</button>
                <button type="button" class="fd-btn ${OAS_STATE.orderStatusFilter === 'active' ? 'primary' : 'ghost'} sm" onclick="window.oasFilterOrderStatus('active')">Active</button>
                <button type="button" class="fd-btn ${OAS_STATE.orderStatusFilter === 'Delivered' ? 'primary' : 'ghost'} sm" onclick="window.oasFilterOrderStatus('Delivered')">Delivered</button>
                <button type="button" class="fd-btn ${OAS_STATE.orderStatusFilter === 'Cancelled' ? 'primary' : 'ghost'} sm" onclick="window.oasFilterOrderStatus('Cancelled')">Cancelled</button>
              </div>
            </div>
          </div>

          <!-- All Orders Table Host -->
          <div class="ag-panel" style="padding:20px 24px">
            <div id="oasAllOrdersTableHost"></div>
          </div>
        </div>

        <!-- Global Order Details & Tracking Modal Container -->
        <div id="oasOrderDetailModalHost" style="display:none"></div>

      </div>
    `;

    host.style.display = "block";
    host.scrollIntoView({ behavior: "smooth", block: "start" });

    // Initial Fetch
    fetchShops();
    fetchNotifications();
    fetchAllOrders();

    // Start 10-second polling for live notifications & sync
    if (OAS_STATE.pollTimer) clearInterval(OAS_STATE.pollTimer);
    OAS_STATE.pollTimer = setInterval(() => {
      fetchNotifications(true);
    }, 10000);

    // Listen to localStorage cross-tab event
    window.removeEventListener("storage", handleStorageEvent);
    window.addEventListener("storage", handleStorageEvent);
  };

  function handleStorageEvent(e) {
    if (e.key === "agri_data_updated") {
      fetchNotifications(true);
      fetchAllOrders();
      if (OAS_STATE.selectedShop && OAS_STATE.view === "shop_detail") {
        fetchShopOrders(OAS_STATE.selectedShop.id);
        fetchShopFertilizers(OAS_STATE.selectedShop.id);
      }
    }
  }

  /* ---------- Switch Primary Views ---------- */
  window.oasSwitchView = function (view) {
    OAS_STATE.view = view;
    const vSearch = document.getElementById("oasViewSearch");
    const vAdd = document.getElementById("oasViewAddShop");
    const vDetail = document.getElementById("oasViewShopDetail");
    const vOrders = document.getElementById("oasViewOrders");
    const bSearch = document.getElementById("oasBtnOptionSearch");
    const bAdd = document.getElementById("oasBtnOptionAdd");
    const bOrders = document.getElementById("oasBtnOptionOrders");

    if (vSearch) vSearch.style.display = view === "search" ? "block" : "none";
    if (vAdd) vAdd.style.display = view === "add_shop" ? "block" : "none";
    if (vDetail) vDetail.style.display = view === "shop_detail" ? "block" : "none";
    if (vOrders) vOrders.style.display = view === "orders" ? "block" : "none";

    if (bSearch) bSearch.className = "fd-btn " + (view === "search" ? "primary" : "ghost");
    if (bAdd) bAdd.className = "fd-btn " + (view === "add_shop" ? "primary" : "ghost");
    if (bOrders) bOrders.className = "fd-btn " + (view === "orders" ? "primary" : "ghost");

    if (view === "search") {
      applyShopFilter();
    } else if (view === "add_shop") {
      const f = document.getElementById("oasAddShopForm");
      if (f) f.reset();
      const n = document.getElementById("oasShopName");
      if (n) n.focus();
    } else if (view === "orders") {
      fetchAllOrders();
      fetchNotifications();
    }
  };

  /* ---------- Switch Shop Sub-Tabs ---------- */
  window.oasSwitchShopSubTab = function (tab) {
    OAS_STATE.shopSubTab = tab;
    const fWrap = document.getElementById("oasShopFertilizersWrap");
    const oWrap = document.getElementById("oasShopOrdersWrap");
    const bFert = document.getElementById("oasSubTabFertBtn");
    const bOrd = document.getElementById("oasSubTabOrdersBtn");

    if (fWrap) fWrap.style.display = tab === "fertilizers" ? "block" : "none";
    if (oWrap) oWrap.style.display = tab === "orders" ? "block" : "none";

    if (bFert) bFert.className = "fd-btn " + (tab === "fertilizers" ? "primary" : "ghost") + " sm";
    if (bOrd) bOrd.className = "fd-btn " + (tab === "orders" ? "primary" : "ghost") + " sm";

    if (tab === "orders" && OAS_STATE.selectedShop) {
      fetchShopOrders(OAS_STATE.selectedShop.id);
    }
  };

  window.oasHandleSearch = function (val) {
    OAS_STATE.searchQuery = val;
    applyShopFilter();
  };

  window.oasHandleFertSearch = function (val) {
    OAS_STATE.fertSearchQuery = val;
    applyFertilizerFilter();
  };

  window.oasRefreshData = async function () {
    if (OAS_STATE.selectedShop && OAS_STATE.view === "shop_detail") {
      await fetchShopFertilizers(OAS_STATE.selectedShop.id);
      await fetchShopOrders(OAS_STATE.selectedShop.id);
    }
    await fetchShops(OAS_STATE.searchQuery);
    await fetchNotifications();
    await fetchAllOrders();
    notify("success", "Agri Store data & orders refreshed.");
  };

  window.oasRefreshShopOrders = async function () {
    if (OAS_STATE.selectedShop) {
      await fetchShopOrders(OAS_STATE.selectedShop.id);
      notify("success", "Dealer orders updated.");
    }
  };

  /* ---------- Render Shops Grid (Search Option) ---------- */
  function renderShopsGrid() {
    const host = document.getElementById("oasShopsGrid");
    const badge = document.getElementById("oasShopCountBadge");
    if (badge) badge.textContent = OAS_STATE.shops.length;
    if (!host) return;

    if (!OAS_STATE.filteredShops || OAS_STATE.filteredShops.length === 0) {
      host.innerHTML = `
        <div class="farm-empty-box" style="grid-column:1/-1;padding:36px 20px">
          <i class="fa-solid fa-shop" style="font-size:2.2rem;color:#94a3b8;margin-bottom:12px"></i>
          <h4 style="margin:0 0 6px 0;font-size:1.05rem;color:#334155">No agricultural input shops found</h4>
          <p style="margin:0 0 16px 0;font-size:0.85rem;color:#64748b">Try searching with a different village name, taluk or click 'Add New Shop' to register one.</p>
          <button type="button" class="fd-btn primary sm" onclick="window.oasSwitchView('add_shop')">
            <i class="fa-solid fa-plus"></i> Add New Shop Now
          </button>
        </div>
      `;
      return;
    }

    host.innerHTML = OAS_STATE.filteredShops.map(s => {
      const pCount = s.product_count || 0;
      return `
        <div class="ag-panel" style="padding:18px 20px;border-radius:14px;box-shadow:0 4px 12px rgba(0,0,0,0.03);display:flex;flex-direction:column;justify-content:space-between;border-top:4px solid #16a34a;transition:transform 0.2s" onmouseover="this.style.transform='translateY(-2px)'" onmouseout="this.style.transform='none'">
          <div>
            <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:10px;margin-bottom:10px">
              <span class="fd-chip green sm" style="font-weight:700">
                <i class="fa-solid fa-store"></i> Verified Dealer
              </span>
              <span class="fd-chip blue sm" style="font-weight:700">
                <i class="fa-solid fa-flask"></i> ${pCount} Fertilizer${pCount === 1 ? '' : 's'}
              </span>
            </div>
            
            <h4 style="margin:0 0 6px 0;font-size:1.05rem;font-weight:800;color:#0f172a;line-height:1.3">${esc(s.shop_name)}</h4>
            
            <div style="font-size:0.83rem;color:#334155;margin-bottom:6px;display:flex;align-items:center;gap:6px">
              <i class="fa-solid fa-user-tie" style="color:#16a34a;width:14px"></i>
              <span><b>Owner:</b> ${esc(s.owner_name)}</span>
            </div>

            <div style="font-size:0.83rem;color:#334155;margin-bottom:6px;display:flex;align-items:center;gap:6px">
              <i class="fa-solid fa-phone" style="color:#0284c7;width:14px"></i>
              <span><b>Phone:</b> <a href="tel:${esc(s.contact_number)}" style="color:#0284c7;text-decoration:none">${esc(s.contact_number)}</a></span>
            </div>

            <div style="font-size:0.83rem;color:#475569;margin-bottom:8px;display:flex;align-items:center;gap:6px">
              <i class="fa-solid fa-location-dot" style="color:#ea580c;width:14px"></i>
              <span>${esc(s.place_name)}, ${esc(s.taluk)}</span>
            </div>

            <p style="font-size:0.78rem;color:#64748b;margin:0 0 14px 0;line-height:1.4;background:#f8fafc;padding:6px 10px;border-radius:6px;border:1px solid #f1f5f9">
              <i class="fa-solid fa-map-pin" style="color:#94a3b8"></i> ${esc(s.shop_location)}
            </p>
          </div>

          <div style="display:flex;gap:8px;border-top:1px solid #f1f5f9;padding-top:12px">
            <button type="button" class="fd-btn primary sm" style="width:100%;font-weight:700;display:inline-flex;align-items:center;justify-content:center;gap:6px" onclick="window.oasSelectShop(${s.id})">
              <i class="fa-solid fa-arrow-right"></i> Select &amp; Manage Shop &amp; Orders
            </button>
          </div>
        </div>
      `;
    }).join("");
  }

  /* ---------- Submit New Shop Handler ---------- */
  window.oasSubmitNewShop = async function (e) {
    if (e) e.preventDefault();
    const btn = document.getElementById("oasSaveShopBtn");
    const shop_name = (document.getElementById("oasShopName").value || "").trim();
    const owner_name = (document.getElementById("oasOwnerName").value || "").trim();
    const contact_number = (document.getElementById("oasContactNumber").value || "").trim();
    const place_name = (document.getElementById("oasPlaceName").value || "").trim();
    const taluk = (document.getElementById("oasTaluk").value || "").trim();
    const email = (document.getElementById("oasEmail").value || "").trim();
    const district = (document.getElementById("oasDistrict").value || "Belagavi").trim();
    const shop_location = (document.getElementById("oasShopLocation").value || "").trim();

    if (!shop_name || !owner_name || !contact_number || !place_name || !taluk || !shop_location) {
      notify("error", "Please fill in all mandatory shop details.");
      return;
    }

    if (btn) {
      btn.disabled = true;
      btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Saving Shop...`;
    }

    try {
      const res = await api("/api/officer/shops", {
        method: "POST",
        body: JSON.stringify({
          shop_name,
          owner_name,
          contact_number,
          place_name,
          taluk,
          district,
          state: "Karnataka",
          email,
          shop_location
        })
      });

      if (res.ok && res.data && res.data.shop) {
        notify("success", res.data.message || `Shop '${shop_name}' saved successfully!`);
        triggerFarmerSync();
        await fetchShops();
        // Immediately select the newly created shop
        window.oasSelectShop(res.data.shop.id);
      } else {
        notify("error", (res.data && res.data.error) || "Could not register shop.");
      }
    } catch (err) {
      console.error("oasSubmitNewShop error:", err);
      notify("error", "Network error while saving shop details.");
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-floppy-disk"></i> Save Shop to Database`;
      }
    }
  };

  /* ---------- Select a Shop & Open Workspace ---------- */
  window.oasSelectShop = async function (shopId) {
    const shop = OAS_STATE.shops.find(s => s.id === shopId);
    if (shop) OAS_STATE.selectedShop = shop;
    OAS_STATE.view = "shop_detail";
    OAS_STATE.isAddingFertilizer = false;
    OAS_STATE.shopSubTab = "fertilizers";

    window.oasSwitchView("shop_detail");
    renderSelectedShopHeader();
    await fetchShopFertilizers(shopId);
    await fetchShopOrders(shopId);
  };

  /* Direct jump from notification click */
  window.oasOpenShopOrder = async function (shopId, orderId) {
    if (shopId) {
      await window.oasSelectShop(shopId);
      window.oasSwitchShopSubTab("orders");
    } else {
      window.oasSwitchView("orders");
    }
    if (orderId) {
      window.oasOpenOrderDetailModal(orderId);
    }
  };

  /* ---------- Render Selected Shop Header Card ---------- */
  function renderSelectedShopHeader() {
    const host = document.getElementById("oasSelectedShopCardHost");
    if (!host || !OAS_STATE.selectedShop) return;
    const s = OAS_STATE.selectedShop;

    host.innerHTML = `
      <div class="ag-panel" style="padding:22px 26px;border-radius:16px;background:linear-gradient(135deg,#ffffff 0%,#f8fafc 100%);border-left:5px solid #0284c7;box-shadow:0 6px 20px rgba(0,0,0,0.04)">
        <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:16px;flex-wrap:wrap">
          <div>
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px">
              <span class="fd-chip green sm"><i class="fa-solid fa-circle-check"></i> Active Agricultural Input Dealer</span>
              <span class="fd-chip blue sm"><i class="fa-solid fa-location-dot"></i> ${esc(s.place_name)}, ${esc(s.taluk)}</span>
            </div>
            <h2 style="margin:0 0 6px 0;font-size:1.38rem;font-weight:900;color:#0f172a">${esc(s.shop_name)}</h2>
            <div style="font-size:0.88rem;color:#334155;margin-bottom:6px;display:flex;align-items:center;gap:16px;flex-wrap:wrap">
              <span><i class="fa-solid fa-user-tie" style="color:#16a34a"></i> <b>Owner:</b> ${esc(s.owner_name)}</span>
              <span><i class="fa-solid fa-phone" style="color:#0284c7"></i> <b>Contact:</b> <a href="tel:${esc(s.contact_number)}" style="color:#0284c7;font-weight:700;text-decoration:none">${esc(s.contact_number)}</a></span>
              ${s.email ? `<span><i class="fa-solid fa-envelope" style="color:#6366f1"></i> <b>Email:</b> ${esc(s.email)}</span>` : ''}
            </div>
            <div style="font-size:0.84rem;color:#64748b;line-height:1.4">
              <i class="fa-solid fa-map-pin" style="color:#ea580c"></i> <b>Location:</b> ${esc(s.shop_location)} (${esc(s.taluk)}, ${esc(s.district || 'Belagavi')}, Karnataka)
            </div>
          </div>
          <div style="display:flex;gap:10px;flex-wrap:wrap">
            <button type="button" class="fd-btn ghost sm" onclick="window.oasSwitchView('search')" style="padding:8px 14px">
              <i class="fa-solid fa-arrow-left"></i> All Shops
            </button>
            <button type="button" class="fd-btn primary sm" onclick="window.oasToggleFertilizerForm(true)" style="padding:8px 16px;font-weight:700;display:inline-flex;align-items:center;gap:6px">
              <i class="fa-solid fa-plus"></i> Add New Fertilizer
            </button>
          </div>
        </div>
      </div>
    `;
  }

  /* ---------- Toggle Fertilizer Form ---------- */
  window.oasToggleFertilizerForm = function (show) {
    OAS_STATE.isAddingFertilizer = show;
    const host = document.getElementById("oasAddFertilizerFormHost");
    if (!host) return;

    if (!show) {
      host.style.display = "none";
      host.innerHTML = "";
      return;
    }

    const shop = OAS_STATE.selectedShop;
    host.innerHTML = `
      <div class="ag-panel" style="padding:22px 26px;border-radius:16px;border:2px solid #bbf7d0;background:#ffffff;box-shadow:0 8px 24px rgba(22,163,74,0.08)">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;border-bottom:1px solid #e2e8f0;padding-bottom:12px">
          <div style="display:flex;align-items:center;gap:10px">
            <div style="width:38px;height:38px;border-radius:10px;background:#e8f5e9;color:#16a34a;display:grid;place-items:center;font-size:1.1rem">
              <i class="fa-solid fa-flask-vial"></i>
            </div>
            <div>
              <h4 style="margin:0;font-size:1.1rem;font-weight:800;color:#0f172a">Add Fertilizer to Shop Inventory</h4>
              <small style="color:#64748b">Associating with dealer: <b>${esc(shop ? shop.shop_name : 'Selected Shop')}</b></small>
            </div>
          </div>
          <button type="button" class="fd-btn ghost sm" onclick="window.oasToggleFertilizerForm(false)">
            <i class="fa-solid fa-xmark"></i> Close Form
          </button>
        </div>

        <form id="oasAddFertForm" onsubmit="window.oasSubmitNewFertilizer(event)">
          <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(260px, 1fr));gap:16px">
            <!-- Product Title -->
            <div style="grid-column:1/-1">
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Fertilizer Product Name / Title <span style="color:#dc2626">*</span>
              </label>
              <input type="text" id="oasFertTitle" class="ag-input" required minlength="3" placeholder="e.g. IFFCO Neem Coated Urea (45 kg Bag) or DAP 18:46:0" style="width:100%">
            </div>

            <!-- Category -->
            <div>
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Product Category <span style="color:#dc2626">*</span>
              </label>
              <select id="oasFertCategory" class="ag-input" style="width:100%">
                <option value="Fertilizers" selected>Chemical / Mineral Fertilizers (FCO)</option>
                <option value="Bio-fertilizers">Bio-fertilizers &amp; Consortia</option>
                <option value="Organic Fertilizers">Organic Fertilizers &amp; Compost</option>
                <option value="Micronutrients">Micronutrients &amp; Chelated Mixtures</option>
                <option value="Soil Amendments">Soil Amendments &amp; Gypsum</option>
                <option value="Seeds">Certified Crop Seeds</option>
              </select>
            </div>

            <!-- Brand / Manufacturer -->
            <div>
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Brand / Manufacturer
              </label>
              <input type="text" id="oasFertBrand" class="ag-input" placeholder="e.g. IFFCO, KRIBHCO, Coromandel, KSSC, Zuari" style="width:100%">
            </div>

            <!-- Package Size -->
            <div>
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Package Size
              </label>
              <input type="text" id="oasFertPackageSize" class="ag-input" placeholder="e.g. 45 kg Bag, 50 kg Bag, 1 Litre Bottle" style="width:100%">
            </div>

            <!-- Nutrient Composition -->
            <div>
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Nutrient Composition / Grade
              </label>
              <input type="text" id="oasFertComposition" class="ag-input" placeholder="e.g. 46% N, 18:46:0, 60% K2O, Zinc Sulphate 21%" style="width:100%">
            </div>

            <!-- Price (₹) -->
            <div>
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Authorized Price / MRP (₹) <span style="color:#dc2626">*</span>
              </label>
              <input type="number" id="oasFertPrice" class="ag-input" required min="0" step="any" placeholder="e.g. 266.50" style="width:100%">
            </div>

            <!-- Price Unit -->
            <div>
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Price Unit
              </label>
              <input type="text" id="oasFertPriceUnit" class="ag-input" placeholder="e.g. 45 kg Bag, 50 kg Bag, Bottle" style="width:100%">
            </div>

            <!-- Price Type -->
            <div>
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Price Type
              </label>
              <select id="oasFertPriceType" class="ag-input" style="width:100%">
                <option value="statutory_mrp" selected>Statutory MRP (FCO / Govt Ceilings)</option>
                <option value="subsidized_price">Subsidized Price (Govt Subsidized Rate)</option>
                <option value="retail_price">Authorized Dealer Retail Price</option>
              </select>
            </div>

            <!-- Available Stock Quantity -->
            <div>
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Available Stock Quantity
              </label>
              <input type="number" id="oasFertStockQty" class="ag-input" min="0" value="100" placeholder="e.g. 250" style="width:100%">
            </div>

            <!-- Stock Availability -->
            <div>
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Stock Availability
              </label>
              <select id="oasFertAvailability" class="ag-input" style="width:100%">
                <option value="available" selected>In Stock (Available)</option>
                <option value="limited">Limited Stock</option>
                <option value="unavailable">Out of Stock</option>
              </select>
            </div>

            <!-- Photo Upload (Compulsory) -->
            <div>
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Product Photo <span style="color:#dc2626">* (Compulsory)</span>
              </label>
              <input type="file" id="oasFertImageFile" class="ag-input" accept="image/jpeg,image/png,image/webp" required style="width:100%;font-size:0.8rem" onchange="window.oasPreviewFertilizerImage(this)">
              <div id="oasFertImagePreviewBox" style="margin-top:8px;display:none;align-items:center;gap:10px;padding:6px 10px;background:#f8fafc;border:1px solid #cbd5e1;border-radius:6px">
                <img id="oasFertImagePreview" src="" alt="Product Photo" style="width:48px;height:48px;object-fit:cover;border-radius:4px;border:1px solid #cbd5e1">
                <div style="font-size:0.78rem;color:#1e293b">
                  <b id="oasFertImageName" style="display:block;word-break:break-all"></b>
                  <span style="color:#16a34a;font-size:0.72rem"><i class="fa-solid fa-circle-check"></i> Photo selected</span>
                </div>
              </div>
            </div>

            <!-- Description -->
            <div style="grid-column:1/-1">
              <label style="font-weight:700;font-size:0.84rem;color:#334155;margin-bottom:4px;display:block">
                Agronomic Description &amp; Usage Instructions <span style="color:#dc2626">*</span>
              </label>
              <textarea id="oasFertDescription" class="ag-input" required rows="2" placeholder="Essential crop nutrient guidance, recommended dosages, and application methods." style="width:100%"></textarea>
            </div>
          </div>

          <div style="display:flex;justify-content:flex-end;gap:12px;margin-top:18px;border-top:1px solid #e2e8f0;padding-top:14px">
            <button type="button" class="fd-btn ghost sm" onclick="window.oasToggleFertilizerForm(false)">Cancel</button>
            <button type="submit" id="oasSaveFertBtn" class="fd-btn primary" style="padding:9px 22px;font-weight:700;display:inline-flex;align-items:center;gap:6px">
              <i class="fa-solid fa-floppy-disk"></i> Save Fertilizer to Shop Inventory
            </button>
          </div>
        </form>
      </div>
    `;

    host.style.display = "block";
    host.scrollIntoView({ behavior: "smooth", block: "center" });
    const tInput = document.getElementById("oasFertTitle");
    if (tInput) tInput.focus();
  };

  /* ---------- Image Preview Helper ---------- */
  window.oasPreviewFertilizerImage = function (input) {
    const box = document.getElementById("oasFertImagePreviewBox");
    const img = document.getElementById("oasFertImagePreview");
    const nameEl = document.getElementById("oasFertImageName");
    if (!box || !img || !nameEl) return;
    if (input && input.files && input.files[0]) {
      const file = input.files[0];
      nameEl.textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
      const reader = new FileReader();
      reader.onload = function (e) {
        img.src = e.target.result;
        box.style.display = "flex";
      };
      reader.readAsDataURL(file);
    } else {
      box.style.display = "none";
      img.src = "";
      nameEl.textContent = "";
    }
  };

  /* ---------- Submit New Fertilizer Handler ---------- */
  window.oasSubmitNewFertilizer = async function (e) {
    if (e) e.preventDefault();
    if (!OAS_STATE.selectedShop) {
      notify("error", "No shop selected. Please select a shop first.");
      return;
    }
    const shopId = OAS_STATE.selectedShop.id;
    const btn = document.getElementById("oasSaveFertBtn");

    const title = (document.getElementById("oasFertTitle")?.value || "").trim();
    const category = (document.getElementById("oasFertCategory")?.value || "Fertilizers").trim();
    const brand = (document.getElementById("oasFertBrand")?.value || "").trim();
    const package_size = (document.getElementById("oasFertPackageSize")?.value || "50 kg Bag").trim();
    const composition = (document.getElementById("oasFertComposition")?.value || "").trim();
    const price = parseFloat(document.getElementById("oasFertPrice")?.value) || 0;
    const price_unit = (document.getElementById("oasFertPriceUnit")?.value || package_size).trim();
    const price_type = document.getElementById("oasFertPriceType")?.value || "statutory_mrp";
    const quantity = parseInt(document.getElementById("oasFertStockQty")?.value, 10) || 100;
    const availability = document.getElementById("oasFertAvailability")?.value || "available";
    const description = (document.getElementById("oasFertDescription")?.value || "").trim();
    const imageInput = document.getElementById("oasFertImageFile");
    const imageFile = imageInput?.files ? imageInput.files[0] : null;

    if (!title || title.length < 3) {
      notify("error", "Please provide Fertilizer Product Name (minimum 3 characters).");
      document.getElementById("oasFertTitle")?.focus();
      return;
    }

    if (price <= 0) {
      notify("error", "Please provide a valid authorized price / MRP (greater than 0).");
      document.getElementById("oasFertPrice")?.focus();
      return;
    }

    if (!description) {
      notify("error", "Please provide Agronomic Description & Usage Instructions.");
      document.getElementById("oasFertDescription")?.focus();
      return;
    }

    // STRICT COMPULSORY PHOTO CHECK
    if (!imageFile) {
      notify("error", "Product photo is compulsory. Please select an image file (JPG, PNG, or WEBP).");
      if (imageInput) {
        imageInput.focus();
        imageInput.scrollIntoView({ behavior: "smooth", block: "center" });
      }
      return;
    }

    if (imageFile.size > 5 * 1024 * 1024) {
      notify("error", "Product photo file size exceeds 5 MB limit. Please select a smaller image.");
      return;
    }

    if (btn) {
      btn.disabled = true;
      btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Saving to Shop...`;
    }

    try {
      const formData = new FormData();
      formData.append("title", title);
      formData.append("category", category);
      formData.append("brand", brand);
      formData.append("package_size", package_size);
      formData.append("composition", composition);
      formData.append("price", String(price));
      formData.append("price_unit", price_unit);
      formData.append("price_type", price_type);
      formData.append("quantity", String(quantity));
      formData.append("availability", availability);
      formData.append("description", description);
      formData.append("image", imageFile);

      const res = await api(`/api/officer/shops/${shopId}/fertilizers`, {
        method: "POST",
        body: formData
      });

      if (res.ok && res.data && res.data.id) {
        notify("success", res.data.message || `Fertilizer '${title}' saved successfully!`);
        triggerFarmerSync();
        window.oasToggleFertilizerForm(false);
        await fetchShopFertilizers(shopId);
        await fetchShops(); // Refresh product counts in shop directory
      } else {
        notify("error", (res.data && res.data.error) || "Could not save fertilizer.");
      }
    } catch (err) {
      console.error("oasSubmitNewFertilizer error:", err);
      notify("error", "Network error while saving fertilizer.");
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-floppy-disk"></i> Save Fertilizer to Shop Inventory`;
      }
    }
  };

  /* ---------- Delete / Withdraw Fertilizer Handler ---------- */
  window.oasDeleteFertilizer = async function (id, title) {
    if (!confirm(`Are you sure you want to withdraw '${title}' from this shop's active inventory?`)) return;

    try {
      const res = await api(`/api/officer/marketplace/listings/${id}`, { method: "DELETE" });
      if (res.ok) {
        notify("success", `Listing for '${title}' withdrawn.`);
        triggerFarmerSync();
        if (OAS_STATE.selectedShop) {
          await fetchShopFertilizers(OAS_STATE.selectedShop.id);
        }
        await fetchShops();
      } else {
        notify("error", (res.data && res.data.error) || "Could not withdraw listing.");
      }
    } catch (err) {
      notify("error", "Network error during withdraw.");
    }
  };

  /* ---------- Render Fertilizers Table ---------- */
  function renderFertilizersTable() {
    const wrap = document.getElementById("oasFertilizersTableWrap");
    const countBadge = document.getElementById("oasShopFertCount");
    if (countBadge) countBadge.textContent = OAS_STATE.shopFertilizers.length;
    if (!wrap) return;

    const list = OAS_STATE.filteredFertilizers;
    if (!list || list.length === 0) {
      wrap.innerHTML = `
        <div class="farm-empty-box" style="padding:32px 16px">
          <i class="fa-solid fa-flask" style="font-size:2rem;color:#94a3b8;margin-bottom:10px"></i>
          <h4 style="margin:0 0 6px 0;font-size:1.02rem;color:#334155">No fertilizers found for this shop</h4>
          <p style="margin:0 0 16px 0;font-size:0.83rem;color:#64748b">Click the button below to add the first fertilizer batch to this dealer's inventory.</p>
          <button type="button" class="fd-btn primary sm" onclick="window.oasToggleFertilizerForm(true)">
            <i class="fa-solid fa-plus"></i> Add New Fertilizer
          </button>
        </div>
      `;
      return;
    }

    const rowsHtml = list.map(f => {
      const priceStr = f.price_min != null ? '₹' + Number(f.price_min).toLocaleString('en-IN') : '₹' + Number(f.price_max || 0).toLocaleString('en-IN');
      const unitStr = f.price_unit || f.package_size || 'Unit';
      const isAvail = f.availability === 'available';
      const availLabel = isAvail ? 'In Stock' : (f.availability === 'limited' ? 'Limited Stock' : 'Out of Stock');
      const availClass = isAvail ? 'green' : (f.availability === 'limited' ? 'amber' : 'red');

      // Genuine Image URL
      let imgSrc = f.image_url || (f.image_available ? (typeof tokenUrl === "function" ? tokenUrl(`/api/farmer/marketplace/listings/${f.id}/image`) : `/api/farmer/marketplace/listings/${f.id}/image`) : "");

      return `
        <tr style="border-bottom:1px solid #f1f5f9">
          <td style="padding:12px 14px;width:60px">
            <div style="width:48px;height:48px;border-radius:8px;background:#f8fafc;border:1px solid #e2e8f0;display:grid;place-items:center;overflow:hidden">
              ${imgSrc ? `
                <img src="${esc(imgSrc)}" alt="${esc(f.title)}" style="width:100%;height:100%;object-fit:cover" onerror="this.onerror=null;this.parentElement.innerHTML='<i class=\\'fa-solid fa-flask\\' style=\\'color:#16a34a\\'></i>'">
              ` : `
                <i class="fa-solid fa-flask" style="color:#16a34a;font-size:1.2rem"></i>
              `}
            </div>
          </td>
          <td style="padding:12px 14px">
            <div style="font-weight:800;color:#0f172a;font-size:0.92rem">${esc(f.title)}</div>
            <div style="font-size:0.75rem;color:#64748b;margin-top:2px">
              <span class="fd-chip sm grey" style="font-size:0.68rem">${esc(f.category || 'Fertilizers')}</span>
              ${f.brand ? ` &bull; <b>Brand:</b> ${esc(f.brand)}` : ''}
              ${f.package_size ? ` &bull; <b>Pack:</b> ${esc(f.package_size)}` : ''}
            </div>
          </td>
          <td style="padding:12px 14px;font-size:0.82rem;color:#334155;max-width:200px">
            <div>${esc(f.composition || 'Standard Nutrients')}</div>
          </td>
          <td style="padding:12px 14px;font-size:0.88rem;font-weight:800;color:#16a34a">
            ${priceStr} <small style="font-size:0.72rem;color:#64748b">/ ${esc(unitStr)}</small>
            <div style="font-size:0.7rem;color:#0284c7;font-weight:600">${esc(f.price_type === 'statutory_mrp' ? 'Statutory MRP' : 'Retail Price')}</div>
          </td>
          <td style="padding:12px 14px">
            <span class="fd-chip ${availClass} sm" style="font-size:0.72rem;font-weight:700">${availLabel}</span>
            <div style="font-size:0.72rem;color:#64748b;margin-top:3px">${f.stock_quantity || f.quantity || 0} Units</div>
          </td>
          <td style="padding:12px 14px;font-size:0.74rem;color:#64748b">
            ${fmtDate(f.updated_at || f.created_at)}
          </td>
          <td style="padding:12px 14px;text-align:right">
            <button type="button" class="fd-btn ghost sm danger" onclick="window.oasDeleteFertilizer(${f.id}, '${esc(f.title).replace(/'/g, "\\'")}')" title="Withdraw listing" style="padding:6px 12px;font-size:0.78rem">
              <i class="fa-solid fa-trash-can"></i> Withdraw
            </button>
          </td>
        </tr>
      `;
    }).join("");

    wrap.innerHTML = `
      <div class="fd-tablewrap" style="overflow-x:auto">
        <table class="fd-table" style="width:100%;border-collapse:collapse">
          <thead>
            <tr style="background:#f8fafc;border-bottom:2px solid #e2e8f0;text-align:left;font-size:0.78rem;color:#475569;text-transform:uppercase">
              <th style="padding:10px 14px">Photo</th>
              <th style="padding:10px 14px">Fertilizer &amp; Brand</th>
              <th style="padding:10px 14px">Nutrient Grade</th>
              <th style="padding:10px 14px">Price / Pack</th>
              <th style="padding:10px 14px">Stock &amp; Availability</th>
              <th style="padding:10px 14px">Last Updated</th>
              <th style="padding:10px 14px;text-align:right">Action</th>
            </tr>
          </thead>
          <tbody>
            ${rowsHtml}
          </tbody>
        </table>
      </div>
    `;
  }

  /* ---------- Render Shop Orders Table (Selected Shop Workspace) ---------- */
  function renderShopOrdersTable() {
    const host = document.getElementById("oasShopOrdersTableHost");
    if (!host) return;

    const orders = OAS_STATE.shopOrders;
    if (!orders || orders.length === 0) {
      host.innerHTML = `
        <div class="farm-empty-box" style="padding:32px 16px">
          <i class="fa-solid fa-box-open" style="font-size:2.2rem;color:#94a3b8;margin-bottom:10px"></i>
          <h4 style="margin:0 0 6px 0;font-size:1.05rem;color:#334155">No customer orders for this shop yet</h4>
          <p style="margin:0;font-size:0.83rem;color:#64748b">When farmers order fertilizers from this dealer, they will appear here with live notification alerts.</p>
        </div>
      `;
      return;
    }

    const rows = orders.map(ord => {
      const itemsText = (ord.items || []).map(it => `${esc(it.product_title)} (Qty: ${it.quantity})`).join(", ");
      const isCod = ord.payment_method === "cod";
      const isPaid = ord.payment_status === "paid" || ord.cash_collected === 1;

      return `
        <tr style="border-bottom:1px solid #f1f5f9">
          <td style="padding:12px 14px">
            <div style="font-weight:800;color:#0284c7;font-size:0.92rem">#${esc(ord.order_number)}</div>
            <div style="font-size:0.74rem;color:#64748b;margin-top:2px">${fmtDate(ord.created_at)}</div>
          </td>
          <td style="padding:12px 14px">
            <div style="font-weight:800;color:#0f172a;font-size:0.88rem">${esc(ord.farmer_name)}</div>
            <div style="font-size:0.75rem;color:#475569"><i class="fa-solid fa-phone" style="color:#0284c7"></i> ${esc(ord.farmer_phone)}</div>
            <div style="font-size:0.72rem;color:#64748b;max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(ord.delivery_address || '—')}</div>
          </td>
          <td style="padding:12px 14px;max-width:260px">
            <div style="font-size:0.84rem;color:#1e293b;font-weight:600">${itemsText || 'General Agricultural Inputs'}</div>
          </td>
          <td style="padding:12px 14px">
            <div style="font-size:0.92rem;font-weight:800;color:#16a34a">₹${Number(ord.total_amount).toLocaleString('en-IN')}</div>
            <div style="margin-top:3px">
              ${isCod ? `
                <span class="fd-chip ${isPaid ? 'green' : 'amber'} sm" style="font-size:0.68rem;font-weight:700">
                  <i class="fa-solid ${isPaid ? 'fa-circle-check' : 'fa-hand-holding-dollar'}"></i> ${isPaid ? 'COD: Cash Collected' : 'COD: Pay on Delivery'}
                </span>
              ` : `
                <span class="fd-chip green sm" style="font-size:0.68rem;font-weight:700"><i class="fa-solid fa-credit-card"></i> Online Paid</span>
              `}
            </div>
          </td>
          <td style="padding:12px 14px">
            <span class="fd-chip ${getStatusBadgeClass(ord.order_status)} sm" style="font-size:0.74rem;font-weight:700">
              ${esc(ord.order_status)}
            </span>
          </td>
          <td style="padding:12px 14px;text-align:right">
            <div style="display:inline-flex;gap:6px;align-items:center">
              <button type="button" class="fd-btn primary sm" onclick="window.oasOpenOrderDetailModal(${ord.id})" style="padding:6px 12px;font-size:0.78rem;font-weight:700;display:inline-flex;align-items:center;gap:5px">
                <i class="fa-solid fa-sliders"></i> Process &amp; Track
              </button>
            </div>
          </td>
        </tr>
      `;
    }).join("");

    host.innerHTML = `
      <div class="fd-tablewrap" style="overflow-x:auto">
        <table class="fd-table" style="width:100%;border-collapse:collapse">
          <thead>
            <tr style="background:#f8fafc;border-bottom:2px solid #e2e8f0;text-align:left;font-size:0.78rem;color:#475569;text-transform:uppercase">
              <th style="padding:10px 14px">Order ID</th>
              <th style="padding:10px 14px">Farmer &amp; Delivery Details</th>
              <th style="padding:10px 14px">Products Ordered</th>
              <th style="padding:10px 14px">Total &amp; Payment (COD)</th>
              <th style="padding:10px 14px">Status</th>
              <th style="padding:10px 14px;text-align:right">Actions</th>
            </tr>
          </thead>
          <tbody>
            ${rows}
          </tbody>
        </table>
      </div>
    `;
  }

  /* ---------- Orders Filter & View All Orders ---------- */
  window.oasHandleOrderSearch = function (q) {
    OAS_STATE.orderSearchQuery = q;
    applyOrderFilters();
  };

  window.oasFilterOrderStatus = function (st) {
    OAS_STATE.orderStatusFilter = st;
    const btns = document.querySelectorAll("#oasViewOrders .fd-btn.sm");
    btns.forEach(b => {
      if (b.textContent.toLowerCase() === st.toLowerCase()) {
        b.className = "fd-btn primary sm";
      } else if (["all", "active", "delivered", "cancelled"].includes(b.textContent.toLowerCase())) {
        b.className = "fd-btn ghost sm";
      }
    });
    applyOrderFilters();
  };

  function applyOrderFilters() {
    const q = (OAS_STATE.orderSearchQuery || "").toLowerCase().trim();
    const stFilter = OAS_STATE.orderStatusFilter;

    let list = [...OAS_STATE.orders];

    if (stFilter === "active") {
      list = list.filter(o => o.order_status !== "Delivered" && o.order_status !== "Cancelled");
    } else if (stFilter !== "all") {
      list = list.filter(o => o.order_status.toLowerCase() === stFilter.toLowerCase());
    }

    if (q) {
      list = list.filter(o => {
        const itemMatch = (o.items || []).some(it => (it.product_title || "").toLowerCase().includes(q) || (it.seller_name || "").toLowerCase().includes(q));
        return (
          (o.order_number || "").toLowerCase().includes(q) ||
          (o.farmer_name || "").toLowerCase().includes(q) ||
          (o.farmer_phone || "").includes(q) ||
          (o.delivery_address || "").toLowerCase().includes(q) ||
          itemMatch
        );
      });
    }

    OAS_STATE.filteredOrders = list;
    updateOrdersStats();
    renderAllOrdersTable();
  }

  function updateOrdersStats() {
    const totalEl = document.getElementById("oasStatTotalOrders");
    const activeEl = document.getElementById("oasStatActiveOrders");
    const delivEl = document.getElementById("oasStatDeliveredOrders");
    const codEl = document.getElementById("oasStatCodCollected");

    const all = OAS_STATE.orders;
    if (totalEl) totalEl.textContent = all.length;
    if (activeEl) activeEl.textContent = all.filter(o => o.order_status !== "Delivered" && o.order_status !== "Cancelled").length;
    if (delivEl) delivEl.textContent = all.filter(o => o.order_status === "Delivered").length;

    let codSum = 0;
    all.forEach(o => {
      if (o.payment_method === "cod" && (o.cash_collected === 1 || o.payment_status === "paid")) {
        codSum += Number(o.total_amount || 0);
      }
    });
    if (codEl) codEl.textContent = "₹" + codSum.toLocaleString("en-IN");
  }

  function renderAllOrdersTable() {
    const host = document.getElementById("oasAllOrdersTableHost");
    if (!host) return;

    const list = OAS_STATE.filteredOrders;
    if (!list || list.length === 0) {
      host.innerHTML = `
        <div class="farm-empty-box" style="padding:32px 16px">
          <i class="fa-solid fa-clipboard-list" style="font-size:2.2rem;color:#94a3b8;margin-bottom:10px"></i>
          <h4 style="margin:0 0 6px 0;font-size:1.05rem;color:#334155">No orders found</h4>
          <p style="margin:0;font-size:0.83rem;color:#64748b">Try searching with a different keyword or change the status filter.</p>
        </div>
      `;
      return;
    }

    const rows = list.map(ord => {
      const shopNames = [...new Set((ord.items || []).map(it => it.seller_name).filter(Boolean))].join(", ") || "Authorized Dealer";
      const itemsText = (ord.items || []).map(it => `${esc(it.product_title)} (Qty: ${it.quantity})`).join(", ");
      const isCod = ord.payment_method === "cod";
      const isPaid = ord.payment_status === "paid" || ord.cash_collected === 1;

      return `
        <tr style="border-bottom:1px solid #f1f5f9">
          <td style="padding:12px 14px">
            <div style="font-weight:800;color:#0284c7;font-size:0.92rem">#${esc(ord.order_number)}</div>
            <div style="font-size:0.74rem;color:#64748b;margin-top:2px">${fmtDate(ord.created_at)}</div>
          </td>
          <td style="padding:12px 14px">
            <div style="font-weight:800;color:#0f172a;font-size:0.88rem">${esc(ord.farmer_name)}</div>
            <div style="font-size:0.75rem;color:#475569"><i class="fa-solid fa-phone" style="color:#0284c7"></i> ${esc(ord.farmer_phone)}</div>
            <div style="font-size:0.72rem;color:#64748b;max-width:180px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(ord.delivery_address || '—')}</div>
          </td>
          <td style="padding:12px 14px">
            <div style="font-weight:700;color:#1e293b;font-size:0.86rem;display:flex;align-items:center;gap:6px">
              <i class="fa-solid fa-store" style="color:#16a34a"></i> ${esc(shopNames)}
            </div>
            <div style="font-size:0.75rem;color:#64748b;margin-top:2px;max-width:240px">${itemsText || 'General Agricultural Inputs'}</div>
          </td>
          <td style="padding:12px 14px">
            <div style="font-size:0.92rem;font-weight:800;color:#16a34a">₹${Number(ord.total_amount).toLocaleString('en-IN')}</div>
            <div style="margin-top:3px">
              ${isCod ? `
                <span class="fd-chip ${isPaid ? 'green' : 'amber'} sm" style="font-size:0.68rem;font-weight:700">
                  <i class="fa-solid ${isPaid ? 'fa-circle-check' : 'fa-hand-holding-dollar'}"></i> ${isPaid ? 'COD: Cash Collected' : 'COD: Pay on Delivery'}
                </span>
              ` : `
                <span class="fd-chip green sm" style="font-size:0.68rem;font-weight:700"><i class="fa-solid fa-credit-card"></i> Online Paid</span>
              `}
            </div>
          </td>
          <td style="padding:12px 14px">
            <span class="fd-chip ${getStatusBadgeClass(ord.order_status)} sm" style="font-size:0.74rem;font-weight:700">
              ${esc(ord.order_status)}
            </span>
          </td>
          <td style="padding:12px 14px;text-align:right">
            <button type="button" class="fd-btn primary sm" onclick="window.oasOpenOrderDetailModal(${ord.id})" style="padding:6px 14px;font-size:0.78rem;font-weight:700;display:inline-flex;align-items:center;gap:5px">
              <i class="fa-solid fa-sliders"></i> Order Details &amp; Tracking
            </button>
          </td>
        </tr>
      `;
    }).join("");

    host.innerHTML = `
      <div class="fd-tablewrap" style="overflow-x:auto">
        <table class="fd-table" style="width:100%;border-collapse:collapse">
          <thead>
            <tr style="background:#f8fafc;border-bottom:2px solid #e2e8f0;text-align:left;font-size:0.78rem;color:#475569;text-transform:uppercase">
              <th style="padding:10px 14px">Order ID</th>
              <th style="padding:10px 14px">Farmer Details</th>
              <th style="padding:10px 14px">Shop &amp; Products</th>
              <th style="padding:10px 14px">Total &amp; Payment (COD)</th>
              <th style="padding:10px 14px">Status</th>
              <th style="padding:10px 14px;text-align:right">Action</th>
            </tr>
          </thead>
          <tbody>
            ${rows}
          </tbody>
        </table>
      </div>
    `;
  }

  /* ---------- ORDER DETAILS & TRACKING MODAL ---------- */
  window.oasOpenOrderDetailModal = async function (orderId) {
    OAS_STATE.activeModalOrderId = orderId;
    const modalHost = document.getElementById("oasOrderDetailModalHost");
    if (!modalHost) return;

    modalHost.style.display = "block";
    modalHost.innerHTML = `
      <div style="position:fixed;inset:0;background:rgba(15,23,42,0.55);z-index:9999;display:flex;align-items:center;justify-content:center;padding:16px;backdrop-filter:blur(3px)">
        <div class="ag-panel" style="width:100%;max-width:820px;max-height:92vh;overflow-y:auto;background:#fff;border-radius:18px;padding:26px 30px;box-shadow:0 20px 40px rgba(0,0,0,0.2)">
          <div style="display:flex;align-items:center;justify-content:center;padding:30px">
            <i class="fa-solid fa-spinner fa-spin" style="font-size:2rem;color:#16a34a"></i>
          </div>
        </div>
      </div>
    `;

    try {
      const res = await api(`/api/farmer/marketplace/orders/${orderId}`);
      if (!res.ok || !res.data || !res.data.order) {
        modalHost.innerHTML = "";
        notify("error", "Could not load order details.");
        return;
      }

      const ord = res.data.order;
      const items = res.data.items || [];
      const history = res.data.status_history || [];

      renderOrderDetailModalContent(ord, items, history);
    } catch (err) {
      console.error("oasOpenOrderDetailModal error:", err);
      modalHost.innerHTML = "";
      notify("error", "Network error loading order modal.");
    }
  };

  function renderOrderDetailModalContent(ord, items, history) {
    const modalHost = document.getElementById("oasOrderDetailModalHost");
    if (!modalHost) return;

    const isCod = ord.payment_method === "cod";
    const isCashCollected = ord.cash_collected === 1 || ord.payment_status === "paid";
    const currentStepIdx = ORDER_STATUS_STEPS.findIndex(s => s.key === ord.order_status);

    const timelineStepsHtml = ORDER_STATUS_STEPS.map((st, idx) => {
      let isDone = false;
      let isCurrent = false;

      if (ord.order_status === "Cancelled") {
        isDone = false;
        isCurrent = false;
      } else if (currentStepIdx >= 0) {
        if (idx < currentStepIdx) isDone = true;
        if (idx === currentStepIdx) isCurrent = true;
      }

      let circleBg = "#e2e8f0";
      let circleColor = "#64748b";
      let circleBorder = "2px solid #cbd5e1";

      if (isDone) {
        circleBg = "#16a34a";
        circleColor = "#fff";
        circleBorder = "2px solid #16a34a";
      } else if (isCurrent) {
        circleBg = "#0284c7";
        circleColor = "#fff";
        circleBorder = "2px solid #0284c7";
      }

      return `
        <div style="flex:1;text-align:center;position:relative;min-width:90px">
          <div style="width:36px;height:36px;border-radius:50%;background:${circleBg};color:${circleColor};border:${circleBorder};display:grid;place-items:center;margin:0 auto 8px auto;font-size:0.95rem;transition:all 0.3s;box-shadow:${isCurrent ? '0 0 0 4px rgba(2,132,199,0.2)' : 'none'}">
            <i class="fa-solid ${isDone ? 'fa-check' : st.icon}"></i>
          </div>
          <div style="font-size:0.76rem;font-weight:${isCurrent ? '800' : '600'};color:${isCurrent ? '#0284c7' : (isDone ? '#16a34a' : '#64748b')}">
            ${st.label}
          </div>
        </div>
      `;
    }).join("");

    const itemsHtml = items.map(it => {
      let imgSrc = it.image_url || (it.image_available ? (typeof tokenUrl === "function" ? tokenUrl(`/api/farmer/marketplace/listings/${it.listing_id}/image`) : `/api/farmer/marketplace/listings/${it.listing_id}/image`) : "");

      return `
        <div style="display:flex;align-items:center;justify-content:space-between;padding:10px 14px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;margin-bottom:8px">
          <div style="display:flex;align-items:center;gap:12px">
            <div style="width:42px;height:42px;border-radius:8px;background:#fff;border:1px solid #cbd5e1;display:grid;place-items:center;overflow:hidden">
              ${imgSrc ? `<img src="${esc(imgSrc)}" style="width:100%;height:100%;object-fit:cover">` : `<i class="fa-solid fa-flask" style="color:#16a34a"></i>`}
            </div>
            <div>
              <div style="font-weight:800;font-size:0.9rem;color:#0f172a">${esc(it.product_title)}</div>
              <div style="font-size:0.75rem;color:#64748b">
                <b>Dealer:</b> ${esc(it.seller_name || 'Agri Store')} &bull; Qty: <b>${it.quantity}</b> ${esc(it.package_size || 'Bags')} &bull; ₹${Number(it.unit_price).toLocaleString('en-IN')} each
              </div>
            </div>
          </div>
          <div style="font-size:0.92rem;font-weight:800;color:#16a34a">
            ₹${Number(it.subtotal || (it.unit_price * it.quantity)).toLocaleString('en-IN')}
          </div>
        </div>
      `;
    }).join("");

    const historyHtml = history.map(h => {
      return `
        <div style="display:flex;gap:12px;padding:8px 0;border-bottom:1px dashed #e2e8f0;font-size:0.82rem">
          <div style="min-width:130px;color:#64748b;font-size:0.76rem">
            <i class="fa-regular fa-clock"></i> ${fmtDate(h.created_at)}
          </div>
          <div>
            <span class="fd-chip ${getStatusBadgeClass(h.status)} sm" style="font-size:0.68rem;font-weight:700">${esc(h.status)}</span>
            <span style="color:#0f172a;margin-left:6px">${esc(h.notes || 'Status updated')}</span>
            <small style="color:#64748b;margin-left:6px">(${esc(h.updated_by_role || 'Staff')}: ${esc(h.updated_by_name || 'Officer')})</small>
          </div>
        </div>
      `;
    }).join("");

    modalHost.innerHTML = `
      <div style="position:fixed;inset:0;background:rgba(15,23,42,0.6);z-index:9999;display:flex;align-items:center;justify-content:center;padding:16px;backdrop-filter:blur(3px)">
        <div class="ag-panel" style="width:100%;max-width:840px;max-height:92vh;overflow-y:auto;background:#fff;border-radius:18px;padding:26px 30px;box-shadow:0 20px 40px rgba(0,0,0,0.2)">
          
          <!-- Modal Header -->
          <div style="display:flex;align-items:flex-start;justify-content:space-between;border-bottom:1px solid #e2e8f0;padding-bottom:16px;margin-bottom:20px">
            <div>
              <div style="display:flex;align-items:center;gap:10px;margin-bottom:4px">
                <span class="fd-chip ${getStatusBadgeClass(ord.order_status)}" style="font-weight:800;font-size:0.85rem">
                  ${esc(ord.order_status)}
                </span>
                <span style="font-size:0.82rem;color:#64748b">Placed on ${fmtDate(ord.created_at)}</span>
              </div>
              <h2 style="margin:0;font-size:1.4rem;font-weight:900;color:#0f172a">
                Order <span style="color:#0284c7">#${esc(ord.order_number)}</span>
              </h2>
            </div>
            <button type="button" class="fd-btn ghost sm" onclick="window.oasCloseOrderDetailModal()" style="border-radius:50%;width:34px;height:34px;padding:0;display:grid;place-items:center">
              <i class="fa-solid fa-xmark" style="font-size:1.1rem"></i>
            </button>
          </div>

          <!-- Farmer & Delivery Information -->
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;background:#f8fafc;padding:14px 18px;border-radius:12px;border:1px solid #e2e8f0;margin-bottom:20px">
            <div>
              <div style="font-size:0.75rem;font-weight:700;color:#64748b;text-transform:uppercase">Farmer Contact</div>
              <div style="font-size:0.95rem;font-weight:800;color:#0f172a;margin-top:2px">${esc(ord.farmer_name)}</div>
              <div style="font-size:0.82rem;color:#0284c7;margin-top:2px">
                <i class="fa-solid fa-phone"></i> <a href="tel:${esc(ord.farmer_phone)}" style="color:#0284c7;text-decoration:none;font-weight:700">${esc(ord.farmer_phone)}</a>
              </div>
            </div>
            <div>
              <div style="font-size:0.75rem;font-weight:700;color:#64748b;text-transform:uppercase">Delivery Location</div>
              <div style="font-size:0.84rem;color:#1e293b;margin-top:2px;line-height:1.4">
                <i class="fa-solid fa-location-dot" style="color:#ea580c"></i> ${esc(ord.delivery_address || 'Handigund, Raibag')}
              </div>
            </div>
          </div>

          <!-- Step-by-Step Order Progress Timeline -->
          <div style="margin-bottom:24px;background:#ffffff;border:1px solid #e2e8f0;border-radius:14px;padding:18px 20px">
            <h4 style="margin:0 0 16px 0;font-size:0.95rem;font-weight:800;color:#0f172a;display:flex;align-items:center;gap:8px">
              <i class="fa-solid fa-bars-progress" style="color:#0284c7"></i> 6-Step Order Fulfillment Timeline
            </h4>
            
            <div style="display:flex;justify-content:space-between;align-items:flex-start;position:relative;margin-bottom:8px">
              <div style="position:absolute;top:18px;left:5%;right:5%;height:3px;background:#e2e8f0;z-index:1"></div>
              ${timelineStepsHtml}
            </div>

            ${ord.order_status === "Cancelled" ? `
              <div style="margin-top:12px;background:#fee2e2;border:1px solid #fca5a5;border-radius:8px;padding:8px 14px;color:#991b1b;font-size:0.82rem;display:flex;align-items:center;gap:8px">
                <i class="fa-solid fa-triangle-exclamation"></i>
                <b>Notice:</b> This order is cancelled. Stock inventory has been automatically restored.
              </div>
            ` : ''}
          </div>

          <!-- Cash on Delivery (COD) Management Section -->
          <div style="margin-bottom:24px;background:linear-gradient(135deg,#f0fdf4 0%,#ecfdf5 100%);border:1px solid #86efac;border-radius:14px;padding:16px 20px;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap">
            <div>
              <div style="font-size:0.75rem;font-weight:700;color:#15803d;text-transform:uppercase">
                Payment Method &bull; Cash on Delivery (COD)
              </div>
              <div style="font-size:1.25rem;font-weight:900;color:#0f172a;margin-top:2px">
                Total Payable: <span style="color:#16a34a">₹${Number(ord.total_amount).toLocaleString('en-IN')}</span>
              </div>
              <div style="font-size:0.82rem;margin-top:3px;color:#475569">
                Status: 
                ${isCashCollected ? `
                  <b style="color:#16a34a"><i class="fa-solid fa-circle-check"></i> Cash Collected on Delivery</b>
                  ${ord.cash_collected_at ? `<small style="color:#64748b">(${fmtDate(ord.cash_collected_at)})</small>` : ''}
                ` : `
                  <b style="color:#d97706"><i class="fa-solid fa-clock"></i> Cash Collection Pending</b>
                `}
              </div>
            </div>

            <div style="display:flex;gap:10px">
              <button type="button" class="fd-btn ${isCashCollected ? 'ghost' : 'primary'} sm" onclick="window.oasToggleOrderCashCollected(${ord.id}, ${isCashCollected ? 0 : 1})" style="padding:9px 18px;font-weight:700;display:inline-flex;align-items:center;gap:6px">
                <i class="fa-solid ${isCashCollected ? 'fa-rotate-left' : 'fa-hand-holding-dollar'}"></i>
                ${isCashCollected ? 'Revert to Cash Pending' : 'Record Cash as Collected'}
              </button>
            </div>
          </div>

          <!-- Ordered Products List -->
          <div style="margin-bottom:24px">
            <h4 style="margin:0 0 10px 0;font-size:0.95rem;font-weight:800;color:#0f172a;display:flex;align-items:center;gap:8px">
              <i class="fa-solid fa-basket-shopping" style="color:#16a34a"></i> Ordered Fertilizers &amp; Input Items
            </h4>
            ${itemsHtml}
          </div>

          <!-- Officer Status Update Action Form -->
          <div class="ag-panel" style="padding:18px 20px;border-radius:12px;background:#f8fafc;margin-bottom:24px">
            <h4 style="margin:0 0 12px 0;font-size:0.95rem;font-weight:800;color:#0f172a;display:flex;align-items:center;gap:8px">
              <i class="fa-solid fa-arrows-spin" style="color:#0284c7"></i> Update Order Status Step
            </h4>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">
              <div>
                <label style="font-weight:700;font-size:0.82rem;color:#334155;margin-bottom:4px;display:block">New Status Step</label>
                <select id="oasModalStatusSelect" class="ag-input" style="width:100%">
                  ${ORDER_STATUS_STEPS.map(s => `
                    <option value="${s.key}" ${s.key === ord.order_status ? 'selected' : ''}>${s.label}</option>
                  `).join("")}
                  <option value="Cancelled" ${ord.order_status === 'Cancelled' ? 'selected' : ''}>Cancelled (Restores Stock)</option>
                </select>
              </div>

              <div>
                <label style="font-weight:700;font-size:0.82rem;color:#334155;margin-bottom:4px;display:block">Officer Notes / Update Comment</label>
                <input type="text" id="oasModalStatusNotes" class="ag-input" placeholder="e.g. Dispatched from dealer warehouse / Out for delivery" style="width:100%">
              </div>
            </div>

            <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:14px">
              <button type="button" id="oasModalUpdateBtn" class="fd-btn primary sm" onclick="window.oasSubmitOrderStatusUpdate(${ord.id})" style="padding:8px 20px;font-weight:700;display:inline-flex;align-items:center;gap:6px">
                <i class="fa-solid fa-floppy-disk"></i> Update Order Status Now
              </button>
            </div>
          </div>

          <!-- Status Tracking History & Audit Log -->
          <div>
            <h4 style="margin:0 0 10px 0;font-size:0.9rem;font-weight:800;color:#0f172a;display:flex;align-items:center;gap:8px">
              <i class="fa-solid fa-clock-rotate-left" style="color:#64748b"></i> Status Tracking History &amp; Timestamps
            </h4>
            <div style="background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:12px 16px;max-height:180px;overflow-y:auto">
              ${historyHtml || '<div style="color:#64748b;font-size:0.82rem">No tracking events recorded yet.</div>'}
            </div>
          </div>

        </div>
      </div>
    `;
  }

  window.oasCloseOrderDetailModal = function () {
    const modalHost = document.getElementById("oasOrderDetailModalHost");
    if (modalHost) {
      modalHost.style.display = "none";
      modalHost.innerHTML = "";
    }
    OAS_STATE.activeModalOrderId = null;
  };

  /* ---------- Update Order Status from Modal ---------- */
  window.oasSubmitOrderStatusUpdate = async function (orderId) {
    const select = document.getElementById("oasModalStatusSelect");
    const notesInput = document.getElementById("oasModalStatusNotes");
    const btn = document.getElementById("oasModalUpdateBtn");

    if (!select) return;
    const newStatus = select.value;
    const notes = notesInput ? notesInput.value.trim() : "";

    if (btn) {
      btn.disabled = true;
      btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Updating...`;
    }

    try {
      const res = await api(`/api/officer/marketplace/orders/${orderId}/status`, {
        method: "PUT",
        body: JSON.stringify({ status: newStatus, notes })
      });

      if (res.ok) {
        notify("success", `Order status updated to '${newStatus}'.`);
        triggerFarmerSync();
        // Refresh modal & lists
        await window.oasOpenOrderDetailModal(orderId);
        await fetchAllOrders();
        await fetchNotifications();
        if (OAS_STATE.selectedShop) {
          await fetchShopOrders(OAS_STATE.selectedShop.id);
        }
      } else {
        notify("error", (res.data && res.data.error) || "Could not update status.");
      }
    } catch (err) {
      console.error("oasSubmitOrderStatusUpdate error:", err);
      notify("error", "Network error updating order status.");
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.innerHTML = `<i class="fa-solid fa-floppy-disk"></i> Update Order Status Now`;
      }
    }
  };

  /* ---------- Toggle Cash on Delivery Status ---------- */
  window.oasToggleOrderCashCollected = async function (orderId, targetCollected) {
    try {
      const res = await api(`/api/officer/marketplace/orders/${orderId}/payment`, {
        method: "PUT",
        body: JSON.stringify({
          cash_collected: targetCollected,
          notes: targetCollected === 1 ? "Cash Collected on Delivery by Officer" : "Cash marked pending"
        })
      });

      if (res.ok) {
        notify("success", targetCollected === 1 ? "✓ Cash recorded as collected." : "Payment status reset to pending.");
        triggerFarmerSync();
        await window.oasOpenOrderDetailModal(orderId);
        await fetchAllOrders();
        await fetchNotifications();
        if (OAS_STATE.selectedShop) {
          await fetchShopOrders(OAS_STATE.selectedShop.id);
        }
      } else {
        notify("error", (res.data && res.data.error) || "Could not update payment status.");
      }
    } catch (err) {
      console.error("oasToggleOrderCashCollected error:", err);
      notify("error", "Network error updating payment.");
    }
  };

})();
