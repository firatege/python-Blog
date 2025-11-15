from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import api_router
from app.middleware import register_logger

app = FastAPI(
    title="Blog API",
    version="1.0.0",
    description="Blog application with FastAPI"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoints (static routes önce)
@app.get("/")
async def root():
    return {"message": "Blog API is running"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)

# ✅ API router'ı /v1 prefix ile ekle
app.include_router(api_router, prefix="/v1")

# Middleware
register_logger(app)
