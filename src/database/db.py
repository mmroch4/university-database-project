import logging
import re
import sqlite3

import click
from flask import current_app, g

from .. import config as CONFIG


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        # rows behave like dicts instead of tuples
        g.db.row_factory = sqlite3.Row
        # enable foreign key validation
        g.db.execute("PRAGMA foreign_keys = ON")
        # guarda o ultimo SQL executado, ja com os paramentros "?" trocados pelos valores
        # usamos ao mostrar o "SQL usado nesta consulta"
        g.db.set_trace_callback(_remember_sql)

    return g.db


def _remember_sql(statement):
    g.last_sql = statement
    # tal como no db.py do modelo: mostra cada SQL executado no terminal
    logging.info("SQL: {}".format(re.sub(r"\s+", " ", statement).strip()))


def execute(sql, args=None):
    # mesma assinatura do db.execute(sql, args) do modelo
    return get_db().execute(sql, args) if args is not None else get_db().execute(sql)


def last_sql():
    return g.get("last_sql")


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@click.command("init-db")
def init_db_command():
    with current_app.open_resource(CONFIG.SCHEMA_FILE) as f:
        get_db().executescript(f.read().decode())

    click.echo("✅ Database initialized.")


@click.command("seed-db")
def seed_db_command():
    with current_app.open_resource(CONFIG.SEED_FILE) as f:
        get_db().executescript(f.read().decode())

    click.echo("✅ Database seeded.")


def init_app(app):
    app.teardown_appcontext(close_db)

    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_db_command)
