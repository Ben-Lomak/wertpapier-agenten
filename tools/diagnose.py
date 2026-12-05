"""Letzte Kursdaten roh anzeigen:  python -m tools.diagnose EUNL.DE ALV.DE AAPL
Mit MARKET als erstem Argument: aufbereitete Daten wie im Live-Lauf, für die folgenden Ticker."""
import sys
from datetime import date, timedelta

import yfinance as yf

if sys.argv[1] == "MARKET":
    from bots import runner
    from bots.data import load_market
    cfg = runner.load_config()
    tick = runner.all_tickers(cfg, runner.universes(cfg))
    md = load_market(tick, start=(date.today() - timedelta(days=60)).strftime("%Y-%m-%d"))
    show = sys.argv[2:]
    txt = "\n".join([
        "INDEX:", str(list(md.dates[-8:])),
        "TRADED:", md.traded[show].tail(8).to_string(),
        "OPEN EUR:", md.open[show].tail(8).round(3).to_string(),
        "CLOSE EUR:", md.close[show].tail(8).round(3).to_string(),
        "Spalte vorhanden: " + str({t: t in md.close.columns for t in show}),
    ])
else:
    raw = yf.download(sys.argv[1:], period="10d", auto_adjust=False, progress=False, group_by="column")
    txt = raw[["Open", "Close"]].tail(8).round(3).to_string()
print(txt)
open("reports/diagnose.txt", "w").write(txt + "\n")
