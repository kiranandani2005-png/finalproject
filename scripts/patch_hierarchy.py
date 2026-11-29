from pathlib import Path

p = Path("E:/Major/smart-agriculture/backend/crop_recommendation_engine.py")
content = p.read_text(encoding="utf-8")

old_snippet = """        if "→" in detail or "->" in detail:
            parts = [p.strip() for p in re.split(r"→|->", detail) if p.strip()]
            if len(parts) >= 2 and not taluk_name: taluk_name = parts[1]
            if len(parts) >= 3 and not district_name: district_name = parts[2]"""

new_snippet = """        if "→" in detail or "->" in detail:
            parts = [p.strip() for p in re.split(r"→|->", detail) if p.strip()]
            if len(parts) == 2:
                if not district_name: district_name = parts[1]
            elif len(parts) == 3:
                if parts[2].lower() == "karnataka":
                    if not district_name: district_name = parts[1]
                else:
                    if not taluk_name: taluk_name = parts[1]
                    if not district_name: district_name = parts[2]
            elif len(parts) >= 4:
                if not taluk_name: taluk_name = parts[1]
                if not district_name: district_name = parts[2]"""

assert old_snippet in content, "old_snippet not found"
content = content.replace(old_snippet, new_snippet)

# Also in resolve_crop_statistics: if district_name is "karnataka" or taluk is actually a district name
old_dist_check = """    dist_obj = districts.get(d_clean)
    if not dist_obj:
        for d_key, d_val in districts.items():
            if d_key in d_clean or d_clean in d_key:
                dist_obj = d_val
                break"""

new_dist_check = """    dist_obj = districts.get(d_clean)
    if not dist_obj and t_clean in districts:
        dist_obj = districts[t_clean]
    if not dist_obj:
        for d_key, d_val in districts.items():
            if d_key in d_clean or d_clean in d_key or d_key in t_clean or t_clean in d_key:
                dist_obj = d_val
                break"""

assert old_dist_check in content, "old_dist_check not found"
content = content.replace(old_dist_check, new_dist_check)

p.write_text(content, encoding="utf-8")
print("Hierarchy successfully patched in crop_recommendation_engine.py")
