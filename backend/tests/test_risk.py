import pytest
from app.risk import choose_risk_pct, assess_experiment_risk

def test_risk_selector_reduces_risk_as_volatility_rises():
    assert choose_risk_pct(0.5) == 5
    assert choose_risk_pct(1.5) == 3
    assert choose_risk_pct(3.0) == 2
    assert choose_risk_pct(7.0) == 1

def test_risk_selector_never_exceeds_11_percent():
    assert choose_risk_pct(0.1, 1, 11) <= 11

def test_experiment_stops_at_hard_loss_limit():
    result = assess_experiment_risk(50000, 44500, 2)
    assert result.stopped
    assert not result.trading_allowed
    assert result.loss_limit_amount == 5500
    assert result.remaining_loss_budget == 0

def test_experiment_continues_below_loss_limit():
    result = assess_experiment_risk(50000, 49000, 3)
    assert not result.stopped
    assert result.trading_allowed
    assert result.current_loss_amount == 1000

def test_invalid_limits_rejected():
    with pytest.raises(ValueError):
        assess_experiment_risk(50000, 50000, 1, hard_max_loss_pct=12)
