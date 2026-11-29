import urllib.request
import urllib.parse
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

def dynamic_google_and_mandi_lookup(query):
    print(f"\n=================== LOOKING UP: {query} ===================")
    clean_q = query.strip()
    
    # 1. Wikipedia Botanical & Commodity Summary (names, botanical identity, image, description)
    wiki_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(clean_q)}"
    wiki_data = {}
    try:
        req = urllib.request.Request(wiki_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req, timeout=5) as r:
            wiki_data = json.loads(r.read().decode('utf-8'))
            print("Wiki Title:", wiki_data.get("title"))
            print("Wiki Desc:", wiki_data.get("description"))
            print("Wiki Thumbnail:", wiki_data.get("thumbnail", {}).get("source"))
    except Exception as e:
        print("Wiki Err:", e)
        
    title = wiki_data.get("title") or clean_q.title()
    desc = wiki_data.get("description") or wiki_data.get("extract") or f"Commercial agricultural commodity {title}."
    thumb = wiki_data.get("thumbnail", {}).get("source")

    # 2. Query DuckDuckGo / Web for live Indian market prices for this commodity
    search_query = f"{title} price per kg in india mandi today"
    ddg_url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(search_query)}"
    
    detected_prices = []
    try:
        req = urllib.request.Request(ddg_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req, timeout=8) as r:
            html = r.read().decode('utf-8', errors='ignore')
            # Extract snippets
            snippets = re.findall(r'<a class="result__snippet[^"]*"[^>]*>(.*?)</a>', html)
            for snip in snippets[:5]:
                clean_snip = re.sub(r'<[^>]+>', ' ', snip)
                # Find Rs / ₹ prices
                matches = re.findall(r'(?:₹|Rs\.?|INR)\s*([\d,]+(?:\.\d+)?)\s*(?:/|-|to|\s)*(?:(?:₹|Rs\.?|INR)\s*([\d,]+(?:\.\d+)?))?\s*(?:per|/|\s)*(?:kg|kilo|quintal|qtl)?', clean_snip, re.I)
                if matches:
                    print(f"  Snip price match: {matches} in: {clean_snip[:100]}...")
    except Exception as e:
        print("Web search Err:", e)

dynamic_google_and_mandi_lookup("carambola")
dynamic_google_and_mandi_lookup("durian")
dynamic_google_and_mandi_lookup("rambutan")
