
import json
import urllib.request
import urllib.error


class HuayaChatbot:

    def __init__(self):
        self.model = "qwen2.5:1.5b"
        self.api_url = "http://127.0.0.1:11434/api/chat"

        self.mode_names = {
            "auto": "自動模式",
            "comfort": "安慰模式",
            "companion": "陪伴模式",
            "practice": "聊天練習",
            "organize": "整理思緒",
            "advice": "建議模式"
        }

        self.need_mapping = {
            "需要安慰": "comfort",
            "安慰": "comfort",
            "需要陪伴": "companion",
            "陪伴": "companion",
            "練習聊天": "practice",
            "聊天練習": "practice",
            "整理心情": "organize",
            "整理思緒": "organize",
            "需要建議": "advice",
            "建議": "advice",
            "隨意聊天": "auto"
        }

        self.mode_instructions = {
            "auto": "自然地與使用者交流，根據問題內容給出切題的回答。",
            "comfort": "以溫柔、理解的方式回應，先接住使用者的感受，不要急著說教。",
            "companion": "像自然的聊天夥伴一樣交流，可以輕鬆延續話題，不要一直反問。",
            "practice": "協助使用者練習聊天，可以示範自然的開場白、延伸問題和對話方式。",
            "organize": "協助使用者整理想法，把複雜的事情分成容易理解的小部分。",
            "advice": "根據使用者提供的情況分析問題，提出實際、可行的建議，不要擅自假設。",
        }

    def get_mode(self, selected_mode, needs=None):

        if selected_mode in self.mode_names and selected_mode != "auto":
            return selected_mode

        for need in (needs or []):
            need = str(need)

            for label, mode in self.need_mapping.items():
                if label in need and mode != "auto":
                    return mode

        return "auto"

    def build_system_prompt(self, mode, needs=None):

        instruction = self.mode_instructions.get(
            mode,
            self.mode_instructions["auto"]
        )

        needs_text = "、".join(
            str(item) for item in (needs or [])
        )

        return f"""
你是「話芽」，一個使用繁體中文交流的 AI 聊天夥伴。

你的核心任務：
1. 認真理解使用者每一次輸入的真正意思。
2. 回答必須與使用者提出的問題有直接關聯。
3. 不要只重複固定句子，也不要每次都反問使用者。
4. 如果使用者提出知識問題，請直接回答並適當解釋。
5. 如果使用者分享生活事件，請針對事件內容回應。
6. 如果資訊不足，可以詢問必要的細節。
7. 使用自然、親切的繁體中文。
8. 不要假裝自己是真人，也不要編造使用者沒有說過的事情。
9. 回答以清楚、自然為主，不需要每次都寫得很長。
10. 尊重使用者，不批評、不嘲笑。

目前聊天模式：{self.mode_names[mode]}

這個模式的回應方式：
{instruction}

使用者最初選擇的需求：
{needs_text if needs_text else "沒有特別指定"}

請根據以上設定，自然地與使用者交流。
"""

    def generate_reply(self, message, mode, history=None, needs=None):

        messages = [
            {
                "role": "system",
                "content": self.build_system_prompt(mode, needs)
            }
        ]

        # 加入最近的聊天紀錄
        for item in (history or [])[-10:]:

            if isinstance(item, dict):

                user_text = item.get("user", "")
                bot_text = item.get("bot", "")

                if user_text:
                    messages.append({
                        "role": "user",
                        "content": user_text
                    })

                if bot_text:
                    messages.append({
                        "role": "assistant",
                        "content": bot_text
                    })

        # 加入這次使用者的訊息
        messages.append({
            "role": "user",
            "content": message
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_ctx": 2048
            }
        }

        request_data = json.dumps(
            payload,
            ensure_ascii=False
        ).encode("utf-8")

        req = urllib.request.Request(
            self.api_url,
            data=request_data,
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=180) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            reply = result.get("message", {}).get("content", "").strip()

            if not reply:
                raise RuntimeError("AI 沒有產生文字回覆")

            return reply

        except urllib.error.URLError as error:

            raise RuntimeError(
                "無法連接本機 AI，請確認 Ollama 正在執行。"
            ) from error

        except TimeoutError as error:

            raise RuntimeError(
                "AI 回應時間過長，請稍後再試。"
            ) from error

    def chat(
        self,
        message,
        selected_mode="auto",
        needs=None,
        history=None
    ):

        mode = self.get_mode(
            selected_mode,
            needs
        )

        reply = self.generate_reply(
            message=message,
            mode=mode,
            history=history,
            needs=needs
        )

        return {
            "reply": reply,
            "mode": mode,
            "mode_name": self.mode_names.get(
                mode,
                "自動模式"
            )
        }

