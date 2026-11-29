from pathlib import Path

p = Path("E:/Major/smart-agriculture/backend/crop_recommendation_engine.py")
content = p.read_text(encoding="utf-8")

old_snippet = """            elif "year_round" in c_data.get("seasons", []) or c_data.get("duration_category") == "long":
                s_info = cal.get("year_round") or cal.get("kharif") or {}
                sowing_window = s_info.get("sowing", "Flexible under irrigation")
                harvest_window = s_info.get("harvest", "10-12 months from planting")
                season_matched = True
                score += 6"""

new_snippet = """            elif "year_round" in c_data.get("seasons", []):
                s_info = cal.get("year_round") or cal.get("kharif") or {}
                sowing_window = s_info.get("sowing", "Flexible under irrigation")
                harvest_window = s_info.get("harvest", "10-12 months from planting")
                season_matched = True
                score += 6"""

assert old_snippet in content, "old_snippet not found"
content = content.replace(old_snippet, new_snippet)

p.write_text(content, encoding="utf-8")
print("Fixed year_round check in crop_recommendation_engine.py")
