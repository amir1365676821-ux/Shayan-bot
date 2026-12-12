import os
import threading
import importlib.util
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Shayan Bot is running!"

def run_bot():
    spec = importlib.util.spec_from_file_location(
        "shayan_bot",
        "shayan-bot-complete.py"
    )
    bot = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bot)
    bot.shayan_loop()

threading.Thread(target=run_bot, daemon=True).start()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
  )
