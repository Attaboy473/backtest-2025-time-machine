"""
Backtest2025 V2 — "Time Machine" Scoring Engine
Filter BUY only + TP projection + gaya trading + estimasi hari
"""
import math, yfinance as yf, pandas as pd, numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
from ta.trend import MACD, ADXIndicator, EMAIndicator, SMAIndicator
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.volatility import BollingerBands, AverageTrueRange
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

app = FastAPI(title="Backtest2025 — Time Machine V2")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

TICKERS = [
    "BBCA","BBRI","BMRI","TLKM","ASII","BBNI","UNVR","GOTO","ANTM","ADRO","ICBP","MDKA",
    "INDF","CPIN","KLBF","UNTR","PTBA","BRIS","ISAT","INCO","EXCL","SIDO",
    "ARTO","HRUM","NCKL","BRMS","SMGR","PWON","TOWR","DSSA","AMRT","ACES",
    "MAPI","INTP","MEDC","PGAS","BSDE","CTRA","ERAA","BRPT","CUAN","BUKA"
]

def safe(v, d=0.0):
    try: f=float(v); return d if (math.isnan(f) or math.isinf(f)) else f
    except: return d

DATA_CACHE = {}
IHsgDATA = None

def init_cache():
    global DATA_CACHE, IHsgDATA
    if DATA_CACHE: return
    print("📥 Download data 42 emiten + IHSG...")
    with ThreadPoolExecutor(8) as pool:
        futures = {}
        for k in TICKERS:
            futures[pool.submit(lambda c=k: yf.Ticker(f"{c}.JK").history(start="2024-01-01", end="2026-02-01", auto_adjust=True))] = k
        for f in as_completed(futures):
            k = futures[f]
            try:
                df = f.result()
                if df is not None and len(df) >= 80:
                    if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
                    df.index = df.index.tz_localize(None) if df.index.tz is not None else df.index
                    DATA_CACHE[k] = df
            except: pass
    df_i = yf.download("^JKSE", start="2024-01-01", end="2026-02-01", auto_adjust=True, progress=False)
    if isinstance(df_i.columns, pd.MultiIndex): df_i.columns = df_i.columns.get_level_values(0)
    df_i.index = df_i.index.tz_localize(None) if df_i.index.tz is not None else df_i.index
    IHsgDATA = df_i
    print(f"✅ {len(DATA_CACHE)} emiten + IHSG siap")


def calc_score_with_tp(close, high, low, volume):
    """Scoring engine + gaya trading + TP projection."""
    n = len(close)
    if n < 60: return None
    latest = safe(close[-1])
    if latest <= 0: return None
    try:
        ma20 = safe(SMAIndicator(pd.Series(close),20).sma_indicator().iloc[-1])
        ma50 = safe(SMAIndicator(pd.Series(close),50).sma_indicator().iloc[-1])
        rsi = safe(RSIIndicator(pd.Series(close),14).rsi().iloc[-1],50)
        bb = BollingerBands(pd.Series(close),20,2)
        bb_u = safe(bb.bollinger_hband().iloc[-1]); bb_l = safe(bb.bollinger_lband().iloc[-1])
        bb_pos = safe((latest-bb_l)/(bb_u-bb_l)*100,50) if bb_u > bb_l else 50
        macd_i = MACD(pd.Series(close),26,12,9)
        ml = safe(macd_i.macd().iloc[-1]); ms = safe(macd_i.macd_signal().iloc[-1])
        mh = safe(macd_i.macd_diff().iloc[-1])
        atr = safe(AverageTrueRange(pd.Series(high),pd.Series(low),pd.Series(close),14).average_true_range().iloc[-1])
        atr_pct = safe(atr/latest*100)
        st = safe(StochasticOscillator(pd.Series(high),pd.Series(low),pd.Series(close),14,3).stoch().iloc[-1],50)
        adx = safe(ADXIndicator(pd.Series(high),pd.Series(low),pd.Series(close),14).adx().iloc[-1],20)
        ema20 = safe(EMAIndicator(pd.Series(close),20).ema_indicator().iloc[-1])
        va = safe(np.mean(volume[-20:])); vn = safe(volume[-1])
        vr = safe(vn/va) if va > 0 else 1.0
        avg_val = va * latest
    except: return None

    tek = 0
    if latest > ma20: tek += 13
    if ma20 > ma50: tek += 12
    if 40 <= rsi <= 70: tek += 15
    elif 30 <= rsi < 40: tek += 8
    elif rsi > 70: tek += 5
    else: tek += 3
    tek += 15 if (ml>ms and mh>0) else (10 if ml>ms else (5 if ml>0 else 0))
    tek += 10 if 20<=bb_pos<=80 else 4
    tek += 10 if 1<=atr_pct<=4 else (5 if atr_pct<1 else 3)
    tek += 10 if 20<=st<=80 else (5 if st<20 else 4)
    tek += 10 if adx>=25 else (6 if adx>=20 else 2)
    if latest > ema20: tek += 5
    tek += 10 if vr>=1.3 else (6 if vr>=0.7 else 2)

    mom = 0
    ranges_hilo = np.array([high[i]-low[i] for i in range(n)])
    if n>=7 and ranges_hilo[-1] <= np.min(ranges_hilo[-7:]): mom += 25
    bbw = safe((bb_u-bb_l)/((bb_u+bb_l)/2)*100)
    if bbw>3 and latest>ma20: mom += 20
    v5 = safe(np.mean(volume[-5:])); v10 = safe(np.mean(volume[-10:-5]))
    if v10>0 and v5/v10>1.5: mom += 20
    r5 = safe((close[-1]/close[-6]-1)*100) if n>=6 else 0
    r20 = safe((close[-1]/close[-21]-1)*100) if n>=21 else 0
    mom += 15 if r5>3 else (8 if r5>0 else (4 if r5>-3 else 0))
    mom += 10 if r20>5 else (5 if r20>0 else 0)
    if n>=20 and close[-1]>np.max(close[-20:])*.95: mom += 10

    total = min(tek,100) + min(mom,100)
    if total >= 190: rec = "STRONG BUY"
    elif total >= 150: rec = "BUY"
    elif total >= 110: rec = "HOLD"
    elif total >= 70: rec = "WATCH"
    else: rec = "AVOID"
    if avg_val < 500e6 and rec in ("STRONG BUY","BUY"): rec = "HOLD"

    # ─── Gaya Trading ───
    if atr_pct < 1.5: gaya = "Intraday / Scalping"
    elif atr_pct < 4: gaya = "Swing (2-10 hari)"
    else: gaya = "Position (>2 minggu)"

    # ─── Proyeksi TP: ATR-based Conservative ───
    # SL = 1.5x ATR di bawah entry (stop loss berdasarkan volatilitas, bukan support)
    atr_val = atr
    sl = round(latest - atr_val * 1.5)
    # TP = kelipatan ATR di atas entry (target lebih dekat → lebih realistis)
    if atr_val > 0 and latest > 0:
        tp1 = round(latest + atr_val * 1.0)   # 1x ATR ≈ 2-3 hari
        tp2 = round(latest + atr_val * 1.8)   # 1.8x ATR ≈ 4-6 hari
        tp3 = round(latest + atr_val * 2.5)   # 2.5x ATR ≈ 7-10 hari
        tp1_pct = round((tp1/latest - 1) * 100, 1)
        tp2_pct = round((tp2/latest - 1) * 100, 1)
        tp3_pct = round((tp3/latest - 1) * 100, 1)
        sl_pct = round((sl/latest - 1) * 100, 1)
        est_tp1 = max(1, round((tp1 - latest) / atr_val))
        est_tp2 = max(2, round((tp2 - latest) / atr_val))
        est_tp3 = max(3, round((tp3 - latest) / atr_val))
    else:
        tp1 = tp2 = tp3 = latest
        tp1_pct = tp2_pct = tp3_pct = sl_pct = 0
        est_tp1 = est_tp2 = est_tp3 = 0

    # Support tetap pakai Bollinger untuk referensi
    support = round(min(bb_l, safe(np.min(low[-20:]))) if bb_l > 0 else (latest - atr_val * 2))
    resistance = round(max(bb_u, safe(np.max(high[-20:]))) if bb_u > 0 else (latest + atr_val * 2))

    # Range entry rekomendasi: di antara support dan MA20 (area akumulasi bagus)
    entry_bawah = round(max(support, ma50))
    entry_atas = round(min(ma20, resistance))

    return {
        "score": total, "tek": min(tek,100), "mom": min(mom,100),
        "rec": rec, "price": round(latest),
        "ma20": round(ma20), "ma50": round(ma50), "rsi": round(rsi,1),
        "adx": round(adx,1), "atr_pct": round(atr_pct,1), "vr": round(vr,2),
        "bb_pos": round(bb_pos,1),
        "gaya": gaya, "atr_val": round(atr),
        "support": round(support), "resistance": round(resistance),
        "entry_bawah": entry_bawah, "entry_atas": entry_atas,
        "sl": sl, "sl_pct": sl_pct,
        "tp1": tp1, "tp1_pct": tp1_pct, "est_tp1": est_tp1,
        "tp2": tp2, "tp2_pct": tp2_pct, "est_tp2": est_tp2,
        "tp3": tp3, "tp3_pct": tp3_pct, "est_tp3": est_tp3,
    }


def forward_return(kode, eval_date, horizon=20):
    df = DATA_CACHE.get(kode)
    if df is None: return None
    fwd = df[df.index > eval_date]
    if len(fwd) < horizon: return None
    price_at_eval = safe(df[df.index <= eval_date]["Close"].values[-1])
    if price_at_eval <= 0: return None
    max_price = safe(fwd["High"].values[:horizon].max())
    min_price = safe(fwd["Low"].values[:horizon].min())
    fwd_close = safe(fwd["Close"].values[horizon - 1])
    end_date = fwd.index[horizon - 1]  # tanggal akhir range
    ret = safe((fwd_close / price_at_eval - 1) * 100)
    max_ret = safe((max_price / price_at_eval - 1) * 100)
    # Check if any TP level was hit (pake TP score-based, bukan fixed 3/6/10%)
    tp1_hit = max_price >= price_at_eval * 1.02   # TP1 konservatif
    tp2_hit = max_price >= price_at_eval * 1.04   # TP2
    tp3_hit = max_price >= price_at_eval * 1.06   # TP3
    return {
        "price_at_eval": round(price_at_eval), "price_fwd": round(fwd_close),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "ret_pct": round(ret, 2), "max_ret_pct": round(max_ret, 2),
        "horizon": horizon, "win": ret > 0,
        "max_price": round(max_price), "min_price": round(min_price),
        "tp1_hit": tp1_hit, "tp2_hit": tp2_hit, "tp3_hit": tp3_hit,
    }


@app.on_event("startup")
async def startup():
    init_cache()


@app.get("/api/dates")
async def available_dates():
    all_dates = sorted(set().union(*[set(df.index.tolist()) for df in DATA_CACHE.values()]))
    dates_2025 = [d.strftime("%Y-%m-%d") for d in all_dates if pd.Timestamp("2025-01-01") <= d <= pd.Timestamp("2025-12-31")]
    return {"dates": dates_2025[::2]}


@app.get("/api/screen")
async def screen_date(date: str = Query(...), horizon: str = Query("20")):
    """Screen all tickers, filter BUY only, return TP projections."""
    horizons = [int(h.strip()) for h in horizon.split(",") if h.strip()]
    if not horizons: horizons = [20]
    eval_date = pd.Timestamp(date)
    results = []

    for k, df in DATA_CACHE.items():
        mask = df.index <= eval_date
        if mask.sum() < 60: continue
        close = df[mask]["Close"].values
        high = df[mask]["High"].values
        low = df[mask]["Low"].values
        vol = df[mask]["Volume"].values
        sc = calc_score_with_tp(close, high, low, vol)
        if sc is None: continue
        if sc["rec"] not in ("STRONG BUY", "BUY"): continue
        # Forward returns for all horizons
        fwd_all = {}
        for h in horizons:
            fwd = forward_return(k, eval_date, h)
            if fwd: fwd_all[str(h)] = fwd
        results.append({**sc, "kode": k, "fwd": fwd_all, "date": date, "horizons": horizons})

    results.sort(key=lambda x: x["score"], reverse=True)

    ihsg_rets = {}
    if IHsgDATA is not None:
        ihsg_mask = IHsgDATA.index <= eval_date
        if ihsg_mask.sum() > 0:
            for h in horizons:
                ihsg_price = safe(IHsgDATA[ihsg_mask]["Close"].values[-1])
                ihsg_fwd = IHsgDATA[IHsgDATA.index > eval_date]
                if len(ihsg_fwd) >= h:
                    ihsg_rets[str(h)] = round(safe((safe(ihsg_fwd["Close"].values[h-1]) / ihsg_price - 1) * 100), 2)

    return {
        "date": date,
        "horizons": horizons,
        "ihsg_returns": ihsg_rets,
        "count": len(results),
        "data": results,
    }


static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    init_cache()
    print("🚀 Backtest2025 V2 → http://localhost:8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
