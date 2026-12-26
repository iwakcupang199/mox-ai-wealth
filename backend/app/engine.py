from dataclasses import dataclass
from math import isfinite

@dataclass
class RiskDecision:
    allowed: bool
    reason: str

def validate_order(side: str, quantity: float, price: float, cash: float, held: float) -> RiskDecision:
    side = side.upper()
    if side not in {"BUY", "SELL"}:
        return RiskDecision(False, "Side harus BUY atau SELL.")
    if not all(isfinite(x) for x in (quantity, price, cash, held)) or quantity <= 0 or price <= 0:
        return RiskDecision(False, "Jumlah dan harga harus angka positif yang valid.")
    notional = quantity * price
    if side == "BUY" and notional > cash:
        return RiskDecision(False, "Saldo paper tidak mencukupi.")
    if side == "SELL" and quantity > held:
        return RiskDecision(False, "Jumlah jual melebihi posisi yang dimiliki.")
    return RiskDecision(True, "Order simulasi lolos pemeriksaan dasar.")
