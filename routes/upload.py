<<<<<<< HEAD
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
=======
from flask import Blueprint, current_app, flash, jsonify, render_template, request, session
>>>>>>> rishabh/analysis

from services.classifier import progress, run_next_batch
from services.importer import import_csv

<<<<<<< HEAD
bp = Blueprint("upload", __name__)


@bp.get("/upload")
def index():
    return render_template(
        "upload.html",
        import_stats=session.get("import_stats"),
=======

bp = Blueprint("upload", __name__)


@bp.route("/upload", methods=["GET"])
def upload_page():
    stats = session.get("import_stats")
    return render_template(
        "upload.html",
        import_stats=stats,
>>>>>>> rishabh/analysis
        analysis_progress=progress(),
    )


<<<<<<< HEAD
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
=======
@bp.route("/upload", methods=["POST"])
def upload_csv():
    file = request.files.get("file")
    if file is None or not file.filename:
        flash("Choose a CSV file.", "error")
        return render_template(
            "upload.html",
            import_stats=session.get("import_stats"),
            analysis_progress=progress(),
        )

    if not file.filename.lower().endswith(".csv"):
        flash("Only CSV files are accepted.", "error")
        return render_template(
            "upload.html",
            import_stats=session.get("import_stats"),
            analysis_progress=progress(),
        )

    try:
        stats = import_csv(file)
    except ValueError as exc:
        flash(str(exc), "error")
        return render_template(
            "upload.html",
            import_stats=session.get("import_stats"),
            analysis_progress=progress(),
        )
    except Exception:
        current_app.logger.exception("CSV import failed")
        flash("The CSV could not be imported.", "error")
        return render_template(
            "upload.html",
            import_stats=session.get("import_stats"),
            analysis_progress=progress(),
        )

    session["import_stats"] = stats
>>>>>>> rishabh/analysis
    flash(
        f"Imported {stats['valid']} valid comments "
        f"({stats['total']} total, {stats['blank']} blank, "
        f"{stats['unique_texts']} unique texts).",
        "success",
    )
<<<<<<< HEAD
    if stats["errors"]:
        flash(f"{len(stats['errors'])} invalid row(s) were skipped.", "warning")
    return redirect(url_for("upload.index"))


@bp.post("/api/analyze")
def analyze():
=======
    if stats.get("errors"):
        flash(f"{len(stats['errors'])} invalid row(s) were skipped.", "warning")

    return render_template(
        "upload.html",
        import_stats=stats,
        analysis_progress=progress(),
    )


@bp.post("/api/analyze")
def analyze_api():
>>>>>>> rishabh/analysis
    from services.llm import LLMError

    try:
        result = run_next_batch()
<<<<<<< HEAD
    except LLMError as error:
=======
    except LLMError as exc:
>>>>>>> rishabh/analysis
        status = {
            "no_key": 503,
            "timeout": 503,
            "rate_limit": 429,
            "bad_output": 502,
            "provider": 502,
<<<<<<< HEAD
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
=======
        }.get(exc.kind, 502)
        return jsonify({"error": exc.user_message}), status

    if not result["pending_unique"] and result["processed_unique"] == 0:
        result["message"] = (
            "All comments already analysed – 0 AI calls (served from cache)"
        )
    return jsonify(result)
>>>>>>> rishabh/analysis
