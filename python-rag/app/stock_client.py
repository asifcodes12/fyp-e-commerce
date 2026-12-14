"""Stock client: sirf backend (MongoDB) se taaza price/stock lena.
BACKEND_URL na ho ya backend band ho to local data waisa hi wapas — jawab rukega nahi."""
import json
import os
import urllib.request

def live_stock_check(products):
    backend = os.getenv("BACKEND_URL")
    if not backend:
        return products
    try:
        with urllib.request.urlopen(f"{backend}/api/products", timeout=3) as resp:
            live = json.loads(resp.read().decode("utf-8"))
        by_name = {p["name"].lower(): p for p in live}
        merged = []
        for p in products:
            fresh = by_name.get(p["name"].lower())
            merged.append({**p, "price": fresh["price"], "stock": fresh["stock"]} if fresh else p)
        return merged
    except Exception:
        return products
