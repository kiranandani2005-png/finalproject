import os
import json
import urllib.request
import urllib.parse
from PIL import Image

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "images", "crops")
os.makedirs(OUT_DIR, exist_ok=True)

CROPS_WIKI = {
    "turmeric": "Turmeric",
    "sugarcane": "Sugarcane",
    "maize": "Maize",
    "paddy": "Paddy_field",
    "cotton": "Cotton",
    "groundnut": "Peanut",
    "tomato": "Tomato",
    "potato": "Potato",
    "wheat": "Wheat",
    "chickpea": "Chickpea",
    "ragi": "Eleusine_coracana",
    "jowar": "Sorghum_bicolor",
    "bajra": "Pearl_millet",
    "soybean": "Soybean",
    "banana": "Banana",
    "onion": "Onion",
    "ginger": "Ginger",
    "chilli": "Chili_pepper",
    "garlic": "Garlic",
    "mustard": "Mustard_plant"
}

HEADERS = {
    "User-Agent": "SmartAgricultureEducationalBot/1.0 (https://smartagriculture.in; contact@smartagriculture.in)"
}

def fetch_wiki_image(crop_key, wiki_title):
    try:
        url = (
            "https://en.wikipedia.org/w/api.php?action=query&titles="
            + urllib.parse.quote(wiki_title)
            + "&prop=pageimages&format=json&pithumbsize=800"
        )
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        pages = data.get("query", {}).get("pages", {})
        for _, page in pages.items():
            if "thumbnail" in page:
                thumb_url = page["thumbnail"]["source"]
                print(f"Downloading real photograph for {crop_key} from {thumb_url}...")
                img_req = urllib.request.Request(thumb_url, headers=HEADERS)
                dest = os.path.join(OUT_DIR, f"{crop_key}.jpg")
                with urllib.request.urlopen(img_req, timeout=12) as img_resp:
                    img_data = img_resp.read()
                    with open(dest, "wb") as f:
                        f.write(img_data)
                # Ensure 800x530 standard crop
                with Image.open(dest) as im:
                    im_rgb = im.convert("RGB")
                    w, h = im_rgb.size
                    target_ratio = 800 / 530
                    if w / h > target_ratio:
                        new_w = int(h * target_ratio)
                        left = (w - new_w) // 2
                        im_rgb = im_rgb.crop((left, 0, left + new_w, h))
                    else:
                        new_h = int(w / target_ratio)
                        top = (h - new_h) // 2
                        im_rgb = im_rgb.crop((0, top, w, top + new_h))
                    im_rgb = im_rgb.resize((800, 530), Image.Resampling.LANCZOS)
                    im_rgb.save(dest, quality=92)
                print(f"[SUCCESS] Real crop photograph saved: {crop_key}.jpg ({os.path.getsize(dest)} bytes)")
                return True
    except Exception as e:
        print(f"Fetch failed for {crop_key}: {e}")
    return False

if __name__ == "__main__":
    success_count = 0
    for crop_key, title in CROPS_WIKI.items():
        if fetch_wiki_image(crop_key, title):
            success_count += 1
    print(f"Downloaded {success_count}/{len(CROPS_WIKI)} authentic photographs.")
