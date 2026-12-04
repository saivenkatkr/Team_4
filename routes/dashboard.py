"""Insights Dashboard routes owned by Arpit."""

from flask import Blueprint, jsonify, render_template, request

from services.filters import parse_filters
from services.stats import dashboard_stats, overview_counts

bp = Blueprint("dashboard", __name__)


@bp.get("/")
def index():
    return render_template("dashboard.html", counts=overview_counts())


@bp.get("/api/stats")
def stats():
    return jsonify(dashboard_stats(parse_filters(request.args)))
