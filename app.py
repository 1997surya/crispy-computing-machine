from flask import Flask, request
from binance.um_futures import UMFutures
import requests, time, threading

app = Flask(__name__)

# === CONFIG ===
API_KEY = 'y5NT4zMxEQxMMTgwWO6oN5NWzaMsilNT4v3jKQOEmROX0Eli9KS0kjV0kXaYMnBe'
API_SECRET = 'IBLpKSFqs1almIxqN98tQtpAtcFPLTool4GEf2UXe5c6iSVIC3uf10ZVTMbfXXx2'
TELEGRAM_TOKEN = '8528808178:AAECGfV9O65Oc0PNHFLN-c_-ayjcaWsohv4'
TELEGRAM_CHAT_ID = '1345679310'
SYMBOL = 'BTCUSDT'

client = UMFutures(key=API_KEY, secret=API_SECRET)

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(url, data={'chat_id': TELEGRAM_CHAT_ID, 'text': msg})

def calc_ofi(trades):
    return sum([float(t['q']) if t['m'] else -float(t['q']) for t in trades])

def calc_qi(book):
    bids = sum([float(b[1]) for b in book['bids'][:5]])
    asks = sum([float(a[1]) for a in book['asks'][:5]])
    return (bids - asks) / (bids + asks) if (bids + asks) > 0 else 0

def run_strategy():
    while True:
        try:
            trades = client.agg_trades(symbol=SYMBOL, limit=200)
            book = client.depth(symbol=SYMBOL, limit=10)
            ofi = calc_ofi(trades)
            qi = calc_qi(book)
            if abs(qi) > 0.3 and ofi * qi > 0:
                side = "LONG" if qi > 0 else "SHORT"
                send_telegram(f"🎯 AlphaFlow Signal\n📈 {side}\nOFI: {ofi:.0f}\nQI: {qi:.2f}")
            time.sleep(5)
        except Exception as e:
            send_telegram(f"❌ Error: {str(e)}")
            time.sleep(10)

@app.route('/')
def home():
    return "AlphaFlow MicroEdge Bot is running."

# Jalankan bot di thread terpisah
threading.Thread(target=run_strategy, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
