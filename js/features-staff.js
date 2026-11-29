/* Officer/Admin operational views for the database-backed Marketplace and Forum. */
(function () {
  const sfEsc = (value) => { const el = document.createElement('div'); el.textContent = value == null ? '' : String(value); return el.innerHTML; };
  const sfDate = (value) => value ? String(value).replace('T', ' ').slice(0, 16) : '—';
  const sfToast = (type, message) => typeof toast === 'function' && toast(type, message);
  const sfEmpty = (title, message, icon) => '<div class="ag-empty"><i class="fa-solid ' + (icon || 'fa-seedling') + '"></i><h3>' + sfEsc(title) + '</h3><p>' + sfEsc(message) + '</p></div>';
  const sfError = (message) => '<div class="ag-inline-error"><i class="fa-solid fa-triangle-exclamation"></i> ' + sfEsc(message) + '</div>';
  let marketplaceRows = [];

  function staffHeader(icon, title, text) {
    return '<div class="ag-panel-title"><i class="fa-solid ' + icon + '"></i><div><h2>' + sfEsc(title) + '</h2><p>' + sfEsc(text) + '</p></div></div>';
  }

  window.staffMarketplacePage = function () {
    return '<section class="ag-panel">' + staffHeader('fa-store', 'Marketplace listing management', 'Create, update or withdraw persistent listings. Farmers can browse, compare prices, submit purchase requests and contact providers directly.') +
      '<form id="staffListingForm" class="ag-form"><input id="staffListingId" type="hidden">' +
      '<label>Listing title *<input id="staffListingTitle" class="ag-input" required minlength="3" placeholder="e.g. Neem Coated Urea (45 kg Bag)"></label>' +
      '<label>Category *<input id="staffListingCategory" class="ag-input" required minlength="2" placeholder="e.g. Fertilizers, Seeds, Organic Fertilizers..."></label>' +
      '<label>Brand / Manufacturer<input id="staffListingBrand" class="ag-input" placeholder="e.g. IFFCO, KRIBHCO, KisanKraft..."></label>' +
      '<label>Package Size<input id="staffListingPackageSize" class="ag-input" placeholder="e.g. 45 kg Bag, 50 kg Bag, 1 Litre..."></label>' +
      '<label>Seller / provider name *<input id="staffListingSeller" class="ag-input" required minlength="2"></label>' +
      '<label>Seller contact phone<input id="staffListingContact" class="ag-input" placeholder="e.g. +91 94801 23451"></label>' +
      '<label>Location / Village *<input id="staffListingLocation" class="ag-input" required minlength="2" placeholder="e.g. Handigund"></label>' +
      '<label>Taluk<input id="staffListingTaluk" class="ag-input" placeholder="e.g. Raibag"></label>' +
      '<label>District<input id="staffListingDistrict" class="ag-input" placeholder="e.g. Belagavi"></label>' +
      '<label>State<input id="staffListingState" class="ag-input" value="Karnataka"></label>' +
      '<label>Seller Type<select id="staffListingSellerType" class="ag-input"><option value="certified_dealer">Certified Dealer</option><option value="cooperative_society">Cooperative Society / PKPS</option><option value="govt_agency">Government Agency / RSK</option><option value="fpo">Farmer Producer Org (FPO)</option><option value="farmer">Farmer Direct</option></select></label>' +
      '<label>Available Quantity<input id="staffListingQuantity" class="ag-input" placeholder="e.g. 350"></label>' +
      '<label>Quantity Unit<input id="staffListingUnit" class="ag-input" placeholder="Bags, Bottles, Units..."></label>' +
      '<label>Minimum price (₹)<input id="staffListingMin" class="ag-input" min="0" step="any" type="number" placeholder="e.g. 242.00"></label>' +
      '<label>Maximum price (₹)<input id="staffListingMax" class="ag-input" min="0" step="any" type="number" placeholder="e.g. 242.00"></label>' +
      '<label>Price unit<input id="staffListingPriceUnit" class="ag-input" placeholder="45 kg Bag, 50 kg Bag, Unit..."></label>' +
      '<label>Price Type<select id="staffListingPriceType" class="ag-input"><option value="statutory_mrp">Statutory MRP (FCO/Govt)</option><option value="retail_price">Retail Price</option><option value="fpo_price">FPO Producer Price</option><option value="subsidized_price">Subsidized Price (Govt Scheme)</option><option value="seller_price">Direct Seller Price</option></select></label>' +
      '<label>Price Source<input id="staffListingPriceSource" class="ag-input" placeholder="e.g. Department of Fertilizers (GoI FCO Statutory MRP)"></label>' +
      '<label>Official Reference URL<input id="staffListingOfficialUrl" class="ag-input" type="url" placeholder="https://www.fert.nic.in"></label>' +
      '<label>Availability<select id="staffListingAvailability" class="ag-input"><option value="available">In Stock (Available)</option><option value="limited">Limited Stock</option><option value="unavailable">Out of Stock</option></select></label>' +
      '<label class="ag-check"><input id="staffListingVerified" type="checkbox"> Mark as Verified Official Listing</label>' +
      '<label>Listing image (optional)<input id="staffListingImage" class="ag-input" type="file" accept="image/jpeg,image/png,image/webp"><small>JPG, PNG or WEBP; maximum 5 MB.</small></label>' +
      '<label class="ag-span2">Nutrient Composition / Grade<input id="staffListingComposition" class="ag-input" placeholder="e.g. 46% Nitrogen (N) Neem Coated Prilled"></label>' +
      '<label class="ag-span2">Description *<textarea id="staffListingDescription" class="ag-input" rows="3" required minlength="5" placeholder="Accurate product specifications, usage guidance, and provider information."></textarea></label>' +
      '<div class="ag-form-action"><button class="fd-btn primary" type="submit"><i class="fa-solid fa-floppy-disk"></i> Save listing</button><button id="staffListingCancel" class="fd-btn ghost sm" type="button" style="display:none">Cancel edit</button></div>' +
      '</form></section>' +
      '<section class="ag-panel">' + staffHeader('fa-solid fa-list', 'Stored listings', 'All unpublished, published and unavailable records are shown to authorised staff.') + '<div id="staffListingRows">' + sfEmpty('Loading listings', 'Loading persistent listing records…', 'fa-spinner fa-spin') + '</div></section>' +
      '<section class="ag-panel" style="margin-top:20px;">' + staffHeader('fa-solid fa-truck-fast', 'Marketplace Orders & Dispatch Management', 'Review orders placed by farmers, monitor payment statuses, and update dispatch or delivery milestones.') + '<div id="staffOrderRows">' + sfEmpty('Loading orders', 'Loading customer order records…', 'fa-spinner fa-spin') + '</div></section>';
  };

  function listingTable(rows) {
    if (!rows.length) return sfEmpty('No marketplace listings', 'Create the first real listing when provider information is available.', 'fa-store');
    return '<div class="fd-tablewrap"><table class="fd-table"><thead><tr><th>Listing</th><th>Provider / location</th><th>Price & availability</th><th>Status</th><th>Updated</th><th></th></tr></thead><tbody>' + rows.map((row) => '<tr><td><b>' + sfEsc(row.title) + '</b><br><small>' + sfEsc(row.category) + (row.brand ? ' • ' + sfEsc(row.brand) : '') + '</small></td><td>' + sfEsc(row.seller_name) + '<br><small>' + sfEsc(row.location_name) + (row.district ? ', ' + sfEsc(row.district) : '') + '</small></td><td>' + sfEsc(row.price_min == null && row.price_max == null ? 'Not provided' : '₹' + (row.price_min == null ? row.price_max : row.price_min) + (row.price_max != null && row.price_max !== row.price_min ? '–₹' + row.price_max : '') + (row.price_unit ? ' / ' + row.price_unit : (row.package_size ? ' / ' + row.package_size : ''))) + '<br><small>' + sfEsc(row.availability) + '</small></td><td><span class="ag-neutral">' + sfEsc(row.status) + '</span>' + (row.verified ? ' <span class="ag-verified">Verified</span>' : '') + '</td><td>' + sfEsc(sfDate(row.updated_at || row.created_at)) + '</td><td><button class="fd-btn ghost sm" data-staff-listing-edit="' + row.id + '">Edit</button><button class="fd-btn ghost sm danger" data-staff-listing-delete="' + row.id + '">Withdraw</button></td></tr>').join('') + '</tbody></table></div>';
  }

  async function loadStaffMarketplace() {
    const result = await api('/api/officer/marketplace/listings'); const host = document.getElementById('staffListingRows'); if (!host) return;
    if (!result.ok) { host.innerHTML = sfError(result.data.error || 'Marketplace records could not be loaded.'); return; }
    marketplaceRows = result.data.listings || []; host.innerHTML = listingTable(marketplaceRows);
    host.querySelectorAll('[data-staff-listing-edit]').forEach((button) => button.onclick = () => fillListingForm(marketplaceRows.find((row) => String(row.id) === button.dataset.staffListingEdit)));
    host.querySelectorAll('[data-staff-listing-delete]').forEach((button) => button.onclick = () => deleteListing(button.dataset.staffListingDelete));
  }

  async function loadStaffOrders() {
    const host = document.getElementById('staffOrderRows');
    if (!host) return;
    const res = await api('/api/officer/marketplace/orders');
    if (!res.ok) {
      host.innerHTML = sfError(res.data.error || 'Failed to load customer orders.');
      return;
    }
    const orders = res.data.orders || [];
    if (!orders.length) {
      host.innerHTML = sfEmpty('No customer orders yet', 'When farmers place marketplace orders, they will appear here with dispatch and delivery controls.', 'fa-truck-fast');
      return;
    }

    const statuses = [
      'Order Placed', 'Payment Pending', 'Payment Confirmed',
      'Preparing', 'Shipped', 'Out for Delivery', 'Delivered', 'Cancelled'
    ];

    host.innerHTML =
      '<div class="fd-tablewrap"><table class="fd-table"><thead><tr>' +
        '<th>Order #</th><th>Farmer / Phone</th><th>Delivery Village</th><th>Items</th><th>Total</th><th>Payment</th><th>Status</th><th>Update Status</th>' +
      '</tr></thead><tbody>' +
      orders.map((ord) => {
        const itemsText = (ord.items || []).map((x) => sfEsc(x.product_title) + ' (x' + x.quantity + ')').join('<br>');
        const optionsHtml = statuses.map((st) => '<option value="' + st + '"' + (ord.order_status === st ? ' selected' : '') + '>' + st + '</option>').join('');
        const statusKey = (ord.order_status || 'Order Placed').toLowerCase().replace(/\s+/g, '-');
        return (
          '<tr>' +
            '<td><b>#' + sfEsc(ord.order_number) + '</b><br><small>' + sfEsc(sfDate(ord.created_at)) + '</small></td>' +
            '<td><b>' + sfEsc(ord.farmer_name) + '</b><br><small>' + sfEsc(ord.farmer_phone) + '</small></td>' +
            '<td>' + sfEsc(ord.delivery_address) + '<br><small>' + sfEsc(ord.taluk || '') + (ord.pincode ? ' - ' + sfEsc(ord.pincode) : '') + '</small></td>' +
            '<td><small>' + itemsText + '</small></td>' +
            '<td><b>₹' + Number(ord.total_amount).toLocaleString('en-IN') + '</b></td>' +
            '<td><span class="ag-neutral">' + (ord.payment_method === 'cod' ? 'Cash on Delivery' : 'Online (' + ord.payment_status + ')') + '</span></td>' +
            '<td><span class="ag-status-pill ' + statusKey + '">' + sfEsc(ord.order_status) + '</span></td>' +
            '<td>' +
              '<select class="ag-input" style="padding:4px 8px;font-size:0.75rem;" data-staff-order-status="' + ord.id + '">' +
                optionsHtml +
              '</select>' +
            '</td>' +
          '</tr>'
        );
      }).join('') +
      '</tbody></table></div>';

    host.querySelectorAll('[data-staff-order-status]').forEach((sel) => {
      sel.onchange = async () => {
        const id = sel.dataset.staffOrderStatus;
        const newStatus = sel.value;
        const upRes = await api('/api/officer/marketplace/orders/' + id + '/status', {
          method: 'PUT',
          body: JSON.stringify({ status: newStatus }),
        });
        if (upRes.ok) {
          sfToast('success', 'Order #' + id + ' status updated to ' + newStatus);
          loadStaffOrders();
        } else {
          sfToast('error', upRes.data.error || 'Failed to update order status');
        }
      };
    });
  }

  function fillListingForm(row) {
    if (!row) return; const form = document.getElementById('staffListingForm'); if (!form) return;
    const assign = (id, key) => { const el = document.getElementById(id); if (el) el.value = row[key] == null ? '' : row[key]; };
    assign('staffListingId', 'id'); assign('staffListingTitle', 'title'); assign('staffListingCategory', 'category');
    assign('staffListingBrand', 'brand'); assign('staffListingPackageSize', 'package_size');
    assign('staffListingSeller', 'seller_name'); assign('staffListingContact', 'seller_contact');
    assign('staffListingLocation', 'location_name'); assign('staffListingTaluk', 'taluk');
    assign('staffListingDistrict', 'district'); assign('staffListingState', 'state');
    assign('staffListingSellerType', 'seller_type'); assign('staffListingQuantity', 'quantity');
    assign('staffListingUnit', 'unit'); assign('staffListingMin', 'price_min'); assign('staffListingMax', 'price_max');
    assign('staffListingPriceUnit', 'price_unit'); assign('staffListingPriceType', 'price_type');
    assign('staffListingPriceSource', 'price_source'); assign('staffListingOfficialUrl', 'official_source_url');
    assign('staffListingComposition', 'composition'); assign('staffListingDescription', 'description');
    assign('staffListingAvailability', 'availability');
    const verEl = document.getElementById('staffListingVerified'); if (verEl) verEl.checked = !!row.verified;
    document.getElementById('staffListingCancel').style.display = ''; form.scrollIntoView({ behavior: 'smooth', block: 'center' });
  }
  function resetListingForm() { const form = document.getElementById('staffListingForm'); if (!form) return; form.reset(); document.getElementById('staffListingId').value = ''; document.getElementById('staffListingCancel').style.display = 'none'; }
  async function deleteListing(id) { if (!window.confirm('Withdraw this marketplace listing from active views?')) return; const result = await api('/api/officer/marketplace/listings/' + id, { method: 'DELETE' }); if (!result.ok) { sfToast('error', result.data.error || 'Listing could not be withdrawn.'); return; } sfToast('success', result.data.message); try { localStorage.setItem('agri_data_updated', Date.now().toString()); } catch (e) {} loadStaffMarketplace(); }
  function wireStaffMarketplace() {
    const form = document.getElementById('staffListingForm'); if (!form || form.dataset.bound) return; form.dataset.bound = 'true';
    form.addEventListener('submit', async (event) => {
      event.preventDefault(); const id = document.getElementById('staffListingId').value;
      const getVal = (i) => { const el = document.getElementById(i); return el ? el.value.trim() : ''; };
      const payload = {
        title: getVal('staffListingTitle'),
        category: getVal('staffListingCategory'),
        brand: getVal('staffListingBrand'),
        package_size: getVal('staffListingPackageSize'),
        seller_name: getVal('staffListingSeller'),
        seller_contact: getVal('staffListingContact'),
        location_name: getVal('staffListingLocation'),
        taluk: getVal('staffListingTaluk'),
        district: getVal('staffListingDistrict'),
        state: getVal('staffListingState'),
        seller_type: getVal('staffListingSellerType'),
        quantity: getVal('staffListingQuantity'),
        unit: getVal('staffListingUnit'),
        price_min: getVal('staffListingMin'),
        price_max: getVal('staffListingMax'),
        price_unit: getVal('staffListingPriceUnit'),
        price_type: getVal('staffListingPriceType'),
        price_source: getVal('staffListingPriceSource'),
        official_source_url: getVal('staffListingOfficialUrl'),
        composition: getVal('staffListingComposition'),
        availability: getVal('staffListingAvailability'),
        verified: document.getElementById('staffListingVerified').checked,
        description: getVal('staffListingDescription')
      };
      const result = await api(id ? '/api/officer/marketplace/listings/' + id : '/api/officer/marketplace/listings', { method: id ? 'PUT' : 'POST', body: JSON.stringify(payload) });
      if (!result.ok) { sfToast('error', result.data.error || 'Listing could not be saved.'); return; }
      const listingId = id || result.data.id;
      const image = document.getElementById('staffListingImage').files[0];
      if (image && listingId) {
        const upload = new FormData(); upload.append('image', image); const headers = {};
        const token = typeof getToken === 'function' ? getToken() : null; if (token) headers.Authorization = 'Bearer ' + token;
        const raw = await fetch((typeof API_BASE === 'string' ? API_BASE : '') + '/api/officer/marketplace/listings/' + listingId + '/image', { method: 'POST', headers, body: upload });
        const imageResult = await raw.json().catch(() => ({}));
        if (!raw.ok) { sfToast('error', 'Listing saved, but its image was not uploaded: ' + (imageResult.error || 'upload failed')); }
      }
      sfToast('success', result.data.message); try { localStorage.setItem('agri_data_updated', Date.now().toString()); } catch (e) {} resetListingForm(); loadStaffMarketplace();
    });
    document.getElementById('staffListingCancel').onclick = resetListingForm;
    loadStaffMarketplace();
    loadStaffOrders();
  }

  window.staffForumPage = function (admin) {
    if (admin) return '<section class="ag-panel">' + staffHeader('fa-shield-halved', 'Community moderation queue', 'Review reports from authenticated community members. Actions are persisted and audited.') + '<div id="staffForumReports">' + sfEmpty('Loading reports', 'Loading pending moderation reports…', 'fa-spinner fa-spin') + '</div></section>';
    return '<section class="ag-panel">' + staffHeader('fa-comments', 'Community discussions', 'Open an active discussion to add an authenticated Officer response. It will be labelled Official Guidance to farmers.') + '<div id="staffForumPosts">' + sfEmpty('Loading discussions', 'Loading stored community discussions…', 'fa-spinner fa-spin') + '</div></section>';
  };

  async function loadOfficerForum() {
    const result = await api('/api/farmer/forum/posts?sort=recent'); const host = document.getElementById('staffForumPosts'); if (!host) return;
    if (!result.ok) { host.innerHTML = sfError(result.data.error || 'Forum posts could not be loaded.'); return; }
    const posts = result.data.posts || []; host.innerHTML = posts.length ? '<div class="ag-guide-list">' + posts.map((post) => '<button class="ag-guide-item" type="button" data-staff-forum-post="' + post.id + '"><span><i class="fa-solid fa-comments"></i></span><div><b>' + sfEsc(post.title) + '</b><small>' + sfEsc(post.category + ' · ' + post.farmer_name + ' · ' + post.reply_count + ' replies') + '</small></div><i class="fa-solid fa-chevron-right"></i></button>').join('') + '</div>' : sfEmpty('No active discussions', 'There are no community discussions requiring a response.', 'fa-comments'); host.querySelectorAll('[data-staff-forum-post]').forEach((button) => button.onclick = () => openOfficerForumPost(button.dataset.staffForumPost));
  }
  async function openOfficerForumPost(id) { const result = await api('/api/farmer/forum/posts/' + id); if (!result.ok) { sfToast('error', result.data.error || 'Discussion could not be opened.'); return; } const data = result.data; const dialog = document.createElement('div'); dialog.className = 'ag-modal'; dialog.id = 'staffForumModal'; dialog.innerHTML = '<div class="ag-modal-dialog"><header><h2>Officer guidance</h2><button class="ag-modal-close" type="button"><i class="fa-solid fa-xmark"></i></button></header><div class="ag-modal-content"><article class="ag-forum-detail"><span class="ag-category">' + sfEsc(data.post.category) + '</span><h2>' + sfEsc(data.post.title) + '</h2><p>' + sfEsc(data.post.content) + '</p></article><div class="ag-replies">' + (data.replies || []).map((reply) => '<article class="ag-reply"><header><b>' + sfEsc(reply.user_name) + '</b>' + (reply.is_official ? '<span class="ag-verified">Official Guidance</span>' : '') + '</header><p>' + sfEsc(reply.content) + '</p></article>').join('') + '</div><form id="staffOfficialReply" class="ag-reply-form"><label>Official Guidance<textarea id="staffOfficialReplyText" class="ag-input" rows="5" minlength="5" required placeholder="Provide only approved, evidence-based guidance. Your role will be visibly labelled."></textarea></label><button class="fd-btn primary" type="submit">Post Official Guidance</button></form></div></div>'; document.body.appendChild(dialog); const close = () => dialog.remove(); dialog.querySelector('.ag-modal-close').onclick = close; dialog.addEventListener('click', (event) => { if (event.target === dialog) close(); }); dialog.querySelector('#staffOfficialReply').onsubmit = async (event) => { event.preventDefault(); const res = await api('/api/farmer/forum/posts/' + id + '/replies', { method: 'POST', body: JSON.stringify({ content: dialog.querySelector('#staffOfficialReplyText').value.trim() }) }); if (!res.ok) { sfToast('error', res.data.error || 'Response could not be saved.'); return; } close(); sfToast('success', res.data.message); loadOfficerForum(); }; }
  function wireOfficerForum() { if (!document.getElementById('staffForumPosts')) return; loadOfficerForum(); }

  async function loadAdminForumReports() { const result = await api('/api/admin/forum/reports'); const host = document.getElementById('staffForumReports'); if (!host) return; if (!result.ok) { host.innerHTML = sfError(result.data.error || 'Moderation reports could not be loaded.'); return; } const reports = result.data.reports || []; host.innerHTML = reports.length ? '<div class="fd-tablewrap"><table class="fd-table"><thead><tr><th>Reported content</th><th>Reason</th><th>Reporter</th><th>Submitted</th><th>Action</th></tr></thead><tbody>' + reports.map((report) => '<tr><td><b>' + sfEsc(report.reply_id ? 'Reply on: ' + (report.post_title || 'discussion') : report.post_title || 'Deleted discussion') + '</b><br><small>' + sfEsc(report.reply_id ? report.reply_content || '' : '') + '</small></td><td>' + sfEsc(report.reason) + '</td><td>' + sfEsc(report.reporter_name) + '</td><td>' + sfEsc(sfDate(report.created_at)) + '</td><td><button class="fd-btn ghost sm" data-staff-report-dismiss="' + report.id + '">Dismiss</button><button class="fd-btn ghost sm danger" data-staff-report-delete="' + report.id + '" data-staff-report-kind="' + (report.reply_id ? 'reply' : 'post') + '">Remove ' + (report.reply_id ? 'reply' : 'discussion') + '</button></td></tr>').join('') + '</tbody></table></div>' : sfEmpty('No pending reports', 'No community content is currently waiting for Admin review.', 'fa-shield-halved'); host.querySelectorAll('[data-staff-report-dismiss]').forEach((button) => button.onclick = () => moderateForumReport(button.dataset.staffReportDismiss, 'dismiss')); host.querySelectorAll('[data-staff-report-delete]').forEach((button) => button.onclick = () => moderateForumReport(button.dataset.staffReportDelete, button.dataset.staffReportKind === 'reply' ? 'delete_reply' : 'delete_post')); }
  async function moderateForumReport(id, action) { if (action !== 'dismiss' && !window.confirm('Remove this reported content from active community views?')) return; const result = await api('/api/admin/forum/reports/' + id, { method: 'POST', body: JSON.stringify({ action }) }); if (!result.ok) { sfToast('error', result.data.error || 'Moderation action failed.'); return; } sfToast('success', result.data.message); loadAdminForumReports(); }
  function wireAdminForum() { if (document.getElementById('staffForumReports')) loadAdminForumReports(); }

  window.initStaffMarketplace = wireStaffMarketplace;
  window.initOfficerForum = wireOfficerForum;
  window.initAdminForum = wireAdminForum;
})();
