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
    "khushbu": "perfume", "khushboo": "perfume", "itar": "perfume",
    "fragrance": "perfume", "fragrances": "perfume", "perfumes": "perfume",
    "scent": "perfume", "attar": "perfume",
    "kapray": "clothes", "kapre": "clothes", "kapde": "clothes", "kapda": "clothes",
    "clothing": "clothes", "outfit": "clothes", "outfits": "clothes", "dressing": "clothes",
    "hoodies": "hoodie", "shirts": "shirt", "jackets": "jacket",
    "trousers": "trouser", "pant": "trouser", "pants": "trouser",
    "dresses": "dress", "kurtis": "kurti", "abayas": "abaya", "tops": "top",
    "shawls": "shawl", "dupatta": "shawl",
    # People / log
    "aurat": "women", "aurton": "women", "ladies": "women", "lady": "women",
    "larkiyon": "women", "larki": "women", "woman": "women", "female": "women",
    "mard": "men", "mardon": "men", "gents": "men", "gent": "men",
    "larkon": "men", "larka": "men", "man": "men", "male": "men",
    # Price / qeemat
    "qeemat": "price", "kimat": "price", "daam": "price", "cost": "price",
    "rates": "price", "rate": "price",
    "sasta": "cheap", "sasti": "cheap", "saste": "cheap",
    "mehenga": "expensive", "mehengi": "expensive", "mehenge": "expensive",
    "costly": "expensive", "premium": "expensive",
    # Availability / hai kya
    "available": "stock", "availability": "stock", "milta": "stock",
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
}
STOP = {"the", "a", "an", "is", "are", "do", "does", "you", "have", "has",
        "i", "me", "please", "for", "of", "to", "in", "on", "any", "some",
        "what", "how", "much", "many", "there", "it", "this", "that"}

def tokens(text: str):
    words = re.findall(r"[a-z0-9]+", text.lower())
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
    m = re.search(r"(\d[\d,]*)\s*(se kam|se neeche|under|below|tak|ke andar)", low)
    if m:
        return int(m.group(1).replace(",", ""))
    m = re.search(r"(under|below|max|less than)\s*(?:pkr|rs\.?)?\s*(\d[\d,]*)", low)
    if m:
        return int(m.group(2).replace(",", ""))
    return None
