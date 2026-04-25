import sqlite3
import os
from flask import Flask, g

DATABASE = os.path.join(os.path.dirname(__file__), '..', 'tasks.db')


def get_db():
    from flask import current_app
    db_path = current_app.config.get("DATABASE", DATABASE)
    if 'db' not in g:
        g.db = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db(app):
    with app.app_context():
        db = get_db()
        db.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                done INTEGER DEFAULT 0,
                created_at TEXT DEFAULT (datetime('now'))
            )
        """)
        db.commit()


def create_app(config=None):
    app = Flask(__name__)
    app.config["DATABASE"] = DATABASE
    app.config["SECRET_KEY"] = "dev-secret-key"
    app.config["TESTING"] = False

    if config:
        app.config.update(config)

    app.teardown_appcontext(close_db)

    from app.routes import main
    app.register_blueprint(main)

    init_db(app)

    return app
