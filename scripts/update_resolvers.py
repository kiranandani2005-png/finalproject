import re

# 1. Update backend/image_provider.py
ip_path = r"e:\Major\smart-agriculture\backend\image_provider.py"
with open(ip_path, "r", encoding="utf-8") as f:
    ip_content = f.read()

# Update CURATED_AGRI_PHOTOS and match_curated_agri_photo
old_matcher_target = """    # 3. Neem-based Fertilizers & Products
    if "neem" in combined and any(k in combined for k in ["cake", "fertilizer", "fertiliser", "organic", "gold", "manure", "based"]):
        if "oil" not in combined and "urea" not in combined:
            return CURATED_AGRI_PHOTOS["neem cake"]
    if "neem oil" in combined:
        return CURATED_AGRI_PHOTOS["neem oil"]
    if "neem coated urea" in combined or "urea" in combined:
        return CURATED_AGRI_PHOTOS["neem coated urea"]"""

new_matcher_code = """    # Specific Brand Matches for Urea
    if "urea" in combined:
        if "kribhco" in combined:
            return "/images/products/urea_kribhco.jpg"
        return "/images/products/urea_iffco.jpg"

    # Specific Brand Matches for DAP
    if "dap" in combined or "di-ammonium" in combined:
        if "gromor" in combined or "coromandel" in combined:
            return "/images/products/dap_gromor.jpg"
        return "/images/products/dap_iffco.jpg"

    # Specific Brand Matches for Potash
    if any(k in combined for k in ["potassium", "potash", "mop", "muriate of potash"]):
        return "/images/products/potash_ipl.jpg"

    # Specific Brand Matches for NPK
    if "19:19:19" in combined:
        return "/images/products/npk_191919.jpg"
    if "10:26:26" in combined or "npk complex" in combined:
        return "/images/products/npk_iffco.jpg"

    # Specific Brand Matches for Compost
    if "vermicompost" in combined or "compost" in combined:
        if "dharwad" in combined:
            return "/images/products/vermicompost_dharwad.jpg"
        if "kvk" in combined or "test" in combined:
            return "/images/products/compost_kvk.jpg"
        return "/images/products/vermicompost.jpg"

    # 3. Neem-based Fertilizers & Products
    if "neem" in combined and any(k in combined for k in ["cake", "fertilizer", "fertiliser", "organic", "gold", "manure", "based"]):
        if "oil" not in combined and "urea" not in combined:
            return CURATED_AGRI_PHOTOS["neem cake"]
    if "neem oil" in combined:
        return CURATED_AGRI_PHOTOS["neem oil"]"""

if old_matcher_target in ip_content:
    ip_content = ip_content.replace(old_matcher_target, new_matcher_code)
    with open(ip_path, "w", encoding="utf-8") as f:
        f.write(ip_content)
    print("Updated backend/image_provider.py with brand-level resolvers")
else:
    print("WARNING: old_matcher_target not found in backend/image_provider.py")

# 2. Update js/features-farmer.js
js_path = r"e:\Major\smart-agriculture\js\features-farmer.js"
with open(js_path, "r", encoding="utf-8") as f:
    js_content = f.read()

old_js_matcher = """    // 1. Potassium Fertilizers (MOP / SOP / Potash)
    if (allText.includes("potash") || allText.includes("mop") || allText.includes("potassium") || allText.includes("sop")) {
      return "/images/products/potash.jpg";
    }

    // 2. Sulfur Fertilizers & Soil Amendments
    if (allText.includes("bensulf") || allText.includes("elemental sulfur") || allText.includes("elemental sulphur") || (allText.includes("sulfur") && !allText.includes("zinc") && !allText.includes("single")) || (allText.includes("sulphur") && !allText.includes("zinc") && !allText.includes("single"))) {
      return "/images/products/sulfur_fertilizer.jpg";
    }
    if (allText.includes("single super phosphate") || allText.includes("ssp")) {
      return "/images/products/ssp.jpg";
    }

    // 3. Neem-based Fertilizers & Organic Products
    if (allText.includes("neem") && (allText.includes("cake") || allText.includes("fertiliz") || allText.includes("organic") || allText.includes("manure") || allText.includes("gold") || allText.includes("based")) && !allText.includes("oil") && !allText.includes("urea")) {
      return "/images/products/neem_cake.jpg";
    }
    if (allText.includes("neem oil") || (allText.includes("neem") && allText.includes("pesticid"))) {
      return "/images/products/neem_oil.jpg";
    }
    if (allText.includes("urea")) {
      return "/images/products/urea.jpg";
    }"""

new_js_matcher = """    // 1. Specific Brand Matches for Urea
    if (allText.includes("urea")) {
      if (allText.includes("kribhco")) return "/images/products/urea_kribhco.jpg";
      return "/images/products/urea_iffco.jpg";
    }

    // 2. Specific Brand Matches for DAP
    if (allText.includes("dap") || allText.includes("di-ammonium")) {
      if (allText.includes("gromor") || allText.includes("coromandel")) return "/images/products/dap_gromor.jpg";
      return "/images/products/dap_iffco.jpg";
    }

    // 3. Potassium Fertilizers (MOP / SOP / Potash)
    if (allText.includes("potash") || allText.includes("mop") || allText.includes("potassium") || allText.includes("sop")) {
      return "/images/products/potash_ipl.jpg";
    }

    // 4. Sulfur Fertilizers & Soil Amendments
    if (allText.includes("bensulf") || allText.includes("elemental sulfur") || allText.includes("elemental sulphur") || (allText.includes("sulfur") && !allText.includes("zinc") && !allText.includes("single")) || (allText.includes("sulphur") && !allText.includes("zinc") && !allText.includes("single"))) {
      return "/images/products/sulfur_fertilizer.jpg";
    }
    if (allText.includes("single super phosphate") || allText.includes("ssp")) {
      return "/images/products/ssp_gromor.jpg";
    }

    // 5. NPK Complexes
    if (allText.includes("19:19:19")) {
      return "/images/products/npk_191919.jpg";
    }
    if (allText.includes("10:26:26") || allText.includes("npk complex") || (allText.includes("npk") && !allText.includes("19:19:19"))) {
      return "/images/products/npk_iffco.jpg";
    }

    // 6. Vermicompost & Organic Manure
    if (allText.includes("vermicompost") || allText.includes("compost")) {
      if (allText.includes("dharwad")) return "/images/products/vermicompost_dharwad.jpg";
      if (allText.includes("kvk") || allText.includes("test")) return "/images/products/compost_kvk.jpg";
      return "/images/products/vermicompost.jpg";
    }

    // 7. Neem-based Fertilizers & Organic Products
    if (allText.includes("neem") && (allText.includes("cake") || allText.includes("fertiliz") || allText.includes("organic") || allText.includes("manure") || allText.includes("gold") || allText.includes("based")) && !allText.includes("oil") && !allText.includes("urea")) {
      return "/images/products/neem_cake.jpg";
    }
    if (allText.includes("neem oil") || (allText.includes("neem") && allText.includes("pesticid"))) {
      return "/images/products/neem_oil.jpg";
    }"""

if old_js_matcher in js_content:
    js_content = js_content.replace(old_js_matcher, new_js_matcher)
    with open(js_path, "w", encoding="utf-8") as f:
        f.write(js_content)
    print("Updated js/features-farmer.js with brand-level resolvers")
else:
    print("WARNING: old_js_matcher not found in js/features-farmer.js")
