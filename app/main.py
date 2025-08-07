from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import cart, order, admin, user, auth

app = FastAPI(
    title="E-commerce Cart API",
    description="A FastAPI application for managing e-commerce cart and orders",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace "*" with your frontend domain for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1", tags=["authentication"])
app.include_router(cart.router, prefix="/api/v1", tags=["cart"])
app.include_router(order.router, prefix="/api/v1", tags=["order"])
app.include_router(admin.router, prefix="/api/v1", tags=["admin"])
app.include_router(user.router, prefix="/api/v1", tags=["users"])

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Welcome to E-commerce Cart API"} 