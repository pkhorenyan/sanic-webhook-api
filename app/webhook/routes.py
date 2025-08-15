from sanic import Blueprint
from sanic.response import json
from sqlalchemy import select, text
from ..db import get_session
from ..models import User, Account, Payment
from ..auth.utils import calc_signature
from ..utils import ok, fail
from sanic.exceptions import NotFound, Forbidden, InvalidUsage

webhook_bp = Blueprint("webhook", url_prefix="/webhook")

@webhook_bp.post("/payment")
async def process_payment_webhook(request):
    data = request.json or {}
    required_fields = ["transaction_id", "account_id", "user_id", "amount", "signature"]
    if not all(k in data for k in required_fields):
        raise InvalidUsage("Missing required fields")

    expected_sig = calc_signature(data)
    if data["signature"] != expected_sig:
        raise Forbidden("Invalid signature")

    async with await get_session() as db:
        async with db.begin():
            existing = await db.execute(select(Payment).where(Payment.external_id == data["transaction_id"]))
            if existing.scalar_one_or_none():
                return fail("Transaction already processed", 409)

            user = await db.get(User, data["user_id"])
            if not user:
                raise NotFound("User not found")

            account = await db.get(Account, data["account_id"])
            if not account:
                account = Account(id=data["account_id"], user_id=user.id, balance=0)
                db.add(account)
                await db.flush()

            payment = Payment(
                account_id=account.id,
                external_id=data["transaction_id"],
                amount=data["amount"]
            )
            db.add(payment)

            await db.execute(
                text("UPDATE accounts SET balance = balance + :amt WHERE id = :aid"),
                {"amt": data["amount"], "aid": account.id}
            )

        await db.commit()
        await db.refresh(payment)
        return ok({"id": payment.id, "amount": payment.amount, "external_id": payment.external_id}, 201)