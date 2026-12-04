from flask import Blueprint, current_app, flash, jsonify, render_template, request, session

from services.classifier import progress, run_next_batch
from services.importer import import_csv


bp = Blueprint("upload", __name__)


@bp.route("/upload", methods=["GET"])
def upload_page():
    stats = session.get("import_stats")
    return render_template(
        "upload.html",
        import_stats=stats,
        analysis_progress=progress(),
    )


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
    flash(
        f"Imported {stats['valid']} valid comments "
        f"({stats['total']} total, {stats['blank']} blank, "
        f"{stats['unique_texts']} unique texts).",
        "success",
    )
    if stats.get("errors"):
        flash(f"{len(stats['errors'])} invalid row(s) were skipped.", "warning")

    return render_template(
        "upload.html",
        import_stats=stats,
        analysis_progress=progress(),
    )


@bp.post("/api/analyze")
def analyze_api():
    from services.llm import LLMError

    try:
        result = run_next_batch()
    except LLMError as exc:
        status = {
            "no_key": 503,
            "timeout": 503,
            "rate_limit": 429,
            "bad_output": 502,
            "provider": 502,
        }.get(exc.kind, 502)
        return jsonify({"error": exc.user_message}), status

    if not result["pending_unique"] and result["processed_unique"] == 0:
        result["message"] = (
            "All comments already analysed – 0 AI calls (served from cache)"
        )
    return jsonify(result)
