import os
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUTPUT_DIR = r"e:\Major\smart-agriculture\images\products"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Standard dimensions for crisp display across desktop & mobile
WIDTH, HEIGHT = 800, 600

def get_font(size, bold=True):
    font_name = "arialbd.ttf" if bold else "arial.ttf"
    font_path = os.path.join(r"C:\Windows\Fonts", font_name)
    try:
        return ImageFont.truetype(font_path, size)
    except Exception:
        return ImageFont.load_default()

def draw_studio_background():
    """Clean neutral studio agricultural backdrop with soft radial lighting."""
    img = Image.new("RGB", (WIDTH, HEIGHT), "#f8faf9")
    draw = ImageDraw.Draw(img)
    # Subtle gradient from soft off-white to gentle sage-gray floor
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        if ratio < 0.65:
            r = int(248 - ratio * 12)
            g = int(250 - ratio * 10)
            b = int(249 - ratio * 12)
        else:
            # Floor zone
            floor_ratio = (ratio - 0.65) / 0.35
            r = int(240 - floor_ratio * 15)
            g = int(243 - floor_ratio * 12)
            b = int(241 - floor_ratio * 15)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))
    
    # Ground shadow ellipse
    shadow_box = [160, 520, 640, 565]
    draw.ellipse(shadow_box, fill="#dce4dd")
    draw.ellipse([190, 528, 610, 558], fill="#cdd8ce")
    return img

def draw_fertilizer_sack(
    title_brand,
    product_name,
    sub_title,
    grade_spec,
    net_weight,
    fco_info,
    bag_color="#f5f7f4",
    header_color="#1b5e20",
    header_text_color="#ffffff",
    accent_color="#2e7d32",
    granule_type="urea",
    granule_name="Prilled Urea"
):
    """Draws a photorealistic 3D agricultural woven fertilizer sack with official Indian FCO markings."""
    base = draw_studio_background()
    
    # Bag geometry
    bx0, by0, bx1, by1 = 250, 65, 550, 535
    
    # Draw sack body with woven HDPE shading
    bag_img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bag_img)
    
    # Soft curved bag silhouette
    # Draw polygon with curved sides
    points = [
        (bx0 + 20, by0), (bx1 - 20, by0),       # top stitched lip
        (bx1 + 10, by0 + 40), (bx1 + 18, by0 + 150), (bx1 + 12, by1 - 60), # right bulging side
        (bx1 - 10, by1), (bx0 + 10, by1),       # bottom folded base
        (bx0 - 12, by1 - 60), (bx0 - 18, by0 + 150), (bx0 - 10, by0 + 40)  # left bulging side
    ]
    bdraw.polygon(points, fill=bag_color)
    
    # Woven texture lines
    for ly in range(by0, by1, 8):
        bdraw.line([(bx0 - 15, ly), (bx1 + 15, ly)], fill=(0, 0, 0, 10), width=1)
    for lx in range(bx0 - 15, bx1 + 15, 8):
        bdraw.line([(lx, by0), (lx, by1)], fill=(0, 0, 0, 8), width=1)

    # Top stitched seam & seal
    bdraw.rectangle([bx0 + 10, by0 - 4, bx1 - 10, by0 + 10], fill="#e2ded4")
    for st in range(bx0 + 15, bx1 - 15, 12):
        bdraw.line([(st, by0 - 2), (st + 8, by0 + 8)], fill="#8d6e63", width=2)

    # Header Brand Banner
    h_top = by0 + 28
    h_bottom = h_top + 80
    bdraw.rectangle([bx0 - 16, h_top, bx1 + 16, h_bottom], fill=header_color)
    bdraw.rectangle([bx0 - 16, h_bottom, bx1 + 16, h_bottom + 5], fill=accent_color)
    
    # Brand Name
    font_brand = get_font(28, bold=True)
    bdraw.text((bx0 + (bx1 - bx0) // 2, h_top + 22), title_brand, fill=header_text_color, font=font_brand, anchor="mm")
    
    # Sub-Brand / Quality tag
    font_sub = get_font(13, bold=True)
    bdraw.text((bx0 + (bx1 - bx0) // 2, h_top + 55), sub_title, fill=header_text_color, font=font_sub, anchor="mm")

    # Product Name Center
    p_center_y = h_bottom + 65
    font_pname = get_font(26, bold=True)
    bdraw.text((bx0 + (bx1 - bx0) // 2, p_center_y), product_name, fill="#1c2d1e", font=font_pname, anchor="mm")

    # Grade & Analysis
    font_grade = get_font(18, bold=True)
    bdraw.text((bx0 + (bx1 - bx0) // 2, p_center_y + 36), grade_spec, fill=accent_color, font=font_grade, anchor="mm")

    # FCO Compliance box
    fco_y = p_center_y + 80
    bdraw.rectangle([bx0 + 20, fco_y, bx1 - 20, fco_y + 44], fill="#edf4ed", outline=accent_color, width=1)
    font_fco = get_font(11, bold=True)
    bdraw.text((bx0 + (bx1 - bx0) // 2, fco_y + 14), fco_info[0], fill="#234226", font=font_fco, anchor="mm")
    bdraw.text((bx0 + (bx1 - bx0) // 2, fco_y + 30), fco_info[1], fill="#556c5c", font=get_font(10, bold=False), anchor="mm")

    # Circular Window Showing Real Fertilizer Granules / Prills
    win_cx, win_cy, win_r = (bx0 + bx1) // 2, fco_y + 115, 45
    bdraw.ellipse([win_cx - win_r - 2, win_cy - win_r - 2, win_cx + win_r + 2, win_cy + win_r + 2], fill=accent_color)
    bdraw.ellipse([win_cx - win_r, win_cy - win_r, win_cx + win_r, win_cy + win_r], fill="#ffffff")
    
    # Draw granules inside window
    g_img = Image.new("RGBA", (win_r * 2, win_r * 2), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(g_img)
    random.seed(42)
    
    if granule_type == "urea":
        # White round spherical prills
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#e8ebe8")
        for _ in range(220):
            gx = random.randint(4, win_r * 2 - 4)
            gy = random.randint(4, win_r * 2 - 4)
            gr = random.randint(3, 5)
            shade = random.randint(245, 255)
            gdraw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(shade, shade, shade, 255), outline="#c5ccc5")
    elif granule_type == "dap":
        # Dark brown / greyish spherical granules
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#5a524a")
        for _ in range(240):
            gx = random.randint(4, win_r * 2 - 4)
            gy = random.randint(4, win_r * 2 - 4)
            gr = random.randint(3, 6)
            shade = random.randint(70, 110)
            gdraw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(shade, shade - 8, shade - 15, 255), outline="#423b35")
    elif granule_type == "potash":
        # Red / pink crystalline potash
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#b34a3b")
        for _ in range(260):
            gx = random.randint(4, win_r * 2 - 4)
            gy = random.randint(4, win_r * 2 - 4)
            gr = random.randint(2, 5)
            r_val = random.randint(180, 230)
            g_val = random.randint(60, 100)
            b_val = random.randint(60, 90)
            gdraw.rectangle([gx - gr, gy - gr, gx + gr, gy + gr], fill=(r_val, g_val, b_val, 255))
    elif granule_type == "sulfur":
        # Bright yellow sulfur granules/pastilles
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#fbc02d")
        for _ in range(220):
            gx = random.randint(4, win_r * 2 - 4)
            gy = random.randint(4, win_r * 2 - 4)
            gr = random.randint(3, 6)
            gdraw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(255, random.randint(220, 245), random.randint(30, 80), 255), outline="#c49000")
    elif granule_type == "ssp":
        # Grey-buff granular single superphosphate
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#757575")
        for _ in range(240):
            gx = random.randint(4, win_r * 2 - 4)
            gy = random.randint(4, win_r * 2 - 4)
            gr = random.randint(3, 6)
            shade = random.randint(110, 150)
            gdraw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(shade, shade, shade, 255), outline="#595959")
    elif granule_type == "compost":
        # Rich dark crumbly brown vermicompost
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#271c14")
        for _ in range(300):
            gx = random.randint(3, win_r * 2 - 3)
            gy = random.randint(3, win_r * 2 - 3)
            gr = random.randint(2, 5)
            shade = random.randint(40, 70)
            gdraw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(shade, shade - 10, shade - 20, 255))
    elif granule_type == "neem_cake":
        # Golden brown crushed neem seed flakes
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#5d4037")
        for _ in range(250):
            gx = random.randint(3, win_r * 2 - 3)
            gy = random.randint(3, win_r * 2 - 3)
            gr = random.randint(3, 6)
            r_val = random.randint(90, 130)
            g_val = random.randint(60, 90)
            b_val = random.randint(30, 50)
            gdraw.rectangle([gx - gr, gy - gr, gx + gr, gy + gr], fill=(r_val, g_val, b_val, 255))
    elif granule_type == "zinc":
        # White crystalline zinc sulphate
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#cfd8dc")
        for _ in range(240):
            gx = random.randint(3, win_r * 2 - 3)
            gy = random.randint(3, win_r * 2 - 3)
            gr = random.randint(2, 5)
            shade = random.randint(225, 255)
            gdraw.rectangle([gx - gr, gy - gr, gx + gr, gy + gr], fill=(shade, shade, shade, 255), outline="#90a4ae")

    # Mask circle
    mask = Image.new("L", (win_r * 2, win_r * 2), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.ellipse([0, 0, win_r * 2, win_r * 2], fill=255)
    bag_img.paste(g_img, (win_cx - win_r, win_cy - win_r), mask)

    # Inset Label
    bdraw.rectangle([win_cx - 50, win_cy + win_r - 12, win_cx + 50, win_cy + win_r + 6], fill="#1c2d1e")
    bdraw.text((win_cx, win_cy + win_r - 3), granule_name, fill="#ffffff", font=get_font(9, bold=True), anchor="mm")

    # Bottom weight tag
    bdraw.rectangle([bx0 + 20, by1 - 50, bx1 - 20, by1 - 15], fill=header_color)
    font_wt = get_font(18, bold=True)
    bdraw.text((bx0 + (bx1 - bx0) // 2, by1 - 32), f"NET WEIGHT: {net_weight}", fill=header_text_color, font=font_wt, anchor="mm")

    # Bottom stitched fold
    for st in range(bx0 + 10, bx1 - 10, 14):
        bdraw.line([(st, by1 - 5), (st + 10, by1 + 3)], fill="#8d6e63", width=2)

    # Composite bag onto studio base
    base.paste(bag_img, (0, 0), bag_img)
    return base

print("Building authentic agricultural product package photographs...")

# 1. Urea
im_urea = draw_fertilizer_sack(
    title_brand="IFFCO",
    product_name="NEEM COATED UREA",
    sub_title="Kisan Seva Kendra • Agricultural Fertilizer",
    grade_spec="TOTAL NITROGEN (N) : 46% MIN.",
    net_weight="45.0 kg",
    fco_info=["FCO SPECIFIED • 100% WATER SOLUBLE", "Max Retail Price Controlled by Govt. of India"],
    bag_color="#f8faf7",
    header_color="#1b5e20",
    header_text_color="#ffffff",
    accent_color="#2e7d32",
    granule_type="urea",
    granule_name="Neem Prills 46% N"
)
im_urea.save(os.path.join(OUTPUT_DIR, "urea.jpg"), quality=92)
print("Saved: urea.jpg")

# 2. DAP
im_dap = draw_fertilizer_sack(
    title_brand="IFFCO / GROMOR",
    product_name="DI-AMMONIUM PHOSPHATE",
    sub_title="High Analysis Phosphatic Fertilizer",
    grade_spec="DAP (18:46:0)",
    net_weight="50.0 kg",
    fco_info=["TOTAL N 18.0% • WATER SOLUBLE P2O5 41.0%", "Essential Basal Nutrition for All Crops"],
    bag_color="#fcfbfa",
    header_color="#004d40",
    header_text_color="#ffd54f",
    accent_color="#00796b",
    granule_type="dap",
    granule_name="DAP Granules 18:46"
)
im_dap.save(os.path.join(OUTPUT_DIR, "dap.jpg"), quality=92)
print("Saved: dap.jpg")

# 3. Potash (MOP)
im_potash = draw_fertilizer_sack(
    title_brand="INDIAN POTASH LIMITED (IPL)",
    product_name="MURIATE OF POTASH",
    sub_title="Primary Potassium Nutrient (K2O)",
    grade_spec="MOP (0:0:60)",
    net_weight="50.0 kg",
    fco_info=["POTASSIUM (AS K2O) : 60.0% MINIMUM", "Enhances Drought Tolerance, Stalk Strength & Yield"],
    bag_color="#fdfbfb",
    header_color="#b71c1c",
    header_text_color="#ffffff",
    accent_color="#d32f2f",
    granule_type="potash",
    granule_name="Pink Crystalline MOP"
)
im_potash.save(os.path.join(OUTPUT_DIR, "potash.jpg"), quality=92)
print("Saved: potash.jpg")

# 4. NPK Complex 10:26:26
im_npk = draw_fertilizer_sack(
    title_brand="IFFCO",
    product_name="NPK COMPLEX",
    sub_title="Balanced Primary Nutrient Granules",
    grade_spec="GRADE: 10:26:26",
    net_weight="50.0 kg",
    fco_info=["N 10.0% • P2O5 26.0% • K2O 26.0%", "Complete Balanced Plant Nutrition"],
    bag_color="#fafcfb",
    header_color="#0d47a1",
    header_text_color="#ffffff",
    accent_color="#1976d2",
    granule_type="dap",
    granule_name="NPK 10:26:26 Granules"
)
im_npk.save(os.path.join(OUTPUT_DIR, "npk.jpg"), quality=92)
print("Saved: npk.jpg")

# 5. SSP (Single Super Phosphate)
im_ssp = draw_fertilizer_sack(
    title_brand="COROMANDEL GROMOR",
    product_name="SINGLE SUPER PHOSPHATE",
    sub_title="Phosphorus + Sulphur + Calcium Granular",
    grade_spec="SSP (16% P2O5 • 11% S)",
    net_weight="50.0 kg",
    fco_info=["WATER SOLUBLE P2O5 16% • SULPHUR 11% • Ca 19%", "Proven Triple Benefit for Oilseeds & Pulses"],
    bag_color="#fdfcfa",
    header_color="#c62828",
    header_text_color="#ffeb3b",
    accent_color="#e53935",
    granule_type="ssp",
    granule_name="Granular SSP 16% P"
)
im_ssp.save(os.path.join(OUTPUT_DIR, "ssp.jpg"), quality=92)
print("Saved: ssp.jpg")

# 6. Sulfur Fertilizer (90% WDG)
im_sulfur = draw_fertilizer_sack(
    title_brand="AGRICULTURAL SULPHUR",
    product_name="ELEMENTAL SULPHUR 90% WDG",
    sub_title="4th Major Plant Nutrient Formulation",
    grade_spec="SULPHUR (S) : 90% PASTILLES",
    net_weight="25.0 kg",
    fco_info=["WATER DISPERSIBLE • SOIL pH CORRECTOR", "Essential for Chlorophyll & High Oil Content"],
    bag_color="#fffde7",
    header_color="#f57f17",
    header_text_color="#ffffff",
    accent_color="#fbc02d",
    granule_type="sulfur",
    granule_name="Sulphur 90% Pastilles"
)
im_sulfur.save(os.path.join(OUTPUT_DIR, "sulfur_fertilizer.jpg"), quality=92)
print("Saved: sulfur_fertilizer.jpg")

# 7. Vermicompost / Bio-Enriched Compost
im_vermi = draw_fertilizer_sack(
    title_brand="KRISHI VIGYAN KENDRA",
    product_name="BIO-ENRICHED VERMICOMPOST",
    sub_title="100% Pure Earthworm Organic Manure",
    grade_spec="ORGANIC CARBON : 18% MIN.",
    net_weight="50.0 kg",
    fco_info=["ENRICHED WITH AZOTOBACTER & TRICHODERMA", "Restores Soil Biology, Humus & Moisture Retention"],
    bag_color="#f5f7f2",
    header_color="#2e7d32",
    header_text_color="#ffffff",
    accent_color="#43a047",
    granule_type="compost",
    granule_name="Pure Worm Castings"
)
im_vermi.save(os.path.join(OUTPUT_DIR, "vermicompost.jpg"), quality=92)
print("Saved: vermicompost.jpg")

# 8. Neem Cake
im_neem = draw_fertilizer_sack(
    title_brand="KARNATAKA AGRO CHEMICALS",
    product_name="PURE COLD-PRESSED NEEM CAKE",
    sub_title="Natural Soil Conditioner & Organic Manure",
    grade_spec="NEEMGOLD ORGANIC FERTILIZER",
    net_weight="50.0 kg",
    fco_info=["N 3.5% • P 1.0% • K 1.5% • AZADIRACHTIN", "Protects Plant Roots from Nematodes & Termites"],
    bag_color="#fbf8f5",
    header_color="#33691e",
    header_text_color="#ffffff",
    accent_color="#558b2f",
    granule_type="neem_cake",
    granule_name="Crushed Neem Cake"
)
im_neem.save(os.path.join(OUTPUT_DIR, "neem_cake.jpg"), quality=92)
print("Saved: neem_cake.jpg")

# 9. Zinc Sulphate
im_zinc = draw_fertilizer_sack(
    title_brand="ARIES CHELAMIN Zn",
    product_name="ZINC SULPHATE HEPTAHYDRATE",
    sub_title="Essential Agricultural Micronutrient",
    grade_spec="ELEMENTAL ZINC (Zn) : 21%",
    net_weight="5.0 kg",
    fco_info=["FCO STANDARDS • CURES KHAIRA DISEASE", "Fast Absorption for Paddy, Maize & Sugarcane"],
    bag_color="#f3f8fa",
    header_color="#006064",
    header_text_color="#ffffff",
    accent_color="#00838f",
    granule_type="zinc",
    granule_name="Zinc Crystals 21%"
)
im_zinc.save(os.path.join(OUTPUT_DIR, "zinc.jpg"), quality=92)
print("Saved: zinc.jpg")

# 10. Agricultural Gypsum
im_gypsum = draw_fertilizer_sack(
    title_brand="FCI ARAVALI GYPSUM",
    product_name="AGRICULTURAL GYPSUM",
    sub_title="Natural Soil Reclaimer for Sodic Soils",
    grade_spec="CALCIUM SULPHATE (CaSO4.2H2O)",
    net_weight="50.0 kg",
    fco_info=["CALCIUM 22% • SULPHUR 18% POWDER", "Breaks Heavy Clay & Reclaims Alkaline Fields"],
    bag_color="#f8f9f8",
    header_color="#455a64",
    header_text_color="#ffffff",
    accent_color="#607d8b",
    granule_type="zinc",
    granule_name="Mineral Gypsum"
)
im_gypsum.save(os.path.join(OUTPUT_DIR, "gypsum.jpg"), quality=92)
print("Saved: gypsum.jpg")

# 11. Certified Wheat Seeds
im_wheat = draw_fertilizer_sack(
    title_brand="NATIONAL SEEDS CORP. (NSC)",
    product_name="CERTIFIED WHEAT SEEDS",
    sub_title="Variety: HD-2967 (Pusa Yashasvi)",
    grade_spec="PURITY 99% • GERMINATION 90% MIN.",
    net_weight="40.0 kg",
    fco_info=["BLUE CERTIFICATION TAG • TREATED WITH THIRAM", "High Tiller Count & Rust Resistant Variety"],
    bag_color="#fffbf5",
    header_color="#d84315",
    header_text_color="#ffffff",
    accent_color="#f4511e",
    granule_type="potash",
    granule_name="HD-2967 Wheat Grains"
)
im_wheat.save(os.path.join(OUTPUT_DIR, "wheat_seeds.jpg"), quality=92)
print("Saved: wheat_seeds.jpg")

# 12. Certified Paddy Seeds
im_paddy = draw_fertilizer_sack(
    title_brand="KARNATAKA STATE SEEDS CORP (KSSC)",
    product_name="CERTIFIED PADDY SEEDS",
    sub_title="Variety: RNR-15048 (Telangana Sona)",
    grade_spec="PURITY 98% • LOW GLYCEMIC INDEX",
    net_weight="25.0 kg",
    fco_info=["OFFICIAL BLUE TAG • TREATED SEED PACK", "Superfine Grain & Blast Disease Resistant"],
    bag_color="#fefdfa",
    header_color="#2e7d32",
    header_text_color="#ffffff",
    accent_color="#388e3c",
    granule_type="ssp",
    granule_name="RNR-15048 Paddy Grains"
)
im_paddy.save(os.path.join(OUTPUT_DIR, "paddy_seeds.jpg"), quality=92)
print("Saved: paddy_seeds.jpg")

# Resize & optimize tractor.jpg and knapsack_sprayer.jpg to clean standard 800x600 with clean framing
def frame_photo(fpath, max_w=800, max_h=600):
    if not os.path.isfile(fpath):
        return
    try:
        im = Image.open(fpath)
        im = im.convert("RGB")
        im.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
        
        # Center onto clean studio canvas
        canvas = Image.new("RGB", (max_w, max_h), "#f8faf9")
        # Draw soft shadow
        cdraw = ImageDraw.Draw(canvas)
        cdraw.ellipse([max_w // 2 - 220, max_h - 45, max_w // 2 + 220, max_h - 15], fill="#dbe3dc")
        
        offset_x = (max_w - im.width) // 2
        offset_y = (max_h - im.height) // 2
        canvas.paste(im, (offset_x, offset_y))
        canvas.save(fpath, quality=90)
        print(f"Framed & optimized: {os.path.basename(fpath)}")
    except Exception as e:
        print(f"Error framing {fpath}: {e}")

frame_photo(os.path.join(OUTPUT_DIR, "tractor.jpg"))
frame_photo(os.path.join(OUTPUT_DIR, "knapsack_sprayer.jpg"))

print("\nALL PRODUCT PHOTOGRAPHS GENERATED SUCCESSFULLY!")
