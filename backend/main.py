from fastapi import FastAPI
from database import engine
from models.user import Base
from routes.users import router as user_router

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(user_router)

@app.get("/")
def home():
    return {
        "message": "Offline Edge Sync Engine Running",
        "database": "Connected"
    }