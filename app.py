"""QuickBite application factory and command-line entry points."""

import os
import secrets
from pathlib import Path

import click
from dotenv import load_dotenv
from flask import Flask

import config
from db import close_db, init_db
from routes import dashboard, explorer, summary, themes, upload


def create_app(test_config=None):
    load_dotenv(Path(__file__).with_name(".env"))
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=config.DB_PATH,
        SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
    )
    if test_config is not None:
        app.config.update(test_config)

    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()

    for module in (dashboard, explorer, summary, themes, upload):
        app.register_blueprint(module.bp)

    @app.cli.command("import-feedback")
    @click.argument("path", type=click.Path(exists=True, dir_okay=False, path_type=Path))
    def import_feedback(path):
        """Import feedback from the supplied CSV."""
        from services.importer import import_csv

        try:
            with path.open("r", encoding="utf-8-sig", newline="") as stream:
                result = import_csv(stream)
        except (OSError, ValueError, NotImplementedError) as error:
            raise click.ClickException(str(error)) from error
        for name in ("total", "blank", "valid", "unique_texts", "inserted", "updated"):
            click.echo(f"{name}: {result[name]}")
        for error in result["errors"]:
            click.echo(str(error), err=True)

    return app
