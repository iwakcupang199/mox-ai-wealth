import os, sqlite3, json, random
from pathlib import Path
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .engine import validate_order
from .risk import assess_experiment_risk

ROOT=Path(__file__).resolve().parents[2]
DB=Path(os.getenv("MOX_DB_PATH",str(Path(__file__).resolve().parents[1]/"mox.db")))
app=FastAPI(title="MOX AI WEALTH API",version="0.1.0",description="Personal research and paper-trading API. Real-money execution is disabled.")
app.add_middleware(CORSMiddleware,allow_origins=os.getenv("MOX_CORS_ORIGINS","*").split(","),allow_methods=["*"],allow_headers=["*"])
def conn():
    c=sqlite3.connect(DB);c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY CHECK(id=1), cash REAL NOT NULL, positions TEXT NOT NULL, history TEXT NOT NULL)")
    c.execute("INSERT OR IGNORE INTO state VALUES (1,100000000,'{}','[]')");c.commit();return c
def state(c):
    r=c.execute("SELECT * FROM state WHERE id=1").fetchone()
    return {"cash":r["cash"],"positions":json.loads(r["positions"]),"history":json.loads(r["history"])}
def save(c,s):
    c.execute("UPDATE state SET cash=?,positions=?,history=? WHERE id=1",(s["cash"],json.dumps(s["positions"]),json.dumps(s["history"])));c.commit()
class Order(BaseModel):
    symbol:str=Field(min_length=1,max_length=20)
    side:str
    quantity:float=Field(gt=0,le=1e12)
    price:float=Field(gt=0,le=1e15)
class Analysis(BaseModel):
    symbol:str=Field(min_length=1,max_length=20)
class Backtest(BaseModel):
    symbol:str="DEMO"
    starting_cash:float=Field(default=100000000,gt=0)
@app.post("/api/risk/evaluate")\ndef risk_evaluate(req:RiskCheck):\n    try:\n        result=assess_experiment_risk(req.initial_equity,req.current_equity,req.volatility_pct,req.min_risk_pct,req.max_loss_pct)\n        return result.__dict__\n    except ValueError as exc:\n        raise HTTPException(400,str(exc))\n@app.get("/api/health")
def health(): return {"status":"ok","data_mode":"hybrid-demo-fallback","real_money_execution":False}
@app.get("/api/market")
def market():
    return {"mode":"demo-fallback","as_of":datetime.now(timezone.utc).isoformat(),"assets":[{"symbol":"BBCA","asset_class":"Indonesia","price":9500},{"symbol":"AAPL","asset_class":"US","price":232.10},{"symbol":"BTC-USD","asset_class":"Crypto","price":96250},{"symbol":"EUR/USD","asset_class":"Forex","price":1.0412}]}
@app.post("/api/analyze")
def analyze(req:Analysis):
    symbol=req.symbol.strip().upper()
    return {"symbol":symbol,"signal":"WATCH","confidence":52,"risk_level":"MEDIUM","summary":"Sinyal demo netral. Konfirmasi tren, likuiditas, valuasi, berita, dan biaya transaksi sebelum mengambil keputusan.","disclaimer":"Demo rule-based; bukan prediksi terverifikasi atau rekomendasi investasi."}
@app.get("/api/paper/portfolio")
def portfolio():
    c=conn()
    try:return state(c)
    finally:c.close()
@app.post("/api/paper/orders")
def order(req:Order):
    c=conn()
    try:
        s=state(c);sym=req.symbol.strip().upper();held=s["positions"].get(sym,{"qty":0,"avg":0})["qty"]
        decision=validate_order(req.side,req.quantity,req.price,s["cash"],held)
        if not decision.allowed: raise HTTPException(400,decision.reason)
        notional=req.quantity*req.price;p=s["positions"].get(sym,{"qty":0.0,"avg":0.0})
        if req.side.upper()=="BUY":
            p["avg"]=(p["qty"]*p["avg"]+notional)/(p["qty"]+req.quantity);p["qty"]+=req.quantity;s["cash"]-=notional
        else:
            p["qty"]-=req.quantity;s["cash"]+=notional
            if p["qty"]<1e-9:p={"qty":0.0,"avg":0.0}
        s["positions"][sym]=p;s["history"].append({"symbol":sym,"side":req.side.upper(),"qty":req.quantity,"price":req.price,"time":datetime.now(timezone.utc).isoformat()})
        save(c,s);return {"message":decision.reason,"portfolio":s}
    finally:c.close()
@app.post("/api/paper/reset")
def reset():
    c=conn()
    try:s={"cash":100000000,"positions":{},"history":[]};save(c,s);return {"status":"reset"}
    finally:c.close()
@app.post("/api/backtest")
def backtest(req:Backtest):
    random.seed(17);equity=req.starting_cash;peak=equity;maxdd=0;wins=0;gross_profit=0;gross_loss=0;trades=120
    for _ in range(trades):
        change=random.gauss(0.001,0.018);pnl=equity*0.01*change*10;equity+=pnl
        if pnl>0:wins+=1;gross_profit+=pnl
        else:gross_loss+=abs(pnl)
        peak=max(peak,equity);maxdd=max(maxdd,(peak-equity)/peak*100)
    return {"symbol":req.symbol.upper(),"trades":trades,"total_return_pct":round((equity/req.starting_cash-1)*100,2),"win_rate_pct":round(wins/trades*100,2),"profit_factor":round(gross_profit/gross_loss,2) if gross_loss else None,"max_drawdown_pct":round(maxdd,2)}
if (ROOT/"index.html").exists():
    app.mount("/assets",StaticFiles(directory=ROOT/"assets"),name="assets")
    from fastapi.responses import FileResponse
    @app.get("/")
    def dashboard():return FileResponse(ROOT/"index.html")
