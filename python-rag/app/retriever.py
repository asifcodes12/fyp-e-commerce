"""Retriever: sawal se milte-julte products dhoondna (TF-IDF style scoring).

English AUR Roman Urdu dono samajhta hai. Koi ML model train nahi hua:
neeche wala synonym map haath se likha hai, jo Roman Urdu aur English ke
alag alfaaz ko ek hi matlab par le aata hai (kaala/black, khushbu/perfume).
Jawab ki shakal banana answer.py ka kaam hai, yahan sirf dhoondna hai."""
import math
import re
from collections import Counter

# Hand-written synonym dictionary (NOT training data, NOT a trained model).
# Roman Urdu aur English dono taraf ke alfaaz ek canonical word par map hote hain,
# taake "Kaala hoodie hai?" aur "Do you have a black hoodie?" ek jaisa match karein.
SYNONYMS = {
    # Colours / rang
    "kaala": "black", "kala": "black", "kali": "black",
    "safed": "white", "neela": "blue", "neeli": "blue", "aasmaani": "sky",
    "laal": "red", "gulabi": "pink", "hara": "green", "sabz": "green",
    "bhoora": "brown", "surmai": "grey", "gray": "grey",
    "rang": "colour", "color": "colour", "colors": "colour", "colours": "colour",
    # Products / cheezein
    "khushbu": "perfume", "khushboo": "perfume", "khushbhu": "perfume", "itar": "perfume", "parfume": "perfume", "perfum": "perfume",
    "fragrance": "perfume", "fragrances": "perfume", "perfumes": "perfume",
    "scent": "perfume", "attar": "perfume",
    "kapray": "clothes", "kapre": "clothes", "kapde": "clothes", "kapda": "clothes", "kapra": "clothes", "kapry": "clothes",
    "clothing": "clothes", "outfit": "clothes", "outfits": "clothes", "dressing": "clothes",
    "hoodies": "hoodie", "hoddie": "hoodie", "hudi": "hoodie", "hoodi": "hoodie",
    "shirts": "shirt", "shrt": "shirt", "jackets": "jacket", "jaket": "jacket", "jackettt": "jacket",
    "trousers": "trouser", "pant": "trouser", "pants": "trouser",
    "dresses": "dress", "kurtis": "kurti", "abayas": "abaya", "tops": "top",
    "shawls": "shawl", "dupatta": "shawl", "kurtas": "kurta", "kurtta": "kurta", "sweaters": "sweater", "sweter": "sweater", "jens": "jeans", "jean": "jeans", "shalvar": "shalwar", "kamees": "kameez", "abayaa": "abaya", "kurtii": "kurti",
    "tshirt": "t-shirt", "tee": "t-shirt", "shalwar": "shalwar", "kameez": "kameez",
    # People / log
    "aurat": "women", "aurton": "women", "ladies": "women", "lady": "women",
    "larkiyon": "women", "larki": "women", "woman": "women", "female": "women",
    "mard": "men", "mardon": "men", "gents": "men", "gent": "men",
    "larkon": "men", "larka": "men", "man": "men", "male": "men",
    # Price / qeemat
    "qeemat": "price", "kimat": "price", "qeematt": "price", "daam": "price", "cost": "price", "pries": "price", "prise": "price",
    "rates": "price", "rate": "price",
    "sasta": "cheap", "sasti": "cheap", "saste": "cheap", "sasty": "cheap", "budget": "cheap", "cheapest": "cheap", "costliest": "expensive",
    "mehenga": "expensive", "mehengi": "expensive", "mehenge": "expensive",
    "costly": "expensive", "premium": "expensive",
    # Availability / hai kya
    "available": "stock", "availible": "stock", "availability": "stock", "milta": "stock", "mily": "stock", "mile": "stock",
    "milega": "stock", "milegi": "stock",
    # Size
    "naap": "size", "sizes": "size",
    # Filler words: matlab nahi badalte, hata do (English + Roman Urdu dono)
    "hai": "", "hain": "", "kya": "", "mujhe": "", "chahiye": "", "chaiye": "",
    "batao": "", "bata": "", "kitne": "", "kitna": "", "kitni": "",
    "mein": "", "mai": "", "ka": "", "ki": "", "ke": "", "ko": "", "se": "",
    "wala": "", "wali": "", "wale": "", "aur": "", "bhi": "", "kuch": "",
    "want": "", "need": "", "looking": "", "show": "", "give": "", "tell": "",
    "sell": "", "sells": "", "get": "", "buy": "", "order": "",
    "bhai": "", "yr": "", "yar": "", "yaar": "", "please": "", "plz": "", "pls": "",
    "btao": "", "bta": "", "btado": "", "dikha": "", "dikhao": "", "do": "",
    "ha": "", "hy": "", "he": "", "k": "", "kr": "", "kar": "", "karo": "",
    "kesy": "", "kesay": "", "kaise": "", "kese": "", "konsa": "", "konsy": "",
    "kitny": "", "lagyn": "", "lagen": "", "gy": "", "ga": "", "gi": "",
    "ayega": "", "ayegi": "", "hoga": "", "hogi": "", "skty": "", "sakta": "", "sakti": "",
    "yeh": "", "ye": "", "is": "", "us": "", "woh": "", "wo": "", "konsi": "",
}
STOP = {"the", "a", "an", "is", "are", "do", "does", "you", "have", "has",
        "i", "me", "please", "for", "of", "to", "in", "on", "any", "some",
        "what", "how", "much", "many", "there", "it", "this", "that"}

# Customer phrasing normalization: slang, short Roman Urdu aur common typos.
# Ye training nahi hai, sirf haath se likhi hui spelling/phrase safai hai.
PHRASE_FIXES = [
    (r"\bassalam\s*(o|u)?\s*alaikum\b", "assalamualaikum"),
    (r"\bkitny\b", "kitne"), (r"\bkitni\b", "kitni"),
    (r"\bbta\s*do\b", "bata do"), (r"\bbtao\b", "batao"),
    (r"\bkesy\b", "kaise"), (r"\bkesay\b", "kaise"), (r"\bkese\b", "kaise"),
    (r"\bkonsa\b", "konsa"), (r"\bkonsy\b", "konsay"), (r"\bkonsi\b", "konsi"),
    (r"\bha\b", "hai"), (r"\bhy\b", "hai"),
    (r"\bk\s+andar\b", "ke andar"), (r"\bk\s+liye\b", "ke liye"),
    (r"\bsy\b", "se"), (r"\bkr\b", "kar"), (r"\bskty\b", "sakte"),
    (r"\blagyn\s+gy\b", "lagenge"), (r"\blagen\s+ge\b", "lagenge"),
    (r"\bmily\s+ga\b", "milega"), (r"\bmile\s+ga\b", "milega"),
    (r"\bho\s+jayega\b", "ho jayega"), (r"\bna\s+aya\b", "na aaya"),
    (r"\bwhats\s*app\b", "whatsapp"), (r"\bwatsapp\b", "whatsapp"),
    (r"\bdelivry\b", "delivery"), (r"\bdelvery\b", "delivery"),
    (r"\bcoupen\b", "coupon"), (r"\bcupon\b", "coupon"),
    (r"\bdiscout\b", "discount"), (r"\bdiscont\b", "discount"),
    (r"\bretun\b", "return"), (r"\bexchnge\b", "exchange"),
    (r"\bpaymnt\b", "payment"), (r"\boder\b", "order"), (r"\bordar\b", "order"),
    (r"\bcolur\b", "colour"), (r"\bcolar\b", "colour"),
    (r"\bavailble\b", "available"), (r"\bavaiable\b", "available"),
]

def normalize_text(text: str) -> str:
    low = " " + re.sub(r"[^a-z0-9 ]+", " ", text.lower()) + " "
    low = re.sub(r"\s+", " ", low)
    for pattern, replacement in PHRASE_FIXES:
        low = re.sub(pattern, replacement, low)
    return low.strip()

def tokens(text: str):
    words = re.findall(r"[a-z0-9]+", normalize_text(text))
    out = []
    for word in words:
        word = SYNONYMS.get(word, word)
        if word and word not in STOP:
            out.append(word)
    return out

def product_text(p):
    colors = " ".join(c.get("name", "") for c in p.get("colors", []))
    # Category aliases taake "ladies kapray" / "men clothes" / "fragrance" bhi match kare
    alias = {"Men Clothes": "men clothes", "Women Clothes": "women clothes",
             "Perfumes": "perfume fragrance"}.get(p["category"], "")
    return (f"{p['name']} {p['category']} {alias} {p['description']} {colors} "
            f"colour price {p['price']} size sizes {' '.join(p['sizes'])} stock")

class ProductRetriever:
    """Products ka index ek dafa banata hai, phir har sawal par top matches deta hai.
    Naya data source lagana ho to products list badal do, class waisi hi rahegi (Open/Closed)."""
    def __init__(self, products):
        self.products = products
        self.docs = [tokens(product_text(p)) for p in products]
        self.df = Counter()
        for doc in self.docs:
            self.df.update(set(doc))
        self.n = len(self.docs)

    def _score(self, query_tokens, doc):
        tf = Counter(doc)
        total = 0.0
        for term in query_tokens:
            if term in tf:
                idf = math.log((self.n + 1) / (self.df[term] + 1)) + 1
                total += tf[term] * idf
            # partial match: "hood" -> "hoodie", "perfum" -> "perfume", "laptops" -> laptop (no doc, no match)
            elif len(term) >= 4 and any(len(d) >= 4 and (d.startswith(term) or term.startswith(d)) for d in tf):
                total += 0.6
        return total

    def retrieve(self, message: str, top_k: int = 4):
        q = tokens(message)
        ranked = sorted(zip(self.products, self.docs), key=lambda pair: self._score(q, pair[1]), reverse=True)
        scored = [(p, self._score(q, d)) for p, d in ranked if self._score(q, d) > 0]
        if not scored:
            return []
        # Sirf top match ke qareeb wale rakho, warna "kaala hoodie" par har kaali cheez aa jayegi
        cutoff = scored[0][1] * 0.45
        return [(p, s) for p, s in scored[:top_k] if s >= cutoff]

def price_limit(message: str):
    """'5000 se kam' / 'under 5000' / '5000 tak' jaisi had pakdo (Roman Urdu + English)."""
    low = message.lower()
    m = re.search(r"(\d[\d,]*)\s*(se kam|se neeche|under|below|tak|ke andar|k andar|andar|range)", low)
    if m:
        return int(m.group(1).replace(",", ""))
    m = re.search(r"(under|below|max|maximum|less than|budget|range)\s*(?:pkr|rs\.?)?\s*(\d[\d,]*)", low)
    if m:
        return int(m.group(2).replace(",", ""))
    return None
