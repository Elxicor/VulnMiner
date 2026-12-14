import uvicorn
from fastapi import FastAPI
from app.routers import orders

app = FastAPI(title="order-service")
app.include_router(orders.router)

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
