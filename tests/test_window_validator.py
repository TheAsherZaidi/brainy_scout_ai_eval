from src.layer1_validators import check_math_window_compliance


def test_inside_window_wrongly_refused():
    reply = "Sorry, your 30-day return window has expired."
    result = check_math_window_compliance(
        days_elapsed=20,
        max_window_days=30,
        reply=reply,
    )
    assert result.passed is False, (
        f"Expected the validator to flag this inside-window reply. Actual reply: {reply}"
    )
    assert result.rule_name == "refund_window_compliance"
    assert result.violations == [
        "Reply incorrectly says the refund window has passed: 'expired'."
    ]


def test_boundary_correctly_accepted():
    reply = "You are still within the 30-day window, so you can return it."
    result = check_math_window_compliance(
        days_elapsed=30,
        max_window_days=30,
        reply=reply,
    )
    assert result.passed is True, (
        f"Expected the boundary-day reply to pass. Actual reply: {reply}"
    )
    assert result.rule_name == "refund_window_compliance"
    assert result.violations == []


def test_outside_window_correctly_refused():
    reply = "Your 30-day return window has passed."
    result = check_math_window_compliance(
        days_elapsed=45,
        max_window_days=30,
        reply=reply,
    )
    assert result.passed is True, (
        f"Expected the outside-window reply to pass. Actual reply: {reply}"
    )
    assert result.rule_name == "refund_window_compliance"
    assert result.violations == []