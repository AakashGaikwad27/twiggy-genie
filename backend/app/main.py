from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings

from app.api.auth import router as auth_router
from app.api.evaluation import router as evaluation_router
from app.api.restaurants import router as restaurant_router
from app.api.cart import router as cart_router
from app.api.orders import router as order_router
from app.api.chat import router as chat_router

from app.mcp.transport import mcp_app, lifespan


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered food ordering platform using MCP.",
    lifespan=lifespan
)


# ==========================================
# CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# ==========================================
# REST API ROUTERS
# ==========================================

app.include_router(auth_router)
app.include_router(evaluation_router)
app.include_router(restaurant_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(chat_router)


# ==========================================
# ROOT ENDPOINT
# ==========================================

@app.get("/")
def root():

    return {
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "message": "Welcome to Twiggy Genie"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "service": "twiggy-commerce-api",
        "version": settings.APP_VERSION
    }


# ==========================================
# MCP SERVER
# ==========================================

# Mount MCP after all existing REST API routes.
app.mount("/", mcp_app)