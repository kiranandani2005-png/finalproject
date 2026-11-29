import sqlite3
import os

db_path = r"e:\Major\smart-agriculture\backend\smart_agri.db"
conn = sqlite3.connect(db_path)

mappings = [
    (4, "/images/products/urea_iffco.jpg"),
    (5, "/images/products/urea_kribhco.jpg"),
    (6, "/images/products/dap_iffco.jpg"),
    (7, "/images/products/dap_gromor.jpg"),
    (8, "/images/products/potash_ipl.jpg"),
    (9, "/images/products/npk_iffco.jpg"),
    (10, "/images/products/ssp_gromor.jpg"),
    (11, "/images/products/npk_191919.jpg"),
    (12, "/images/products/zinc.jpg"),
    (13, "/images/products/vermicompost.jpg"),
    (14, "/images/products/vermicompost_dharwad.jpg"),
    (15, "/images/products/neem_cake.jpg"),
    (16, "/images/products/bio_fertilizer.jpg"),
    (17, "/images/products/trichoderma.jpg"),
    (18, "/images/products/neem_oil.jpg"),
    (19, "/images/products/wheat_seeds.jpg"),
    (20, "/images/products/paddy_seeds.jpg"),
    (21, "/images/products/turmeric_rhizomes.jpg"),
    (22, "/images/products/maize_seeds.jpg"),
    (23, "/images/products/knapsack_sprayer.jpg"),
    (24, "/images/products/cono_weeder.jpg"),
    (25, "/images/products/power_tiller.jpg"),
    (26, "/images/products/drip_irrigation.jpg"),
    (27, "/images/products/rain_gun.jpg"),
    (28, "/images/products/gypsum.jpg"),
    (29, "/images/products/jaggery.jpg"),
    (30, "/images/products/turmeric_fingers.jpg"),
    (31, "/images/products/compost_kvk.jpg"),
]

for lid, img in mappings:
    conn.execute("UPDATE marketplace_listings SET image_url=? WHERE id=?", (img, lid))

conn.commit()
print("Updated database listings with brand-specific exact images!")

# Verification
rows = conn.execute("SELECT id, title, brand, image_url FROM marketplace_listings WHERE id IN (4,5,6,7,8,9,10,11,14,31)").fetchall()
for r in rows:
    print(f"#{r[0]} '{r[1]}' [{r[2]}] -> {r[3]}")

conn.close()
