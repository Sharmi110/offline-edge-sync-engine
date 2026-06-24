from fastapi import APIRouter
from database import SessionLocal
from models.user import User
from schemas.user import UserCreate

router = APIRouter()

@router.post("/users")
def create_user(user: UserCreate):

    db = SessionLocal()

    new_user = User(
        name=user.name,
        email=user.email
    )

    db.add(new_user)
    db.commit()

    return {"message": "User created successfully"}

@router.get("/users")
def get_users():

    db = SessionLocal()

    users = db.query(User).all()

    return users