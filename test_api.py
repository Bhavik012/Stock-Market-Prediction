import requests

try:
    r = requests.get('http://localhost:5000/api/stocks/popular')
    print("Node API POPULAR:")
    for stock in r.json():
        print(f"  {stock['symbol']}: {stock.get('price')}")
except Exception as e:
    print("Node API popular error:", e)
