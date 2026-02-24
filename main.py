from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from models import User
from db import engine, Base, get_db
from schemas import UserCreate
from sqlalchemy import text

app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(user_details: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_details.email).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    new_user = User(
        name=user_details.name,
        email=user_details.email
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.get("/users/search")
def search_users(name: str, db: Session = Depends(get_db)):
    users = db.query(User).filter(User.name.ilike(f"%{name}%")).all()
    return users

@app.get("/users/search-unsafe")
def search_users_unsafe(name: str, db: Session = Depends(get_db)):
    query = f"SELECT * FROM users WHERE name LIKE '%{name}%'"
    result = db.execute(text(query)).fetchall()
    return result