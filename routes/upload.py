"""Upload and analysis routes."""

from flask import Blueprint, jsonify, render_template

from services.classifier import progress

bp = Blueprint("upload", __name__)


@bp.get("/upload")
def index():
    return render_template("upload.html")


@bp.post("/upload")
def upload_csv():
    # TODO owner: Member 3. Call the importer on the submitted CSV.
    return jsonify(error="CSV upload is being connected."), 503


@bp.post("/api/analyze")
def analyze():
    # TODO owner: Member 3. Call the classifier and map provider errors.
    return jsonify(error="Live classification is being connected."), 503


@bp.get("/api/progress")
def analysis_progress():
    return jsonify(progress())
