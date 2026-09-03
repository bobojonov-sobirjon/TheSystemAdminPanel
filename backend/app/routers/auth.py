from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ..database import get_db, one
from ..security import create_token, current_user, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginBody(BaseModel):
    email: str
    password: str


class PasswordBody(BaseModel):
    current_password: str
    new_password: str


@router.post("/login")
def login(body: LoginBody):
    with get_db() as conn:
        user = one(
            conn,
            "SELECT id, email, password_hash, full_name, role FROM users WHERE email = ?",
            (body.email.strip().lower(),),
        )
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Email or password is incorrect")
    token = create_token(user)
    return {
        "token": token,
        "user": {"id": user["id"], "email": user["email"], "full_name": user["full_name"], "role": user["role"]},
    }


@router.get("/me")
def me(user: dict = Depends(current_user)):
    return user


@router.post("/password")
def change_password(body: PasswordBody, user: dict = Depends(current_user)):
    if len(body.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    with get_db() as conn:
        row = one(conn, "SELECT password_hash FROM users WHERE id = ?", (user["id"],))
        if not row or not verify_password(body.current_password, row["password_hash"]):
            raise HTTPException(status_code=400, detail="Current password is incorrect")
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?",
            (hash_password(body.new_password), user["id"]),
        )
    return {"ok": True}
