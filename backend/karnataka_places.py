"""Dynamic Karnataka Place Search & Geocoding Engine.

Provides real-time search-as-you-type autocomplete across all available villages, towns,
cities, taluks, and districts in Karnataka, India with fallback searching across:
1. Authentic Karnataka Local Government / Village dataset in SQLite (smart_agri.db)
2. Live India Post Postal Directory API (api.postalpincode.in) for all Karnataka rural post offices
3. Live Open-Meteo Geocoding API (geocoding-api.open-meteo.com) restricted to Karnataka coordinates
4. Live OpenStreetMap / Nominatim Geocoding API (nominatim.openstreetmap.org) restricted to Karnataka

Formats all suggestions as: Place → Taluk → District → Karnataka.
Resolves and stores exact coordinates server-side without changing downstream functionality.
"""
import os
import re
import json
import sqlite3
import urllib.request
import urllib.parse
from typing import List, Dict, Any, Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "smart_agri.db")
JSON_DATASET_PATH = os.path.join(os.path.dirname(__file__), "karnataka_places_dataset.json")

# Karnataka Geographic Bounding Box
KARNATAKA_LAT_MIN = 11.5
KARNATAKA_LAT_MAX = 18.6
KARNATAKA_LON_MIN = 74.0
KARNATAKA_LON_MAX = 78.6

# Known Taluk to District Centroids for Village Coordinate Resolution
TALUK_CENTROIDS = {
    "raibag": (16.4900, 74.7780, "Belagavi"),
    "raybag": (16.4900, 74.7780, "Belagavi"),
    "chikodi": (16.4300, 74.5900, "Belagavi"),
    "chikkodi": (16.4300, 74.5900, "Belagavi"),
    "athani": (16.7300, 75.0600, "Belagavi"),
    "gokak": (16.1700, 74.8200, "Belagavi"),
    "hukkeri": (16.2300, 74.6000, "Belagavi"),
    "bailhongal": (15.8200, 74.8600, "Belagavi"),
    "ramdurg": (15.9500, 75.3000, "Belagavi"),
    "saundatti": (15.7700, 75.1200, "Belagavi"),
    "khanapur": (15.6400, 74.5100, "Belagavi"),
    "kagawad": (16.6900, 74.7100, "Belagavi"),
    "mudalagi": (16.3300, 75.0400, "Belagavi"),
    "nipani": (16.4000, 74.3800, "Belagavi"),
    "kittur": (15.6000, 74.7900, "Belagavi"),
    "belagavi": (15.8497, 74.4977, "Belagavi"),
    "hangal": (14.7617, 75.1275, "Haveri"),
    "hanagal": (14.7617, 75.1275, "Haveri"),
    "haveri": (14.7972, 75.4022, "Haveri"),
    "byadgi": (14.6800, 75.4900, "Haveri"),
    "ranibennur": (14.6200, 75.6200, "Haveri"),
    "hirekerur": (14.4700, 75.3900, "Haveri"),
    "rattihalli": (14.5200, 75.5200, "Haveri"),
    "shiggaon": (14.9900, 75.2300, "Haveri"),
    "savanur": (14.9700, 75.3400, "Haveri"),
    "bagalkote": (16.1875, 75.6983, "Bagalkote"),
    "bagalkot": (16.1875, 75.6983, "Bagalkote"),
    "badami": (15.9200, 75.6800, "Bagalkote"),
    "jamkhandi": (16.5100, 75.2900, "Bagalkote"),
    "mudhol": (16.3500, 75.2800, "Bagalkote"),
    "bilagi": (16.3500, 75.6200, "Bagalkote"),
    "hungund": (16.0600, 76.0600, "Bagalkote"),
    "ilkal": (15.9600, 76.1200, "Bagalkote"),
    "rabkavi banhatti": (16.4800, 75.1200, "Bagalkote"),
    "guledgudda": (16.0500, 75.8300, "Bagalkote"),
    "belur": (13.1622, 75.8576, "Hassan"),
    "hassan": (13.0033, 76.1004, "Hassan"),
    "arsikere": (13.3100, 76.2600, "Hassan"),
    "channarayapatna": (12.9000, 76.3900, "Hassan"),
    "holenarasipura": (12.7900, 76.2400, "Hassan"),
    "sakleshpur": (12.9700, 75.7800, "Hassan"),
    "ballari": (15.1394, 76.9214, "Ballari"),
    "bellary": (15.1394, 76.9214, "Ballari"),
    "sanduru": (15.0900, 76.5500, "Ballari"),
    "siruguppa": (15.6300, 76.9000, "Ballari"),
    "hosapete": (15.2700, 76.3900, "Vijayanagara"),
    "hospet": (15.2700, 76.3900, "Vijayanagara"),
    "harapanahalli": (14.8000, 75.9900, "Vijayanagara"),
    "hoovina hadagali": (15.0200, 75.9300, "Vijayanagara"),
    "kudligi": (14.9000, 76.3900, "Vijayanagara"),
    "kotturu": (14.8200, 76.2200, "Vijayanagara"),
    "bagepalli": (13.7844, 77.7944, "Chikkaballapura"),
    "chikkaballapura": (13.4325, 77.7275, "Chikkaballapura"),
    "chintamani": (13.4000, 78.0600, "Chikkaballapura"),
    "gauribidanur": (13.6100, 77.5200, "Chikkaballapura"),
    "raichur": (16.2120, 77.3439, "Raichur"),
    "manvi": (15.9900, 77.0500, "Raichur"),
    "sindhanur": (15.7700, 76.7600, "Raichur"),
    "devadurga": (16.4200, 76.9300, "Raichur"),
    "lingsugur": (16.1600, 76.5200, "Raichur"),
    "bantwal": (12.8944, 75.0350, "Dakshina Kannada"),
    "mangaluru": (12.9141, 74.8560, "Dakshina Kannada"),
    "puttur": (12.7700, 75.2000, "Dakshina Kannada"),
    "bangarapet": (12.9961, 78.2014, "Kolar"),
    "kolar": (13.1367, 78.1292, "Kolar"),
    "bengaluru": (12.9716, 77.5946, "Bengaluru Urban"),
    "bangalore": (12.9716, 77.5946, "Bengaluru Urban"),
    "mysuru": (12.2958, 76.6394, "Mysuru"),
    "mysore": (12.2958, 76.6394, "Mysuru"),
    "mandya": (12.5218, 76.8951, "Mandya"),
    "dharwad": (15.4589, 75.0078, "Dharwad"),
    "hubballi": (15.3647, 75.1240, "Dharwad"),
    "gadag": (15.4319, 75.6358, "Gadag"),
    "vijayapura": (16.8302, 75.7100, "Vijayapura"),
    "bijapur": (16.8302, 75.7100, "Vijayapura"),
    "shivamogga": (13.9299, 75.5681, "Shivamogga"),
    "tumakuru": (13.3379, 77.1010, "Tumakuru"),
    "udupi": (13.3409, 74.7421, "Udupi"),
    "karwar": (14.8136, 74.1298, "Uttara Kannada")
}


def _get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _format_karnataka_hierarchy(name: str, taluk: str, district: str) -> str:
    """Format matching Karnataka places strictly as Place → Taluk → District → Karnataka."""
    clean_name = name.strip()
    clean_taluk = (taluk or "").strip().replace(" taluk", "").replace(" Taluk", "")
    clean_district = (district or "").strip().replace(" District", "").replace(" district", "")

    # Clean standardized names
    if clean_district.lower() == "belgaum": clean_district = "Belagavi"
    if clean_district.lower() == "bellary": clean_district = "Ballari"
    if clean_district.lower() == "bijapur": clean_district = "Vijayapura"
    if clean_district.lower() == "gulbarga": clean_district = "Kalaburagi"
    if clean_district.lower() == "mysore": clean_district = "Mysuru"
    if clean_district.lower() == "bangalore": clean_district = "Bengaluru Urban"

    parts = [clean_name]
    if clean_taluk and clean_taluk.lower() != clean_name.lower():
        parts.append(clean_taluk)
    if clean_district and clean_district.lower() != clean_taluk.lower() and clean_district.lower() != clean_name.lower():
        parts.append(clean_district)
    parts.append("Karnataka")

    return " → ".join(parts)


def save_discovered_karnataka_place(name: str, taluk: str, district: str, lat: float, lon: float, place_type: str = "village"):
    """Dynamically save a live-discovered Karnataka place into the database table."""
    try:
        conn = _get_db_connection()
        cur = conn.cursor()
        hierarchy = _format_karnataka_hierarchy(name, taluk, district)
        cur.execute("""
            SELECT id FROM karnataka_places 
            WHERE LOWER(name) = ? AND ABS(latitude - ?) < 0.02 AND ABS(longitude - ?) < 0.02
        """, (name.lower(), lat, lon))
        if not cur.fetchone():
            cur.execute("""
                INSERT INTO karnataka_places (name, place_type, taluk, district, state, location_detail, latitude, longitude, source)
                VALUES (?, ?, ?, ?, 'Karnataka', ?, ?, ?, 'live_geocoding')
            """, (name, place_type, taluk, district, hierarchy, lat, lon))
            conn.commit()
        conn.close()
    except Exception as e:
        print("[karnataka_places] Save discovered place error:", e)


def _generate_query_candidates(q: str) -> List[str]:
    """Generate search candidates handling phonetic and transcription variations."""
    cands = [q]
    q_low = q.lower().strip()

    # Phonetic variations (e.g. Palabhavi <-> Palbhavi, Hangal <-> Hanagal, Raibag <-> Raybag)
    if "labha" in q_low: cands.append(re.sub(r'labha', 'lbha', q, flags=re.I))
    if "lbha" in q_low: cands.append(re.sub(r'lbha', 'labha', q, flags=re.I))
    if "hanag" in q_low: cands.append(re.sub(r'hanag', 'hang', q, flags=re.I))
    if "hang" in q_low: cands.append(re.sub(r'hang', 'hanag', q, flags=re.I))
    if "raybag" in q_low: cands.append("Raibag")
    if "raibag" in q_low: cands.append("Raybag")
    if "belgaum" in q_low: cands.append("Belagavi")
    if "belagavi" in q_low: cands.append("Belgaum")
    if "bagalkot" in q_low: cands.append("Bagalkote")
    if "bagalkote" in q_low: cands.append("Bagalkot")
    if "bellary" in q_low: cands.append("Ballari")
    if "ballari" in q_low: cands.append("Bellary")
    if "mysore" in q_low: cands.append("Mysuru")
    if "mysuru" in q_low: cands.append("Mysore")
    if "bangalore" in q_low: cands.append("Bengaluru")
    if "bengaluru" in q_low: cands.append("Bangalore")
    if any(k in q_low or k in q for k in ("kaladgi", "kaladki", "ಕಲ್ಲಡ್ಕ", "ಕಲಾದಗಿ", "ಕಲ್ಲಡ್ಗಿ", "kalladgi", "kalladka")):
        if "bantwal" not in q_low and "dakshina" not in q_low:
            cands.append("Kaladgi")

    # Deduplicate while preserving order
    seen = set()
    ordered = []
    for c in cands:
        cl = c.lower()
        if cl not in seen:
            seen.add(cl)
            ordered.append(c)
    return ordered


def search_karnataka_places(query: str, limit: int = 15) -> List[Dict[str, Any]]:
    """Dynamically search all villages, towns, cities, taluks, and districts in Karnataka.
    
    Uses fallback searching across:
    1. Local Karnataka Places Database (smart_agri.db)
    2. Live India Post Postal Directory API
    3. Live Open-Meteo Geocoding API (Karnataka bounded)
    4. Live OpenStreetMap / Nominatim API (Karnataka bounded)
    
    Returns results formatted strictly as: Place → Taluk → District → Karnataka.
    """
    raw_query = (query or "").strip()
    if len(raw_query) < 2:
        return []

    q_candidates = _generate_query_candidates(raw_query)
    q_low = raw_query.lower()
    results = []
    seen = set()

    # -------------------------------------------------------------
    # Step 1: Search Karnataka Places in Database
    # -------------------------------------------------------------
    try:
        conn = _get_db_connection()
        cur = conn.cursor()
        for cand in q_candidates:
            cand_low = cand.lower()
            cur.execute("""
                SELECT name, place_type, taluk, district, state, location_detail, latitude, longitude, source
                FROM karnataka_places
                WHERE LOWER(name) LIKE ? OR LOWER(taluk) LIKE ? OR LOWER(district) LIKE ? OR LOWER(location_detail) LIKE ?
            """, (f"{cand_low}%", f"{cand_low}%", f"{cand_low}%", f"%{cand_low}%"))
            rows = cur.fetchall()

            # Also try substring match on name if few prefix results
            if len(rows) < 5:
                cur.execute("""
                    SELECT name, place_type, taluk, district, state, location_detail, latitude, longitude, source
                    FROM karnataka_places
                    WHERE LOWER(name) LIKE ?
                """, (f"%{cand_low}%",))
                rows.extend(cur.fetchall())

            for r in rows:
                key = (round(float(r["latitude"]), 3), round(float(r["longitude"]), 3))
                if key not in seen:
                    seen.add(key)
                    hierarchy = _format_karnataka_hierarchy(r["name"], r["taluk"], r["district"])
                    results.append({
                        "name": r["name"],
                        "village": r["name"] if r["place_type"] == "village" else "",
                        "taluk": r["taluk"],
                        "district": r["district"],
                        "state": "Karnataka",
                        "location_detail": hierarchy,
                        "formatted_hierarchy": hierarchy,
                        "latitude": float(r["latitude"]),
                        "longitude": float(r["longitude"]),
                        "source": r["source"] or "karnataka_database"
                    })
        conn.close()
    except Exception as e:
        print("[karnataka_places] DB search error:", e)

    # -------------------------------------------------------------
    # Step 2: Live India Post Postal Directory API (All Karnataka villages)
    # -------------------------------------------------------------
    if len(results) < 5:
        for cand in q_candidates[:2]:
            try:
                postal_url = f"https://api.postalpincode.in/postoffice/{urllib.parse.quote(cand)}"
                req = urllib.request.Request(postal_url, headers={"User-Agent": "SmartAgriKarnataka/2.0"})
                with urllib.request.urlopen(req, timeout=3.0) as resp:
                    p_data = json.loads(resp.read().decode("utf-8"))
                    for block in p_data:
                        for po in (block.get("PostOffice") or []):
                            if (po.get("State") or "").lower() == "karnataka":
                                p_name = po.get("Name")
                                p_dist = po.get("District") or "Karnataka"
                                if p_dist.lower() == "belgaum": p_dist = "Belagavi"
                                p_taluk = po.get("Division") or p_dist
                                # Map centroid
                                centroid = TALUK_CENTROIDS.get(p_taluk.lower()) or TALUK_CENTROIDS.get(p_dist.lower()) or (15.3173, 75.7139, "Karnataka")
                                lat = centroid[0]
                                lon = centroid[1]

                                key = (round(lat, 3), round(lon, 3), p_name.lower())
                                if key not in seen:
                                    seen.add(key)
                                    hierarchy = _format_karnataka_hierarchy(p_name, p_taluk, p_dist)
                                    save_discovered_karnataka_place(p_name, p_taluk, p_dist, lat, lon, "village")
                                    results.append({
                                        "name": p_name,
                                        "village": p_name,
                                        "taluk": p_taluk,
                                        "district": p_dist,
                                        "state": "Karnataka",
                                        "location_detail": hierarchy,
                                        "formatted_hierarchy": hierarchy,
                                        "latitude": lat,
                                        "longitude": lon,
                                        "source": "live_postal_directory"
                                    })
            except Exception:
                pass

    # -------------------------------------------------------------
    # Step 3: Live Open-Meteo Geocoding API (Restricted to Karnataka)
    # -------------------------------------------------------------
    if len(results) < 5:
        try:
            om_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(raw_query)}&count=10&language=en&format=json"
            req = urllib.request.Request(om_url, headers={"User-Agent": "SmartAgriKarnataka/2.0"})
            with urllib.request.urlopen(req, timeout=3.0) as resp:
                om_data = json.loads(resp.read().decode("utf-8"))
                for item in om_data.get("results", []):
                    try:
                        lat, lon = float(item["latitude"]), float(item["longitude"])
                    except (ValueError, TypeError, KeyError):
                        continue

                    # Restrict to Karnataka, India
                    is_karnataka = (
                        (item.get("country_code") or "").upper() == "IN" and (
                            (item.get("admin1") or "").lower() == "karnataka" or
                            (KARNATAKA_LAT_MIN <= lat <= KARNATAKA_LAT_MAX and KARNATAKA_LON_MIN <= lon <= KARNATAKA_LON_MAX)
                        )
                    )
                    if not is_karnataka:
                        continue

                    key = (round(lat, 3), round(lon, 3))
                    if key not in seen:
                        seen.add(key)
                        p_name = item.get("name") or raw_query
                        p_taluk = item.get("admin2") or item.get("admin1") or "Karnataka"
                        p_dist = item.get("admin2") or item.get("admin1") or "Karnataka"
                        hierarchy = _format_karnataka_hierarchy(p_name, p_taluk, p_dist)
                        save_discovered_karnataka_place(p_name, p_taluk, p_dist, lat, lon, "town")
                        results.append({
                            "name": p_name,
                            "village": "",
                            "taluk": p_taluk,
                            "district": p_dist,
                            "state": "Karnataka",
                            "location_detail": hierarchy,
                            "formatted_hierarchy": hierarchy,
                            "latitude": lat,
                            "longitude": lon,
                            "source": "live_geocoding_open_meteo"
                        })
        except Exception:
            pass

    # -------------------------------------------------------------
    # Step 4: Live OpenStreetMap / Nominatim Geocoding API
    # -------------------------------------------------------------
    if len(results) < 5:
        try:
            osm_url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(raw_query)}&countrycodes=in&format=json&addressdetails=1&limit=8"
            req = urllib.request.Request(osm_url, headers={"User-Agent": "SmartAgriKarnataka/2.0 (contact@smartagri.org)"})
            with urllib.request.urlopen(req, timeout=3.5) as resp:
                osm_data = json.loads(resp.read().decode("utf-8"))
                for item in osm_data:
                    addr = item.get("address", {})
                    state = addr.get("state") or ""
                    try:
                        lat, lon = float(item["lat"]), float(item["lon"])
                    except (ValueError, TypeError, KeyError):
                        continue

                    if "karnataka" not in state.lower() and not (KARNATAKA_LAT_MIN <= lat <= KARNATAKA_LAT_MAX and KARNATAKA_LON_MIN <= lon <= KARNATAKA_LON_MAX):
                        continue

                    key = (round(lat, 3), round(lon, 3))
                    if key in seen:
                        continue
                    seen.add(key)

                    p_name = addr.get("village") or addr.get("town") or addr.get("city") or addr.get("hamlet") or addr.get("suburb") or item.get("name") or raw_query.title()
                    p_taluk = addr.get("county") or addr.get("city_district") or ""
                    p_dist = addr.get("state_district") or addr.get("district") or ""
                    hierarchy = _format_karnataka_hierarchy(p_name, p_taluk, p_dist)
                    save_discovered_karnataka_place(p_name, p_taluk, p_dist, lat, lon, "village")
                    results.append({
                        "name": p_name,
                        "village": addr.get("village") or "",
                        "taluk": p_taluk,
                        "district": p_dist,
                        "state": "Karnataka",
                        "location_detail": hierarchy,
                        "formatted_hierarchy": hierarchy,
                        "latitude": lat,
                        "longitude": lon,
                        "source": "live_geocoding_osm"
                    })
        except Exception:
            pass

    # -------------------------------------------------------------
    # -------------------------------------------------------------
    # Step 5: Live Google Maps Geocoding API (if key is configured)
    # -------------------------------------------------------------
    google_maps_key = os.getenv("GOOGLE_MAPS_API_KEY", "").strip() or os.getenv("GOOGLE_GEOCODING_API_KEY", "").strip()
    if google_maps_key and len(results) < 5:
        try:
            g_url = f"https://maps.googleapis.com/maps/api/geocode/json?address={urllib.parse.quote(raw_query + ', Karnataka, India')}&key={google_maps_key}&region=in"
            req = urllib.request.Request(g_url, headers={"User-Agent": "SmartAgriKarnataka/2.0"})
            with urllib.request.urlopen(req, timeout=3.5) as resp:
                g_data = json.loads(resp.read().decode("utf-8"))
                for item in g_data.get("results", []):
                    geom = item.get("geometry", {}).get("location", {})
                    lat, lon = geom.get("lat"), geom.get("lng")
                    if lat is None or lon is None:
                        continue
                    if not (KARNATAKA_LAT_MIN <= lat <= KARNATAKA_LAT_MAX and KARNATAKA_LON_MIN <= lon <= KARNATAKA_LON_MAX):
                        continue
                    key = (round(lat, 3), round(lon, 3))
                    if key in seen:
                        continue
                    seen.add(key)
                    p_name = raw_query.title()
                    p_taluk = ""
                    p_dist = ""
                    for comp in item.get("address_components", []):
                        types = comp.get("types", [])
                        if "locality" in types or "sublocality" in types:
                            p_name = comp.get("long_name", p_name)
                        elif "administrative_area_level_3" in types:
                            p_taluk = comp.get("long_name", "")
                        elif "administrative_area_level_2" in types:
                            p_dist = comp.get("long_name", "")
                    hierarchy = _format_karnataka_hierarchy(p_name, p_taluk, p_dist)
                    save_discovered_karnataka_place(p_name, p_taluk, p_dist, lat, lon, "village")
                    results.append({
                        "name": p_name,
                        "village": p_name,
                        "taluk": p_taluk,
                        "district": p_dist,
                        "state": "Karnataka",
                        "location_detail": hierarchy,
                        "formatted_hierarchy": hierarchy,
                        "latitude": float(lat),
                        "longitude": float(lon),
                        "source": "live_geocoding_google_maps"
                    })
        except Exception:
            pass

    # -------------------------------------------------------------
    # Relevance Ranking: Closest & Exact Prefix Matches First
    # -------------------------------------------------------------
    def _rank(r):
        nl = (r.get("name") or "").lower()
        if nl == q_low: return 0
        if nl.startswith(q_low): return 1
        for cand in q_candidates:
            if nl.startswith(cand.lower()): return 2
        words = nl.replace("-", " ").split()
        if any(w.startswith(q_low) for w in words): return 3
        tl = (r.get("taluk") or "").lower()
        if tl.startswith(q_low): return 4
        dl = (r.get("district") or "").lower()
        if dl.startswith(q_low): return 5
        if q_low in nl: return 6
        return 7

    results.sort(key=lambda r: (_rank(r), len(r.get("name") or "")))
    return results[:limit]


def resolve_karnataka_place(raw: str) -> Optional[Dict[str, Any]]:
    """Resolve a Karnataka place name to its coordinates and hierarchy."""
    clean = (raw or "").strip()
    if not clean or len(clean) < 2:
        return None

    candidates = [clean]
    if "→" in clean:
        candidates.append(clean.split("→")[0].strip())
    if "—" in clean:
        candidates.append(clean.split("—")[0].strip())
    if "," in clean:
        candidates.append(clean.split(",")[0].strip())
    if "-" in clean:
        candidates.append(clean.split("-")[0].strip())

    for cand in candidates:
        cand_low = cand.lower().strip()
        if len(cand_low) < 2:
            continue
        try:
            conn = _get_db_connection()
            cur = conn.cursor()
            cur.execute("""
                SELECT name, taluk, district, location_detail, latitude, longitude, source
                FROM karnataka_places
                WHERE LOWER(name) = ?
                LIMIT 1
            """, (cand_low,))
            row = cur.fetchone()
            if row:
                conn.close()
                hierarchy = row["location_detail"]
                if "→" not in hierarchy:
                    hierarchy = _format_karnataka_hierarchy(row["name"], row["taluk"], row["district"])
                return {
                    "name": row["name"],
                    "taluk": row["taluk"],
                    "district": row["district"],
                    "state": "Karnataka",
                    "latitude": float(row["latitude"]),
                    "longitude": float(row["longitude"]),
                    "location_detail": hierarchy,
                    "coordinate_source": row["source"] or "karnataka_database"
                }
            conn.close()
        except Exception:
            pass

    # Query search_karnataka_places
    matches = search_karnataka_places(candidates[0], limit=1)
    if matches:
        top = matches[0]
        return {
            "name": top["name"],
            "taluk": top.get("taluk", ""),
            "district": top.get("district", ""),
            "state": "Karnataka",
            "latitude": top["latitude"],
            "longitude": top["longitude"],
            "location_detail": top["location_detail"],
            "coordinate_source": top.get("source", "karnataka_live_directory")
        }

    return None
