
import os
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = "9138497497"


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/answer", methods=["POST"])
def answer():
    data = request.get_json(silent=True) or {}

    question = data.get("question")
    answer_text = data.get("answer")

    if not question or not answer_text:
        return jsonify({"error": "Missing data"}), 400

    if not TELEGRAM_BOT_TOKEN:
        return jsonify({"error": "Telegram token is not configured"}), 500

    message = (
        "❤️ Новый ответ от Оксаны!\n\n"
        f"Вопрос: {question}\n"
        f"Ответ: {answer_text}"
    )

    telegram_url = (
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    )

    try:
        response = requests.post(
            telegram_url,
            json={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": message
            },
            timeout=15
        )

        response.raise_for_status()

        result = response.json()

        if not result.get("ok"):
            return jsonify({"error": "Telegram delivery failed"}), 502

        return jsonify({"success": True})

    except requests.RequestException:
        app.logger.exception("Telegram request failed")
        return jsonify({"error": "Could not send Telegram message"}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
