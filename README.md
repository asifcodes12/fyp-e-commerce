# Butt Outfits — MERN E-commerce + Python RAG Chatbot

Butt Outfits is a clothes and perfumes store for Pakistan. Customers browse 22 products
(11 Men, 6 Women, 5 Perfumes), choose size and colour in a product popup, add items to
the cart, use coupon **BUTT10** for 10% off, and check out with Cash on Delivery.
Delivery is free on orders over PKR 5,000; otherwise the delivery charge is PKR 250.

Design: clean white/black store design with a strong frosted-glass (sheesha) effect,
smooth scrolling, elegant heading font, light full-width banners, small professional
product boxes, a professional header/footer, and a hero with 3 floating product images.
The UI is English only. The chatbot answers in English and understands Roman Urdu
questions such as "Kaala hoodie hai? Price kya hai?"

There is intentionally **no Order Tracking page**.

## Tech Stack

| Part | Technology | Deploy |
|---|---|---|
| Frontend | React + Vite + React Router + Axios | Vercel |
| Backend | Node.js + Express + Mongoose + JWT + bcryptjs | Render |
| Database | MongoDB Atlas | MongoDB Atlas (free cloud) |
| Chatbot | Python + FastAPI RAG service (no paid API key needed) | Render (second service) |

## Project Structure

```text
butt-outfits/
├── frontend/                 React website (customer + admin UI)
│   ├── public/products/      Product photos (main + colour variants)
│   └── src/
│       ├── components/       Navbar, Footer, ProductCard, ProductModal, ChatWidget
│       ├── pages/            Home, Shop, Wishlist, Cart, Checkout, Auth, Help, admin/
│       ├── context/          ShopContext: products, cart, wishlist, popup state
│       ├── services/         API calls only (auth, products, orders, chat)
│       ├── data/products.js  Approved 17-product catalog (fallback + seed source)
│       ├── hooks/            useAuth
│       └── utils/            Price formatting, perfume pricing, live search matching
├── backend/                  Express API
│   ├── data/products.json    Same 22 products for seeding MongoDB
│   ├── seed.js               Seeds products + admin user
│   └── src/
│       ├── config/           Environment + MongoDB connection
│       ├── models/           User, Product, Order schemas only
│       ├── repositories/     Database queries only
│       ├── services/         Business rules (auth, products, orders, stock)
│       ├── controllers/      Request/response only
│       ├── routes/           URL -> controller mapping + guards
│       ├── middleware/       JWT auth, admin guard, error handler
│       └── utils/            AppError, asyncHandler, JWT token helper
├── python-rag/               Python chatbot service
│   ├── app/                  data_loader, retriever, answer, stock_client, main
│   └── data/                 products.json + policies.md (grounding data)
└── README.md
```

## SOLID Principles (how to explain this project)

- **S — Single Responsibility:** every file has one job. `ProductCard.jsx` only shows a
  card; `orderService.js` only has order rules; `productRepository.js` only talks to MongoDB.
- **O — Open/Closed:** add a new page, route or chatbot data source without rewriting old
  modules. Example: new products are added in data/seed, not by changing cart code.
- **L — Liskov Substitution:** services return the same shape whether data comes from the
  backend or the fallback catalog, so pages do not care which source answered.
- **I — Interface Segregation:** frontend services are small and separate
  (`authService`, `productService`, `orderService`, `chatService`) instead of one huge API file.
- **D — Dependency Inversion:** controllers depend on services, services depend on
  repositories, repositories depend on models. The Python `AnswerService` receives its
  retriever from outside, so it can be tested with fake data.

Dependency direction: `routes -> controllers -> services -> repositories -> models`.

## How an Order Works

1. Customer taps a product. A popup opens in front of the screen.
2. Customer selects size and colour. Tapping a colour instantly changes the photo.
   Perfume 100ml costs PKR 1,500 more than 50ml, and the price updates immediately.
3. Quantity cannot go above stock. Add to Cart saves the cart in the browser.
4. Checkout sends the order to the Express backend.
5. The backend checks prices itself, applies BUTT10/delivery rules, decreases stock in
   MongoDB, saves the order, and returns an order number.
6. Admin logs in and sees stats, sales graph, low-stock warnings, inventory and orders.
   Admin routes are protected by JWT + admin role in the backend.

## How the RAG Chatbot Works

**Honest explanation — was a model trained? No.** There is no ML model training
and no training file of questions in this chatbot. Nobody trained it on a dataset.
It is a RAG (Retrieval-Augmented Generation) style service built from simple parts:

1. **Grounding data (the "knowledge"):** `python-rag/data/products.json` (the 17
   products with price, stock, sizes, colours) and `python-rag/data/policies.md`
   (delivery, payment, returns, coupon). The chatbot can only answer from this data,
   so it does not invent prices or products.
2. **Hand-written synonym dictionary:** in `python-rag/app/retriever.py` there is a
   dictionary written by hand that maps Roman Urdu and English words to the same
   meaning — kaala/kala = black, safed = white, neela = blue, khushbu = perfume /
   fragrance, kapray = clothes, qeemat = price / cost, sasta = cheap,
   mehenga = expensive, aurat/ladies = women, mard/gents = men, rang = colour,
   wapsi = return, delivery/shipping, hai kya / available / in stock, chahiye /
   want / need. That is how it understands **both English and Roman Urdu**
   questions, while always answering in English.
3. **TF-IDF style matching:** the question words are matched against each product's
   name, category, description, colours and sizes with a TF-IDF style score
   (rare matching words count more). The best-matching products are retrieved first,
   then the answer is built from their real price/stock/sizes/colours.
4. **Policy answers:** delivery, returns, payment and coupon questions (in either
   language) are answered from the store policies.
5. **Optional live stock:** if `BACKEND_URL` is set, it checks live price/stock from
   the Express backend/MongoDB before answering. No paid API key is required; an
   optional Gemini/OpenAI key only polishes wording, it does not decide facts.
6. **Clear refusal:** if a product is not sold (for example a laptop), it clearly
   refuses instead of inventing an answer.

So if a teacher asks "how did you train the chatbot?", the correct answer is:
*"We did not train an ML model. We used RAG retrieval over our own products and
policies data, with a hand-written English + Roman Urdu synonym dictionary and
TF-IDF style matching. To teach it a new word, we add one line to the dictionary;
to add a product, we add it to the data — no retraining is needed."*

Test questions (English and Roman Urdu both work):

- `Kaala hoodie hai? Qeemat kya hai?` -> Black Hoodie, PKR 4,500, stock and sizes.
- `Do you have a black hoodie? What is the price?` -> same answer in English.
- `Khushbu chahiye, sasti wali` -> cheapest perfumes first, Musk Perfume PKR 3,900.
- `I want a cheap perfume` -> same cheapest perfumes first.
- `Delivery kitne din mein hogi?` -> 3-5 working days, free over PKR 5,000.
- `How many days for delivery?` -> same delivery answer.
- `Ladies ke kapray 5000 se kam` / `Women clothes under 5000` -> women items under PKR 5,000.
- `Wapsi ho sakti hai?` / `Can I return this?` -> 7-day exchange policy.
- `Laptop hai?` / `Do you sell laptops?` -> clear refusal: only clothing and perfumes are sold.

## Run Locally (Windows, VS Code)

Open the whole `butt-outfits` folder in VS Code. Use three terminals.

> Windows PowerShell blocks `npm.ps1` on many computers. Use `npm.cmd` exactly as below.

### 1) Backend (Terminal 1)

```powershell
cd backend
copy .env.example .env
npm.cmd install
npm.cmd run seed
npm.cmd run dev
```

Edit `backend/.env` first: put your MongoDB Atlas `MONGO_URI` and a long `JWT_SECRET`.
Backend runs at `http://localhost:5000`. Check `http://localhost:5000/health`.

### 2) Frontend (Terminal 2)

```powershell
cd frontend
copy .env.example .env
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:5173`.

### 3) Python RAG Chatbot (Terminal 3)

```powershell
cd python-rag
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

Check `http://localhost:8001/health`.

Without the backend/database, the frontend still shows the approved 17-product catalog,
cart, wishlist and checkout demo flow. Real orders, login and admin data need MongoDB.

## Environment Variables

Backend (`backend/.env`): `PORT`, `MONGO_URI`, `JWT_SECRET`, `ADMIN_EMAIL`,
`ADMIN_PASSWORD`, `CORS_ORIGIN`.

Frontend (`frontend/.env`): `VITE_API_URL` (backend URL), `VITE_RAG_URL` (chatbot URL).

Python RAG: `BACKEND_URL` (optional, for live stock), optional `GEMINI_API_KEY` or
`OPENAI_API_KEY` (only to polish answers; not required).

## Admin Login — Change the Password

Seed creates the admin user from `ADMIN_EMAIL` / `ADMIN_PASSWORD`.
Default for first local run: `admin@buttoutfits.pk` / `admin123`.

**Warning: change this password before going live.** Set a strong `ADMIN_PASSWORD`
in `backend/.env` / Render environment variables, then run the seed on a fresh database
or update the admin user in MongoDB. Never share the real admin password publicly.

## Deploy

Logins must be done by the project owner personally.

1. **MongoDB Atlas:** create a free cluster, create a database user, allow network access,
   copy the `mongodb+srv://...` connection string.
2. **GitHub:** push this project to a GitHub repository (do not commit `.env` files).
3. **Render — Backend:** New Web Service from the repo, root directory `backend`,
   build `npm install`, start `npm start`. Set `MONGO_URI`, `JWT_SECRET`,
   `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `CORS_ORIGIN` (your Vercel frontend URL).
   Run seed once against Atlas (locally with the Atlas URI in `backend/.env`, or Render shell).
4. **Render — Python RAG:** second Web Service, root directory `python-rag`,
   build `pip install -r requirements.txt`, start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
   Set `BACKEND_URL` to the Render backend URL.
5. **Vercel — Frontend:** import the repo, root directory `frontend`, framework Vite.
   Set `VITE_API_URL` to the Render backend URL and `VITE_RAG_URL` to the Render RAG URL.
   Redeploy after setting environment variables.

## API Summary

- `GET /health` — backend health.
- `POST /api/auth/register`, `POST /api/auth/login` — customer/admin auth (JWT).
- `GET /api/products`, `GET /api/products/:id` — public product list/detail.
- `POST/PUT/DELETE /api/products` — admin only.
- `POST /api/orders` — place COD order (guest or logged-in), stock decreases.
- `GET /api/orders/mine` — logged-in customer's orders.
- `GET /api/orders`, `PUT /api/orders/:id/status` — admin only.
- Python: `GET /health`, `POST /chat` with `{ "message": "..." }`.

## Notes and Honest Limits

- Product ratings/reviews and the admin 7-day sales graph start as sample/demo data;
  replace them with real data after launch.
- Contact page has no phone/WhatsApp number yet; add the real number before launch.
- Privacy Policy and Terms pages should be added before taking real public orders.
