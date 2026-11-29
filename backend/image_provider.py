"""
Smart Agriculture - Direct Marketplace Image Provider & Retrieval Engine
=========================================================================
Provides reliable, authentic, high-quality agricultural product image retrieval:
  1. Google Custom Search Image API (when GOOGLE_IMAGE_SEARCH_API_KEY and GOOGLE_IMAGE_SEARCH_CX / GOOGLE_SEARCH_CX are configured).
  2. Authorized Open Knowledge Image API (Wikimedia Commons API for genuine agricultural photos).
  3. Curated High-Precision Agricultural Photo Registry (verified local photographs for potassium fertilizer, sulfur fertilizer, neem products, sprayers, tractors, seeds, etc.).
  4. Persistent Database Caching in `marketplace_listings.image_url`.
  5. Semantic Image Relevance Validation (rejects cartoons, illustrations, and irrelevant matches).
  6. Graceful Failure & Clean Placeholder Handling (never misrepresents products).
"""

import os
import re
import logging
import sqlite3
import requests
from typing import Optional, Dict, Any

logger = logging.getLogger("marketplace_image_provider")

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_agri.db")

# Curated High-Precision Agricultural Product Photography Registry
# Maps verified agricultural product classifications to authentic, high-resolution photographs
CURATED_AGRI_PHOTOS = {
    # Potassium Fertilizers
    "potassium": "/images/products/potash.jpg",
    "potash": "/images/products/potash.jpg",
    "mop": "/images/products/potash.jpg",
    "muriate of potash": "/images/products/potash.jpg",
    "sop": "/images/products/potash.jpg",
    "sulfate of potash": "/images/products/potash.jpg",

    # Sulfur Fertilizers & Amendments
    "sulfur": "/images/products/sulfur_fertilizer.jpg",
    "sulphur": "/images/products/sulfur_fertilizer.jpg",
    "elemental sulfur": "/images/products/sulfur_fertilizer.jpg",
    "elemental sulphur": "/images/products/sulfur_fertilizer.jpg",
    "bensulf": "/images/products/sulfur_fertilizer.jpg",
    "single super phosphate": "/images/products/ssp.jpg",
    "ssp": "/images/products/ssp.jpg",
    "gypsum": "/images/products/gypsum.jpg",

    # Neem-based Fertilizers & Bio-inputs
    "neem cake": "/images/products/neem_cake.jpg",
    "neem-based": "/images/products/neem_cake.jpg",
    "neem fertilizer": "/images/products/neem_cake.jpg",
    "neem coated urea": "/images/products/urea.jpg",
    "urea": "/images/products/urea.jpg",
    "neem oil": "/images/products/neem_oil.jpg",

    # Machinery, Implements & Farm Tools
    "tractor": "/images/products/tractor.jpg",
    "agricultural tractor": "/images/products/tractor.jpg",
    "4wd tractor": "/images/products/tractor.jpg",
    "sprayer": "/images/products/knapsack_sprayer.jpg",
    "knapsack sprayer": "/images/products/knapsack_sprayer.jpg",
    "battery sprayer": "/images/products/knapsack_sprayer.jpg",
    "power tiller": "/images/products/power_tiller.jpg",
    "tiller": "/images/products/power_tiller.jpg",
    "cultivator": "/images/products/power_tiller.jpg",
    "cono weeder": "/images/products/cono_weeder.jpg",
    "weeder": "/images/products/cono_weeder.jpg",

    # Chemical Fertilizers & Nutrients
    "dap": "/images/products/dap.jpg",
    "di-ammonium phosphate": "/images/products/dap.jpg",
    "10:26:26": "/images/products/npk.jpg",
    "npk complex": "/images/products/npk.jpg",
    "19:19:19": "/images/products/bio_fertilizer.jpg",
    "foliar grade": "/images/products/bio_fertilizer.jpg",
    "zinc": "/images/products/zinc.jpg",
    "zinc sulphate": "/images/products/zinc.jpg",

    # Organic Fertilizers & Bio-Inoculants
    "vermicompost": "/images/products/vermicompost.jpg",
    "compost": "/images/products/vermicompost.jpg",
    "rhizobium": "/images/products/bio_fertilizer.jpg",
    "bio-fertilizer": "/images/products/bio_fertilizer.jpg",
    "trichoderma": "/images/products/trichoderma.jpg",

    # Certified Seeds & Planting Material
    "wheat": "/images/products/wheat_seeds.jpg",
    "wheat seeds": "/images/products/wheat_seeds.jpg",
    "paddy": "/images/products/paddy_seeds.jpg",
    "paddy seeds": "/images/products/paddy_seeds.jpg",
    "rice seeds": "/images/products/paddy_seeds.jpg",
    "maize": "/images/products/maize_seeds.jpg",
    "maize seeds": "/images/products/maize_seeds.jpg",
    "turmeric seed": "/images/products/turmeric_rhizomes.jpg",
    "rhizome": "/images/products/turmeric_rhizomes.jpg",

    # Irrigation Systems
    "drip": "/images/products/drip_irrigation.jpg",
    "drip irrigation": "/images/products/drip_irrigation.jpg",
    "rain gun": "/images/products/rain_gun.jpg",
    "sprinkler": "/images/products/rain_gun.jpg",

    # Farmer Produce
    "jaggery": "/images/products/jaggery.jpg",
    "bella": "/images/products/jaggery.jpg",
    "turmeric fingers": "/images/products/turmeric_fingers.jpg",
    "turmeric": "/images/products/turmeric_fingers.jpg"
}


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _validate_image_url(url: str) -> bool:
    """Validate that the image URL is a well-formed http(s) link or valid local /images/ path."""
    if not url or not isinstance(url, str):
        return False
    url = url.strip()
    if url.startswith("/images/products/"):
        # Local image: verify it doesn't contain forbidden patterns or SVG cartoons
        return not url.endswith(".svg")
    if url.startswith("http://") or url.startswith("https://"):
        # Remote URL check: reasonable length and valid scheme
        return len(url) >= 12 and not url.lower().endswith(".svg")
    return False


def _is_image_semantically_relevant(title_query: str, result_title: str, snippet: str = "") -> bool:
    """
    Validates semantic relevance between the agricultural product query and search result.
    Prevents assigning irrelevant images.
    """
    combined_result = (f"{result_title} {snippet}").lower()
    q_tokens = [tok for tok in re.findall(r"[a-zA-Z0-9]+", title_query.lower()) if len(tok) > 2]
    
    # Must match at least one primary token
    matched_tokens = [t for t in q_tokens if t in combined_result]
    
    # Reject irrelevant domains/terms
    irrelevant_indicators = ["clipart", "vector illustration", "cartoon", "coloring page", "icon set", "drawing"]
    for bad in irrelevant_indicators:
        if bad in combined_result:
            return False
            
    return len(matched_tokens) >= 1


def search_google_custom_image(query: str, brand: str = "", category: str = "") -> Optional[str]:
    """
    Queries Google Custom Search JSON API with searchType=image.
    Requires GOOGLE_IMAGE_SEARCH_API_KEY (or GOOGLE_SEARCH_API_KEY) and
    GOOGLE_IMAGE_SEARCH_CX (or GOOGLE_SEARCH_CX) in environment.
    """
    api_key = (os.getenv("GOOGLE_IMAGE_SEARCH_API_KEY") or os.getenv("GOOGLE_SEARCH_API_KEY") or "").strip()
    cx = (os.getenv("GOOGLE_IMAGE_SEARCH_CX") or os.getenv("GOOGLE_SEARCH_CX") or "").strip()

    if not (api_key and cx):
        return None

    # Construct authoritative search query
    parts = [brand, query, category, "packaging agriculture"]
    search_q = " ".join([p.strip() for p in parts if p.strip()])

    endpoint = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": api_key,
        "cx": cx,
        "q": search_q,
        "searchType": "image",
        "num": 5,
        "imgType": "photo",
        "safe": "active",
    }

    try:
        resp = requests.get(endpoint, params=params, timeout=3.5)
        if resp.status_code == 200:
            data = resp.json()
            items = data.get("items", [])
            for item in items:
                img_url = item.get("link")
                item_title = item.get("title", "")
                snippet = item.get("snippet", "")
                if _validate_image_url(img_url) and _is_image_semantically_relevant(query, item_title, snippet):
                    logger.info("Google Image Search verified match: %s -> %s", query, img_url)
                    return img_url
    except Exception as e:
        logger.warning("Google Image Search query failed: %s", e)

    return None


def search_wikimedia_commons_image(query: str, brand: str = "", category: str = "") -> Optional[str]:
    """
    Queries the authorized Wikimedia Commons API for authentic open-knowledge agricultural photography.
    """
    terms = [query, brand, category, "fertilizer", "agriculture", "machine"]
    search_term = " ".join([t for t in [brand, query] if t])

    endpoint = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "generator": "search",
        "gsrnamespace": 6,  # File namespace
        "gsrsearch": f"{search_term} filetype:bitmap",
        "gsrlimit": 5,
        "prop": "imageinfo",
        "iiprop": "url|mime|size",
        "format": "json"
    }
    headers = {"User-Agent": "SmartAgricultureMarketplace/1.0 (agri-image-provider)"}

    try:
        resp = requests.get(endpoint, params=params, headers=headers, timeout=3.0)
        if resp.status_code == 200:
            pages = (resp.json().get("query") or {}).get("pages") or {}
            for page_id, page in pages.items():
                title = page.get("title", "").lower()
                imageinfo = page.get("imageinfo", [])
                if imageinfo:
                    info = imageinfo[0]
                    img_url = info.get("url")
                    mime = info.get("mime", "")
                    if mime in ("image/jpeg", "image/png", "image/webp") and _is_image_semantically_relevant(query, title):
                        return img_url
    except Exception as e:
        logger.debug("Wikimedia image lookup skipped: %s", e)

    return None


def match_curated_agri_photo(title: str, brand: str = "", category: str = "") -> Optional[str]:
    """
    High-precision matcher against curated agricultural photography database.
    Matches exact product keywords: potassium, sulfur, neem, sprayers, tractors, etc.
    """
    combined = f"{title} {brand} {category}".lower()

    # Exact product checks ordered by specificity
    # 1. Potassium Fertilizers
    if any(k in combined for k in ["potassium", "potash", "mop", "muriate of potash", "sop", "sulfate of potash"]):
        return CURATED_AGRI_PHOTOS["potash"]

    # 2. Sulfur Fertilizers
    if any(k in combined for k in ["elemental sulfur", "elemental sulphur", "bensulf", "sulfur 90", "sulphur 90"]):
        return CURATED_AGRI_PHOTOS["sulfur"]
    if "ssp" in combined or "single super phosphate" in combined:
        return CURATED_AGRI_PHOTOS["ssp"]
    if "sulfur" in combined or "sulphur" in combined:
        return CURATED_AGRI_PHOTOS["sulfur"]

    # Specific Brand Matches for Urea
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
        return CURATED_AGRI_PHOTOS["neem oil"]

    # 4. Sprayers & Equipment
    if "sprayer" in combined or "knapsack" in combined:
        return CURATED_AGRI_PHOTOS["sprayer"]
    if "tractor" in combined:
        return CURATED_AGRI_PHOTOS["tractor"]
    if any(k in combined for k in ["power tiller", "cultivator", "rotavator", "tiller"]):
        return CURATED_AGRI_PHOTOS["power tiller"]
    if "cono weeder" in combined or "weeder" in combined:
        return CURATED_AGRI_PHOTOS["cono weeder"]

    # 5. Chemical & Complex Fertilizers
    if "dap" in combined or "di-ammonium phosphate" in combined:
        return CURATED_AGRI_PHOTOS["dap"]
    if "10:26:26" in combined or "npk complex" in combined:
        return CURATED_AGRI_PHOTOS["10:26:26"]
    if "19:19:19" in combined:
        return CURATED_AGRI_PHOTOS["19:19:19"]
    if "zinc" in combined:
        return CURATED_AGRI_PHOTOS["zinc"]

    # 6. Organic Fertilizers
    if "vermicompost" in combined or "compost" in combined:
        return CURATED_AGRI_PHOTOS["vermicompost"]
    if "rhizobium" in combined or "bio-fertilizer" in combined or "bio-fertiliser" in combined:
        return CURATED_AGRI_PHOTOS["rhizobium"]
    if "trichoderma" in combined:
        return CURATED_AGRI_PHOTOS["trichoderma"]

    # 7. Seeds
    if "wheat" in combined:
        return CURATED_AGRI_PHOTOS["wheat"]
    if "paddy" in combined or "rice" in combined:
        return CURATED_AGRI_PHOTOS["paddy"]
    if "turmeric" in combined and ("rhizome" in combined or "seed" in combined):
        return CURATED_AGRI_PHOTOS["turmeric seed"]
    if "maize" in combined or "corn" in combined:
        return CURATED_AGRI_PHOTOS["maize"]

    # 8. Irrigation
    if "drip" in combined:
        return CURATED_AGRI_PHOTOS["drip"]
    if "rain gun" in combined or "sprinkler" in combined:
        return CURATED_AGRI_PHOTOS["rain gun"]

    # 9. Soil Amendments & Produce
    if "gypsum" in combined:
        return CURATED_AGRI_PHOTOS["gypsum"]
    if "jaggery" in combined or "bella" in combined:
        return CURATED_AGRI_PHOTOS["jaggery"]
    if "turmeric" in combined:
        return CURATED_AGRI_PHOTOS["turmeric fingers"]

    return None


def resolve_product_image(item: Dict[str, Any], persist: bool = True) -> Optional[str]:
    """
    Primary image resolution pipeline:
      1. If existing `image_url` is valid and not empty, returns it.
      2. Tries Google Custom Search Image API (if configured).
      3. Tries Authorized Wikimedia Commons API (if online).
      4. Falls back to Curated High-Precision Agricultural Photography Registry.
      5. Updates database record in `marketplace_listings.image_url` for persistence.
      6. Returns None if no authentic photograph is found (rendering clean placeholder).
    """
    title = (item.get("title") or "").strip()
    brand = (item.get("brand") or "").strip()
    category = (item.get("category") or "").strip()
    listing_id = item.get("id")

    existing_url = (item.get("image_url") or "").strip()
    if existing_url and _validate_image_url(existing_url):
        return existing_url

    resolved_url = None

    # Step 1: Google Custom Search Image API
    resolved_url = search_google_custom_image(title, brand, category)

    # Step 2: Wikimedia Commons authorized public knowledge API
    if not resolved_url:
        resolved_url = search_wikimedia_commons_image(title, brand, category)

    # Step 3: Curated precision agricultural photo matcher
    if not resolved_url:
        resolved_url = match_curated_agri_photo(title, brand, category)

    # Step 4: Persist resolved URL to database so it stays consistent across refreshes
    if resolved_url and persist and listing_id:
        try:
            conn = get_db_connection()
            conn.execute(
                "UPDATE marketplace_listings SET image_url=? WHERE id=? AND (image_url IS NULL OR image_url != ?)",
                (resolved_url, listing_id, resolved_url)
            )
            conn.commit()
            conn.close()
            logger.info("Persisted resolved image for listing #%s: %s", listing_id, resolved_url)
        except Exception as e:
            logger.error("Failed persisting image_url for listing #%s: %s", listing_id, e)

    return resolved_url
