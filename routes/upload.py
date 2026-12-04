"""CSV upload and comment-analysis routes."""

import csv
import sqlite3

from flask import (
    Blueprint,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from services.classifier import progress, run_next_batch
from services.importer import import_csv

bp = Blueprint("upload", __name__)


@bp.get("/upload")
def index():
    return render_template(
        "upload.html",
        import_stats=session.get("import_stats"),
        analysis_progress=progress(),
    )


@bp.post("/upload")
def upload_csv():
    uploaded_file = request.files.get("file")
    if uploaded_file is None or not uploaded_file.filename:
        flash("Choose a CSV file to upload.", "error")
        return redirect(url_for("upload.index"))

    if not uploaded_file.filename.lower().endswith(".csv"):
        flash("Only CSV files are accepted.", "error")
        return redirect(url_for("upload.index"))

    try:
        stats = import_csv(uploaded_file)
    except (ValueError, UnicodeError, csv.Error) as error:
        flash(str(error), "error")
        return redirect(url_for("upload.index"))
    except sqlite3.Error:
        current_app.logger.exception("Database error while importing feedback CSV")
        flash("The CSV could not be imported because of a database error.", "error")
        return redirect(url_for("upload.index"))

    session["import_stats"] = {
        key: stats[key]
        for key in ("total", "blank", "valid", "unique_texts", "inserted", "updated")
    }
    flash(
        f"Imported {stats['valid']} valid comments "
        f"({stats['total']} total, {stats['blank']} blank, "
        f"{stats['unique_texts']} unique texts).",
        "success",
    )
    if stats["errors"]:
        flash(f"{len(stats['errors'])} invalid row(s) were skipped.", "warning")
    return redirect(url_for("upload.index"))


@bp.post("/api/analyze")
def analyze():
    from services.llm import LLMError

    try:
        result = run_next_batch()
    except LLMError as error:
        status = {
            "no_key": 503,
            "timeout": 503,
            "rate_limit": 429,
            "bad_output": 502,
            "provider": 502,
        }.get(error.kind, 502)
        return jsonify(error=error.user_message), status
    except sqlite3.Error:
        current_app.logger.exception("Database error during comment analysis")
        return jsonify(error="The analysis database is unavailable. Please retry."), 503

    if result["pending_unique"] == 0 and result["processed_unique"] == 0:
        result["message"] = (
            "All comments already analysed – 0 AI calls (served from cache)"
        )
    elif result["processed_unique"] == 0 and result["has_more"]:
        result["message"] = (
            "The response contained no valid classifications. You can resume to retry."
        )
    return jsonify(result)


@bp.get("/api/progress")
def analysis_progress():
    return jsonify(progress())
