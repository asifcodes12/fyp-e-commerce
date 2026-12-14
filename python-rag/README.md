# Butt Outfits Python RAG Chatbot

FastAPI service. No paid API key required.

**No ML model was trained.** There is no training dataset and no training file of
questions. This is RAG retrieval over the store's own data:

- `data/products.json` — 17 products (price, stock, sizes, colours)
- `data/policies.md` — delivery, payment, returns, coupon
- `app/retriever.py` — hand-written English + Roman Urdu synonym dictionary
  (kaala = black, khushbu = perfume/fragrance, qeemat = price, sasta = cheap,
  aurat/ladies = women, mard/gents = men, wapsi = return, ...) plus TF-IDF style
  matching of question words against product text
- `app/answer.py` — builds the English answer from retrieved data only, and
  clearly refuses products the store does not sell (e.g. laptops)

It understands both English and Roman Urdu questions and always answers in
English. To teach it a new word, add one line to the synonym dictionary; to add
a product, add it to the data. No retraining is needed.

Run:

```powershell
cd python-rag
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

Optional environment variables: `BACKEND_URL` for live stock from Express/MongoDB,
`GEMINI_API_KEY` / `OPENAI_API_KEY` only to polish answer wording.

Test: POST `http://localhost:8001/chat` with `{"message":"Kaala hoodie hai? Qeemat kya hai?"}`
or `{"message":"Do you have a black hoodie? What is the price?"}`
