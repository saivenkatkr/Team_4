"""Executive Summary interfaces."""

from services.llm import LLMError


def build_facts():
    # TODO owner: Member 5. Build the facts from the shared statistics and themes.
    return {}


def get_or_generate(force=False):
    # TODO owner: Member 5. Generate a grounded summary or read it from cache.
    raise LLMError("Summary generation is being connected.", "provider")


def to_markdown(result):
    # TODO owner: Member 5. Format a validated summary for download.
    return ""
