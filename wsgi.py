import os

from app import app

app.config["DEBUG"] = False

if os.environ.get("RENDER") == "true":
    app.config["SESSION_COOKIE_SECURE"] = True

application = app