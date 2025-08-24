from fastapi import FastAPI
from .handlers import router as webhook_router

app = FastAPI(title="Monday Automation API", version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(webhook_router)
