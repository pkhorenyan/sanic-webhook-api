from sanic import Blueprint
from sanic.response import json
from sqlalchemy import select
from ..db import get_session
from ..models import User
from ..auth.utils import admin_only, hash_password
from ..utils import ok
from sanic.exceptions import NotFound

admin_bp = Blueprint("admin", url_prefix="/admin")

@admin_bp.get("/users")
@admin_only
async def list_users(request):
    async with await get_session() as db:
        rows = await db.execute(select(User))
        users = rows.scalars().all()
        return ok([{"id": u.id, "email": u.email, "full_name": u.full_name} for u in users])

@admin_bp.post("/users")
@admin_only
async def create_user(request):
    data = request.json
    async with await get_session() as db:
        user = User(
            email=data["email"],
            full_name=data.get("full_name", ""),
            password_hash=hash_password(data["password"]),
            role="user"
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return ok({"id": user.id, "email": user.email}, 201)

@admin_bp.patch("/users/<user_id:int>")
@admin_only
async def update_user(request, user_id: int):
    data = request.json
    async with await get_session() as db:
        user = await db.get(User, user_id)
        if not user:
            raise NotFound("User not found")
        if "email" in data:
            user.email = data["email"]
        if "full_name" in data:
            user.full_name = data["full_name"]
        if "password" in data:
            user.password_hash = hash_password(data["password"])
        await db.commit()
        return ok({"id": user.id, "email": user.email})

@admin_bp.delete("/users/<user_id:int>")
@admin_only
async def delete_user(request, user_id: int):
    async with await get_session() as db:
        user = await db.get(User, user_id)
        if not user:
            raise NotFound("User not found")
        await db.delete(user)
        await db.commit()
        return ok({"deleted": user_id})