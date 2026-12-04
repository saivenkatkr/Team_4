"""Comment Explorer routes."""

from flask import Blueprint, render_template

bp = Blueprint("explorer", __name__)


@bp.get("/comments")
def index():
    # TODO owner: Member 2. Connect the filter form and paginated feedback query.
    return render_template("explorer.html")
