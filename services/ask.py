"""Optional Ask QuickBite interface."""

from services.llm import LLMError


def answer_question(q):
    # TODO owner: Member 4. Add the grounded Ask flow after required screens pass.
    raise LLMError("Ask QuickBite is being connected.", "provider")
