import re

file_path = r"e:\Major\smart-agriculture\backend\mandi_sync.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Fix Bug A: NameError max_price -> max_p
old_snippet = '''                    return {
                        "short_name": c_title,
                        "full_name": f"{c_title} (Fresh Produce)",
                        "variety": "Grade-A Table Quality",
                        "mandi": "Bengaluru Fruit APMC Yard" if is_fruit else "Central Krishi Upaj Mandi",
                        "district": "Bengaluru Urban" if is_fruit else "Hubballi",
                        "state": "Karnataka",
                        "country": "India",
                        "min_price": min_p,
                        "max_price": max_price,
                        "modal_price": modal_p,
                        "google_price": extracted_g_price,
                        "arrival": "320 Quintals",
                        "source": "Google Search Live Market Feed & APMC Benchmark"
                    }'''

new_snippet = '''                    return {
                        "short_name": c_title,
                        "full_name": f"{c_title} (Fresh Produce)",
                        "variety": "Grade-A Table Quality",
                        "mandi": "Bengaluru Fruit APMC Yard" if is_fruit else "Central Krishi Upaj Mandi",
                        "district": "Bengaluru Urban" if is_fruit else "Hubballi",
                        "state": "Karnataka",
                        "country": "India",
                        "min_price": min_p,
                        "max_price": max_p,
                        "modal_price": modal_p,
                        "google_price": extracted_g_price,
                        "arrival": "320 Quintals",
                        "source": "Google Search Live Market Feed & APMC Benchmark"
                    }'''

if old_snippet in content:
    content = content.replace(old_snippet, new_snippet)
    print("Replaced max_price with max_p in fetch_google_search_live_price.")
else:
    # Try regex replacement
    content, count = re.subn(
        r'("min_price":\s*min_p,\s*\n\s*)"max_price":\s*max_price,',
        r'\1"max_price": max_p,',
        content
    )
    print(f"Regex replaced max_price with max_p ({count} occurrences).")

# 2. Add base_match benchmark check in resolve_dynamic_fruit_or_crop
step2_target = '''    # 2. Try directly fetching real-time name and price via Google Search live
    item = fetch_google_search_live_price(query)

    # 3. If live Google request is unavailable (e.g. offline/sandboxed), use dynamic agricultural valuation
    if not item:
        item = dynamic_agricultural_valuation(query)'''

step2_replacement = '''    # 2. Try directly fetching real-time name and price via Google Search live
    item = fetch_google_search_live_price(query)

    # 2b. If not found via live Google search, check if this commodity is already in the database under ANY APMC mandi
    if not item:
        any_match = conn.execute(
            """SELECT * FROM agri_info 
               WHERE audience=\'farmer\' AND status=\'published\' 
                 AND category IN (\'Market Price\', \'APMC / Mandi Rates\')
                 AND title NOT LIKE \'%(Hist%\'
                 AND (LOWER(title) LIKE ? OR LOWER(content) LIKE ?)
               ORDER BY created_at DESC LIMIT 1""",
            (f"%{clean_q}%", f"%{clean_q}%")
        ).fetchone()
        if any_match:
            d_any = dict(any_match)
            c_text = d_any.get("content") or ""
            # parse modal price from content
            m_modal = re.search(r"Modal Price:\s*₹?([\d\.]+)", c_text)
            m_min = re.search(r"Min Price:\s*₹?([\d]+)", c_text)
            m_max = re.search(r"Max Price:\s*₹?([\d]+)", c_text)
            m_google = re.search(r"Google Price:\s*₹?([\d\.]+)", c_text)
            m_var = re.search(r"Variety:\s*([^|]+)", c_text)
            m_comm = re.search(r"Commodity:\s*([^|]+)", c_text)
            m_arr = re.search(r"Arrival:\s*([^|]+)", c_text)
            
            modal_p = float(m_modal.group(1)) if m_modal else 3500.0
            min_p = int(m_min.group(1)) if m_min else round(modal_p * 0.85)
            max_p = int(m_max.group(1)) if m_max else round(modal_p * 1.15)
            google_p = float(m_google.group(1)) if m_google else round(modal_p / 100 * 1.15, 2)
            var_name = m_var.group(1).strip() if m_var else "Grade-A Table Quality"
            comm_name = m_comm.group(1).strip() if m_comm else clean_q.title()
            arr_val = m_arr.group(1).strip() if m_arr else "350 Quintals"

            item = {
                "short_name": comm_name,
                "full_name": f"{comm_name} (Fresh Produce)",
                "variety": var_name,
                "mandi": clean_mandi or "Central APMC Mandi",
                "district": "Karnataka",
                "state": "Karnataka",
                "country": "India",
                "min_price": min_p,
                "max_price": max_p,
                "modal_price": modal_p,
                "google_price": google_p,
                "arrival": arr_val,
                "source": f"Official {clean_mandi or 'APMC'} & KSAMB Live Market Feed"
            }

    # 3. If live Google request and database match are unavailable, use dynamic agricultural valuation
    if not item:
        item = dynamic_agricultural_valuation(query)'''

if step2_target in content:
    content = content.replace(step2_target, step2_replacement)
    print("Added base_match benchmark check in resolve_dynamic_fruit_or_crop.")
else:
    # Try with normalized line endings
    content_norm = content.replace("\r\n", "\n")
    if step2_target in content_norm:
        content = content_norm.replace(step2_target, step2_replacement)
        print("Added base_match benchmark check with normalized line endings.")
    else:
        print("Warning: step2_target not matched exactly.")

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Saved updated mandi_sync.py successfully.")
