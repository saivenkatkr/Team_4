"""Classification interfaces for the Analysis owner."""


def pending_items():
    # TODO owner: Member 3. Select distinct uncached comment keys.
    return []


def progress():
    # TODO owner: Member 3. Count rows and unique pending texts.
    return dict.fromkeys(
        ("total_rows", "blank_rows", "analysed_rows", "pending_rows", "pending_unique"), 0
    )


def run_next_batch():
    # TODO owner: Member 3. Add one live, validated, cached batch.
    raise NotImplementedError("Live classification is being connected.")
