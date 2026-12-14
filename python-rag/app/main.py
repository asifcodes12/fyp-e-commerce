"""FastAPI app: sirf /health aur /chat endpoints. Asli kaam modules karte hain:
data_loader (data), retriever (dhoondna), answer (jawab), llm_polisher (optional polish).
Run:  uvicorn app.main:app --reload --port 8001   (python-rag folder ke andar se)
Test: POST http://localhost:8001/chat  {"message": "Kaala hoodie hai? Price kya hai?"}"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .answer import AnswerService
from .data_loader import load_policies, load_products
from .llm_polisher import llm_polish
from .retriever import ProductRetriever

PRODUCTS = load_products()
POLICIES = load_policies()  # policies ka data (jawab answer.py mein grounded hain)
answer_service = AnswerService(PRODUCTS, ProductRetriever(PRODUCTS))

app = FastAPI(title="Butt Outfits RAG Chatbot")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class ChatRequest(BaseModel):
    message: str

@app.get("/health")
def health():
    return {"status": "ok", "service": "butt-outfits-rag", "products": len(PRODUCTS)}

@app.post("/chat")
def chat(req: ChatRequest):
    return {"answer": llm_polish(req.message, answer_service.answer(req.message))}
