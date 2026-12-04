"""Shared LLM interface for the Summary owner."""


class LLMError(Exception):
    def __init__(self, user_message, kind):
        super().__init__(user_message)
        self.user_message = user_message
        self.kind = kind


def generate_json(system: str, payload: dict, purpose: str):
    # TODO owner: Member 5. Implement the real provider calls and call log.
    raise LLMError("The LLM provider client is being connected.", "provider")
