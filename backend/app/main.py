from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import auth, dashboard, inventory, products, stores

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartFresh Legacy API",
    version="1.0.0",
    description="Legacy inventory management API for SmartFresh Foods (fictional enterprise). "
    "All data is synthetic.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(stores.router)
app.include_router(inventory.router)
app.include_router(dashboard.router)


@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok", "application": "SmartFresh Legacy", "version": "1.0.0"}