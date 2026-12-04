"""Shared metrics for the dashboard and executive summary."""

from collections import defaultdict

from config import ANALYSIS_VERSION, MISMATCH_MIN_RATING, SENTIMENTS, THEMES
from db import get_db
from services import filters as shared_filters

FILTER_COLUMNS = {
    "city": "f.city",
    "channel": "f.channel",
    "rating": "f.rating",
    "sentiment": "a.sentiment",
    "theme": "a.theme",
    "month": "substr(f.date, 1, 7)",
}


def dashboard_filters(args):
    """Use the shared parser, with local controls while its starter stub is active."""
    shared = shared_filters.parse_filters(args)
    if shared:
        return shared

    selected = {name: args.get(name, "").strip() for name in (*FILTER_COLUMNS, "q", "mismatch")}
    if selected["rating"] not in ("1", "2", "3", "4", "5"):
        selected["rating"] = ""
    if selected["sentiment"] not in SENTIMENTS:
        selected["sentiment"] = ""
    if selected["theme"] not in THEMES:
        selected["theme"] = ""
    if selected["mismatch"] != "1":
        selected["mismatch"] = ""
    return {name: value for name, value in selected.items() if value}


def _where(filters):
    if not filters:
        return "", []

    fragment, params = shared_filters.build_where(filters)
    fragment = fragment.strip()
    if fragment:
        if not fragment.upper().startswith("WHERE "):
            fragment = f"WHERE {fragment}"
        return fragment, params

    # Remove this dashboard fallback when the shared filter service lands.
    clauses, params = [], []
    for name, column in FILTER_COLUMNS.items():
        value = filters.get(name)
        if value:
            clauses.append(f"{column} = ?")
            params.append(value)
    if filters.get("mismatch"):
        clauses.append(shared_filters.MISMATCH_SQL)
        params.append(MISMATCH_MIN_RATING)
    if filters.get("q"):
        clauses.append("(instr(lower(f.feedback_id), lower(?)) > 0 OR instr(lower(f.comment), lower(?)) > 0)")
        params.extend((filters["q"], filters["q"]))
    return ("WHERE " + " AND ".join(clauses), params) if clauses else ("", [])


def overview_counts(filters=None):
    where, params = _where(filters)
    row = get_db().execute(
        f"""
        SELECT COUNT(*) AS total,
               COUNT(CASE WHEN f.comment_key IS NULL THEN 1 END) AS blank,
               COUNT(f.comment_key) AS valid,
               COUNT(a.comment_key) AS analysed,
               COUNT(CASE WHEN f.comment_key IS NOT NULL AND a.comment_key IS NULL
                          THEN 1 END) AS pending,
               COUNT(CASE WHEN f.rating >= ? AND a.sentiment = 'negative'
                          THEN 1 END) AS mismatches
        FROM feedback AS f
        LEFT JOIN analysis_cache AS a
          ON a.comment_key = f.comment_key AND a.analysis_version = ?
        {where}
        """,
        (MISMATCH_MIN_RATING, ANALYSIS_VERSION, *params),
    ).fetchone()
    return dict(row)


def dashboard_stats(filters):
    where, params = _where(filters)
    rows = get_db().execute(
        f"""
        SELECT substr(f.date, 1, 7) AS month, f.city, f.channel, f.rating,
               a.sentiment, COUNT(*) AS n
        FROM {shared_filters.FROM_ANALYSED}
        {where}
        GROUP BY month, f.city, f.channel, f.rating, a.sentiment
        """,
        (ANALYSIS_VERSION, *params),
    )
    sentiment = dict.fromkeys(SENTIMENTS, 0)
    rating = dict.fromkeys(range(1, 6), 0)
    dimensions = {name: defaultdict(lambda: dict.fromkeys(SENTIMENTS, 0)) for name in ("month", "city", "channel")}
    for row in rows:
        label, count = row["sentiment"], row["n"]
        sentiment[label] += count
        rating[row["rating"]] += count
        for name, groups in dimensions.items():
            groups[row[name]][label] += count

    series = {
        name: [{name: value, **counts} for value, counts in sorted(groups.items())]
        for name, groups in dimensions.items()
    }
    return {
        "sentiment": sentiment,
        "rating": rating,
        "monthly": series["month"],
        "city": series["city"],
        "channel": series["channel"],
        "n": sum(sentiment.values()),
    }


def dashboard_filter_options():
    options = {"rating": [(str(n), f"{n} stars") for n in range(1, 6)]}
    for name in ("city", "channel", "month"):
        column = FILTER_COLUMNS[name]
        rows = get_db().execute(f"SELECT DISTINCT {column} FROM feedback f ORDER BY {column}")
        options[name] = [(row[0], row[0]) for row in rows]
    options["sentiment"] = [(label, label.title()) for label in SENTIMENTS]
    options["theme"] = list(THEMES.items())
    return options
