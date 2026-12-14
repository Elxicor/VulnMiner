"""Aplicación mínima ajena a SecureShop para demostrar el empaquetado."""
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}
