from sanic import Sanic, json
from sanic.exceptions import SanicException
from .db import init_db
from .auth.routes import auth_bp
from .users.routes import users_bp
from .admin.routes import admin_bp
from .webhook.routes import webhook_bp

app = Sanic("BankAPI")

# Подключение Blueprints
app.blueprint(auth_bp)
app.blueprint(users_bp)
app.blueprint(admin_bp)
app.blueprint(webhook_bp)

@app.listener("before_server_start")
async def setup_db(app, loop):
    await init_db()

@app.exception(SanicException)
async def handle_exceptions(request, exception):
    return json(
        {"status": "error", "message": str(exception)},
        status=getattr(exception, "status_code", 500),
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)