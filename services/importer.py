
"""CSV import service."""

from contextlib import contextmanager
import csv
from datetime import datetime
import io
from typing import Iterator

import db
from services.text_utils import comment_key


REQUIRED_COLUMNS = (
    "feedback_id", "date", "city", "channel", "rating", "comment"
)

REVIEW_COLUMNS = (
    "review_id", "posted_on", "store",
    "app_version", "score_out_of_10", "review_text"
)

STORE_TO_CHANNEL = {
    "ios": "App Store",
    "android": "Play Store"
}

UNKNOWN_CITY = "Unknown"


def _score_to_rating(score_raw: str) -> str:
    """Convert a 1-10 score into a 1-5 rating."""
    try:
        score = int(score_raw)
    except ValueError:
        return score_raw

    if not 1 <= score <= 10:
        return str(score)

    return str((score + 1) // 2)


def _from_review_export(row: dict) -> dict:
    """Convert app-store review columns into standard feedback columns."""
    store = (row.get("store") or "").strip()

    return {
        "feedback_id": row.get("review_id"),
        "date": (row.get("posted_on") or "").strip()[:10],
        "city": UNKNOWN_CITY,
        "channel": STORE_TO_CHANNEL.get(store.lower(), store),
        "rating": _score_to_rating(
            (row.get("score_out_of_10") or "").strip()
        ),
        "comment": row.get("review_text"),
    }


_UPSERT_SQL = """
INSERT INTO feedback
(feedback_id, date, city, channel, rating, comment, comment_key)
VALUES (?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(feedback_id) DO UPDATE SET
    date = excluded.date,
    city = excluded.city,
    channel = excluded.channel,
    rating = excluded.rating,
    comment = excluded.comment,
    comment_key = excluded.comment_key
"""


@contextmanager
def _open_text_stream(file_obj) -> Iterator:
    """Support both text and binary CSV streams."""

    if isinstance(file_obj, io.TextIOBase):
        yield file_obj
        return

    wrapper = io.TextIOWrapper(
        file_obj,
        encoding="utf-8-sig",
        newline=""
    )

    try:
        yield wrapper
    finally:
        wrapper.detach()


def _validate_row(row: dict, row_num: int):
    """Validate one CSV row."""

    feedback_id = (row.get("feedback_id") or "").strip()
    date_str = (row.get("date") or "").strip()
    city = (row.get("city") or "").strip()
    channel = (row.get("channel") or "").strip()
    rating_raw = (row.get("rating") or "").strip()

    comment = row.get("comment") or ""

    missing_fields = [
        name
        for name, value in [
            ("feedback_id", feedback_id),
            ("date", date_str),
            ("city", city),
            ("channel", channel),
            ("rating", rating_raw),
        ]
        if not value
    ]

    if missing_fields:
        return None, (
            f"Row {row_num}: missing "
            f"{', '.join(missing_fields)}"
        )

    if len(date_str) != 10:
        return None, (
            f"Row {row_num}: invalid date '{date_str}'"
        )

    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return None, (
            f"Row {row_num}: invalid date '{date_str}'"
        )

    try:
        rating = int(rating_raw)
    except ValueError:
        return None, (
            f"Row {row_num}: invalid rating '{rating_raw}'"
        )

    if not 1 <= rating <= 5:
        return None, (
            f"Row {row_num}: rating must be between 1 and 5"
        )

    key = comment_key(comment)

    record = (
        feedback_id,
        date_str,
        city,
        channel,
        rating,
        comment,
        key
    )

    return record, None


def import_csv(file_obj) -> dict:
    """Import CSV feedback into SQLite using UPSERT."""

    records = []
    errors = []

    blank = 0
    valid = 0

    unique_keys = set()

    with _open_text_stream(file_obj) as text_stream:

        reader = csv.DictReader(text_stream)

        if not reader.fieldnames:
            raise ValueError(
                "CSV is empty or missing its header row."
            )

        # Handle UTF-8 BOM.
        reader.fieldnames = [
            name.lstrip("\ufeff") if i == 0 and name else name
            for i, name in enumerate(reader.fieldnames)
        ]

        # Detect supported CSV format.
        if all(col in reader.fieldnames for col in REQUIRED_COLUMNS):
            to_standard = lambda row: row

        elif all(col in reader.fieldnames for col in REVIEW_COLUMNS):
            to_standard = _from_review_export

        else:
            missing_cols = [
                col for col in REQUIRED_COLUMNS
                if col not in reader.fieldnames
            ]

            raise ValueError(
                f"Missing required columns: {', '.join(missing_cols)}"
            )

        # Read and validate rows.
        for row_num, row in enumerate(reader, start=2):

            record, error = _validate_row(
                to_standard(row),
                row_num
            )

            if error:
                errors.append(error)
                continue

            records.append(record)

            key = record[6]

            if key is None:
                blank += 1
            else:
                valid += 1
                unique_keys.add(key)

    # Insert records into SQLite.
    conn = db.get_db()

    inserted = 0
    updated = 0

    with conn:

        existing_ids = {
            row[0]
            for row in conn.execute(
                "SELECT feedback_id FROM feedback"
            )
        }

        for record in records:

            feedback_id = record[0]

            if feedback_id in existing_ids:
                updated += 1
            else:
                inserted += 1
                existing_ids.add(feedback_id)

            conn.execute(_UPSERT_SQL, record)

    return {
        "total": blank + valid,
        "blank": blank,
        "valid": valid,
        "unique_texts": len(unique_keys),
        "inserted": inserted,
        "updated": updated,
        "errors": errors,
    }
