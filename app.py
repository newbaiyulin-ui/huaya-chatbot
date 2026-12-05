from flask import Flask, render_template, request, jsonify, session
import json
import os

from chatbot import HuayaChatbot

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "huaya-local-secret-key"
)

chatbot = HuayaChatbot()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/needs")
def needs():
    return render_template("index.html")


@app.route("/chat", methods=["GET", "POST"])
def chat():
    selected_needs = []

    if request.method == "POST":
        needs_text = request.form.get("needs", "[]")

        try:
            selected_needs = json.loads(needs_text)

            if not isinstance(selected_needs, list):
                selected_needs = []

        except (json.JSONDecodeError, TypeError):
            selected_needs = []

    session["needs"] = selected_needs

    # 每次進入聊天頁，建立新的對話紀錄
    session["history"] = []

    return render_template(
        "chat.html",
        needs=selected_needs
    )


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}

    message = data.get("message", "").strip()
    selected_mode = data.get("mode", "auto")

    if not message:
        return jsonify({
            "error": "請先輸入訊息"
        }), 400

    allowed_modes = [
        "auto",
        "comfort",
        "companion",
        "practice",
        "organize",
        "advice"
    ]

    if selected_mode not in allowed_modes:
        selected_mode = "auto"

    history = session.get("history", [])

    result = chatbot.chat(
    message=message,
    selected_mode=selected_mode,
    needs=session.get("needs", []),
    history=history
)

    history.append({
        "user": message,
        "bot": result["reply"]
    })

    # 只保留最近 10 組對話
    session["history"] = history[-10:]

    return jsonify(result)


if __name__ == "__main__":
    print("話芽正在啟動！")
    app.run(debug=True)
