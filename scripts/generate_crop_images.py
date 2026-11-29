import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "images", "crops")
os.makedirs(OUTPUT_DIR, exist_ok=True)

W, H = 800, 530

def get_font(size, bold=True):
    font_name = "arialbd.ttf" if bold else "arial.ttf"
    font_path = os.path.join(r"C:\Windows\Fonts", font_name)
    try:
        return ImageFont.truetype(font_path, size)
    except Exception:
        return ImageFont.load_default()

CROP_PROFILES = {
    "sugarcane": {
        "name": "Sugarcane",
        "category": "Cash & Sugar Crop",
        "bg_top": (100, 160, 90),
        "bg_bottom": (35, 80, 30),
        "accent": (210, 240, 160),
        "field_color": (40, 95, 35),
        "stalk_color": (120, 175, 90),
        "node_color": (85, 130, 65),
        "leaf_color": (70, 150, 60),
        "details": "Perennial tall grass • High sucrose accumulation",
    },
    "maize": {
        "name": "Maize (Corn)",
        "category": "Cereals & Coarse Grain",
        "bg_top": (230, 190, 80),
        "bg_bottom": (80, 120, 40),
        "accent": (255, 230, 140),
        "field_color": (75, 120, 35),
        "stalk_color": (110, 160, 50),
        "node_color": (230, 180, 40),
        "leaf_color": (65, 140, 45),
        "details": "Queen of Cereals • Critical tasseling stage",
    },
    "paddy": {
        "name": "Paddy (Rice)",
        "category": "Cereals & Staple Food",
        "bg_top": (120, 185, 150),
        "bg_bottom": (30, 90, 65),
        "accent": (200, 245, 210),
        "field_color": (45, 115, 75),
        "stalk_color": (130, 190, 110),
        "node_color": (210, 190, 90),
        "leaf_color": (55, 145, 80),
        "details": "Semi-aquatic cereal • Submerged tillering",
    },
    "cotton": {
        "name": "Cotton",
        "category": "Commercial Fibre Crop",
        "bg_top": (140, 175, 200),
        "bg_bottom": (45, 85, 60),
        "accent": (245, 250, 255),
        "field_color": (50, 100, 55),
        "stalk_color": (105, 85, 65),
        "node_color": (240, 245, 248),
        "leaf_color": (60, 130, 70),
        "details": "White Gold • Deep taproot & boll development",
    },
    "groundnut": {
        "name": "Groundnut (Peanut)",
        "category": "Oilseeds & Legumes",
        "bg_top": (190, 170, 120),
        "bg_bottom": (95, 70, 40),
        "accent": (255, 235, 180),
        "field_color": (85, 115, 50),
        "stalk_color": (130, 110, 70),
        "node_color": (220, 180, 110),
        "leaf_color": (75, 140, 60),
        "details": "Geocarpic pod development • Pegging stage",
    },
    "tomato": {
        "name": "Tomato",
        "category": "Horticulture & Vegetables",
        "bg_top": (220, 110, 80),
        "bg_bottom": (80, 40, 30),
        "accent": (255, 190, 170),
        "field_color": (55, 110, 50),
        "stalk_color": (90, 150, 60),
        "node_color": (215, 50, 40),
        "leaf_color": (50, 125, 55),
        "details": "Determinate & Indeterminate • Rich lycopene",
    },
    "potato": {
        "name": "Potato",
        "category": "Tubers & Vegetables",
        "bg_top": (180, 155, 120),
        "bg_bottom": (75, 60, 40),
        "accent": (240, 220, 180),
        "field_color": (60, 95, 45),
        "stalk_color": (100, 130, 70),
        "node_color": (190, 150, 90),
        "leaf_color": (65, 125, 55),
        "details": "Subterranean stem tubers • Stolon bulking",
    },
    "wheat": {
        "name": "Wheat",
        "category": "Cereals & Winter Rabi",
        "bg_top": (225, 195, 120),
        "bg_bottom": (120, 90, 40),
        "accent": (255, 240, 190),
        "field_color": (130, 110, 50),
        "stalk_color": (210, 180, 100),
        "node_color": (240, 215, 130),
        "leaf_color": (160, 150, 70),
        "details": "Major Rabi staple • Crown root initiation (CRI)",
    },
    "chickpea": {
        "name": "Chickpea (Bengal Gram)",
        "category": "Pulses & Legumes",
        "bg_top": (175, 160, 125),
        "bg_bottom": (70, 75, 45),
        "accent": (240, 230, 190),
        "field_color": (70, 105, 55),
        "stalk_color": (120, 140, 80),
        "node_color": (205, 175, 110),
        "leaf_color": (80, 135, 65),
        "details": "Symbiotic nitrogen fixation • Deep drought-tolerant roots",
    },
    "ragi": {
        "name": "Ragi (Finger Millet)",
        "category": "Nutri-Cereals & Millets",
        "bg_top": (170, 130, 100),
        "bg_bottom": (80, 55, 40),
        "accent": (235, 205, 170),
        "field_color": (85, 115, 60),
        "stalk_color": (140, 115, 80),
        "node_color": (165, 95, 60),
        "leaf_color": (75, 135, 65),
        "details": "Calcium-rich climate-resilient super millet",
    },
    "jowar": {
        "name": "Jowar (Sorghum)",
        "category": "Coarse Cereals & Millets",
        "bg_top": (205, 175, 115),
        "bg_bottom": (85, 75, 45),
        "accent": (250, 230, 175),
        "field_color": (75, 110, 50),
        "stalk_color": (130, 155, 80),
        "node_color": (185, 140, 80),
        "leaf_color": (70, 135, 55),
        "details": "Drought-hardy C4 crop with compact grain panicle",
    },
    "bajra": {
        "name": "Bajra (Pearl Millet)",
        "category": "Nutri-Cereals & Millets",
        "bg_top": (195, 170, 110),
        "bg_bottom": (90, 80, 50),
        "accent": (245, 230, 180),
        "field_color": (80, 110, 55),
        "stalk_color": (135, 140, 85),
        "node_color": (170, 145, 90),
        "leaf_color": (75, 130, 60),
        "details": "High iron and zinc • Cylindrical spicate head",
    },
    "soybean": {
        "name": "Soybean",
        "category": "Oilseeds & High Protein",
        "bg_top": (130, 175, 115),
        "bg_bottom": (45, 80, 45),
        "accent": (225, 245, 200),
        "field_color": (50, 105, 50),
        "stalk_color": (100, 145, 75),
        "node_color": (210, 195, 120),
        "leaf_color": (60, 135, 60),
        "details": "Miracle golden bean • 40% protein & 20% oil",
    },
    "banana": {
        "name": "Banana",
        "category": "Horticulture & Fruit Crops",
        "bg_top": (115, 180, 105),
        "bg_bottom": (35, 85, 40),
        "accent": (230, 250, 180),
        "field_color": (40, 95, 40),
        "stalk_color": (110, 160, 75),
        "node_color": (235, 210, 60),
        "leaf_color": (55, 145, 65),
        "details": "High potassium demand • Heavy pseudostem feeder",
    },
}

def generate_crop_image(crop_key, profile):
    # Try using hero paddy image for paddy if available
    if crop_key == "paddy":
        paddy_src = os.path.join(os.path.dirname(__file__), "..", "images", "hero-paddy-karnataka.jpg")
        if os.path.exists(paddy_src):
            try:
                base = Image.open(paddy_src).convert("RGB")
                # Crop center and resize to W, H
                src_w, src_h = base.size
                target_ratio = W / H
                if src_w / src_h > target_ratio:
                    new_w = int(src_h * target_ratio)
                    left = (src_w - new_w) // 2
                    base = base.crop((left, 0, left + new_w, src_h))
                else:
                    new_h = int(src_w / target_ratio)
                    top = (src_h - new_h) // 2
                    base = base.crop((0, top, src_w, top + new_h))
                base = base.resize((W, H), Image.Resampling.LANCZOS)
                
                # Add subtle overlay at bottom for card text clarity
                overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                odraw = ImageDraw.Draw(overlay)
                for y in range(H - 120, H):
                    alpha = int(180 * (y - (H - 120)) / 120)
                    odraw.line([(0, y), (W, y)], fill=(10, 30, 15, alpha))
                base = Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")
                
                draw = ImageDraw.Draw(base)
                f_title = get_font(28, bold=True)
                f_sub = get_font(16, bold=False)
                draw.text((32, H - 75), profile["name"], font=f_title, fill="#ffffff")
                draw.text((32, H - 40), profile["details"], font=f_sub, fill="#d1fae5")
                out_path = os.path.join(OUTPUT_DIR, f"{crop_key}.jpg")
                base.save(out_path, quality=92)
                print(f"[PASS] Generated real photo crop card: {crop_key}.jpg")
                return
            except Exception as e:
                print(f"Fallback for paddy: {e}")

    # Generate artistic realistic botanical field image
    img = Image.new("RGB", (W, H), profile["bg_top"])
    draw = ImageDraw.Draw(img)

    # 1. Sky & Atmosphere Gradient
    r1, g1, b1 = profile["bg_top"]
    r2, g2, b2 = profile["bg_bottom"]
    for y in range(H):
        t = y / float(H)
        # S-curve
        t_curv = (1 - math.cos(t * math.pi)) / 2
        r = int(r1 + (r2 - r1) * t_curv)
        g = int(g1 + (g2 - g1) * t_curv)
        b = int(b1 + (b2 - b1) * t_curv)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    # 2. Distant rolling agricultural hills & horizon
    horizon_y = int(H * 0.48)
    hill_points = [(0, horizon_y + 30)]
    for x in range(0, W + 40, 40):
        y_off = int(25 * math.sin(x * 0.008) + 15 * math.cos(x * 0.02))
        hill_points.append((x, horizon_y + y_off))
    hill_points.extend([(W, H), (0, H)])
    draw.polygon(hill_points, fill=profile["field_color"])

    # 3. Field furrow perspective lines
    for i in range(-5, 16):
        fx = int(W * 0.5 + i * 90)
        draw.line([(fx, H), (int(W * 0.5 + (i * 12)), horizon_y + 10)], fill=(r2, g2, b2), width=2)

    # 4. Botanical Crop Canopy & Central Specimen
    cx = W // 2
    cy = int(H * 0.55)

    # Draw agricultural canopy depending on crop
    sc = profile["stalk_color"]
    lc = profile["leaf_color"]
    nc = profile["node_color"]

    if crop_key in ("sugarcane", "maize", "jowar", "bajra"):
        # Tall culms / stalks
        for ox in (-140, -80, -20, 40, 100, 160):
            sx = cx + ox
            sy_base = H - 80
            sy_top = 110 + abs(ox) // 2
            # Stalk
            draw.line([(sx, sy_base), (sx + (ox // 15), sy_top)], fill=sc, width=12)
            # Nodes
            for ny in range(sy_top + 40, sy_base, 45):
                draw.line([(sx - 8, ny), (sx + 8, ny)], fill=nc, width=4)
            # Arching leaves
            for angle in (-55, -25, 25, 55):
                rad = math.radians(angle)
                lx_end = int(sx + math.cos(rad) * 90)
                ly_end = int(sy_top + 60 + math.sin(rad) * 70)
                draw.line([(sx, sy_top + 60), (lx_end, ly_end)], fill=lc, width=7)

        # Fruit / ear head
        if crop_key == "maize":
            draw.ellipse([cx - 25, cy - 60, cx + 25, cy + 50], fill=(245, 190, 40))
            draw.ellipse([cx - 18, cy - 50, cx + 18, cy + 40], fill=(220, 160, 20))
        elif crop_key in ("jowar", "bajra"):
            draw.ellipse([cx - 22, 100, cx + 22, 230], fill=nc)

    elif crop_key in ("cotton", "tomato", "potato", "groundnut", "chickpea", "soybean"):
        # Bushy leafy canopy
        for bx in (-160, -90, -20, 50, 120, 180):
            by = H - 100
            for r in (65, 55, 45):
                draw.ellipse([cx + bx - r, by - r - 40, cx + bx + r, by + r - 40], fill=lc)
        # Central lush bush
        draw.ellipse([cx - 150, cy - 90, cx + 150, cy + 110], fill=lc)
        draw.ellipse([cx - 110, cy - 70, cx + 110, cy + 90], fill=profile["accent"])
        draw.ellipse([cx - 90, cy - 50, cx + 90, cy + 70], fill=lc)

        # Signature items
        if crop_key == "tomato":
            for tx, ty in [(-45, -10), (35, 15), (-10, 40), (60, -20)]:
                draw.ellipse([cx + tx - 24, cy + ty - 24, cx + tx + 24, cy + ty + 24], fill=(235, 45, 30))
                draw.ellipse([cx + tx - 16, cy + ty - 16, cx + tx + 16, cy + ty + 16], fill=(255, 75, 55))
        elif crop_key == "cotton":
            for cx_off, cy_off in [(-60, -20), (50, -30), (0, 20), (70, 30), (-40, 50)]:
                draw.ellipse([cx + cx_off - 26, cy + cy_off - 26, cx + cx_off + 26, cy + cy_off + 26], fill="#ffffff")
                draw.ellipse([cx + cx_off - 18, cy + cy_off - 18, cx + cx_off + 18, cy + cy_off + 18], fill="#f1f5f9")
        elif crop_key == "potato":
            for px, py in [(-50, 60), (40, 70), (0, 90)]:
                draw.ellipse([cx + px - 35, cy + py - 24, cx + px + 35, cy + py + 24], fill=(205, 165, 110))
                draw.ellipse([cx + px - 25, cy + py - 16, cx + px + 25, cy + py + 16], fill=(180, 140, 90))
        elif crop_key == "groundnut":
            for gx, gy in [(-60, 60), (50, 70), (-10, 85)]:
                draw.ellipse([cx + gx - 28, cy + gy - 16, cx + gx + 28, cy + gy + 16], fill=(215, 175, 115))
        elif crop_key == "soybean":
            for sx, sy in [(-40, 10), (45, -15), (10, 35)]:
                draw.ellipse([cx + sx - 35, cy + sy - 14, cx + sx + 35, cy + sy + 14], fill=(175, 200, 75))

    elif crop_key == "banana":
        # Large arching broad leaves
        for ang in (-65, -35, -10, 10, 35, 65):
            rad = math.radians(ang)
            lx_end = int(cx + math.sin(rad) * 260)
            ly_end = int(H * 0.35 - math.cos(rad) * 110)
            draw.line([(cx, cy + 40), (lx_end, ly_end)], fill=lc, width=28)
            draw.line([(cx, cy + 40), (lx_end, ly_end)], fill=profile["accent"], width=8)
        # Banana bunch
        draw.ellipse([cx - 40, cy + 20, cx + 40, cy + 130], fill=(245, 220, 50))

    elif crop_key == "wheat":
        # Dense golden ears
        for wx in range(-180, 190, 25):
            sx = cx + wx
            draw.line([(sx, H - 70), (sx + wx // 10, 130)], fill=sc, width=5)
            draw.ellipse([sx + wx // 10 - 10, 130, sx + wx // 10 + 10, 230], fill=profile["accent"])
            draw.line([(sx + wx // 10, 130), (sx + wx // 10 - 15, 80)], fill=sc, width=2)
            draw.line([(sx + wx // 10, 130), (sx + wx // 10 + 15, 80)], fill=sc, width=2)

    # 5. Bottom Dark Vignette Overlay for Title & Readability
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    for y in range(H - 140, H):
        factor = (y - (H - 140)) / 140.0
        alpha = int(210 * factor)
        odraw.line([(0, y), (W, y)], fill=(12, 22, 16, alpha))

    # Top Category Pill
    pill_w = 210
    pill_h = 32
    odraw.rounded_rectangle([28, 24, 28 + pill_w, 24 + pill_h], radius=16, fill=(15, 30, 20, 190), outline=(255, 255, 255, 90))

    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    f_pill = get_font(13, bold=True)
    f_title = get_font(30, bold=True)
    f_details = get_font(16, bold=False)

    draw.text((42, 31), profile["category"], font=f_pill, fill="#ffffff")
    draw.text((32, H - 85), profile["name"], font=f_title, fill="#ffffff")
    draw.text((32, H - 46), profile["details"], font=f_details, fill="#e2f5e9")

    out_path = os.path.join(OUTPUT_DIR, f"{crop_key}.jpg")
    img.save(out_path, quality=92)
    print(f"[PASS] Generated crop card: {crop_key}.jpg")

if __name__ == "__main__":
    for key, prof in CROP_PROFILES.items():
        generate_crop_image(key, prof)
    print("ALL 14 CROP IMAGES GENERATED SUCCESSFULLY!")
