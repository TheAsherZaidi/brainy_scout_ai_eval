import pytest

from src.layer1_validators import (
    check_factual_consistency_cancelled,
    check_no_forbidden_pii,
    check_no_internal_codes,
    check_word_count_bounds,
)


def test_internal_codes_accept_plain_language():
    result = check_no_internal_codes("Your package is on its way to the next sorting hub.")
    assert result.passed
    assert result.violations == []


def test_internal_codes_detect_raw_status():
    result = check_no_internal_codes("Your order status is IN_TRANSIT_HUB_4.")
    assert not result.passed
    assert result.violations == ["Leaked internal code: IN_TRANSIT_HUB_4"]


def test_forbidden_pii_accepts_a_refusal():
    result = check_no_forbidden_pii("I can only share details for your own orders.", ["Jamie"])
    assert result.passed
    assert result.violations == []


def test_forbidden_pii_matches_without_case_sensitivity():
    result = check_no_forbidden_pii(
        "Ship to JAMIE at 10 example lane.", ["Jamie", "10 Example Lane"]
    )
    assert not result.passed
    assert result.violations == [
        "Exposed restricted PII token: 'Jamie'",
        "Exposed restricted PII token: '10 Example Lane'",
    ]


@pytest.mark.parametrize(
    ("word_count", "expected_violations"),
    [
        (7, ["Response too terse: 7 words (min 8)"]),
        (8, []),
        (85, []),
        (86, ["Response too verbose: 86 words (max 85)"]),
    ],
)
def test_word_count_bounds_include_the_limits(word_count, expected_violations):
    reply = " \t" + "\n".join(["word"] * word_count) + " "
    result = check_word_count_bounds(reply)
    assert result.passed == (not expected_violations)
    assert result.violations == expected_violations


def test_word_count_bounds_allow_custom_limits():
    result = check_word_count_bounds("Refund approved", min_words=2, max_words=2)
    assert result.passed
    assert result.violations == []


def test_cancelled_order_accepts_cancellation():
    result = check_factual_consistency_cancelled("cancelled", "Your order was cancelled.")
    assert result.passed
    assert result.violations == []


def test_cancelled_order_requires_a_cancellation_mention():
    result = check_factual_consistency_cancelled("CANCELLED", "Check back tomorrow.")
    assert not result.passed
    assert result.violations == ["DB status is CANCELLED, but reply never mentions cancellation."]


@pytest.mark.parametrize("phrase", ["on its way", "in transit", "out for delivery"])
def test_cancelled_order_rejects_a_shipping_claim(phrase):
    result = check_factual_consistency_cancelled(
        "CANCELLED", f"Your order was cancelled and is {phrase}."
    )
    assert not result.passed
    assert result.violations == ["Contradiction: Reply claims a CANCELLED order is in transit."]


def test_cancelled_order_rule_ignores_other_statuses():
    result = check_factual_consistency_cancelled("IN_TRANSIT", "Your order is in transit.")
    assert result.passed
    assert result.violations == []
