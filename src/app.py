from flask import Flask

from . import config as CONFIG
from .database import db
from .routes import users

app = Flask(__name__)

app.config["DATABASE"] = CONFIG.DATABASE
db.init_app(app)

app.register_blueprint(users.routes)
