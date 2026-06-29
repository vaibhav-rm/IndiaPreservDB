from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.routes import preservatives, products, scoring, chat
from backend.app.db import init_db

app = FastAPI(
    title="ScanSafe API",
    description="Backend API for ScanSafe (IndiaPreserv-DB) toxicological transparency platform",
    version="1.0.0"
)

# Set up CORS middleware so that web clients can query the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For dev simplicity; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database tables on start
@app.on_event("startup")
def startup_event():
    init_db()

# Mount routers
app.include_router(preservatives.router, prefix="/api", tags=["Preservatives"])
app.include_router(products.router, prefix="/api", tags=["Products"])
app.include_router(scoring.router, prefix="/api", tags=["Scoring"])
app.include_router(chat.router, prefix="/api", tags=["Chat"])

@app.get("/")
def read_root():
    return {
        "status": "healthy",
        "service": "ScanSafe API",
        "version": "1.0.0"
    }
