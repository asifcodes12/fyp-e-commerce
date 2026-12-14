"""Answer: retrieved data se jawab banana (policy jawab, product list, na mile to saaf inkaar).
Dhoondna retriever ka kaam hai, stock check stock_client ka, polish llm_polisher ka."""
from .retriever import price_limit, tokens
from .stock_client import live_stock_check

# English + Roman Urdu dono alfaaz ek hi policy par jate hain
POLICY_KEYWORDS = {
    "delivery": "delivery", "deliver": "delivery", "shipping": "delivery",
    "ship": "delivery", "din": "delivery", "days": "delivery",
    "return": "return", "exchange": "return", "wapas": "return", "wapsi": "return",
    "badalna": "return", "size galat": "return", "wrong size": "return",
    "payment": "payment", "cash": "payment", "card": "payment", "paisay": "payment",
    "paise": "payment", "pay": "payment",
    "coupon": "coupon", "discount": "coupon", "butt10": "coupon", "offer": "coupon",
}
POLICY_ANSWERS = {
    "delivery": "We deliver across Pakistan within 3-5 working days. Delivery is free on orders over PKR 5,000; otherwise, the delivery charge is PKR 250.",
    "return": "You can exchange an item within 7 days if the size is wrong or the product is damaged, as long as it is unused. For size exchanges, the customer covers the delivery charges.",
    "payment": "We offer Cash on Delivery — you pay when your order arrives.",
    "coupon": "Use coupon BUTT10 in your cart for 10% off. Delivery is free on orders over PKR 5,000 after discount.",
}

class AnswerService:
    """Retriever bahar se diya jata hai (Dependency Inversion): test mein nakli retriever
    de kar jawab check ho sakta hai, asal data chhoone ki zaroorat nahi."""
    def __init__(self, products, retriever, stock_check=live_stock_check):
        self.products = products
        self.retriever = retriever
        self.stock_check = stock_check

    def answer(self, message: str) -> str:
        low = message.lower().strip()
        import re
        # 0) Salam/duaa/shukriya: aam baat cheet ka jawab bhi zaroor do
        if re.fullmatch(r"(hi|hello|hey|salam|assalamualaikum|assalam o alaikum|aoa)[!. ]*", low):
            return "Hello! Welcome to Butt Outfits. Ask me about products, prices, sizes, colours or delivery."
        if re.fullmatch(r"(thanks|thank you|shukriya|meherbani)[!. ]*", low):
            return "You are welcome! If you need help with a product, price, size or delivery, just ask."
        if re.fullmatch(r"(bye|goodbye|allah hafiz|khuda hafiz)[!. ]*", low):
            return "Goodbye! Thank you for visiting Butt Outfits."
        if re.fullmatch(r"(help|madad|menu|options)[!. ]*", low):
            return "I can help with product availability, prices, sizes, colours, delivery, returns, payment and coupon BUTT10. For example, ask: Black hoodie price?"
        # 1) Policy sawal? (lafz ki had ke saath, taake "din" kisi aur lafz mein na phanse)
        for keyword, key in POLICY_KEYWORDS.items():
            if re.search(r"\b" + re.escape(keyword) + r"\b", low):
                return POLICY_ANSWERS[key]
        # 2) Product retrieval
        limit = price_limit(message)
        hits = self.retriever.retrieve(message)
        products = [p for p, _ in hits]
        if limit:
            # Price had ho to category se match karne wale saare saste products dikhao
            q = set(tokens(message))
            pool = [p for p in self.products if p["price"] <= limit]
            if "women" in q:
                pool = [p for p in pool if p["category"] == "Women Clothes"]
            elif "men" in q:
                pool = [p for p in pool if p["category"] == "Men Clothes"]
            elif "perfume" in q or "attar" in q:
                pool = [p for p in pool if p["category"] == "Perfumes"]
            products = sorted(pool, key=lambda p: p["price"])[:5]
        # Sasta/mehenga sawal: "Khushbu chahiye, sasti wali" / "I want a cheap perfume"
        q = set(tokens(message))
        if "cheap" in q or "expensive" in q:
            pool = list(self.products)
            if "perfume" in q:
                pool = [p for p in pool if p["category"] == "Perfumes"]
            elif "women" in q:
                pool = [p for p in pool if p["category"] == "Women Clothes"]
            elif "men" in q:
                pool = [p for p in pool if p["category"] == "Men Clothes"]
            elif products:
                cats = {p["category"] for p in products}
                pool = [p for p in pool if p["category"] in cats]
            pool.sort(key=lambda p: p["price"], reverse=("expensive" in q))
            products = pool[:3]
        if not products:
            return ("Sorry, we don't carry that product. Butt Outfits only sells clothing "
                    "(for men and women) and perfumes. Tell me the name of a clothing item or perfume and I'll help you find it.")
        products = self.stock_check(products)
        lines = ["Yes, this is available:" if len(products) == 1 else "Here are the available options:"]
        for p in products:
            stock = f"stock {p['stock']}" if p["stock"] > 0 else "out of stock"
            extra=f", 100ml PKR {p['price']+1500:,}" if p["category"]=="Perfumes" else ""
            colors=", colours: "+", ".join(c["name"] for c in p.get("colors",[])) if p.get("colors") else ""
            lines.append(f"- {p['name']} — PKR {p['price']:,}{extra} ({stock}, sizes: {', '.join(p['sizes'])}{colors})")
        lines.append("To order, choose your size on the product page and add it to your cart. We offer Cash on Delivery.")
        return "\n".join(lines)
