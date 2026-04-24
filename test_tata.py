import yfinance as yf
print("TATAMOTORS.NS:", yf.Ticker("TATAMOTORS.NS").history(period="1d").empty)
print("TATAMOTORS.BO:", yf.Ticker("TATAMOTORS.BO").history(period="1d").empty)
print("ITC.NS:", yf.Ticker("ITC.NS").history(period="1d").empty)
print("ITC.BO:", yf.Ticker("ITC.BO").history(period="1d").empty)
