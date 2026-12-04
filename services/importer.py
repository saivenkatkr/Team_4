"""CSV import service."""

from contextlib import contextmanager
import csv
from datetime import datetime
import io
from typing import Iterator

import db
from services.text_utils import comment_key

REQUIRED_COLUMNS = ("feedback_id", "date", "city", "channel", "rating", "comment")

_UPSERT_SQL = """
INSERT INTO feedback (feedback_id, date, city, channel, rating, comment, comment_key)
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
def _open_text_stream(file_obj) -> Iterator[io.TextIOBase]:
    """Yield a text stream from either a text or binary file-like object."""
    if isinstance(file_obj, io.TextIOBase):
        yield file_obj
        return

    wrapper = io.TextIOWrapper(file_obj, encoding="utf-8-sig", newline="")
    try:
        yield wrapper
    finally:
        wrapper.detach()


def _validate_row(row: dict[str, str | None], row_num: int) -> tuple[tuple | None, str | None]:
    """Validate a single CSV row and return (record_tuple, error_message)."""
    feedback_id = (row.get("feedback_id") or "").strip()
    date_str = (row.get("date") or "").strip()
    city = (row.get("city") or "").strip()
    channel = (row.get("channel") or "").strip()
    rating_raw = (row.get("rating") or "").strip()
    comment = row.get("comment") if row.get("comment") is not None else ""

    missing_fields = [
        name
        for name, val in (
            ("feedback_id", feedback_id),
            ("date", date_str),
            ("city", city),
            ("channel", channel),
            ("rating", rating_raw),
        )
        if not val
    ]
    if missing_fields:
        return None, f"Row {row_num} ({feedback_id or 'unknown'}): missing {', '.join(missing_fields)}"

    if len(date_str) != 10:
        return None, f"Row {row_num} ({feedback_id}): invalid date '{date_str}' (expected YYYY-MM-DD)"
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return None, f"Row {row_num} ({feedback_id}): invalid date '{date_str}' (expected YYYY-MM-DD)"

    try:
        rating = int(rating_raw)
    except ValueError:
        return None, f"Row {row_num} ({feedback_id}): invalid rating '{rating_raw}' (expected 1-5)"
    if not 1 <= rating <= 5:
        return None, f"Row {row_num} ({feedback_id}): rating {rating} out of range (expected 1-5)"

    key = comment_key(comment)
    return (feedback_id, date_str, city, channel, rating, comment, key), None


def import_csv(file_obj) -> dict:
    """Import feedback rows from a CSV stream into SQLite using upsert."""
    records: list[tuple] = []
    errors: list[str] = []
    blank = 0
    valid = 0
    unique_keys: set[str] = set()

    with _open_text_stream(file_obj) as text_stream:
        reader = csv.DictReader(text_stream)
        if not reader.fieldnames:
            raise ValueError("CSV file is empty or missing a header row.")

        # Strip UTF-8 BOM if the caller passed a plain text stream.
        reader.fieldnames = [
            name.lstrip("\ufeff") if i == 0 and name else name
            for i, name in enumerate(reader.fieldnames)
        ]

        missing_cols = [col for col in REQUIRED_COLUMNS if col not in reader.fieldnames]
        if missing_cols:
            raise ValueError(f"Missing required CSV columns: {', '.join(missing_cols)}")

        for row_num, row in enumerate(reader, start=2):
            record, err = _validate_row(row, row_num)
            if err:
                errors.append(err)
                continue

            records.append(record)
            key = record[6]
            if key is None:
                blank += 1
            else:
                valid += 1
                unique_keys.add(key)

    conn = db.get_db()
    inserted = 0
    updated = 0

    with conn:
        existing_ids = {r[0] for r in conn.execute("SELECT feedback_id FROM feedback")}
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

