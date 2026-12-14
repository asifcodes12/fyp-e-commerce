"""Purana entry point (backward compatible): asal app app/main.py mein hai.
Dono tareeqay chalte hain:
  uvicorn app.main:app --reload --port 8001   (naya, modules wala)
  uvicorn main:app --reload --port 8001       (purana)"""
from app.main import app  # noqa: F401
