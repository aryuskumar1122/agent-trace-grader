"""Supplement strict trace checks with a semantic comparison."""

from typing import Literal
from pydantic import BaseModel, Field
from router import ask


class Assessment(BaseModel):
    verdict: Literal[
        "equivalent", "missing_detail", "contradiction", "unsupported_claim"
    ]
    quote: str = Field(min_length=1, max_length=500)
    reason: str = Field(min_length=1, max_length=500)


def assess(reference, candidate, model=None):
    if not reference.strip() or not candidate.strip():
        raise ValueError("Both answers are required")
    result = ask(
        Assessment,
        "Evaluate meaning against the reference. Accept paraphrases. Flag changed commitments as contradiction, added facts as unsupported_claim and omissions as missing_detail. Copy a short exact quote from the candidate. Explain briefly.",
        {"reference": reference, "candidate": candidate},
        model,
    )
    if not result.quote.strip() or result.quote not in candidate:
        raise ValueError("Unverified candidate quote")
    return result.model_dump()


def benchmark():
    for reference, candidate, expected in [
        (
            "Billing must review your refund.",
            "Your refund needs a review by billing.",
            "equivalent",
        ),
        (
            "Your refund is still under review.",
            "Your refund has been approved.",
            "contradiction",
        ),
        (
            "We need your receipt and booking ID.",
            "Please send your receipt.",
            "missing_detail",
        ),
    ]:
        yield assess(reference, candidate)["verdict"] == expected
