from flask import Flask, render_template, request
import json

app = Flask(__name__)


# 首頁
@app.route("/")
def home():
    return render_template("home.html")


# 需求選擇頁
@app.route("/needs")
def needs():
    return render_template("index.html")


# 聊天頁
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

    return render_template("chat.html", needs=selected_needs)


# 啟動話芽
if __name__ == "__main__":
    print("🌱 話芽正在啟動！")
    app.run(debug=True)
