"""Executive Summary routes."""

from flask import Blueprint, jsonify, render_template

bp = Blueprint("summary", __name__)


@bp.get("/summary")
def index():
    return render_template("summary.html")


@bp.post("/summary/generate")
def generate():
    # TODO owner: Member 5. Generate or reuse the cached report.
    return jsonify(error="Summary generation is being connected."), 503


@bp.get("/summary/download")
def download():
    return jsonify(error="Generate an executive summary first."), 503
