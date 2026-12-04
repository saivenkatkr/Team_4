"""Shared feedback filter contract."""

FROM_ANALYSED = (
    "feedback f JOIN analysis_cache a "
    "ON a.comment_key = f.comment_key AND a.analysis_version = ?"
)
MISMATCH_SQL = "(f.rating >= ? AND a.sentiment = 'negative')"


def parse_filters(args):
    # TODO owner: Member 2. Validate the agreed request parameters.
    return {}


def build_where(f):
    # TODO owner: Member 2. Return a WHERE fragment and bound parameters.
    return "", []
