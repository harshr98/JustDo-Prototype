"""Small SQLite helpers for the JustDo prototype."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import click
from flask import current_app, g


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        database = Path(current_app.config["DATABASE"])
        database.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(database)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error: BaseException | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = get_db()
    with current_app.open_resource("schema.sql") as schema_file:
        db.executescript(schema_file.read().decode("utf-8"))
    db.commit()


def query(sql: str, args: tuple = (), one: bool = False):
    cursor = get_db().execute(sql, args)
    rows = cursor.fetchall()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql: str, args: tuple = ()):
    db = get_db()
    cursor = db.execute(sql, args)
    db.commit()
    return cursor


@click.command("init-db")
def init_db_command() -> None:
    """Create the database tables without adding demo content."""
    init_db()
    click.echo("Initialised the JustDo database.")


def init_app(app) -> None:
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
