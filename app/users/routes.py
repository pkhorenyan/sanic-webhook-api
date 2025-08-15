from sanic import Blueprint
from sanic.response import json
from sqlalchemy import select
from ..db import get_session
from ..models import User, Account, Payment
from ..auth.utils import auth_required
from ..utils import ok
from sanic.exceptions import NotFound

users_bp = Blueprint("users", url_prefix="/")

@users_bp.get("/me")
@auth_required
async def get_me(request):
    async with await get_session() as db:
        user = await db.get(User, int(request.ctx.user["sub"]))
        if not user:
            raise NotFound("User not found")
        return ok({"id": user.id, "email": user.email, "full_name": user.full_name})

@users_bp.get("/me/accounts")
@auth_required
async def get_my_accounts(request):
    async with await get_session() as db:
        rows = await db.execute(select(Account).where(Account.user_id == int(request.ctx.user["sub"])))
        accounts = rows.scalars().all()
        return ok([{"id": a.id, "balance": a.balance} for a in accounts])

@users_bp.get("/me/payments")
@auth_required
async def get_my_payments(request):
    async with await get_session() as db:
        rows = await db.execute(
            select(Payment).join(Account).where(Account.user_id == int(request.ctx.user["sub"]))
        )
        payments = rows.scalars().all()
        return ok([{"id": p.id, "amount": p.amount, "external_id": p.external_id} for p in payments])