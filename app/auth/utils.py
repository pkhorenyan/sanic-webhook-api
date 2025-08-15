import hashlib
import datetime as dt
import jwt
import functools
from passlib.hash import bcrypt
from sanic.exceptions import Unauthorized, Forbidden
from ..config import JWT_SECRET, JWT_ALG, ACCESS_TOKEN_TTL_MIN, WEBHOOK_SECRET_KEY

def hash_password(password: str) -> str:
    return bcrypt.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.verify(password, password_hash)

def make_access_token(user) -> str:
    now = dt.datetime.now(dt.timezone.utc)
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role,
        "iat": int(now.timestamp()),
        "exp": int((now + dt.timedelta(minutes=ACCESS_TOKEN_TTL_MIN)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)

def auth_required(fn):
    @functools.wraps(fn)
    async def wrapper(request, *args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            raise Unauthorized("Missing Bearer token")
        token = auth_header.split(" ", 1)[1]
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
        except jwt.ExpiredSignatureError:
            raise Unauthorized("Token expired")
        except Exception:
            raise Unauthorized("Invalid token")
        request.ctx.user = payload
        return await fn(request, *args, **kwargs)
    return wrapper

def admin_only(fn):
    @auth_required
    @functools.wraps(fn)
    async def wrapper(request, *args, **kwargs):
        if request.ctx.user.get("role") != "admin":
            raise Forbidden("Admin only")
        return await fn(request, *args, **kwargs)
    return wrapper

def calc_signature(payload: dict) -> str:
    keys = sorted([k for k in payload.keys() if k != "signature"])
    concat_str = "".join(str(payload[k]) for k in keys) + WEBHOOK_SECRET_KEY
    return hashlib.sha256(concat_str.encode()).hexdigest()