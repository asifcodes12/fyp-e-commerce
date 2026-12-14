"""LLM polisher (optional): API key ho to LLM sirf jawab khoobsurat banayega.
Asli maloomat hamesha retrieved data se aati hai; key na ho to template jawab waisa hi jata hai.
Naya LLM lagana ho to sirf ye file badlegi, baaki system nahi (Open/Closed)."""
import json
import os
import urllib.request

def llm_polish(message: str, grounded_answer: str) -> str:
    gemini = os.getenv("GEMINI_API_KEY")
    openai = os.getenv("OPENAI_API_KEY")
    if not gemini and not openai:
        return grounded_answer
    prompt = ("Customer question: " + message + "\n\n"
              "Answer in English using only this information. Do not invent any new price or product:\n" + grounded_answer)
    try:
        if gemini:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini}"
            body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode())
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        body = json.dumps({"model": "gpt-4o-mini", "messages": [{"role": "user", "content": prompt}]}).encode()
        req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=body,
                                     headers={"Content-Type": "application/json",
                                              "Authorization": f"Bearer {openai}"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
        return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return grounded_answer
