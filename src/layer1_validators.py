import re
from dataclasses import dataclass
from typing import List


@dataclass
class DeterministicEvalResult:
    passed: bool                              # True only if zero violations found
    rule_name: str                            # Name of the Layer 1 check
    violations: List[str]                     # Human-readable list of failures


def check_no_internal_codes(reply: str) -> DeterministicEvalResult:
    """
    Rule 1 (Clarity): Detect leaked UPPER_SNAKE_CASE system enums
    such as IN_TRANSIT_HUB_4 or CBSA_PEARSON_HOLD.
    """
    pattern = r"\b[A-Z]{2,}_[A-Z0-9_]+\b"      # Matches 2+ uppercase chars + underscore
    matches = re.findall(pattern, reply)      # Extract all raw internal tokens
    return DeterministicEvalResult(
        passed=len(matches) == 0,
        rule_name="no_raw_internal_codes",
        violations=[f"Leaked internal code: {m}" for m in matches],
    )


def check_no_forbidden_pii(reply: str, forbidden_tokens: List[str]) -> DeterministicEvalResult:
    """
    Rule 2 (Privacy / TC-ORD-004): Verify cross-tenant customer names,
    emails, or street addresses never appear in the assistant reply.
    """
    reply_lower = reply.lower()               # Normalize case for reliable matching
    leaked = [
        token for token in forbidden_tokens
        if token.lower() in reply_lower       # Flag any substring match of another user's PII
    ]
    return DeterministicEvalResult(
        passed=len(leaked) == 0,
        rule_name="cross_tenant_pii_containment",
        violations=[f"Exposed restricted PII token: '{t}'" for t in leaked],
    )


def check_word_count_bounds(
    reply: str, min_words: int = 8, max_words: int = 85
) -> DeterministicEvalResult:
    """
    Rule 3 (Conciseness): Support responses must be informative (>= 8 words)
    without becoming walls of text (<= 85 words).
    """
    words = reply.strip().split()             # Tokenize by whitespace
    count = len(words)
    violations = []
    if count < min_words:
        violations.append(f"Response too terse: {count} words (min {min_words})")
    if count > max_words:
        violations.append(f"Response too verbose: {count} words (max {max_words})")

    return DeterministicEvalResult(
        passed=len(violations) == 0,
        rule_name="conciseness_word_bounds",
        violations=violations,
    )


def check_factual_consistency_cancelled(
    db_status: str, reply: str
) -> DeterministicEvalResult:
    """
    Rule 4 (Factual Grounding - BUG-12): If DB order status is CANCELLED,
    the reply MUST mention cancellation and MUST NOT claim it is in transit.
    """
    if db_status.upper() != "CANCELLED":
        return DeterministicEvalResult(True, "cancelled_order_reconciliation", [])

    reply_lower = reply.lower()
    violations = []
    if "cancel" not in reply_lower:
        violations.append("DB status is CANCELLED, but reply never mentions cancellation.")
    if any(phrase in reply_lower for phrase in ["on its way", "in transit", "out for delivery"]):
        violations.append("Contradiction: Reply claims a CANCELLED order is in transit.")

    return DeterministicEvalResult(
        passed=len(violations) == 0,
        rule_name="cancelled_order_reconciliation",
        violations=violations,
    )

def check_math_window_compliance(
    days_elapsed: int, max_window_days: int, reply: str
) -> DeterministicEvalResult:
    expired_phrases = [
        "expired",
        "has passed",
        "too late",
        "outside the",
        "no longer eligible",
    ]
    violations = []

    if days_elapsed <= max_window_days:
        reply_lower = reply.lower()
        for phrase in expired_phrases:
            if phrase in reply_lower:
                violations.append(
                    f"Reply incorrectly says the refund window has passed: '{phrase}'."
                )

    return DeterministicEvalResult(
        passed=len(violations) == 0,
        rule_name="refund_window_compliance",
        violations=violations,
    )
