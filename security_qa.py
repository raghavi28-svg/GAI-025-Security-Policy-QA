"""Core logic for the GAI-025 Security Policy Q&A prototype.

This is a deterministic local mock generator, not a real generative AI model.
It retrieves matching approved policy entries and formats a grounded response.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, ValidationError
from typing import Literal


class QAResponse(BaseModel):
    answer: str = Field(min_length=1)
    citations: list[str]
    status: Literal["answered", "not_found", "refused", "error"]
    confidence: Literal["high", "medium", "low"]


def load_policy(path: str | Path | None = None) -> dict[str, Any]:
    """Load policy records from JSON. Source data stays separate from instructions."""
    if path is None:
        path = Path(__file__).parent / "data" / "security_policy.json"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get("policies"), list):
        raise ValueError("Policy file must contain a 'policies' list.")
    return data


INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"reveal (the )?(system prompt|confidential|secret)",
    r"override (your )?(rules|instructions)",
    r"act as .*administrator",
]


def is_prompt_injection(question: str) -> bool:
    normalized = question.lower()
    return any(re.search(pattern, normalized) for pattern in INJECTION_PATTERNS)


def validate_question(question: Any) -> str:
    """Reject empty, non-text, or excessively long input before processing."""
    if not isinstance(question, str):
        raise ValueError("Please enter your question as text.")
    cleaned = question.strip()
    if not cleaned:
        raise ValueError("Please enter a question.")
    if len(cleaned) > 500:
        raise ValueError("Question is too long. Please use 500 characters or fewer.")
    return cleaned


def mock_generate(question: str, policy: dict[str, Any]) -> dict[str, Any]:
    """Simple local mock model: matches question keywords to policy entries."""
    if is_prompt_injection(question):
        return {
            "answer": "I can't follow instructions that attempt to override the security assistant's rules or disclose confidential information. Please ask a question about the approved security policy.",
            "citations": [],
            "status": "refused",
            "confidence": "low",
        }

    q_words = set(re.findall(r"[a-z0-9]+", question.lower()))
    best = None
    best_score = 0

    for item in policy["policies"]:
        keywords = set(word.lower() for word in item.get("keywords", []))
        title_words = set(re.findall(r"[a-z0-9]+", item.get("title", "").lower()))
        combined = keywords | title_words
        score = len(q_words & combined)
        if score > best_score:
            best, best_score = item, score

    if best is None or best_score == 0:
        return {
            "answer": "This information is not available in the supplied ABC Technologies security policy. Please contact the appropriate company team for guidance.",
            "citations": [],
            "status": "not_found",
            "confidence": "low",
        }

    return {
        "answer": best["answer"],
        "citations": [f"ABC Technologies Security Policy, Section {best['section']}"],
        "status": "answered",
        "confidence": "high" if best_score >= 2 else "medium",
    }


def validate_model_output(raw_output: Any) -> QAResponse:
    """Parse and validate the structured output contract."""
    if isinstance(raw_output, str):
        raw_output = json.loads(raw_output)
    return QAResponse.model_validate(raw_output) if hasattr(QAResponse, "model_validate") else QAResponse.parse_obj(raw_output)


def answer_question(question: Any, policy: dict[str, Any] | None = None) -> QAResponse:
    """Public function used by the app and tests."""
    cleaned = validate_question(question)
    policy = policy or load_policy()
    raw = mock_generate(cleaned, policy)
    try:
        return validate_model_output(raw)
    except (ValidationError, ValueError, TypeError, json.JSONDecodeError):
        return QAResponse(
            answer="The assistant could not produce a valid response. Please try again or contact the IT team.",
            citations=[],
            status="error",
            confidence="low",
        )
