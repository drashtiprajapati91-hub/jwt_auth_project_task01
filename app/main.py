from fastapi import FastAPI
from app.db.database import Base, engine
from app.auth.routes import router as auth_router
from app.users.routes import router as user_router

# Create tables (safe to call on startup)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="JWT Auth API")

# Include routers
app.include_router(auth_router)
app.include_router(user_router)

@app.get("/")
def root():
    return {"message": "JWT Auth API is running!"}
