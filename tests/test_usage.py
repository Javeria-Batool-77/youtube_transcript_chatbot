from types import SimpleNamespace

import pytest

from chatbot import config
from chatbot.usage import UsageTracker, estimate_tokens, message_text


def test_estimate_tokens():
    assert estimate_tokens("") == 0
    assert estimate_tokens("abcd" * 10) == 10
    assert estimate_tokens("hi") == 1


def test_message_text_variants():
    assert message_text(SimpleNamespace(content="hello")) == "hello"
    parts = [{"type": "text", "text": "a"}, {"type": "image"}, "b"]
    assert message_text(SimpleNamespace(content=parts)) == "ab"
    assert message_text(SimpleNamespace(content=None)) == ""


def test_tracker_totals_and_cost(monkeypatch):
    monkeypatch.setattr(config, "PRICE_INPUT_PER_M", 1.0)
    monkeypatch.setattr(config, "PRICE_OUTPUT_PER_M", 2.0)
    monkeypatch.setattr(config, "PRICE_EMBEDDING_PER_M", 0.5)
    t = UsageTracker()
    t.add_embedding(1_000_000)
    t.add_llm(1_000_000, 1_000_000)
    assert t.total_tokens == 3_000_000
    assert t.requests == 1
    assert t.cost == pytest.approx(0.5 + 1.0 + 2.0)
    assert t.cost_label() == "$3.5000"


def test_add_message_uses_real_usage_when_present():
    msg = SimpleNamespace(content="four", usage_metadata={"input_tokens": 120, "output_tokens": 30})
    t = UsageTracker()
    t.add_message(msg, prompt_text="ignored")
    assert (t.input_tokens, t.output_tokens) == (120, 30)


def test_add_message_falls_back_to_estimate():
    msg = SimpleNamespace(content="x" * 40, usage_metadata=None)
    t = UsageTracker()
    t.add_message(msg, prompt_text="y" * 80)
    assert (t.input_tokens, t.output_tokens) == (20, 10)


def test_cost_label_edges():
    assert UsageTracker().cost_label() == "$0.0000"
    t = UsageTracker()
    t.add_embedding(1)
    assert t.cost_label() == "< $0.0001"
