from sanic import Blueprint
from sanic.response import json
from sqlalchemy import select
from ..db import get_session
from ..models import User
from .utils import verify_password, make_access_token
from ..utils import ok, fail

auth_bp = Blueprint("auth", url_prefix="/")

@auth_bp.post("/login")
async def login(request):
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return fail("Missing email or password", 400)
    async with await get_session() as db:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalars().first()
        if not user or not verify_password(password, user.password_hash):
            return fail("Invalid credentials", 401)
        token = make_access_token(user)
        return ok({"token": token})