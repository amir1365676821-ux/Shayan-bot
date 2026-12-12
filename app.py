import os
import threading
import importlib.util
import logging
from pathlib import Path
from flask import Flask

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)

BOT_FILE = Path(__file__).parent / "bot-shayan-complete.py"

def run_bot():
    try:
        if not BOT_FILE.exists():
            raise FileNotFoundError(
                f"Bot file not found: {BOT_FILE}"
            )

        spec = importlib.util.spec_from_file_location(
            "shayan_bot",
            str(BOT_FILE)
        )

        bot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bot)

        if not hasattr(bot, "shayan_loop"):
            raise AttributeError(
                "Function shayan_loop() was not found"
            )

        logging.info("Starting Shayan bot...")
        bot.shayan_loop()

    except Exception:
        logging.exception("Bot stopped with an error")

@app.route("/")
def home():
    return "Shayan Bot Server is running!"

@app.route("/health")
def health():
    return {"status": "online"}

threading.Thread(
    target=run_bot,
    daemon=True,
    name="shayan-bot"
).start()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
)
