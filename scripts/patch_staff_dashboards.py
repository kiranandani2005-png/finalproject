import sys

def patch():
    # 1. dashboard-officer.html
    path_off = "smart-agriculture/dashboard-officer.html"
    with open(path_off, "r", encoding="utf-8") as f:
        off_html = f.read()

    old_cards = """        <a class="fd-qcard" href="javascript:void(0)" onclick="openFeatureView('forum')" style="--accent:#558b2f">
          <div class="qi" style="background:#558b2f"><i class="fa-solid fa-comments"></i></div>
          <h4>Community Forum</h4>
          <small>Discuss with farmers &amp; experts</small>
          <i class="fa-solid fa-arrow-right arr"></i>
        </a>
        <a class="fd-qcard" href="javascript:void(0)" onclick="openFeatureView('community_farmer')" style="--accent:#1b5e20">
          <div class="qi" style="background:#1b5e20"><i class="fa-solid fa-users-line"></i></div>
          <h4>Community Farmer</h4>
          <small>Direct farmer inquiries &amp; expert advice</small>
          <i class="fa-solid fa-arrow-right arr"></i>
        </a>"""

    new_card = """        <a class="fd-qcard" href="javascript:void(0)" onclick="openFeatureView('community_forum')" style="--accent:#1b5e20">
          <div class="qi" style="background:#1b5e20"><i class="fa-solid fa-users-line"></i></div>
          <h4>Community &amp; Advisory Forum</h4>
          <small>Farmer inquiries, officer advisories &amp; community discussions</small>
          <i class="fa-solid fa-arrow-right arr"></i>
        </a>"""

    off_norm = off_html.replace("\r\n", "\n")
    old_norm = old_cards.replace("\r\n", "\n")
    new_norm = new_card.replace("\r\n", "\n")

    if old_norm in off_norm:
        off_norm = off_norm.replace(old_norm, new_norm, 1)
        with open(path_off, "w", encoding="utf-8") as f:
            f.write(off_norm)
        print("1. Replaced cards in dashboard-officer.html")
    else:
        print("1. FAILED to find cards in dashboard-officer.html")
        sys.exit(1)

    # 2. dashboard-admin.html
    path_adm = "smart-agriculture/dashboard-admin.html"
    with open(path_adm, "r", encoding="utf-8") as f:
        adm_html = f.read()

    adm_norm = adm_html.replace("\r\n", "\n")
    if old_norm in adm_norm:
        adm_norm = adm_norm.replace(old_norm, new_norm, 1)
        with open(path_adm, "w", encoding="utf-8") as f:
            f.write(adm_norm)
        print("2. Replaced cards in dashboard-admin.html")
    else:
        print("2. FAILED to find cards in dashboard-admin.html")
        sys.exit(1)

    print("Staff dashboard HTMLs updated successfully.")

if __name__ == "__main__":
    patch()
