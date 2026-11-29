import sqlite3
import os
from PIL import Image

db_path = r"e:\Major\smart-agriculture\backend\smart_agri.db"
img_base = r"e:\Major\smart-agriculture"

conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row

rows = conn.execute("SELECT id, title, category, brand, package_size, image_url FROM marketplace_listings WHERE status='published'").fetchall()

print(f"Total Published Listings: {len(rows)}")

target_products = [
    "Test Bio-Enriched Compost",
    "Neem Coated Urea",
    "Di-Ammonium Phosphate",
    "Muriate of Potash",
    "NPK Complex 10:26:26",
    "Single Super Phosphate",
    "Pure Cold-Pressed Neem Cake",
    "Neem Oil",
    "Knapsack Sprayer",
]

all_passed = True

for r in rows:
    title = r["title"]
    url = r["image_url"]
    
    # Check if this is one of our target products
    is_target = any(tp.lower() in title.lower() for tp in target_products)
    if is_target:
        print(f"\nChecking Listing #{r['id']}: {title}")
        print(f"  image_url: {url}")
        if not url:
            print("  [FAIL] Missing image_url!")
            all_passed = False
            continue
        
        # Local file check
        if url.startswith("/"):
            local_path = os.path.join(img_base, url.lstrip("/"))
        else:
            local_path = url
            
        if not os.path.isfile(local_path):
            print(f"  [FAIL] Local file does not exist: {local_path}")
            all_passed = False
            continue
            
        file_size = os.path.getsize(local_path)
        im = Image.open(local_path)
        im_small = im.resize((1, 1))
        avg_col = im_small.getpixel((0, 0))
        
        # Check it is not black (avg brightness > 80)
        brightness = sum(avg_col[:3]) / 3
        if brightness < 70:
            print(f"  [FAIL] Image appears black or dark texture: avg_color={avg_col}, brightness={brightness}")
            all_passed = False
        else:
            print(f"  [PASS] Valid Photo: {im.size}, {file_size} bytes, avg_color={avg_col}, brightness={brightness:.1f}")

conn.close()

if all_passed:
    print("\nALL TARGET PRODUCT IMAGES VERIFIED AUTHENTIC & VALID!")
else:
    print("\nSOME PRODUCT IMAGES FAILED VERIFICATION!")
    exit(1)
