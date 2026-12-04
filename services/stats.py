"""Shared metrics for the dashboard and executive summary."""

from config import ANALYSIS_VERSION, MISMATCH_MIN_RATING, SENTIMENTS
from db import get_db


def overview_counts():
    row = get_db().execute(
        """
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
        """,
        (MISMATCH_MIN_RATING, ANALYSIS_VERSION),
    ).fetchone()
    return dict(row)


def dashboard_stats(filters):
    # TODO owner: Arpit. Add chart queries when the shared filters are merged.
    return {
        "sentiment": dict.fromkeys(SENTIMENTS, 0),
        "rating": dict.fromkeys(range(1, 6), 0),
        "monthly": [],
        "city": [],
        "channel": [],
        "n": 0,
    }
