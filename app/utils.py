from sanic.response import json

def ok(data, status=200):
    return json({"status": "ok", "data": data}, status=status)

def fail(message, status=400):
    return json({"status": "error", "message": message}, status=status)