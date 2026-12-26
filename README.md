# MOX AI WEALTH

Personal multi-asset investment research and paper-trading workspace.

## Current release: MVP foundation
- Personal-use dashboard with Indonesia/US stocks, ETFs, mutual funds, forex and crypto watchlists.
- Hybrid data mode: clearly labelled demo fallback; optional live quote adapter is configured on the backend only.
- Research signals are educational scenarios, not guaranteed predictions.
- Paper portfolio, buy/sell orders, transaction history and risk checks.
- Backtest endpoint with win rate, profit factor and max drawdown.
- Live brokerage execution is intentionally disabled. No real orders are sent.

## Run locally
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000 for the dashboard and http://127.0.0.1:8000/docs for the API.

## Configuration
Copy `backend/.env.example` to `backend/.env` if desired. Never commit API keys. Live provider integration is optional; without credentials the app uses labelled demo data. Provider coverage and licensing vary by asset class.

## Safety
Paper trading only. Auto-trading with real money is not implemented. Do not treat the 60–90% win-rate ambition as a promise or minimum return. Backtests can overfit and do not predict future results. Validate out-of-sample and forward-test after fees/slippage before considering any broker integration.

## Roadmap
1. MVP dashboard, paper ledger, risk engine and tests.
2. Live data adapters with source/freshness labels per asset class.
3. Walk-forward backtesting and alerts.
4. Authentication, encrypted secrets, audit logs and deployment hardening.
5. Broker integration only after explicit authorization, compliance review and extensive paper testing.

## Experiment risk controls
- Dynamic rule-based risk selection stays within a configured 1%-11% band and lowers the selected risk as volatility rises. It is a transparent heuristic, not a trained AI model.
- The experiment loss stop is measured against the cycle's initial equity. The default hard stop is 11%; the API can be configured lower.
- Endpoint: `POST /api/risk/evaluate` with `initial_equity`, `current_equity`, and `volatility_pct`. Optional controls: `min_risk_pct` and `max_loss_pct`.
- A stop response means the app should block new paper entries. It cannot guarantee realized losses stay exactly within the threshold because gaps, slippage, fees, and execution delays can exceed it.
- This endpoint currently evaluates risk; it does not yet automatically liquidate positions or connect to a broker. Real-money trading remains disabled.
