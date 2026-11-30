import os
import requests
import yfinance as yf

URL = os.environ["WEBAPP_URL"]

PAIRS = [
    "EURUSD", "GBPUSD", "AUDUSD", "NZDUSD", "USDCAD", "USDCHF",
    "EURGBP", "EURJPY", "GBPJPY", "AUDJPY", "NZDJPY", "CADJPY",
    "CHFJPY", "EURAUD", "EURCAD", "EURNZD", "GBPAUD", "GBPCAD",
    "GBPNZD", "AUDCAD", "AUDNZD", "NZDCAD", "AUDCHF", "CADCHF",
    "EURCHF", "GBPCHF", "NZDCHF", "USDJPY",
]  # palitan ng eksaktong 28 pairs mo

EMA_PERIOD = 20

def ema(series):
    return series.ewm(span=EMA_PERIOD, adjust=False).mean()

def score_for(series):
    # [-2] = huling sarado nang bar, hindi ang kasalukuyang gumagalaw
    e = ema(series).iloc[-2]
    c = series.iloc[-2]
    return 1 if c > e else -1  # PLACEHOLDER: palitan ng QAZ logic

for pair in PAIRS:
    t = yf.Ticker(pair + "=X")
    h1 = t.history(period="60d", interval="1h")["Close"].dropna()
    h4 = h1.resample("4h").last().dropna()
    d1 = t.history(period="1y", interval="1d")["Close"].dropna()

    for tf, series in [("1H", h1), ("4H", h4), ("1D", d1)]:
        if len(series) < EMA_PERIOD + 2:
            continue
        requests.get(URL, params={
            "pair": pair,
            "tf": tf,
            "score": score_for(series),
        }, timeout=20)
