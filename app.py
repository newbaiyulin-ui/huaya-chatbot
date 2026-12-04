
from flask import Flask, render_template, request, jsonify
import json
import random

app = Flask(__name__)


# =========================
# 頁面路由
# =========================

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

    return render_template("chat.html", needs=selected_needs)


# =========================
# 自動判斷聊天模式
# =========================

def detect_mode(message, selected_needs):

    text = message.lower()

    # 優先依照當前訊息判斷
    if any(word in text for word in [
        "難過", "傷心", "委屈", "失落", "不開心",
        "孤單", "壓力", "疲倦", "好累"
    ]):
        return "comfort"

    if any(word in text for word in [
        "怎麼辦", "建議", "該不該", "如何解決"
    ]):
        return "advice"

    if any(word in text for word in [
        "練習聊天", "不知道怎麼聊", "開話題"
    ]):
        return "practice"

    if any(word in text for word in [
        "整理心情", "想不清楚", "思緒很亂"
    ]):
        return "organize"

    # 再參考最初選擇的需求
    needs_text = " ".join(selected_needs)

    if "需要安慰" in needs_text:
        return "comfort"

    if "需要陪伴" in needs_text:
        return "companion"

    if "練習聊天" in needs_text:
        return "practice"

    if "整理心情" in needs_text:
        return "organize"

    if "需要建議" in needs_text:
        return "advice"

    return "companion"


# =========================
# 判斷訊息主題
# =========================

def detect_topic(message):

    topics = {
        "school": ["學校", "考試", "成績", "老師", "同學", "作業", "讀書"],
        "friend": ["朋友", "友情", "吵架", "冷戰", "相處"],
        "love": ["喜歡", "告白", "曖昧", "感情", "暗戀"],
        "family": ["家人", "父母", "爸爸", "媽媽", "家庭"],
        "hobby": ["遊戲", "動漫", "音樂", "電影", "興趣"],
        "daily": ["今天", "早上", "晚上", "吃飯", "睡覺", "放學"]
    }

    for topic, words in topics.items():
        if any(word in message for word in words):
            return topic

    return "general"


# =========================
# 產生回覆
# =========================

def generate_reply(message, mode, history):

    text = message.strip()
    topic = detect_topic(text)

    previous_user_messages = [
        item.get("content", "")
        for item in history
        if item.get("role") == "user"
    ]

    previous_bot_messages = [
        item.get("content", "")
        for item in history
        if item.get("role") == "assistant"
    ]

    # 判斷是否為簡短回答
    short_answers = ["是", "不是", "對", "沒有", "有", "不知道", "還好"]

    is_short = text in short_answers or len(text) <= 3

    # 安慰模式
    if mode == "comfort":

        replies = [
            "聽起來這件事讓你有些不好受。你願意多說一點發生了什麼嗎？🌷",
            "先不用急著解決所有事情，我們可以慢慢來。你現在最在意的是哪個部分？",
            "我想先了解你的感受，而不是急著告訴你應該怎麼做。這件事困擾你多久了？",
            "有些事情真的需要時間消化。你覺得最難接受的地方是什麼呢？"
        ]

        return random.choice(replies)

    # 陪伴模式
    if mode == "companion":

        topic_replies = {
            "school": [
                "聽起來今天和學校有關的事情不少呢！你最想分享哪一件？",
                "學校生活有時候真的很豐富。這件事是今天才發生的嗎？"
            ],
            "friend": [
                "朋友之間的相處有很多值得聊的地方。你們平常也是這樣相處嗎？",
                "我想多了解你們的故事，這件事後來怎麼發展了？"
            ],
            "love": [
                "感情的事情常常有很多細節。你最在意的是對方的想法，還是自己的感受呢？",
                "聽起來這件事對你有特別的意義。你們平常會聊天嗎？"
            ],
            "family": [
                "家庭相處有時候也有很多不同的感受。你想從哪個部分開始聊？",
                "這件事對你來說重要嗎？可以多分享一點。"
            ],
            "hobby": [
                "這個話題感覺很有趣！你最喜歡它的哪個部分？",
                "原來你對這方面有興趣！最近有沒有什麼新發現？"
            ],
            "daily": [
                "這就是日常生活中的小故事呢！後來還發生了什麼？",
                "聽起來是你今天生活的一部分。你對這件事有什麼感覺？"
            ],
            "general": [
                "我想多了解你的想法。你為什麼會突然想到這件事？",
                "這個話題可以慢慢聊。你最想從哪個部分開始？",
                "如果讓你用幾句話形容這件事，你會怎麼說？",
                "我想聽聽你的看法，你自己是怎麼想的呢？"
            ]
        }

        if is_short:
            return random.choice([
                "可以再多告訴我一點嗎？我想知道你的想法。",
                "嗯嗯，我在聽。你願意再分享一些細節嗎？",
                "沒關係，我們慢慢聊。你還有其他想法嗎？"
            ])

        return random.choice(topic_replies[topic])

    # 聊天練習模式
    if mode == "practice":

        replies = [
            "如果我是你的同學，我會好奇地問：「然後呢？後來發生什麼事？」試著接著回答看看！💬",
            "我們換個方式練習！你可以先分享一件今天發生的小事，再試著問對方一個相關問題。",
            "很棒，我們繼續練習。如果對方也分享自己的經驗，你覺得可以怎麼接話？",
            "假設現在正在和新朋友聊天，你會想問對方什麼問題？"
        ]

        return random.choice(replies)

    # 心情整理模式
    if mode == "organize":

        questions = [
            "我們先把事情拆開來看。這件事最讓你在意的是什麼？🍃",
            "如果把你的感受分成期待、擔心和失望，你覺得哪一種比較接近現在的心情？",
            "你覺得這件事是自己能控制的，還是有些部分取決於別人？",
            "如果先不考慮別人的看法，你自己真正希望事情怎麼發展？"
        ]

        return random.choice(questions)

    # 建議模式
    if mode == "advice":

        replies = [
            "我們可以先看看有哪些可能的做法。你目前想到的第一個方法是什麼？🌻",
            "或許可以先列出事情的幾個選擇，再比較每個選擇可能帶來的結果。你覺得呢？",
            "我想先了解一下，你最希望改善的是哪個部分？",
            "除了目前想到的方法之外，有沒有一個比較小、比較容易開始的步驟？"
        ]

        return random.choice(replies)

    return "我們可以慢慢聊。你願意再多分享一些嗎？🌱"


# =========================
# 聊天 API
# =========================

@app.route("/reply", methods=["POST"])
def reply():

    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()
    mode = str(data.get("mode", "auto"))

    selected_needs = data.get("needs", [])
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "請輸入訊息"}), 400

    if not isinstance(selected_needs, list):
        selected_needs = []

    if not isinstance(history, list):
        history = []

    # 只保留最近 8 則訊息
    history = [
        item for item in history[-8:]
        if isinstance(item, dict)
        and item.get("role") in ["user", "assistant"]
    ]

    if mode == "auto":
        mode = detect_mode(message, selected_needs)

    valid_modes = [
        "comfort", "companion",
        "practice", "organize", "advice"
    ]

    if mode not in valid_modes:
        mode = "companion"

    answer = generate_reply(message, mode, history)

    return jsonify({
        "reply": answer,
        "mode": mode
    })


# =========================
# 啟動話芽
# =========================

if __name__ == "__main__":
    print("🌱 話芽正在啟動！")
    app.run(debug=True)
