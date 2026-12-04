"""Insights Dashboard routes owned by Arpit."""

from flask import Blueprint, jsonify, render_template, request

from config import SENTIMENTS, THEMES
from services.stats import dashboard_filter_options, dashboard_filters, dashboard_stats, overview_counts

bp = Blueprint("dashboard", __name__)


@bp.get("/")
def index():
    filters = dashboard_filters(request.args)
    options = dashboard_filter_options()
    return render_template(
        "dashboard.html",
        filters=filters,
        filter_options=options,
        cities=[value for value, _ in options["city"]],
        channels=[value for value, _ in options["channel"]],
        months=[value for value, _ in options["month"]],
        ratings=range(1, 6),
        sentiments=SENTIMENTS,
        themes=THEMES,
        dashboard_data=_snapshot(filters),
    )


@bp.get("/api/stats")
def stats():
    return jsonify(_snapshot(dashboard_filters(request.args)))


def _snapshot(filters):
    return {**dashboard_stats(filters), "counts": overview_counts(filters)}
