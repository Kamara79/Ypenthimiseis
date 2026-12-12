"""Φρέσκες τιμές Χαλκιαδάκη (xalkiadakis.gr) για προϊόντα που έχουμε αντιστοιχίσει με βεβαιότητα.
Αλλάζει στο prices.json μόνο την τιμή του halkiadakis. Αν η σελίδα δεν διαβάζεται, έχει προσφορά
ή η τιμή είναι παράξενη, η παλιά τιμή μένει ως έχει (καμία μαντεψιά)."""
import json, re, sys, urllib.request, datetime

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"

def fetch_price(slug):
    req = urllib.request.Request("https://xalkiadakis.gr/product/" + slug, headers={"User-Agent": UA})
    h = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    if "έχει αλλάξει θέση" in h[:6000] or "<h1" not in h:
        return None
    i = h.find('class="prices-wrapper"')
    seg = h[i:i + 2500] if i >= 0 else ""
    sale = re.search(r'class="sale-price"[^>]*>(.*?)</div>', seg, re.S)
    if sale and re.search(r"\d", re.sub(r"<[^>]+>", "", sale.group(1))):
        return None   # προσφορά με άγνωστη λήξη: δεν τη μετράμε
    m = re.search(r'class="main-price"[^>]*>\s*([0-9]+[.,][0-9]{2})', seg)
    return float(m.group(1).replace(",", ".")) if m else None

def main(prices_path, map_path):
    d = json.load(open(prices_path, encoding="utf-8"))
    mp = json.load(open(map_path, encoding="utf-8"))
    today = datetime.date.today().isoformat()
    n = 0
    for item in d["products"]:
        slug = mp.get(item["id"])
        old = item["p"].get("halkiadakis")
        if not slug or not old:
            continue
        try:
            new = fetch_price(slug)
        except Exception as e:
            print("σφάλμα", slug, e); continue
        if new is None or not (0.3 * old[0] <= new <= 3 * old[0]):
            print("παραλείπεται", slug, new, old[0]); continue
        norm = round(old[1] * new / old[0], 2) if old[1] else None
        item["p"]["halkiadakis"] = [new, norm, False, new]
        item.setdefault("live", {})["halkiadakis"] = today
        print("ενημερώθηκε", slug, old[0], "->", new); n += 1
    json.dump(d, open(prices_path, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(n, "τιμές ανανεώθηκαν")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
