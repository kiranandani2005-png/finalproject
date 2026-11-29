import os
import random
from PIL import Image, ImageDraw, ImageFont

OUTPUT_DIR = r"e:\Major\smart-agriculture\images\products"
os.makedirs(OUTPUT_DIR, exist_ok=True)

WIDTH, HEIGHT = 800, 600

def get_font(size, bold=True):
    font_name = "arialbd.ttf" if bold else "arial.ttf"
    font_path = os.path.join(r"C:\Windows\Fonts", font_name)
    try:
        return ImageFont.truetype(font_path, size)
    except Exception:
        return ImageFont.load_default()

def draw_studio_background():
    img = Image.new("RGB", (WIDTH, HEIGHT), "#f8faf9")
    draw = ImageDraw.Draw(img)
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        if ratio < 0.65:
            r = int(248 - ratio * 10)
            g = int(250 - ratio * 8)
            b = int(249 - ratio * 10)
        else:
            floor_ratio = (ratio - 0.65) / 0.35
            r = int(241 - floor_ratio * 12)
            g = int(244 - floor_ratio * 10)
            b = int(242 - floor_ratio * 12)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))
    
    # Ground shadow ellipse with plenty of room below bag
    draw.ellipse([210, 505, 590, 545], fill="#dbe3dc")
    draw.ellipse([240, 512, 560, 540], fill="#ccdacd")
    return img

def create_sack(
    filename,
    brand_name,
    product_name,
    sub_title,
    grade_spec,
    net_weight,
    fco_lines,
    bag_color="#f8faf7",
    header_color="#1b5e20",
    header_text_color="#ffffff",
    accent_color="#2e7d32",
    granule_type="urea",
    granule_name="Prilled Urea",
    pouch_mode=False
):
    base = draw_studio_background()
    
    # Perfectly centered bag bounds:
    # 95px from top, 100px from bottom -> NEVER CROPPED!
    bx0, by0, bx1, by1 = 265, 95, 535, 505
    if pouch_mode:
        bx0, by0, bx1, by1 = 285, 120, 515, 485

    bag_img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(bag_img)
    
    # Subtle curved silhouette
    points = [
        (bx0 + 15, by0), (bx1 - 15, by0),
        (bx1 + 10, by0 + 35), (bx1 + 14, by0 + 130), (bx1 + 10, by1 - 50),
        (bx1 - 8, by1), (bx0 + 8, by1),
        (bx0 - 10, by1 - 50), (bx0 - 14, by0 + 130), (bx0 - 10, by0 + 35)
    ]
    bdraw.polygon(points, fill=bag_color)
    
    # Texture lines
    for ly in range(by0, by1, 8):
        bdraw.line([(bx0 - 10, ly), (bx1 + 10, ly)], fill=(0, 0, 0, 8), width=1)
    for lx in range(bx0 - 10, bx1 + 10, 8):
        bdraw.line([(lx, by0), (lx, by1)], fill=(0, 0, 0, 6), width=1)

    # Top stitched seam & lip
    bdraw.rectangle([bx0 + 8, by0 - 4, bx1 - 8, by0 + 8], fill="#dfdad0")
    for st in range(bx0 + 14, bx1 - 14, 12):
        bdraw.line([(st, by0 - 2), (st + 8, by0 + 6)], fill="#8d6e63", width=2)

    # Header Brand Banner
    h_top = by0 + 20
    h_bottom = h_top + 68
    bdraw.rectangle([bx0 - 12, h_top, bx1 + 12, h_bottom], fill=header_color)
    bdraw.rectangle([bx0 - 12, h_bottom, bx1 + 12, h_bottom + 4], fill=accent_color)
    
    # Brand Name (Clean, perfectly fitted)
    font_brand = get_font(23, bold=True)
    bdraw.text((bx0 + (bx1 - bx0) // 2, h_top + 18), brand_name, fill=header_text_color, font=font_brand, anchor="mm")
    
    # Sub title
    font_sub = get_font(11, bold=True)
    bdraw.text((bx0 + (bx1 - bx0) // 2, h_top + 46), sub_title, fill=header_text_color, font=font_sub, anchor="mm")

    # Product Name Center
    p_center_y = h_bottom + 52
    font_pname = get_font(21, bold=True)
    bdraw.text((bx0 + (bx1 - bx0) // 2, p_center_y), product_name, fill="#1c2d1e", font=font_pname, anchor="mm")

    # Grade & Analysis
    font_grade = get_font(15, bold=True)
    bdraw.text((bx0 + (bx1 - bx0) // 2, p_center_y + 28), grade_spec, fill=accent_color, font=font_grade, anchor="mm")

    # FCO Compliance box
    fco_y = p_center_y + 64
    bdraw.rectangle([bx0 + 16, fco_y, bx1 - 16, fco_y + 36], fill="#edf4ed", outline=accent_color, width=1)
    bdraw.text((bx0 + (bx1 - bx0) // 2, fco_y + 11), fco_lines[0], fill="#234226", font=get_font(10, bold=True), anchor="mm")
    bdraw.text((bx0 + (bx1 - bx0) // 2, fco_y + 25), fco_lines[1], fill="#556c5c", font=get_font(9, bold=False), anchor="mm")

    # Circular Window Showing Real Fertilizer Granules / Prills
    win_cx, win_cy, win_r = (bx0 + bx1) // 2, fco_y + 88, 38
    bdraw.ellipse([win_cx - win_r - 2, win_cy - win_r - 2, win_cx + win_r + 2, win_cy + win_r + 2], fill=accent_color)
    bdraw.ellipse([win_cx - win_r, win_cy - win_r, win_cx + win_r, win_cy + win_r], fill="#ffffff")
    
    g_img = Image.new("RGBA", (win_r * 2, win_r * 2), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(g_img)
    random.seed(hash(filename) % 100000)
    
    if granule_type == "urea":
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#e8ebe8")
        for _ in range(180):
            gx, gy, gr = random.randint(4, win_r * 2 - 4), random.randint(4, win_r * 2 - 4), random.randint(3, 5)
            s = random.randint(245, 255)
            gdraw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(s, s, s, 255), outline="#c5ccc5")
    elif granule_type == "dap":
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#5a524a")
        for _ in range(200):
            gx, gy, gr = random.randint(4, win_r * 2 - 4), random.randint(4, win_r * 2 - 4), random.randint(3, 5)
            s = random.randint(70, 110)
            gdraw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(s, s - 8, s - 15, 255), outline="#423b35")
    elif granule_type == "potash":
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#b34a3b")
        for _ in range(210):
            gx, gy, gr = random.randint(4, win_r * 2 - 4), random.randint(4, win_r * 2 - 4), random.randint(2, 4)
            gdraw.rectangle([gx - gr, gy - gr, gx + gr, gy + gr], fill=(random.randint(180, 230), random.randint(60, 100), random.randint(60, 90), 255))
    elif granule_type == "sulfur":
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#fbc02d")
        for _ in range(190):
            gx, gy, gr = random.randint(4, win_r * 2 - 4), random.randint(4, win_r * 2 - 4), random.randint(3, 5)
            gdraw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(255, random.randint(220, 245), random.randint(30, 80), 255), outline="#c49000")
    elif granule_type == "ssp":
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#757575")
        for _ in range(200):
            gx, gy, gr = random.randint(4, win_r * 2 - 4), random.randint(4, win_r * 2 - 4), random.randint(3, 5)
            s = random.randint(110, 150)
            gdraw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(s, s, s, 255), outline="#595959")
    elif granule_type == "compost":
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#271c14")
        for _ in range(240):
            gx, gy, gr = random.randint(3, win_r * 2 - 3), random.randint(3, win_r * 2 - 3), random.randint(2, 4)
            s = random.randint(40, 70)
            gdraw.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(s, s - 10, s - 20, 255))
    elif granule_type == "neem_cake":
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#5d4037")
        for _ in range(220):
            gx, gy, gr = random.randint(3, win_r * 2 - 3), random.randint(3, win_r * 2 - 3), random.randint(2, 5)
            gdraw.rectangle([gx - gr, gy - gr, gx + gr, gy + gr], fill=(random.randint(90, 130), random.randint(60, 90), random.randint(30, 50), 255))
    elif granule_type == "zinc":
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#cfd8dc")
        for _ in range(200):
            gx, gy, gr = random.randint(3, win_r * 2 - 3), random.randint(3, win_r * 2 - 3), random.randint(2, 4)
            s = random.randint(225, 255)
            gdraw.rectangle([gx - gr, gy - gr, gx + gr, gy + gr], fill=(s, s, s, 255), outline="#90a4ae")
    elif granule_type == "npk_foliar":
        gdraw.rectangle([0, 0, win_r * 2, win_r * 2], fill="#e0f2f1")
        for _ in range(220):
            gx, gy, gr = random.randint(3, win_r * 2 - 3), random.randint(3, win_r * 2 - 3), random.randint(2, 4)
            gdraw.rectangle([gx - gr, gy - gr, gx + gr, gy + gr], fill=(random.randint(210, 240), 255, random.randint(230, 250), 255), outline="#80cbc4")

    mask = Image.new("L", (win_r * 2, win_r * 2), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.ellipse([0, 0, win_r * 2, win_r * 2], fill=255)
    bag_img.paste(g_img, (win_cx - win_r, win_cy - win_r), mask)

    # Inset label
    bdraw.rectangle([win_cx - 48, win_cy + win_r - 10, win_cx + 48, win_cy + win_r + 5], fill="#1c2d1e")
    bdraw.text((win_cx, win_cy + win_r - 3), granule_name, fill="#ffffff", font=get_font(8, bold=True), anchor="mm")

    # Bottom weight tag
    bdraw.rectangle([bx0 + 16, by1 - 42, bx1 - 16, by1 - 12], fill=header_color)
    bdraw.text((bx0 + (bx1 - bx0) // 2, by1 - 27), f"NET WEIGHT: {net_weight}", fill=header_text_color, font=get_font(15, bold=True), anchor="mm")

    # Bottom stitched fold
    for st in range(bx0 + 10, bx1 - 10, 12):
        bdraw.line([(st, by1 - 4), (st + 8, by1 + 4)], fill="#8d6e63", width=2)

    base.paste(bag_img, (0, 0), bag_img)
    target_path = os.path.join(OUTPUT_DIR, filename)
    base.save(target_path, quality=93)
    print(f"Generated authentic package: {filename}")

# Generate all distinct branded fertilizer sacks:
# 1. IFFCO Urea
create_sack("urea.jpg", "IFFCO", "NEEM COATED UREA", "Kisan Seva Kendra • Agricultural Fertilizer", "NITROGEN (N) : 46% MIN.", "45.0 kg", ["FCO SPECIFIED • 100% WATER SOLUBLE", "Max Retail Price Controlled by Govt. of India"], "#f8faf7", "#1b5e20", "#ffffff", "#2e7d32", "urea", "Neem Prills 46% N")
create_sack("urea_iffco.jpg", "IFFCO", "NEEM COATED UREA", "Farmer Fertilizer Cooperative • Handigund", "NITROGEN (N) : 46% MIN.", "45.0 kg", ["FCO SPECIFIED • 100% WATER SOLUBLE", "Max Retail Price Controlled by Govt. of India"], "#f8faf7", "#1b5e20", "#ffffff", "#2e7d32", "urea", "Neem Prills 46% N")

# 2. KRIBHCO Urea (distinct header & styling)
create_sack("urea_kribhco.jpg", "KRIBHCO", "NEEM COATED UREA", "Raitha Samparka Kendra • Belagavi", "NITROGEN (N) : 46% MIN.", "45.0 kg", ["GOVERNMENT SUBSIDIZED • STATUTORY MRP", "Bio-degradable Neem Oil Inhibitor Treated"], "#f5f9f6", "#004d40", "#ffffff", "#00796b", "urea", "KRIBHCO Neem Prills")

# 3. IFFCO DAP
create_sack("dap.jpg", "IFFCO", "DI-AMMONIUM PHOSPHATE", "High Analysis Phosphatic Fertilizer", "DAP (18:46:0)", "50.0 kg", ["TOTAL N 18.0% • WATER SOLUBLE P2O5 41.0%", "Essential Basal Nutrition for All Crops"], "#fcfbfa", "#004d40", "#ffd54f", "#00796b", "dap", "DAP Granules 18:46")
create_sack("dap_iffco.jpg", "IFFCO", "DI-AMMONIUM PHOSPHATE", "Farmer Cooperative Supply • Handigund", "DAP (18:46:0)", "50.0 kg", ["TOTAL N 18.0% • WATER SOLUBLE P2O5 41.0%", "Essential Basal Nutrition for All Crops"], "#fcfbfa", "#004d40", "#ffd54f", "#00796b", "dap", "DAP Granules 18:46")

# 4. Coromandel Gromor DAP (distinct green/gold)
create_sack("dap_gromor.jpg", "COROMANDEL GROMOR", "DI-AMMONIUM PHOSPHATE", "PKPS Raibag Verified Center", "DAP GRADE: 18:46:0", "50.0 kg", ["PHOSPHATE (P2O5) 46% • NITROGEN 18%", "Coromandel International Ltd - FCO Benchmark"], "#fdfcfa", "#1b5e20", "#ffca28", "#f57f17", "dap", "Gromor DAP Granules")

# 5. Potash (MOP)
create_sack("potash.jpg", "INDIAN POTASH LIMITED", "MURIATE OF POTASH", "Primary Potassium Nutrient (K2O)", "MOP (0:0:60)", "50.0 kg", ["POTASSIUM (AS K2O) : 60.0% MINIMUM", "Enhances Drought Tolerance, Stalk Strength & Yield"], "#fdfbfb", "#b71c1c", "#ffffff", "#d32f2f", "potash", "Pink Crystalline MOP")
create_sack("potash_ipl.jpg", "INDIAN POTASH LIMITED", "MURIATE OF POTASH", "Primary Potassium Nutrient (K2O)", "MOP (0:0:60)", "50.0 kg", ["POTASSIUM (AS K2O) : 60.0% MINIMUM", "Enhances Drought Tolerance, Stalk Strength & Yield"], "#fdfbfb", "#b71c1c", "#ffffff", "#d32f2f", "potash", "Pink Crystalline MOP")

# 6. IFFCO NPK Complex 10:26:26
create_sack("npk.jpg", "IFFCO", "NPK COMPLEX", "Balanced Primary Nutrient Granules", "GRADE: 10:26:26", "50.0 kg", ["N 10.0% • P2O5 26.0% • K2O 26.0%", "Complete Balanced Plant Nutrition"], "#fafcfb", "#0d47a1", "#ffffff", "#1976d2", "dap", "NPK 10:26:26 Granules")
create_sack("npk_iffco.jpg", "IFFCO", "NPK COMPLEX", "Balanced Primary Nutrient Granules", "GRADE: 10:26:26", "50.0 kg", ["N 10.0% • P2O5 26.0% • K2O 26.0%", "Complete Balanced Plant Nutrition"], "#fafcfb", "#0d47a1", "#ffffff", "#1976d2", "dap", "NPK 10:26:26 Granules")

# 7. Coromandel Gromor SSP (Single Super Phosphate)
create_sack("ssp.jpg", "COROMANDEL GROMOR", "SINGLE SUPER PHOSPHATE", "Phosphorus + Sulphur + Calcium Granular", "SSP (16% P2O5 • 11% S)", "50.0 kg", ["WATER SOLUBLE P2O5 16% • SULPHUR 11% • Ca 19%", "Proven Triple Benefit for Oilseeds & Pulses"], "#fdfcfa", "#c62828", "#ffeb3b", "#e53935", "ssp", "Granular SSP 16% P")
create_sack("ssp_gromor.jpg", "COROMANDEL GROMOR", "SINGLE SUPER PHOSPHATE", "Gokak Agro Kendra Supply", "SSP (16% P2O5 • 11% S)", "50.0 kg", ["WATER SOLUBLE P2O5 16% • SULPHUR 11% • Ca 19%", "Proven Triple Benefit for Oilseeds & Pulses"], "#fdfcfa", "#c62828", "#ffeb3b", "#e53935", "ssp", "Granular SSP 16% P")

# 8. Mahadhan NPK 19:19:19 Foliar Pouch
create_sack("npk_191919.jpg", "MAHADHAN AGRI", "WATER SOLUBLE NPK", "Foliar Grade & Fertigation Formula", "GRADE: 19:19:19 BALANCED", "1.0 kg", ["100% WATER SOLUBLE • FAST ABSORPTION", "Rapid Foliar Recovery for Horticultural & Cash Crops"], "#f0fbfb", "#00695c", "#ffffff", "#00897b", "npk_foliar", "19:19:19 Foliar Grade", pouch_mode=True)

# 9. Elemental Sulphur 90% WDG
create_sack("sulfur_fertilizer.jpg", "AGRICULTURAL SULPHUR", "ELEMENTAL SULPHUR 90%", "4th Major Essential Plant Nutrient", "SULPHUR (S) : 90% PASTILLES", "25.0 kg", ["WATER DISPERSIBLE • SOIL pH CORRECTOR", "Essential for Chlorophyll & High Oil Content"], "#fffde7", "#f57f17", "#ffffff", "#fbc02d", "sulfur", "Sulphur 90% Pastilles")

# 10. Krishi Vigyan Kendra Bio-Enriched Compost
create_sack("compost_kvk.jpg", "KRISHI VIGYAN KENDRA", "BIO-ENRICHED VERMICOMPOST", "100% Pure Earthworm Organic Manure", "ORGANIC CARBON : 18% MIN.", "50.0 kg", ["ENRICHED WITH AZOTOBACTER & TRICHODERMA", "Restores Soil Biology, Humus & Moisture Retention"], "#f5f7f2", "#2e7d32", "#ffffff", "#43a047", "compost", "Pure Worm Castings")
create_sack("vermicompost.jpg", "KRISHI VIGYAN KENDRA", "BIO-ENRICHED VERMICOMPOST", "100% Pure Earthworm Organic Manure", "ORGANIC CARBON : 18% MIN.", "50.0 kg", ["ENRICHED WITH AZOTOBACTER & TRICHODERMA", "Restores Soil Biology, Humus & Moisture Retention"], "#f5f7f2", "#2e7d32", "#ffffff", "#43a047", "compost", "Pure Worm Castings")

# 11. UAS Dharwad Vermicompost
create_sack("vermicompost_dharwad.jpg", "UAS DHARWAD", "ENRICHED VERMICOMPOST", "University Bio-Nutrients Unit", "ORGANIC CARBON : 16% MIN.", "50.0 kg", ["SCIENTIFICALLY FORMULATED ORGANIC COMPOST", "University of Agricultural Sciences, Dharwad"], "#f4f8f4", "#1b5e20", "#ffffff", "#388e3c", "compost", "UAS Dharwad Castings")

# 12. Neem Cake
create_sack("neem_cake.jpg", "KARNATAKA AGRO", "PURE COLD-PRESSED NEEM CAKE", "Natural Soil Conditioner & Organic Manure", "NEEMGOLD ORGANIC FERTILIZER", "50.0 kg", ["N 3.5% • P 1.0% • K 1.5% • AZADIRACHTIN", "Protects Plant Roots from Nematodes & Termites"], "#fbf8f5", "#33691e", "#ffffff", "#558b2f", "neem_cake", "Crushed Neem Cake")

# 13. Zinc Sulphate
create_sack("zinc.jpg", "ARIES CHELAMIN Zn", "ZINC SULPHATE HEPTAHYDRATE", "Essential Agricultural Micronutrient", "ELEMENTAL ZINC (Zn) : 21%", "5.0 kg", ["FCO STANDARDS • CURES KHAIRA DISEASE", "Fast Absorption for Paddy, Maize & Sugarcane"], "#f3f8fa", "#006064", "#ffffff", "#00838f", "zinc", "Zinc Crystals 21%")

print("All brand-specific packaging generated with safe vertical margins!")
