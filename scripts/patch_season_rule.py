from pathlib import Path

p = Path("E:/Major/smart-agriculture/backend/crop_recommendation_engine.py")
content = p.read_text(encoding="utf-8")

old_season_rule = """            if active_season_key in cal:
                s_info = cal[active_season_key]
                sowing_window = s_info.get("sowing", "Seasonal")
                harvest_window = s_info.get("harvest", "Seasonal")
                season_matched = True
                score += 10
            elif "year_round" in c_data.get("seasons", []) or c_data.get("duration_category") == "long":
                s_info = cal.get("year_round") or cal.get("kharif") or {}
                sowing_window = s_info.get("sowing", "Flexible under irrigation")
                harvest_window = s_info.get("harvest", "10-12 months from planting")
                season_matched = True
                score += 6
            else:
                first_k = next(iter(cal.keys())) if cal else "kharif"
                s_info = cal.get(first_k, {})
                sowing_window = s_info.get("sowing", "Seasonal")
                harvest_window = s_info.get("harvest", "Seasonal")
                score -= 28"""

new_season_rule = """            if active_season_key in cal:
                s_info = cal[active_season_key]
                sowing_window = s_info.get("sowing", "Seasonal")
                harvest_window = s_info.get("harvest", "Seasonal")
                season_matched = True
                score += 10
            elif "year_round" in c_data.get("seasons", []) or c_data.get("duration_category") == "long":
                s_info = cal.get("year_round") or cal.get("kharif") or {}
                sowing_window = s_info.get("sowing", "Flexible under irrigation")
                harvest_window = s_info.get("harvest", "10-12 months from planting")
                season_matched = True
                score += 6
            else:
                # Agronomic Rule: Crop cannot be grown in this requested season
                continue"""

assert old_season_rule in content, "old_season_rule not found"
content = content.replace(old_season_rule, new_season_rule)

p.write_text(content, encoding="utf-8")
print("Season strictness successfully updated in crop_recommendation_engine.py")
