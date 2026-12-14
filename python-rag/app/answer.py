"""Answer: retrieved data se jawab banana.
Real customer phrasing ke liye tayyar: English, Roman Urdu, mixed, slang,
typos aur short fragments. Jawab hamesha English, product data grounded.
Dhoondna retriever ka kaam hai."""
import re
from .retriever import normalize_text, price_limit, tokens
from .stock_client import live_stock_check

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
    "delivery": "We deliver across Pakistan within 3-5 working days. Delivery is free on orders over PKR 5,000; otherwise, the delivery charge is PKR 250. Payment is Cash on Delivery.",
    "return": "You can exchange an item within 7 days if the size is wrong or the product is damaged, as long as it is unused. For size exchanges, the customer covers the delivery charges. Perfumes can only be exchanged if the bottle arrives damaged or leaking.",
    "payment": "We offer Cash on Delivery only — you pay in cash when your order arrives. We do not take card or online payment.",
    "coupon": "Use coupon BUTT10 in your cart for 10% off. Delivery is free on orders over PKR 5,000 after discount, otherwise PKR 250.",
}

WEBSITE_KNOWLEDGE = [
    (["track", "tracking", "order kahan", "mera order", "order status", "order kab", "parcel kahan", "package kahan"],
     "There is no order tracking page on this website. When you complete checkout, your order number is shown on the screen — please save it. Delivery takes 3-5 working days across Pakistan, and you pay Cash on Delivery when it arrives."),
    (["admin", "dashboard", "panel"],
     "The admin panel is only for the store owner. The owner logs in with the admin account and goes straight to the admin dashboard, where products, orders, sales and low-stock warnings are managed. Customers cannot use the admin panel, and I cannot share the admin password."),
    (["account zaroori", "account necessary", "account required", "need an account", "bina account", "without account", "guest order", "register", "signup", "sign up", "login", "log in", "password bhool", "forgot", "account banana", "account chahiye"],
     "You can create an account from the Register page and log in from the Login page using the account icon at the top of the website. An account is optional — you can also order as a guest. Checkout only needs your name, phone number and address, and payment is Cash on Delivery."),
    (["order kaise", "how to order", "order karna", "buy kaise", "kharidna", "checkout kaise", "place order", "order karna hai", "order kar doon", "order karun", "buy karna"],
     "Ordering is easy: 1) Open Shop and tap a product. 2) In the popup choose your size and colour, then tap Add to Cart. 3) Open the cart, check quantity, and apply coupon BUTT10 for 10% off if you like. 4) Tap Checkout and enter your name, phone number and address. 5) Your order number appears on the screen — save it. You pay Cash on Delivery when the order arrives in 3-5 working days."),
    (["cart kaise", "cart use", "how to use cart", "use the cart", "cart", "cart mein", "tokri", "basket", "add to cart"],
     "Your cart is the shopping bag icon at the top right. Tap a product, choose size and colour in the popup, then Add to Cart. In the cart you can change quantity, remove items, and apply coupon BUTT10 for 10% off. Delivery is PKR 250, free on orders over PKR 5,000 after discount. Your cart is saved in your browser, so it stays even if you refresh the page."),
    (["wishlist", "pasandeeda", "dil wala", "heart"],
     "The wishlist is the heart icon. Tap the heart on any product to save it, then open the wishlist from the heart icon at the top to see your saved products and move them to the cart."),
    (["search", "dhoond", "talash"],
     "Use the search bar at the top of the website. Results appear from the first letter — for example type H for hoodie, S for shirts, or P for perfumes. Tap a result to open that product, or press Enter to see all matching products in the Shop."),
    (["size guide", "size chart", "naap", "chest", "waist size", "kaunsa size", "konsa size", "which size", "size lun", "size loon", "size choose", "medium ayega", "medium aayega", "large ayega", "small ayega"],
     "Size guide: S = chest 36-38 inches, waist 28-30. M = chest 38-40, waist 30-32. L = chest 40-42, waist 32-34. XL = chest 42-44, waist 34-36. Jeans and Trouser sizes are waist sizes: 30, 32, 34, 36. Perfumes come in 50ml and 100ml, and the 100ml bottle costs PKR 1,500 more. The Shawl is One Size. You can also open the Size Guide page from the footer."),
    (["contact", "rabta", "phone", "whatsapp", "email", "address", "location", "kahan hai dukaan", "shop kahan", "dukaan kahan", "timing", "timings", "open kab", "band kab", "shop location"],
     "Butt Outfits is in Lahore, Pakistan, open Monday to Saturday, 9am-9pm. There is no phone, WhatsApp or email shown on this website — for product, price or delivery questions, use this chat assistant. You can also open the Contact page from the footer."),
    (["about", "butt outfits kya", "ye website", "is website", "store ke baare", "dukaan ke baare"],
     "Butt Outfits is an online clothing and perfume store from Lahore, Pakistan. We sell men's clothes, women's clothes and perfumes — 22 products in total. Delivery is across Pakistan in 3-5 working days, payment is Cash on Delivery, and coupon BUTT10 gives 10% off in the cart."),
    (["home page", "homepage", "home par", "shop page", "pages", "website par kya"],
     "The Home page is the showcase: new collection banner, category cards, featured products, best sellers, perfume guide and customer reviews. The Shop page is the full catalogue of all 22 products with a left filter sidebar (All, Men, Women, Perfumes, Sale), live search and price sorting. Help pages — Delivery, Returns, Size Guide, FAQs and Contact — are in the footer."),
    (["faq", "sawal jawab", "help page"],
     "Common answers: delivery 3-5 working days across Pakistan, free over PKR 5,000 otherwise PKR 250. Payment is Cash on Delivery. Size exchange is possible within 7 days if unused. Coupon BUTT10 gives 10% off. Tap any product and choose colour in the popup — the photo changes instantly. More details are on the FAQs page in the footer."),
]


CATEGORY_WORDS = {
    "Men Clothes": ["men", "mard", "gents", "larkon", "larka", "boys"],
    "Women Clothes": ["women", "aurat", "ladies", "larkiyon", "larki", "girls"],
    "Perfumes": ["perfumes", "perfume", "khushbu", "khushboo", "itar", "fragrance", "attar"],
}
CITIES = ["lahore", "karachi", "islamabad", "rawalpindi", "faisalabad", "multan", "peshawar", "quetta", "sialkot", "gujranwala", "hyderabad", "bahawalpur", "sargodha", "abbottabad", "mardan", "sukkur", "larkana", "sheikhupura", "rahim yar khan", "gujrat", "kasur", "sahiwal", "okara", "wah", "dera ghazi khan", "mirpur", "nawabshah", "mingora", "chiniot", "kamoke", "burewala", "jhang", "muzaffargarh", "khanewal", "hafizabad", "kohat", "dadu", "gojra", "mandi bahauddin", "jacobabad", "shikarpur", "khuzdar", "pakpattan", "hub", "dera ismail khan", "turbat", "muzaffarabad", "attock", "jhelum", "chakwal", "mansehra", "layyah"]
COLOUR_WORDS = ["black", "white", "blue", "pink", "green", "grey", "gray", "beige", "teal", "purple", "brown", "olive", "navy", "ivory", "kaala", "kala", "safed", "neela", "gulabi", "hara", "sabz"]


# --- Language: customer jis language mein sawal kare, jawab usi mein ---
# English sawal -> English jawab. Roman Urdu / mixed sawal -> Roman Urdu jawab.
RU_MARKERS = {"bhai","hai","ha","hy","kya","kitne","kitni","kitny","kitna","kesy","kesay","kaise","kese","konsa","konsy","konsi","chahiye","chaiye","batao","btao","bta","dikhao","dikha","kapray","kapre","kapra","khushbu","khushboo","qeemat","kimat","sasta","sasti","sasty","mehenga","mehengi","wala","wali","wale","liye","andar","lagi","kesa","kaisa","jesa","jaisa","ayega","ayegi","hogi","hoga","mily","milega","milegi","zaroori","bina","kahan","shukriya","salam","aoa","assalamualaikum","acha","achha","theek","madad","wapsi","wapas","badalna","paisay","paise","rang","naap","dukaan","tohfa","shadi","shaadi","sardi","garmi","kaala","kala","safed","neela","gulabi","larkon","larkiyon","aurat","mard","yr","yar","yaar","kr","skty","lagyn","gy","hn","krna","karna","lun","loon","rehti","dair","der","pasand","galat","kab","kis","kyun","kyu","bhi","aur","mein","mai","se","ko","ki","ka","ke","k"}
def detect_language(message: str) -> str:
    low = normalize_text(message)
    words = set(low.split()) | set(message.lower().replace("?"," ").split())
    if words & RU_MARKERS: return "ur"
    if low.endswith(" do") or " ho jayega" in low or " agar " in low or low.startswith("agar "): return "ur"
    return "en"

RU_EXACT = {
 "Hello! Welcome to Butt Outfits. Ask me about products, prices, sizes, colours, delivery, returns, payment, coupon, your cart, account, or how to order.":
 "Assalamualaikum! Butt Outfits mein khush aamdeed. Products, price, size, rang, delivery, return, payment, coupon, cart, account ya order karne ke baare mein jo poochna hai, pooch lein.",
 "You are welcome! If you need help with a product, price, size, delivery or ordering, just ask.":
 "Koi baat nahi bhai! Product, price, size, delivery ya order mein madad chahiye ho to bas pooch lein.",
 "Goodbye! Thank you for visiting Butt Outfits.":
 "Allah Hafiz! Butt Outfits par aane ka shukriya.",
 "Great! Tell me if you want help choosing a product, checking a price or size, or placing an order.":
 "Boht acha! Product choose karne, price ya size check karne, ya order karne mein madad chahiye ho to bata dein.",
 "We deliver across Pakistan within 3-5 working days. Delivery is free on orders over PKR 5,000; otherwise, the delivery charge is PKR 250. Payment is Cash on Delivery.":
 "Hum poore Pakistan mein 3-5 working days mein delivery karte hain. PKR 5,000 se zyada ke order par delivery free hai, warna delivery charges PKR 250 hain. Payment Cash on Delivery hai, paisay cheez milne par dene hain.",
 "You can exchange an item within 7 days if the size is wrong or the product is damaged, as long as it is unused. For size exchanges, the customer covers the delivery charges. Perfumes can only be exchanged if the bottle arrives damaged or leaking.":
 "Agar size galat ho ya product damaged ho to 7 din ke andar exchange ho jayega, bas cheez istemal na hui ho. Size exchange par delivery charges customer ko dene honge. Perfume sirf tab exchange hoga jab bottle damaged ya leaking aayi ho.",
 "We offer Cash on Delivery only — you pay in cash when your order arrives. We do not take card or online payment.":
 "Hamare paas sirf Cash on Delivery hai — paisay tab dene hain jab order aap ke paas pohanch jaye. Card ya online payment nahi chalti.",
 "Use coupon BUTT10 in your cart for 10% off. Delivery is free on orders over PKR 5,000 after discount, otherwise PKR 250.":
 "Cart mein coupon BUTT10 lagayen, 10% discount mil jayega. Discount ke baad PKR 5,000 se zyada ke order par delivery free hai, warna PKR 250.",
 "I cannot share the admin password. The admin panel is only for the store owner, who logs in with the admin account and goes straight to the dashboard. Customers can shop, use the cart, and order with Cash on Delivery.":
 "Admin password main nahi bata sakta. Admin panel sirf dukaan ke malik ke liye hai, wo admin account se login karke seedha dashboard mein jata hai. Customer shopping, cart aur Cash on Delivery par order kar sakta hai.",
 "There is no order tracking page on this website. When you complete checkout, your order number is shown on the screen — please save it. Delivery takes 3-5 working days across Pakistan, and you pay Cash on Delivery when it arrives.":
 "Is website par order tracking wala page nahi hai. Checkout mukammal karne par order number screen par nazar aata hai, wo save kar lein. Delivery poore Pakistan mein 3-5 working days mein hoti hai, aur paisay Cash on Delivery par cheez milne par dene hain.",
 "There is no phone, WhatsApp or email shown on this website, so I cannot share a number. Butt Outfits is in Lahore, Pakistan, open Monday to Saturday, 9am-9pm. For product, price or delivery questions, use this chat assistant, or open the Contact page from the footer.":
 "Is website par phone, WhatsApp ya email nahi diya gaya, is liye main number nahi de sakta. Butt Outfits Lahore, Pakistan mein hai, Monday se Saturday subah 9 se raat 9 baje tak khula hai. Product, price ya delivery ka sawal ho to yahin chat mein pooch lein, ya neeche footer se Contact page khol lein.",
 "Butt Outfits is open Monday to Saturday, 9am-9pm. It is an online store in Lahore, Pakistan, with delivery across Pakistan in 3-5 working days and Cash on Delivery.":
 "Butt Outfits Monday se Saturday subah 9 se raat 9 baje tak khula hai. Ye Lahore, Pakistan ki online dukaan hai, poore Pakistan mein 3-5 working days mein delivery hoti hai aur payment Cash on Delivery hai.",
 "Butt Outfits is an online store from Lahore, Pakistan, open Monday to Saturday, 9am-9pm. We deliver across Pakistan in 3-5 working days, and payment is Cash on Delivery. There is no phone, WhatsApp or email shown on this website.":
 "Butt Outfits Lahore, Pakistan ki online dukaan hai, Monday se Saturday subah 9 se raat 9 baje tak khuli hai. Poore Pakistan mein 3-5 working days mein delivery hoti hai, payment Cash on Delivery hai. Website par phone, WhatsApp ya email nahi diya gaya.",
 "From our product data, the Golden Amber Oud Perfume and Gold Musk Attar Perfume are described as long-lasting. Exact hours are not listed on the website, so I cannot promise a number of hours. Oud is PKR 6,500 for 50ml and PKR 8,000 for 100ml; Musk is PKR 3,900 for 50ml and PKR 5,400 for 100ml.":
 "Hamare product data ke mutabiq Golden Amber Oud Perfume aur Gold Musk Attar Perfume long-lasting bataye gaye hain. Kitne ghante rehti hai, ye website par nahi likha, is liye main ghanton ka waada nahi kar sakta. Oud 50ml PKR 6,500 aur 100ml PKR 8,000 hai, Musk 50ml PKR 3,900 aur 100ml PKR 5,400 hai.",
 "Quality and fabric details are given in each product description. For example, the Sky Blue Linen Casual Shirt is light and breathable, the Black Crew-Neck T-Shirt is soft cotton, the Pink Chiffon Shawl is chiffon, and the Light Blue Denim Jacket is denim. Tell me a product name and I will share its exact description, price, sizes and stock.":
 "Quality aur kapre ki tafseel har product ki description mein di hai. Masalan Sky Blue Linen Casual Shirt halki aur hawa-daar hai, Black Crew-Neck T-Shirt soft cotton hai, Pink Chiffon Shawl chiffon hai, aur Light Blue Denim Jacket denim hai. Product ka naam bata dein, main us ki asal description, price, size aur stock bata dunga.",
 "The product photos on the website show the actual product and its colour options. Tap a product and choose a colour in the popup — the photo changes to that colour. Screen colours can look slightly different on different phones, so please check the selected colour name before ordering. If the size is wrong or the item is damaged, exchange is possible within 7 days if unused.":
 "Website par product ki photos asal product aur us ke rang dikhati hain. Product par tap karke popup mein rang choose karein, photo usi rang ki ho jayegi. Mobile ki screen par rang thoda alag lag sakta hai, is liye order se pehle rang ka naam check kar lein. Agar size galat ho ya cheez damaged ho to 7 din ke andar exchange ho jayega, bas istemal na hui ho.",
 "Colours depend on the product. Tell me the product name, for example hoodie, shirt or kurti, and I will list its exact colours, price, sizes and stock. You can also tap a product and choose colour in the popup — the photo changes instantly.":
 "Rang har product ke alag hain. Product ka naam bata dein, masalan hoodie, shirt ya kurti, main us ke asal rang, price, size aur stock bata dunga. Aap product par tap karke popup mein rang bhi choose kar sakte hain, photo foran usi rang ki ho jati hai.",
 "Which product's price do you want? For example, ask: hoodie kitne ki hai, kurta price, or perfume price. I will tell you the exact price, sizes, colours and stock.":
 "Kis product ki price chahiye? Masalan poochein: hoodie kitne ki hai, kurta ki price, ya perfume ki price. Main asal price, size, rang aur stock bata dunga.",
 "Which product are you asking about? Tell me the name, for example hoodie, kurta, jeans or oud perfume, and I will check its stock, price, sizes and colours.":
 "Kis product ke baare mein pooch rahe hain? Naam bata dein, masalan hoodie, kurta, jeans ya oud perfume, main us ka stock, price, size aur rang check karke bata dunga.",
}
RU_PREFIX = [
 ("I can help with everything", "Main is website ki har cheez mein madad kar sakta hoon: product available hai ya nahi, price, size, rang aur stock; men, women, perfume aur sale categories; delivery, return, payment aur coupon BUTT10; size guide; order kaise karna hai, cart, wishlist, search, account aur contact. Masalan poochein: hoodie kitne ki hai? ya delivery kitne din mein hogi?"),
 ("The admin panel is only", "Admin panel sirf dukaan ke malik ke liye hai. Malik admin account se login karke seedha dashboard mein jata hai, jahan products, orders, sales aur low-stock warning manage hoti hai. Customer admin panel istemal nahi kar sakta, aur admin password main nahi bata sakta."),
 ("You can create an account", "Account banana ho to Register page se bana lein aur Login page se login kar lein, upar account wala icon hai. Account zaroori nahi hai, bina account bhi guest order ho jata hai. Checkout par sirf naam, phone number aur address chahiye, payment Cash on Delivery hai."),
 ("Ordering is easy", "Order karna asaan hai: 1) Shop khol kar product par tap karein. 2) Popup mein size aur rang choose karke Add to Cart dabayen. 3) Cart khol kar quantity check karein, chahein to coupon BUTT10 laga kar 10% discount le lein. 4) Checkout dabaa kar naam, phone number aur address likhein. 5) Order number screen par ayega, wo save kar lein. Paisay Cash on Delivery par dene hain, order 3-5 working days mein pohanch jayega."),
 ("Your cart is", "Cart upar right side par shopping bag wala icon hai. Product par tap karein, popup mein size aur rang choose karke Add to Cart dabayen. Cart mein quantity badal sakte hain, cheez hata sakte hain, aur coupon BUTT10 se 10% discount le sakte hain. Delivery PKR 250 hai, discount ke baad PKR 5,000 se zyada par free. Cart browser mein save rehta hai, page refresh karne par bhi nahi urta."),
 ("The wishlist is", "Wishlist dil wala icon hai. Kisi product par dil dabayen to wo save ho jayega, phir upar dil wale icon se wishlist khol kar saved products dekh sakte hain aur cart mein daal sakte hain."),
 ("Use the search bar", "Upar search bar istemal karein. Pehle harf se hi results aa jate hain, masalan H likhein to hoodie, S likhein to shirts, P likhein to perfumes. Result par tap karke product khol lein, ya Enter dabaa kar Shop mein saare milte-julte products dekh lein."),
 ("Size guide:", "Size guide ye hai: S = chest 36-38 inch, waist 28-30. M = chest 38-40, waist 30-32. L = chest 40-42, waist 32-34. XL = chest 42-44, waist 34-36. Jeans aur Trouser ke size waist wale hain: 30, 32, 34, 36. Perfume 50ml aur 100ml mein hai, 100ml wali bottle PKR 1,500 mehngi hai. Shawl One Size hai. Neeche footer se Size Guide page bhi khol sakte hain."),
 ("Butt Outfits is in Lahore", "Butt Outfits Lahore, Pakistan mein hai, Monday se Saturday subah 9 se raat 9 baje tak khula hai. Website par phone, WhatsApp ya email nahi diya gaya, product, price ya delivery ka sawal ho to yahin chat mein pooch lein. Neeche footer se Contact page bhi khol sakte hain."),
 ("Butt Outfits is an online clothing", "Butt Outfits Lahore, Pakistan ki online kapron aur perfume ki dukaan hai. Hum mardon ke kapray, aurton ke kapray aur perfumes bechte hain, kul 22 products hain. Delivery poore Pakistan mein 3-5 working days mein hoti hai, payment Cash on Delivery hai, aur coupon BUTT10 se cart mein 10% discount milta hai."),
 ("The Home page is", "Home page dukaan ka showcase hai: new collection banner, category cards, featured products, best sellers, perfume guide aur customer reviews. Shop page par saare 22 products hain, left side filter sidebar hai (All, Men, Women, Perfumes, Sale), live search aur price sort bhi hai. Madad wale pages, Delivery, Returns, Size Guide, FAQs aur Contact, neeche footer mein hain."),
 ("Common answers:", "Aam jawab ye hain: delivery poore Pakistan mein 3-5 working days, PKR 5,000 se zyada par free warna PKR 250. Payment Cash on Delivery hai. Size exchange 7 din ke andar ho jata hai agar cheez istemal na hui ho. Coupon BUTT10 se 10% discount milta hai. Product par tap karke popup mein rang choose karein, photo foran badal jati hai. Zyada tafseel neeche footer mein FAQs page par hai."),
 ("Tell me your chest size", "Shirt, hoodie aur kurte ke liye apna chest size bata dein, jeans aur trouser ke liye waist size, main size suggest kar dunga. Guide: S = chest 36-38, waist 28-30. M = chest 38-40, waist 30-32. L = chest 40-42, waist 32-34. XL = chest 42-44, waist 34-36. Jeans aur Trouser ke size waist 30, 32, 34, 36 hain. Perfume 50ml aur 100ml hai, Shawl One Size hai."),
 ("Medium (M) usually fits", None),  # dynamic, neeche handle hota hai
 ("Sorry, I can only answer", "Maaf karein, main sirf Butt Outfits ke baare mein jawab de sakta hoon: mardon aur aurton ke kapray, perfumes, price, size, delivery, return, payment, coupon, cart, account aur order. Ye cheez hum nahi bechte, aur aam maloomat wale sawalon ka jawab main nahi deta. Kisi product ya website ki kisi cheez ke baare mein pooch lein."),
]
RU_TITLES = {
 "For a perfume gift, these are good options from our catalog:": "Perfume gift ke liye hamare catalog se ye ache options hain:",
 "For a gift, our best sellers are a safe choice:": "Gift ke liye hamare best sellers mehfooz choice hain:",
 "For a wedding or festive occasion, these catalog options fit best:": "Shadi ya tehwaar ke liye catalog se ye options sab se ache rahenge:",
 "Our best sellers are:": "Hamare best sellers ye hain:",
 "New in our collection:": "Hamari new collection ye hai:",
 "For winter, these warm options are available:": "Sardi ke liye ye garam options available hain:",
 "For summer, these light options are available:": "Garmi ke liye ye halke options available hain:",
 "For office or formal wear, these options are available:": "Office ya formal pehnaave ke liye ye options available hain:",
 "Cheapest options:": "Sab se saste options ye hain:",
 "Most expensive options:": "Sab se mehnge options ye hain:",
 "Yes, this is available:": "Haan bhai, ye available hai:",
 "Here are the available options:": "Ye options available hain:",
}
def to_roman_urdu(text: str) -> str:
    if text in RU_EXACT:
        return RU_EXACT[text]
    for prefix, ru in RU_PREFIX:
        if ru and text.startswith(prefix):
            return ru
    out = text
    # Dynamic templates
    out = re.sub(r"Yes, we deliver to (.+?) and across Pakistan within 3-5 working days\. Delivery is free on orders over PKR 5,000; otherwise the delivery charge is PKR 250\. Payment is Cash on Delivery\.",
                 r"Haan, hum \1 aur poore Pakistan mein 3-5 working days mein delivery karte hain. PKR 5,000 se zyada ke order par delivery free hai, warna delivery charges PKR 250 hain. Payment Cash on Delivery hai.", out)
    out = re.sub(r"Yes, sale items are products under PKR 5,000 — (\d+) products:",
                 r"Haan, sale lagi hai, PKR 5,000 se kam wale \1 products ye hain:", out)
    out = re.sub(r"Products within PKR ([\d,]+):", r"PKR \1 ke andar wale products ye hain:", out)
    out = re.sub(r"Yes, these products have a (\w+) colour option:", r"Haan, in products mein \1 rang ka option hai:", out)
    out = re.sub(r"(Men Clothes|Women Clothes|Perfumes) — (\d+) products:",
                 lambda m: {"Men Clothes": "Mardon ke kapray", "Women Clothes": "Aurton ke kapray", "Perfumes": "Perfumes"}[m.group(1)] + f" — {m.group(2)} products ye hain:", out)
    out = re.sub(r"Butt Outfits has (\d+) products: 11 men's clothes, 6 women's clothes and 5 perfumes\.",
                 r"Butt Outfits ke paas kul \1 products hain: 11 mardon ke kapray, 6 aurton ke kapray aur 5 perfumes.", out)
    out = out.replace("Men Clothes (", "Mardon ke kapray (").replace("Women Clothes (", "Aurton ke kapray (").replace("Perfumes (", "Perfumes (")
    out = out.replace("Open the Shop page to see photos, or ask me about any product by name.",
                      "Photos dekhne ke liye Shop page khol lein, ya kisi product ka naam lekar mujh se pooch lein.")
    for en, ru in RU_TITLES.items():
        out = out.replace(en, ru)
    out = out.replace("Tap any product in the Shop, choose size and colour in the popup, and add it to your cart. Cash on Delivery is available.",
                      "Shop mein kisi product par tap karein, popup mein size aur rang choose karke cart mein daal dein. Cash on Delivery available hai.")
    out = out.replace("To order, tap the product, choose your size and colour in the popup, and add it to your cart. We offer Cash on Delivery.",
                      "Order karne ke liye product par tap karein, popup mein apna size aur rang choose karke cart mein daal dein. Payment Cash on Delivery hai.")
    # Medium dynamic
    out = out.replace("Medium (M) usually fits chest 38-40 inches and waist 30-32 inches. If your chest is in that range, M should fit; if you are between sizes, L gives a looser fit.",
                      "Medium (M) aam tor par chest 38-40 inch aur waist 30-32 inch par fit aata hai. Agar aap ka chest is range mein hai to M theek ayega, agar do size ke darmiyan hain to L dheela aur araam-deh rahega.")
    out = re.sub(r" (.+?) is available in sizes (.+?), stock (\d+), price PKR ([\d,]+)\.",
                 r" \1 ke size \2 available hain, stock \3 hai, price PKR \4 hai.", out)
    # Fabric named dynamic: intro/outro Roman Urdu, description product data se English rehti hai
    out = re.sub(r"For (.+?), our product description says: ", r"\1 ke baare mein hamari product description ye kehti hai: ", out)
    out = re.sub(r" Price PKR ([\d,]+), stock (\d+), sizes (.+?)\. Exact fabric composition is only stated where the product name or description mentions it, so I will not invent fabric details\.",
                 r" Price PKR \1 hai, stock \2 hai, size \3 hain. Kapre ki asal tarkeeb sirf wahi batayi gayi hai jahan product ke naam ya description mein likhi ho, is liye main kapre ki tafseel khud se nahi banaunga.", out)
    # Product line labels
    out = out.replace(", sizes: ", ", size: ").replace(", colours: ", ", rang: ").replace("out of stock", "stock khatam")
    return out


class AnswerService:
    def __init__(self, products, retriever, stock_check=live_stock_check):
        self.products = products
        self.retriever = retriever
        self.stock_check = stock_check

    def _product_line(self, p):
        stock = f"stock {p['stock']}" if p["stock"] > 0 else "out of stock"
        extra = f", 100ml PKR {p['price']+1500:,}" if p["category"] == "Perfumes" else ""
        colors = ", colours: " + ", ".join(c["name"] for c in p.get("colors", [])) if p.get("colors") else ""
        return f"- {p['name']} — PKR {p['price']:,}{extra} ({stock}, sizes: {', '.join(p['sizes'])}{colors})"

    def _list_answer(self, title, pool):
        lines = [title]
        lines += [self._product_line(p) for p in pool]
        lines.append("Tap any product in the Shop, choose size and colour in the popup, and add it to your cart. Cash on Delivery is available.")
        return "\n".join(lines)

    def _specific(self, hits):
        return [p for p, s in hits if s >= 2.2]

    def _named(self, low):
        q=set(tokens(low)); generic={"clothes","men","women","perfume","colour","price","stock","size","black","white","blue","pink","green","grey","beige"}
        best=None; best_score=0
        for p in self.products:
            name_words=set(tokens(p["name"]))-generic
            score=len(q & name_words)
            if score>best_score: best, best_score=p, score
        return best if best_score else None

    def _answer_en(self, message: str) -> str:
        low = normalize_text(message)
        words = set(low.split())
        # 0) Small talk / greetings, customer style
        if re.fullmatch(r"(hi|hello|hey|salam|assalamualaikum|aoa|hii|heyy)( bhai| yr| yaar)?", low):
            return "Hello! Welcome to Butt Outfits. Ask me about products, prices, sizes, colours, delivery, returns, payment, coupon, your cart, account, or how to order."
        if re.search(r"^(thanks|thank you|shukriya|meherbani)( bhai)?$", low) or "thanks bhai" in low or "shukriya bhai" in low:
            return "You are welcome! If you need help with a product, price, size, delivery or ordering, just ask."
        if re.fullmatch(r"(bye|goodbye|allah hafiz|khuda hafiz)( bhai)?", low):
            return "Goodbye! Thank you for visiting Butt Outfits."
        if re.fullmatch(r"(ok|okay|acha|achha|theek hai|theek ha|thik hai|samajh gaya|samajh gayi|done|great|nice|good)", low):
            return "Great! Tell me if you want help choosing a product, checking a price or size, or placing an order."
        if re.fullmatch(r"(help|madad|menu|options)", low):
            return ("I can help with everything on this website: product availability, prices, sizes, colours and stock; "
                    "men, women, perfume and sale categories; delivery, returns, payment and coupon BUTT10; size guide; "
                    "how to order, cart, wishlist, search, account and contact. For example, ask: Black hoodie price? "
                    "or: Delivery kitne din mein hogi?")
        q = set(tokens(message))
        hits = self.retriever.retrieve(message)
        specific = self._specific(hits)
        has = lambda *phrases: any(p in low for p in phrases)

        # 1) Admin password safety, tracking, contact/timing/location
        if "admin" in words and has("password", "pass", "login details"):
            return "I cannot share the admin password. The admin panel is only for the store owner, who logs in with the admin account and goes straight to the dashboard. Customers can shop, use the cart, and order with Cash on Delivery."
        if has("order kahan", "mera order", "where is my order", "my order", "track", "tracking", "order status", "parcel kahan", "order kab aayega", "order kab ayega"):
            return "There is no order tracking page on this website. When you complete checkout, your order number is shown on the screen — please save it. Delivery takes 3-5 working days across Pakistan, and you pay Cash on Delivery when it arrives."
        if has("whatsapp", "contact number", "phone number", "number do", "number batao", "call kar", "email"):
            return "There is no phone, WhatsApp or email shown on this website, so I cannot share a number. Butt Outfits is in Lahore, Pakistan, open Monday to Saturday, 9am-9pm. For product, price or delivery questions, use this chat assistant, or open the Contact page from the footer."
        if has("timing", "timings", "open kab", "band kab", "kis time", "shop time", "opening"):
            return "Butt Outfits is open Monday to Saturday, 9am-9pm. It is an online store in Lahore, Pakistan, with delivery across Pakistan in 3-5 working days and Cash on Delivery."
        if has("shop kahan", "dukaan kahan", "where is your shop", "where is the shop", "shop location", "location", "address", "kahan hai shop", "store kahan"):
            return "Butt Outfits is an online store from Lahore, Pakistan, open Monday to Saturday, 9am-9pm. We deliver across Pakistan in 3-5 working days, and payment is Cash on Delivery. There is no phone, WhatsApp or email shown on this website."

        # 2) Delivery city / free / charges / days, customer phrasing
        city = next((c for c in CITIES if c in low), None)
        if city and has("delivery", "deliver", "bhej", "pohanch", "milega", "hogi", "aayega", "ayega") or (city and "delivery" in words):
            return f"Yes, we deliver to {city.title()} and across Pakistan within 3-5 working days. Delivery is free on orders over PKR 5,000; otherwise the delivery charge is PKR 250. Payment is Cash on Delivery."
        if has("delivery free", "free delivery", "delivery charges", "delivery charge", "delivery kitne", "delivery kitni", "kitne din", "kitni dair", "lagenge", "kab milega", "kab aayega", "kab ayega") and not has("khushbu", "perfume", "scent"):
            return POLICY_ANSWERS["delivery"]
        # 3) Return / exchange, size na aaya
        if has("return", "exchange", "wapas", "wapsi", "badalna", "size na aaya", "size na aya", "size galat", "wrong size", "fit na", "pasand na"):
            return POLICY_ANSWERS["return"]
        # 4) Payment / COD / card
        if re.search(r"\bcod\b", low) or has("cash on delivery", "card se", "card sy", "card chalega", "online payment", "payment kaise", "pay kar", "paisay kaise", "paise kaise", "easypaisa", "jazzcash", "bank transfer"):
            return POLICY_ANSWERS["payment"]
        # 5) Discount / coupon
        if has("discount", "coupon", "offer", "kam kar do", "price kam", "sasta kar"):
            return POLICY_ANSWERS["coupon"]

        # 6) Occasion / gift / best / new recommendations, grounded in catalog
        if has("gift", "tohfa", "present") and has("perfume", "khushbu", "itar", "fragrance"):
            pool = sorted([p for p in self.products if p["category"] == "Perfumes"], key=lambda p: (-(p.get("rating") or 0), p["price"]))[:4]
            return self._list_answer("For a perfume gift, these are good options from our catalog:", pool)
        if has("gift", "tohfa", "present"):
            pool = [p for p in self.products if p.get("bestSeller")] or sorted(self.products, key=lambda p: -(p.get("rating") or 0))[:4]
            return self._list_answer("For a gift, our best sellers are a safe choice:", pool[:4])
        if has("shadi", "shaadi", "wedding", "mehndi", "baraat", "walima"):
            names = ["Beige Classic Kurta", "White Shalwar Kameez", "White Formal Dress Shirt", "Teal Midi Dress", "Black Classic Abaya", "Golden Amber Oud Perfume"]
            pool = sorted([p for p in self.products if p["name"] in names], key=lambda p: names.index(p["name"]))
            return self._list_answer("For a wedding or festive occasion, these catalog options fit best:", pool)
        if has("best seller", "bestseller", "sab se best", "most popular", "popular konsa", "top product"):
            pool = [p for p in self.products if p.get("bestSeller")]
            return self._list_answer("Our best sellers are:", pool)
        if has("new collection", "new arrival", "naya collection", "naye products", "new products", "latest"):
            pool = [p for p in self.products if p.get("isNew")]
            return self._list_answer("New in our collection:", pool)
        if has("winter", "sardi", "thand"):
            pool = [p for p in self.products if any(w in p["name"] for w in ("Hoodie", "Jacket", "Sweater"))]
            return self._list_answer("For winter, these warm options are available:", pool)
        if has("summer", "garmi"):
            pool = [p for p in self.products if p["name"] in ("Sky Blue Linen Casual Shirt", "Green Geometric Printed Kurti", "Black Crew-Neck T-Shirt", "Citrus Fresh Perfume")]
            return self._list_answer("For summer, these light options are available:", pool)
        if has("office", "formal wear"):
            pool = [p for p in self.products if p["name"] in ("White Formal Dress Shirt", "Light Grey Formal Trouser", "Navy Polo Shirt", "Ivory Pleated Blouse Top")]
            return self._list_answer("For office or formal wear, these options are available:", pool)

        # 7) Quality / fabric / photo / longevity — honest, data only
        if has("long lasting", "longlasting", "how long", "perfume last", "scent last", "kitni dair rehti", "kitni der rehti", "khushbu kitni", "scent kitni", "stay karegi", "hours chalegi"):
            return ("From our product data, the Golden Amber Oud Perfume and Gold Musk Attar Perfume are described as long-lasting. "
                    "Exact hours are not listed on the website, so I cannot promise a number of hours. Oud is PKR 6,500 for 50ml and PKR 8,000 for 100ml; Musk is PKR 3,900 for 50ml and PKR 5,400 for 100ml.")
        if has("fabric", "kapra kesa", "kapra kaisa", "quality", "material", "stuff kesa", "stuff kaisa"):
            named = self._named(low)
            if named:
                p = named
                return (f"For {p['name']}, our product description says: {p['description']} "
                        f"Price PKR {p['price']:,}, stock {p['stock']}, sizes {', '.join(p['sizes'])}. "
                        "Exact fabric composition is only stated where the product name or description mentions it, so I will not invent fabric details.")
            return ("Quality and fabric details are given in each product description. For example, the Sky Blue Linen Casual Shirt is light and breathable, "
                    "the Black Crew-Neck T-Shirt is soft cotton, the Pink Chiffon Shawl is chiffon, and the Light Blue Denim Jacket is denim. "
                    "Tell me a product name and I will share its exact description, price, sizes and stock.")
        if has("photo jesa", "photo jaisa", "look like photo", "same as photo", "like the photo", "tasveer jesa", "same ayega", "same aayega", "original photo", "real photo"):
            return ("The product photos on the website show the actual product and its colour options. Tap a product and choose a colour in the popup — the photo changes to that colour. "
                    "Screen colours can look slightly different on different phones, so please check the selected colour name before ordering. If the size is wrong or the item is damaged, exchange is possible within 7 days if unused.")

        # 8) Size help, medium etc.
        if has("medium ayega", "medium aayega", "medium fit", "m size", "size medium"):
            extra = ""
            if specific:
                p = specific[0]
                extra = f" {p['name']} is available in sizes {', '.join(p['sizes'])}, stock {p['stock']}, price PKR {p['price']:,}."
            return "Medium (M) usually fits chest 38-40 inches and waist 30-32 inches. If your chest is in that range, M should fit; if you are between sizes, L gives a looser fit." + extra
        if has("size konsa", "size kaunsa", "konsa size", "kaunsa size", "size lun", "size loon", "which size", "size choose", "size guide", "size chart", "naap"):
            return ("Tell me your chest size for shirts, hoodies and kurtas, or waist size for jeans and trousers, and I will suggest a size. "
                    "Guide: S = chest 36-38, waist 28-30. M = chest 38-40, waist 30-32. L = chest 40-42, waist 32-34. XL = chest 42-44, waist 34-36. "
                    "Jeans and Trouser sizes are waist 30, 32, 34, 36. Perfumes are 50ml and 100ml, and the Shawl is One Size.")

        # 9) Sale / all / category fragments
        if "sale" in words or has("sale lagi", "sale hai"):
            pool = sorted([p for p in self.products if p["price"] < 5000], key=lambda p: p["price"])
            return self._list_answer(f"Yes, sale items are products under PKR 5,000 — {len(pool)} products:", pool)
        if has("all products", "sab products", "saare products", "total products", "kitne products", "how many products", "catalogue", "catalog", "kya kya hai", "kya kya milta"):
            lines = [f"Butt Outfits has {len(self.products)} products: 11 men's clothes, 6 women's clothes and 5 perfumes."]
            for cat in ["Men Clothes", "Women Clothes", "Perfumes"]:
                pool = [p for p in self.products if p["category"] == cat]
                lines.append(f"{cat} ({len(pool)}): " + "; ".join(f"{p['name']} PKR {p['price']:,}" for p in pool))
            lines.append("Open the Shop page to see photos, or ask me about any product by name.")
            return "\n".join(lines)
        # Category-only fragments: "ladies ke liye kya hai", "gents kapray", "perfumes"
        for cat, cat_words in CATEGORY_WORDS.items():
            if any(re.search(r"\b" + re.escape(w) + r"\b", low) for w in cat_words):
                if not specific or has("ke liye", "k liye", "dikhao", "show", "list", "kapray", "kapre", "clothes", "collection", "kya hai", "kya kya", "sab"):
                    # perfume + specific scent name should fall through to product answer
                    if cat == "Perfumes" and specific and has("oud", "musk", "rose", "vanilla", "fresh", "citrus"):
                        break
                    pool = [p for p in self.products if p["category"] == cat]
                    return self._list_answer(f"{cat} — {len(pool)} products:", pool)

        # 10) Colour-only / black wala
        colour = next((c for c in COLOUR_WORDS if re.search(r"\b" + c + r"\b", low)), None)
        if has("colour konsay", "colour konsay hain", "colours", "colors", "rang konsay", "rang kya", "what colours", "which colours") and not self._named(low):
            return "Colours depend on the product. Tell me the product name, for example hoodie, shirt or kurti, and I will list its exact colours, price, sizes and stock. You can also tap a product and choose colour in the popup — the photo changes instantly."
        if colour and has("wala", "wali") and not self._named(low):
            canon = {"kaala": "black", "kala": "black", "safed": "white", "neela": "blue", "gulabi": "pink", "hara": "green", "sabz": "green", "gray": "grey"}.get(colour, colour)
            pool = [p for p in self.products if any(canon in c["name"].lower() for c in p.get("colors", []))]
            if pool:
                return self._list_answer(f"Yes, these products have a {canon} colour option:", pool[:6])

        # 11) Generic price/stock/available fragments without a product
        if has("price bata", "price bta", "qeemat bata", "kitne ki hai", "kitne ka hai", "kitny ki", "price kya", "tell me the price", "what is the price", "price please") and not self._named(low) and not price_limit(message):
            return "Which product's price do you want? For example, ask: hoodie kitne ki hai, kurta price, or perfume price. I will tell you the exact price, sizes, colours and stock."
        if has("available hai", "available ha", "stock hai", "stock ha", "mil jayega", "mil jayegi", "hai kya", "is this available", "is it available", "available?") and not self._named(low):
            return "Which product are you asking about? Tell me the name, for example hoodie, kurta, jeans or oud perfume, and I will check its stock, price, sizes and colours."

        # 12) Website knowledge
        for keywords, ans in WEBSITE_KNOWLEDGE:
            if any(k in low for k in keywords):
                return ans
        # 13) Policy sawal
        for keyword, key in POLICY_KEYWORDS.items():
            if re.search(r"\b" + re.escape(keyword) + r"\b", low):
                return POLICY_ANSWERS[key]

        # 14) Price limit / cheap / expensive / product retrieval
        limit = price_limit(message)
        products = [p for p, _ in hits]
        if limit:
            pool = [p for p in self.products if p["price"] <= limit]
            if "women" in q:
                pool = [p for p in pool if p["category"] == "Women Clothes"]
            elif "men" in q:
                pool = [p for p in pool if p["category"] == "Men Clothes"]
            elif "perfume" in q:
                pool = [p for p in pool if p["category"] == "Perfumes"]
            products = sorted(pool, key=lambda p: p["price"])[:6]
            if products:
                return self._list_answer(f"Products within PKR {limit:,}:", products)
        if "cheap" in q or "expensive" in q or has("sasta kuch", "sasti kuch", "budget mein", "kam price"):
            pool = list(self.products)
            if "perfume" in q:
                pool = [p for p in pool if p["category"] == "Perfumes"]
            elif "women" in q:
                pool = [p for p in pool if p["category"] == "Women Clothes"]
            elif "men" in q:
                pool = [p for p in pool if p["category"] == "Men Clothes"]
            pool.sort(key=lambda p: p["price"], reverse=("expensive" in q))
            products = pool[:4]
            title = "Most expensive options:" if "expensive" in q else "Cheapest options:"
            return self._list_answer(title, products)
        if not products:
            return ("Sorry, I can only answer about Butt Outfits — our men's and women's clothing, perfumes, prices, "
                    "sizes, delivery, returns, payment, coupon, cart, account and ordering. We don't sell that item, "
                    "and I don't answer general knowledge questions. Ask me about a product or anything on this website.")
        products = self.stock_check(products)
        lines = ["Yes, this is available:" if len(products) == 1 else "Here are the available options:"]
        lines += [self._product_line(p) for p in products]
        lines.append("To order, tap the product, choose your size and colour in the popup, and add it to your cart. We offer Cash on Delivery.")
        return "\n".join(lines)


    def answer(self, message: str) -> str:
        result = self._answer_en(message)
        return to_roman_urdu(result) if detect_language(message) == "ur" else result
