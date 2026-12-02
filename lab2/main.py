from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr

app = FastAPI(
    title="Users CRUD API",
    description="Лабораторная работа №2: REST API для сущности User",
    version="1.0.0",
)


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    role: str = "user"


class UserUpdate(BaseModel):
    name: str
    email: EmailStr
    role: str


class User(UserCreate):
    id: int


users_db: dict[int, User] = {}
next_id: int = 1


@app.get("/users", response_model=list[User], status_code=status.HTTP_200_OK)
def get_users() -> list[User]:
    return list(users_db.values())


@app.get("/users/{user_id}", response_model=User, status_code=status.HTTP_200_OK)
def get_user(user_id: int) -> User:
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id={user_id} not found",
        )
    return users_db[user_id]


@app.post("/users", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate) -> User:
    global next_id
    user = User(id=next_id, **payload.model_dump())
    users_db[next_id] = user
    next_id += 1
    return user


@app.put("/users/{user_id}", response_model=User, status_code=status.HTTP_200_OK)
def update_user(user_id: int, payload: UserUpdate) -> User:
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id={user_id} not found",
        )
    updated = User(id=user_id, **payload.model_dump())
    users_db[user_id] = updated
    return updated


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int) -> None:
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id={user_id} not found",
        )
    del users_db[user_id]