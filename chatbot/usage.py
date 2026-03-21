"""Token counting and cost estimates for one processed video."""
from dataclasses import dataclass

from . import config


def estimate_tokens(text):
    """Rough token count (about 4 characters per token) for text without usage data."""
    return max(1, len(text) // 4) if text else 0


def message_text(message):
    """Plain text of a chat model reply (content can be a string or a list of parts)."""
    content = getattr(message, "content", message)
    if isinstance(content, str):
        return content
    parts = []
    for part in content or []:
        if isinstance(part, str):
            parts.append(part)
        elif isinstance(part, dict) and part.get("type") == "text":
            parts.append(part.get("text", ""))
    return "".join(parts)


@dataclass
class UsageTracker:
    """Adds up tokens used while indexing and chatting about one video."""

    embedding_tokens: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    requests: int = 0

    def add_embedding(self, tokens):
        self.embedding_tokens += int(tokens)

    def add_llm(self, input_tokens, output_tokens):
        self.input_tokens += int(input_tokens)
        self.output_tokens += int(output_tokens)
        self.requests += 1

    def add_message(self, message, prompt_text=""):
        """Record a model reply, using real usage data when the API provides it."""
        meta = getattr(message, "usage_metadata", None) or {}
        input_tokens = meta.get("input_tokens") or estimate_tokens(prompt_text)
        output_tokens = meta.get("output_tokens") or estimate_tokens(message_text(message))
        self.add_llm(input_tokens, output_tokens)

    @property
    def total_tokens(self):
        return self.embedding_tokens + self.input_tokens + self.output_tokens

    @property
    def cost(self):
        """Estimated cost in USD."""
        return (
            self.embedding_tokens * config.PRICE_EMBEDDING_PER_M
            + self.input_tokens * config.PRICE_INPUT_PER_M
            + self.output_tokens * config.PRICE_OUTPUT_PER_M
        ) / 1_000_000

    def cost_label(self):
        """Human-friendly cost, e.g. '$0.0012' (or '< $0.0001' for tiny amounts)."""
        if self.cost == 0:
            return "$0.0000"
        if self.cost < 0.0001:
            return "< $0.0001"
        return f"${self.cost:.4f}"
