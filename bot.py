cat > bot.py << 'ENDOFFILE'
import os, requests, time, json

BOT_TOKEN = os.getenv("AURORA_BOT_TOKEN")
API_URL = os.getenv("AURORA_API_URL", "http://localhost:8000")
BASE_URL = f"https://tapi.bale.ai/bot{BOT_TOKEN}"

def send(chat, text):
    try: requests.post(f"{BASE_URL}/sendMessage", json={"chat_id":chat,"text":text}, timeout=10)
    except: pass

def get_updates(offset=None):
    p = {"timeout":30}
    if offset: p["offset"] = offset
    try:
        r = requests.get(f"{BASE_URL}/getUpdates", params=p, timeout=35)
        return r.json().get("result", [])
    except: return []

def handle(cmd, chat):
    if cmd in ["/start","/help"]:
        send(chat, "AURORA Bot\n/advice\n/contract <symbol>\n/demo")
    elif cmd == "/advice":
        try:
            data = requests.get(f"{API_URL}/predictions", timeout=10).json()
            preds = data.get("predictions", [])
            msg = "Top Opportunities:\n"
            for p in sorted(preds, key=lambda x: x['Final_Score'], reverse=True)[:5]:
                msg += f"{p['contract_id']}: {p['action']} RProfit:{p['realistic_profit_toman']/10:,.0f}T\n"
            send(chat, msg)
        except Exception as e: send(chat, f"Error: {e}")
    elif cmd.startswith("/contract "):
        sym = cmd.split(" ",1)[1].strip().upper()
        try:
            data = requests.get(f"{API_URL}/predictions", timeout=10).json()
            for p in data.get("predictions", []):
                if p["contract_id"] == sym:
                    msg = f"{sym}\nMkt: {p['market_price']/10:,.0f}T\n{p['action']} DTE:{p['days_to_expiry']}\n"
                    send(chat, msg)
                    return
            send(chat, f"{sym} not found")
        except Exception as e: send(chat, f"Error: {e}")
    else:
        send(chat, "Unknown. /help")

def main():
    print("Bot started...")
    offset = 0
    while True:
        for upd in get_updates(offset):
            offset = upd["update_id"] + 1
            msg = upd.get("message")
            if msg and msg.get("text","").startswith("/"):
                handle(msg["text"].strip(), msg["chat"]["id"])
        time.sleep(1)

if __name__ == "__main__":
    main()
ENDOFFILE