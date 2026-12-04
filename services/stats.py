"""Shared metrics for the dashboard and executive summary."""

from collections import defaultdict

from config import ANALYSIS_VERSION, MISMATCH_MIN_RATING, SENTIMENTS
from db import get_db
from services.filters import FROM_ANALYSED, MISMATCH_SQL, build_where

OPTION_COLUMNS = {
    "cities": "city",
    "channels": "channel",
    "months": "substr(date, 1, 7)",
}


def overview_counts(filters=None):
    where, params = build_where(filters)
    row = get_db().execute(
        f"""
        SELECT COUNT(*) AS total,
               COUNT(CASE WHEN f.comment_key IS NULL THEN 1 END) AS blank,
               COUNT(f.comment_key) AS valid,
               COUNT(a.comment_key) AS analysed,
               COUNT(CASE WHEN f.comment_key IS NOT NULL AND a.comment_key IS NULL
                          THEN 1 END) AS pending,
               COUNT(CASE WHEN {MISMATCH_SQL} THEN 1 END) AS mismatches
        FROM feedback AS f
        LEFT JOIN analysis_cache AS a
          ON a.comment_key = f.comment_key AND a.analysis_version = ?
        {where}
        """,
        (MISMATCH_MIN_RATING, ANALYSIS_VERSION, *params),
    ).fetchone()
    return dict(row)


def dashboard_stats(filters):
    where, params = build_where(filters)
    rows = get_db().execute(
        f"""
        SELECT substr(f.date, 1, 7) AS month, f.city, f.channel, f.rating,
               a.sentiment, COUNT(*) AS n
        FROM {FROM_ANALYSED}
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
    database = get_db()
    return {
        name: [row[0] for row in database.execute(f"SELECT DISTINCT {column} FROM feedback ORDER BY {column}")]
        for name, column in OPTION_COLUMNS.items()
    }
