
from flask import Flask, render_template, request, jsonify
import json
import random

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


# 話芽回覆系統
@app.route("/reply", methods=["POST"])
def reply():
    data = request.get_json(silent=True) or {}

    message = data.get("message", "")
    mode = data.get("mode", "auto")
    history = data.get("history", [])

    if not isinstance(message, str) or not message.strip():
        return jsonify({"reply": "可以多告訴我一點嗎？🌱"}), 400

    if not isinstance(history, list):
        history = []

    message = message.strip()

    # 判斷聊天方向
    if mode == "auto":
        if any(word in message for word in ["難過", "傷心", "委屈", "哭", "失落"]):
            mode = "comfort"
        elif any(word in message for word in ["練習", "聊天技巧", "怎麼開口"]):
            mode = "practice"
        elif any(word in message for word in ["整理", "不知道怎麼辦", "好亂"]):
            mode = "organize"
        elif any(word in message for word in ["建議", "怎麼辦", "該怎麼做"]):
            mode = "advice"
        else:
            mode = "companion"

    # 不同模式的回覆
    replies = {
        "comfort": [
            "聽起來這件事真的讓你不好受。願意多跟我說說嗎？",
            "你的感受值得被好好理解，不需要急著整理好一切。",
            "我聽見你的心情了。這件事最讓你在意的是哪個部分呢？"
        ],
        "companion": [
            "原來如此！後來又發生了什麼事呢？",
            "這聽起來滿有意思的！你當時是怎麼想的？",
            "我想多了解一點，這件事對你來說有什麼特別的地方？",
            "如果讓你用一句話形容當下的感受，你會怎麼說？"
        ],
        "practice": [
            "我們可以慢慢練習，不用一次就說得很完美。你想先練習哪種情境？",
            "試著從一個簡單的開放式問題開始，讓對話有延伸的空間。",
            "如果對方回答了，你可以接著問：「那你為什麼會這麼想呢？」"
        ],
        "organize": [
            "我們先不用急著解決。可以先把最困擾你的事情說出來。",
            "要不要先把事情分成「已經發生的」和「還沒確定的」？",
            "先抓出最重要的一件事，一步一步整理就好。"
        ],
        "advice": [
            "我們可以先看看有哪些可能性，再選擇適合你的方向。",
            "在做決定之前，可以先想想每個選擇可能帶來什麼結果。",
            "我可以陪你分析。你目前最在意的條件是什麼？"
        ]
    }

    # 嘗試參考上一段對話
    previous_user_messages = [
        item.get("content", "")
        for item in history[-6:]
        if isinstance(item, dict) and item.get("role") == "user"
        and isinstance(item.get("content", ""), str)
    ]

    if previous_user_messages and mode == "companion":
        previous = previous_user_messages[-1][:30]
        reply_text = random.choice([
            f"你剛才提到「{previous}」，我想知道後來有沒有新的發展？",
            "接著剛才的話題，你還有什麼想補充的嗎？",
            "我想繼續了解這件事，你覺得最重要的部分是什麼？"
        ])
    else:
        reply_text = random.choice(
            replies.get(mode, replies["companion"])
        )

    return jsonify({
        "reply": reply_text,
        "mode": mode
    })


# 啟動話芽
if __name__ == "__main__":
    print("🌱 話芽正在啟動！")
    app.run(debug=True)
