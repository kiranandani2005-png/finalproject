import sys

def patch():
    # 1. dashboard-officer.js
    path_off = "smart-agriculture/js/dashboard-officer.js"
    with open(path_off, "r", encoding="utf-8") as f:
        off_js = f.read()

    old_off_def = """  { id: "community_farmer", name: "Community Farmer", icon: "fa-users-line", color: "#1b5e20", desc: "Manage farmer inquiries, provide expert advice and track feedback", blurb: "Dedicated two-way agricultural support platform connecting farmers with officers." },"""
    new_off_def = """  { id: "community_forum", name: "Community & Advisory Forum", icon: "fa-users-line", color: "#1b5e20", desc: "Manage farmer inquiries, officer advisories and community discussions", blurb: "Unified officer advisory desk & interactive agricultural community discussions." },
  { id: "community_farmer", name: "Community & Advisory Forum", icon: "fa-users-line", color: "#1b5e20", desc: "Manage farmer inquiries, officer advisories and community discussions", blurb: "Unified officer advisory desk & interactive agricultural community discussions." },"""

    old_off_open = """window.openFeatureView = function(id) {
  if (id === "personal_advisory") id = "advisory";
  if (typeof window.renderStaffManagementModule === "function") {"""
    new_off_open = """window.openFeatureView = function(id) {
  if (id === "personal_advisory") id = "advisory";
  if (id === "community_farmer" || id === "forum") id = "community_forum";
  if (typeof window.renderStaffManagementModule === "function") {"""

    off_norm = off_js.replace("\r\n", "\n")
    if old_off_def in off_norm:
        off_norm = off_norm.replace(old_off_def, new_off_def, 1)
        print("1. Replaced DASH_FEATURES_DEF in dashboard-officer.js")
    else:
        print("1. FAILED to find DASH_FEATURES_DEF in dashboard-officer.js")
        sys.exit(1)

    if old_off_open in off_norm:
        off_norm = off_norm.replace(old_off_open, new_off_open, 1)
        print("2. Replaced openFeatureView in dashboard-officer.js")
    else:
        print("2. FAILED to find openFeatureView in dashboard-officer.js")
        sys.exit(1)

    with open(path_off, "w", encoding="utf-8") as f:
        f.write(off_norm)

    # 2. dashboard-admin.js
    path_adm = "smart-agriculture/js/dashboard-admin.js"
    with open(path_adm, "r", encoding="utf-8") as f:
        adm_js = f.read()

    old_adm_def = """  { id: "community_farmer", name: "Community Farmer", icon: "fa-users-line", color: "#1b5e20", desc: "Oversee farmer inquiries, reply as Administrator, manage threads", blurb: "Central communication hub between farmers, officers, and administrators." },"""
    new_adm_def = """  { id: "community_forum", name: "Community & Advisory Forum", icon: "fa-users-line", color: "#1b5e20", desc: "Oversee farmer inquiries, reply as Administrator, manage threads and discussions", blurb: "Unified officer advisory desk & interactive agricultural community discussions." },
  { id: "community_farmer", name: "Community & Advisory Forum", icon: "fa-users-line", color: "#1b5e20", desc: "Oversee farmer inquiries, reply as Administrator, manage threads and discussions", blurb: "Unified officer advisory desk & interactive agricultural community discussions." },"""

    old_adm_open = """window.openFeatureView = function(id) {
  if (id === "personal_advisory") id = "advisory";
  if (typeof window.renderStaffManagementModule === "function") {"""
    new_adm_open = """window.openFeatureView = function(id) {
  if (id === "personal_advisory") id = "advisory";
  if (id === "community_farmer" || id === "forum") id = "community_forum";
  if (typeof window.renderStaffManagementModule === "function") {"""

    adm_norm = adm_js.replace("\r\n", "\n")
    if old_adm_def in adm_norm:
        adm_norm = adm_norm.replace(old_adm_def, new_adm_def, 1)
        print("3. Replaced DASH_FEATURES_DEF in dashboard-admin.js")
    else:
        print("3. FAILED to find DASH_FEATURES_DEF in dashboard-admin.js")
        sys.exit(1)

    if old_adm_open in adm_norm:
        adm_norm = adm_norm.replace(old_adm_open, new_adm_open, 1)
        print("4. Replaced openFeatureView in dashboard-admin.js")
    else:
        print("4. FAILED to find openFeatureView in dashboard-admin.js")
        sys.exit(1)

    with open(path_adm, "w", encoding="utf-8") as f:
        f.write(adm_norm)

    # 3. management-staff.js
    path_mgmt = "smart-agriculture/js/management-staff.js"
    with open(path_mgmt, "r", encoding="utf-8") as f:
        mgmt_js = f.read()

    mgmt_norm = mgmt_js.replace("\r\n", "\n")

    old_alias = "MODULE_CONFIG.personal_advisory = MODULE_CONFIG.advisory;"
    new_alias = """MODULE_CONFIG.personal_advisory = MODULE_CONFIG.advisory;
  MODULE_CONFIG.community_forum = {
    name: "Farmer Community & Advisory Forum",
    short: "Community & Advisory Forum",
    icon: "fa-users-line",
    color: "#1b5e20",
    desc: "Direct two-way agricultural inquiries between farmers, agriculture officers, and administrative staff, plus community discussions.",
    itemLabel: "Conversation",
    columns: MODULE_CONFIG.community_farmer.columns
  };"""

    if old_alias in mgmt_norm:
        mgmt_norm = mgmt_norm.replace(old_alias, new_alias, 1)
        print("5. Added community_forum to MODULE_CONFIG in management-staff.js")
    else:
        print("5. FAILED to find MODULE_CONFIG alias in management-staff.js")
        sys.exit(1)

    old_tab = '["marketplace", "community_farmer", "schemes", "mandi", "cropmatch", "advisory", "personal_advisory"]'
    new_tab = '["marketplace", "community_farmer", "community_forum", "schemes", "mandi", "cropmatch", "advisory", "personal_advisory"]'

    if old_tab in mgmt_norm:
        mgmt_norm = mgmt_norm.replace(old_tab, new_tab)
        print("6. Updated getOperationalTabHtml in management-staff.js")
    else:
        print("6. FAILED to find getOperationalTabHtml in management-staff.js")
        sys.exit(1)

    old_ws = '} else if (mod === "community_farmer") {'
    new_ws = '} else if (mod === "community_farmer" || mod === "community_forum") {'

    if old_ws in mgmt_norm:
        mgmt_norm = mgmt_norm.replace(old_ws, new_ws)
        print("7. Updated loadStaffModuleWorkspace in management-staff.js")
    else:
        print("7. FAILED to find loadStaffModuleWorkspace in management-staff.js")
        sys.exit(1)

    with open(path_mgmt, "w", encoding="utf-8") as f:
        f.write(mgmt_norm)

    print("All staff scripts updated successfully.")

if __name__ == "__main__":
    patch()
