"""Data loader: sirf products aur policies file se parhna.
Retrieval ya jawab banana is ka kaam nahi hai."""
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

def load_products(path=None):
    return json.loads(Path(path or DATA_DIR / "products.json").read_text(encoding="utf-8"))

def load_policies(path=None):
    return Path(path or DATA_DIR / "policies.md").read_text(encoding="utf-8")
