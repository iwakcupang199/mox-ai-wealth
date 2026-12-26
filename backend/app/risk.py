from dataclasses import dataclass
from math import isfinite

@dataclass
class RiskAssessment:
    trading_allowed: bool
    selected_risk_pct: float
    loss_limit_amount: float
    current_loss_amount: float
    remaining_loss_budget: float
    stopped: bool
    reason: str

def choose_risk_pct(volatility_pct: float, configured_min_pct: float = 1.0,
                    configured_max_pct: float = 11.0) -> float:
    """Conservative rule-based risk selector; this is not an ML model."""
    if not all(isfinite(x) for x in (volatility_pct, configured_min_pct, configured_max_pct)):
        raise ValueError("Input risiko harus berupa angka valid.")
    if volatility_pct < 0 or configured_min_pct < 1 or configured_max_pct > 11 or configured_min_pct > configured_max_pct:
        raise ValueError("Rentang risiko harus berada pada 1%-11%.")
    if volatility_pct < 1:
        chosen = 5.0
    elif volatility_pct < 2.5:
        chosen = 3.0
    elif volatility_pct < 5:
        chosen = 2.0
    else:
        chosen = 1.0
    return min(configured_max_pct, max(configured_min_pct, chosen))

def assess_experiment_risk(initial_equity: float, current_equity: float,
                           volatility_pct: float, configured_min_pct: float = 1.0,
                           hard_max_loss_pct: float = 11.0) -> RiskAssessment:
    values = (initial_equity, current_equity, volatility_pct,
              configured_min_pct, hard_max_loss_pct)
    if not all(isfinite(x) for x in values) or initial_equity <= 0 or current_equity < 0:
        raise ValueError("Nilai modal dan volatilitas tidak valid.")
    if configured_min_pct < 1 or hard_max_loss_pct > 11 or configured_min_pct > hard_max_loss_pct:
        raise ValueError("Batas risiko harus berada pada 1%-11%.")
    selected = choose_risk_pct(volatility_pct, configured_min_pct, hard_max_loss_pct)
    loss_limit = initial_equity * hard_max_loss_pct / 100
    current_loss = max(0.0, initial_equity - current_equity)
    remaining = max(0.0, loss_limit - current_loss)
    stopped = current_loss >= loss_limit
    return RiskAssessment(
        trading_allowed=not stopped,
        selected_risk_pct=selected,
        loss_limit_amount=round(loss_limit, 2),
        current_loss_amount=round(current_loss, 2),
        remaining_loss_budget=round(remaining, 2),
        stopped=stopped,
        reason=("Batas kerugian siklus tercapai; hentikan pembukaan posisi baru."
                if stopped else "Trading eksperimen diizinkan dalam batas risiko yang ditetapkan.")
    )
