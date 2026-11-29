import os

# 1. Update backend/features.py
features_path = os.path.join(os.path.dirname(__file__), "..", "backend", "features.py")
with open(features_path, "r", encoding="utf-8") as f:
    text = f.read()

# Update fertilizer_guide_list item dict
old_item_code = '''        item = {
            "key": key, "name": name, "icon": ref.get("icon", "🌱"),
            "category": CROP_CATEGORIES.get(key, "Other Crops"),
            "N": value["general_requirement"]["N"],
            "P": value["general_requirement"]["P"],
            "K": value["general_requirement"]["K"],
            "unit": value["general_requirement"].get("unit", "kg/ha"),
            "stage_count": len(value.get("stages", [])),
            "source": value["source"],
            "varieties_count": len(varieties),
            "varieties_summary": variety_names[:3],
            "all_varieties": variety_names
        }'''

new_item_code = '''        sowing_rec = "Kharif: June–July | Rabi: Oct–Nov"
        if varieties and varieties[0].get("sowing_windows"):
            sowing_rec = " | ".join([w["window"] for w in varieties[0]["sowing_windows"][:2]])

        item = {
            "key": key,
            "name": name,
            "icon": ref.get("icon", "🌱"),
            "category": CROP_CATEGORIES.get(key, "Other Crops"),
            "image_url": f"/images/crops/{key}.jpg",
            "description": ref.get("match_reasons", f"Verified agronomic nutrient guide for {name}."),
            "duration": ref.get("duration", f"{varieties[0].get('duration_days', 120)} days" if varieties else "90-120 days"),
            "recommended_sowing": sowing_rec,
            "N": value["general_requirement"]["N"],
            "P": value["general_requirement"]["P"],
            "K": value["general_requirement"]["K"],
            "unit": value["general_requirement"].get("unit", "kg/ha"),
            "stage_count": len(value.get("stages", [])),
            "source": value["source"],
            "varieties_count": len(varieties),
            "varieties_summary": variety_names[:3],
            "all_varieties": variety_names,
            "varieties": varieties,
        }'''

norm_text = text.replace("\r\n", "\n")
norm_old_item = old_item_code.replace("\r\n", "\n")
norm_new_item = new_item_code.replace("\r\n", "\n")

if norm_old_item in norm_text:
    norm_text = norm_text.replace(norm_old_item, norm_new_item)
    print("Updated fertilizer_guide_list item dictionary!")
else:
    print("Warning: old_item_code not matched directly.")

# Add place search route right before fertilizer_timeline
places_route = '''@features_bp.route("/api/farmer/fertilizer/places", methods=["GET"])
@role_required("farmer", "officer", "admin")
def fertilizer_places_search(user):
    """Dynamic searchable Karnataka districts/taluks/places with selectable suggestions."""
    query = (request.args.get("q") or "").strip()
    if len(query) < 2:
        return jsonify({"results": [], "error": None})
    try:
        from karnataka_places import search_karnataka_places
        results = search_karnataka_places(query, limit=12)
        return jsonify({"results": results, "error": None})
    except Exception as e:
        return jsonify({"results": [], "error": str(e)})


@features_bp.route("/api/farmer/fertilizer/timeline", methods=["GET", "POST"], strict_slashes=False)'''

target_timeline_route = '@features_bp.route("/api/farmer/fertilizer/timeline", methods=["GET", "POST"], strict_slashes=False)'
if places_route not in norm_text and target_timeline_route in norm_text:
    norm_text = norm_text.replace(target_timeline_route, places_route, 1)
    print("Added /api/farmer/fertilizer/places route!")

# Also handle place input in timeline
norm_text = norm_text.replace(
    'district = d.get("district") or u_dict.get("district") or "Mandya"',
    'district = d.get("district") or d.get("place") or u_dict.get("district") or "Mandya"'
)

with open(features_path, "w", encoding="utf-8", newline="") as f:
    f.write(norm_text.replace("\n", "\r\n"))

# 2. Update smart-agriculture/app.py to use reloader
app_path = os.path.join(os.path.dirname(__file__), "..", "app.py")
with open(app_path, "r", encoding="utf-8") as f:
    app_text = f.read()

app_text = app_text.replace(
    "use_reloader=False",
    'use_reloader=os.environ.get("FLASK_USE_RELOADER", "true").lower() in ("true", "1", "yes")'
)
with open(app_path, "w", encoding="utf-8", newline="") as f:
    f.write(app_text)
print("Updated app.py reloader configuration!")

# 3. Update smart-agriculture/backend/app.py to use reloader
bapp_path = os.path.join(os.path.dirname(__file__), "..", "backend", "app.py")
with open(bapp_path, "r", encoding="utf-8") as f:
    bapp_text = f.read()

bapp_text = bapp_text.replace(
    "use_reloader=False",
    'use_reloader=os.environ.get("FLASK_USE_RELOADER", "true").lower() in ("true", "1", "yes")'
)
with open(bapp_path, "w", encoding="utf-8", newline="") as f:
    f.write(bapp_text)
print("Updated backend/app.py reloader configuration!")

print("All backend routes & configs successfully updated!")
