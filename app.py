
import os
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = "9138497497"

QUESTIONS = {
    "q1": "Я тебе ещё нравлюсь?",
    "q2": "Ты иногда скучаешь по нашим отношениям?",
    "q3": "Ты хотела бы попробовать всё заново?",
    "q4": "Ты бы хотела со мной ещё встречаться?"
}

ANSWERS = {
    "q1": ["Да", "Не знаю", "Нет"],
    "q2": ["Да", "Иногда", "Нет"],
    "q3": ["Да", "Не уверена", "Нет"],
    "q4": ["Да", "Мне нужно подумать", "Нет"]
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/answer", methods=["POST"])
def answer():
    data = request.get_json(silent=True) or {}
    question_id = data.get("question")
    selected_answer = data.get("answer")

    if question_id not in QUESTIONS:
        return jsonify({"error": "Некорректный вопрос"}), 400

    if selected_answer not in ANSWERS[question_id]:
        return jsonify({"error": "Некорректный ответ"}), 400

    if not TELEGRAM_BOT_TOKEN:
        return jsonify({"error": "Сервер не настроен"}), 500

    message = (
        "💗 Новый ответ от Оксаны!\n\n"
        f"❓ {QUESTIONS[question_id]}\n"
        f"💕 Ответ: {selected_answer}"
    )

    try:
        response = requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={"chat_id": TELEGRAM_CHAT_ID, "text": message},
            timeout=15
        )
        response.raise_for_status()

        if not response.json().get("ok"):
            return jsonify({"error": "Ошибка Telegram"}), 502

        return jsonify({"success": True})

    except requests.RequestException:
        app.logger.exception("Telegram notification failed")
        return jsonify({"error": "Не удалось отправить ответ"}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
