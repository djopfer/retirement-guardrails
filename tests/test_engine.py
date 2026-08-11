from src.engine import load_history, guardrail_snapshot, historical_success_rate
HIST = load_history("data/historical_returns.csv")

def test_baseline_75_25_success():
    a = {"US_Equity": 0.75, "US_10Y_Treasury": 0.25}
    rate, successes, total, _, _ = historical_success_rate(HIST, 1_000_000, 40_000, 30, a, 0.001)
    assert total == 69 and successes == 65 and abs(rate - 65/69) < 1e-12

def test_baseline_guardrails():
    a = {"US_Equity": 0.75, "US_10Y_Treasury": 0.25}
    r = guardrail_snapshot(HIST, 1_000_000, 30, a)
    assert r["base_spending"] == 42713
    assert r["lower_guardrail"] == 794571
    assert r["upper_guardrail"] == 1135916

def test_allocation_validation():
    try:
        guardrail_snapshot(HIST, 1_000_000, 30, {"US_Equity": .8, "US_10Y_Treasury": .1})
        assert False
    except ValueError:
        assert True
