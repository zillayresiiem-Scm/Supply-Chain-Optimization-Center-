from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, inventory, procurement, sales, logistics, production, planning, finance

app = FastAPI(
    title="Supply Chain Optimization Center",
    description="Complete supply chain management system with AI-powered planning",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(inventory.router)
app.include_router(procurement.router)
app.include_router(sales.router)
app.include_router(logistics.router)
app.include_router(production.router)
app.include_router(planning.router)
app.include_router(finance.router)


@app.get("/")
def root():
    return {"message": "Supply Chain Optimization Center API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
