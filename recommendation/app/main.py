from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.recommend import router as recommend_router
from app.api.search import router as search_router
from app.scheduler import start_scheduler
from app.api.hot_search import router as hot_search_router
from app.middleware.trace_middleware import TraceIDMiddleware
from app.logger import get_logger

logger = get_logger("main")

app = FastAPI(
    title="Recommendation & Search API",
    description="API for recommending similar products and searching products based on text.",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Cho phép tất cả domain (hoặc fix domain cụ thể)
    allow_credentials=True,
    allow_methods=["*"],          # POST, GET, OPTIONS, PUT, DELETE...
    allow_headers=["*"],
)

app.add_middleware(TraceIDMiddleware)

# Các routers
app.include_router(search_router, prefix="/search", tags=["Search"])
app.include_router(recommend_router, prefix="/recommend", tags=["Recommend"])
app.include_router(hot_search_router, prefix="/hot-search", tags=["HotSearch"])

# Start scheduler background
start_scheduler(run_every_hours=24)

@app.get("/")
async def root():
    logger.info("Accessed root endpoint")
    return {"message": "Welcome to the Recommendation and Search API"}
