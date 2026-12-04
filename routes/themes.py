"""Themes and optional Ask routes."""

from flask import Blueprint, abort, jsonify, render_template

from config import THEMES

bp = Blueprint("themes", __name__)


@bp.get("/themes")
def index():
    # TODO owner: Member 4. Pass theme counts and the active filters.
    return render_template("themes.html")


@bp.get("/themes/<theme>")
def detail(theme):
    if theme not in THEMES:
        abort(404)
    return render_template("theme_detail.html", theme_label=THEMES[theme])


@bp.post("/api/ask")
def ask():
    return jsonify(error="Ask QuickBite is being connected."), 503
