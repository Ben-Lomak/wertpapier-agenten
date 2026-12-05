"""Letzte Kursdaten roh anzeigen:  python -m tools.diagnose EUNL.DE ALV.DE AAPL
Mit MARKET als erstem Argument: aufbereitete Daten wie im Live-Lauf, für die folgenden Ticker."""
import sys
from datetime import date, timedelta

import yfinance as yf

if sys.argv[1] == "REPLAY":
    # REPLAY <depot> <ab_datum>: Depotstand laden und Tage ab Datum mit Ausgaben nachrechnen (ohne zu speichern)
    import copy
    from bots import runner, engine
    from bots.data import load_market
    from bots.portfolio import Portfolio
    cfg = runner.load_config(); unis = runner.universes(cfg)
    md = load_market(runner.all_tickers(cfg, unis), start=(date.today() - timedelta(days=500)).strftime("%Y-%m-%d"))
    p = Portfolio.load("state", sys.argv[2])
    p.last_date = sys.argv[3]
    p.equity_curve = [e for e in p.equity_curve if e[0] <= sys.argv[3]]
    lines = [f"Start pending: {p.pending}"]
    for i, d in enumerate(md.dates):
        if d.strftime("%Y-%m-%d") <= sys.argv[3]:
            continue
        t = p.pending[0]["ticker"] if p.pending else None
        if t:
            lines.append(f"{d:%Y-%m-%d} vor Ausführung: traded={md.traded.iloc[i].get(t)} open={md.open.iloc[i].get(t)} cash={p.cash}")
        engine.step(p, md, i, cfg, unis[p.agent])
        lines.append(f"{d:%Y-%m-%d} danach: trades={p.trades[-1:]} pending={p.pending} cash={round(p.cash, 2)}")
    if len(sys.argv) > 4 and sys.argv[4] == "SAVE":
        p.save("state")
        lines.append("Depot gespeichert.")
    txt = "\n".join(lines)
elif sys.argv[1] == "MARKET":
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
