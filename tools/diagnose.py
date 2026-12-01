"""Letzte Kursdaten roh anzeigen:  python -m tools.diagnose EUNL.DE ALV.DE AAPL"""
import sys

import yfinance as yf

raw = yf.download(sys.argv[1:], period="10d", auto_adjust=False, progress=False, group_by="column")
txt = raw[["Open", "Close"]].tail(8).round(3).to_string()
print(txt)
open("reports/diagnose.txt", "w").write(txt + "\n")
