fp = r"e:\Major\smart-agriculture\backend\features.py"
with open(fp, "r", encoding="utf-8") as f:
    text = f.read()

target = """    if category and category.upper() != "ALL":
        sql += " AND LOWER(m.category) = LOWER(?)"
        params.append(category)"""

replacement = """    if category and category.upper() != "ALL":
        sql += " AND LOWER(m.category) = LOWER(?)"
        params.append(category)
    if crop and crop.lower() != "all":
        sql += " AND (LOWER(m.title) LIKE ? OR LOWER(COALESCE(m.description, '')) LIKE ? OR LOWER(COALESCE(m.variety, '')) LIKE ? OR LOWER(COALESCE(m.category, '')) LIKE ?)"
        c_pat = f"%{crop.strip().lower()}%"
        params.extend([c_pat, c_pat, c_pat, c_pat])"""

assert target in text, "target not found in features.py"
text = text.replace(target, replacement)

with open(fp, "w", encoding="utf-8") as f:
    f.write(text)

print("Updated backend/features.py with crop filtering!")
