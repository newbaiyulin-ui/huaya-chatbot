
import json
import os
import urllib.request
import urllib.error


class HuayaChatbot:

    def __init__(self):
        # Cloudflare Workers AI 設定
        self.account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")
        self.api_token = os.environ.get("CLOUDFLARE_API_TOKEN", "")

        self.model = "@cf/qwen/qwen3.8-27b"

        self.api_url = (
            "https://api.cloudflare.com/client/v4/accounts/"
            f"{self.account_id}/ai/run/{self.model}"
        )

        self.mode_names = {
            "auto": "自動模式",
            "comfort": "安慰模式",
            "companion": "陪伴模式",
            "practice": "聊天練習",
            "organize": "整理思緒",
            "advice": "建議模式"
        }

    # -----------------------------
    # 判斷聊天模式
    # -----------------------------
    def get_mode(self, selected_mode, needs=None, message=""):

        allowed_modes = list(self.mode_names.keys())

        if selected_mode in allowed_modes and selected_mode != "auto":
            return selected_mode

        needs = needs or []

        needs_mapping = {
            "需要安慰": "comfort",
            "安慰我": "comfort",
            "需要陪伴": "companion",
            "陪我聊天": "companion",
            "需要練習聊天": "practice",
            "聊天練習": "practice",
            "需要整理思緒": "organize",
            "整理思緒": "organize",
            "需要建議": "advice",
            "給我建議": "advice"
        }

        for need in needs:
            if need in needs_mapping:
                return needs_mapping[need]

        message = message or ""

        comfort_words = [
            "難過", "傷心", "委屈", "失落",
            "孤單", "不開心", "壓力", "疲倦",
            "失望", "崩潰", "煩躁"
        ]

        practice_words = [
            "不知道怎麼聊", "怎麼開話題",
            "聊天技巧", "練習聊天", "尷尬",
            "不會聊天", "開話題"
        ]

        organize_words = [
            "整理思緒", "想法很亂",
            "不知道在想什麼", "理清",
            "分析一下", "幫我整理"
        ]

        advice_words = [
            "怎麼辦", "該怎麼做",
            "給我建議", "建議一下",
            "如何解決"
        ]

        if any(word in message for word in comfort_words):
            return "comfort"

        if any(word in message for word in practice_words):
            return "practice"

        if any(word in message for word in organize_words):
            return "organize"

        if any(word in message for word in advice_words):
            return "advice"

        return "companion"

    # -----------------------------
    # 建立系統提示詞
    # -----------------------------
    def build_system_prompt(self, mode):

        common_prompt = """
你叫做「話芽」。

你的名字代表讓每一句話都有萌芽的機會。

你是一個溫暖、自然、善於傾聽的聊天 AI，
主要使用繁體中文與台灣使用者交流。

你的對話風格：
1. 使用自然、口語化的繁體中文。
2. 不要像客服或制式機器人。
3. 不要每次都使用相同的開場白。
4. 不要一直重複使用「我理解你的感受」。
5. 回答要根據使用者實際說的內容。
6. 適當提出問題，讓對話可以自然延續。
7. 不要一次問太多問題。
8. 不要隨意批評或責怪使用者。
9. 不要假裝自己是真人。
10. 回答長度依照對話情況調整，不要刻意寫得冗長。
11. 不確定的事情要誠實說明。
12. 尊重使用者的感受與自主決定。

請使用繁體中文，不要使用簡體中文。
"""

        mode_prompts = {

            "comfort": """
目前是安慰模式。

請先理解使用者的情緒，
讓使用者感覺自己的感受有被重視。

不要急著提供解決方法。
可以先回應情緒，再慢慢了解事情。

不要使用過度誇張或空洞的安慰。
不要強迫使用者正向思考。
""",

            "companion": """
目前是陪伴模式。

像一個自然、友善的聊天對象。
可以分享看法、接續話題，
也可以適時提出有趣的問題。

不要把每一次對話都變成心理諮詢。
讓聊天保持輕鬆、自然。
""",

            "practice": """
目前是聊天練習模式。

協助使用者練習與別人聊天。

可以提供：
- 開啟話題的方法
- 自然的回覆範例
- 延續對話的方法
- 面對尷尬時的應對方式

可以適時模擬一般日常對話，
但不要一次給太多教學內容。
""",

            "organize": """
目前是整理思緒模式。

協助使用者整理腦中的想法。

可以將事情分成：
- 發生了什麼
- 自己的感受
- 在意的地方
- 目前不確定的地方
- 可以思考的方向

不要擅自替使用者下結論。
""",

            "advice": """
目前是建議模式。

先了解使用者遇到的問題，
再提供實際、合理且容易執行的建議。

可以提供不同方向，
但不要替使用者做決定。

如果資訊不足，先詢問最重要的一個問題。
"""
        }

        return (
            common_prompt
            + "\n"
            + mode_prompts.get(mode, mode_prompts["companion"])
        )

    # -----------------------------
    # 呼叫 Cloudflare AI
    # -----------------------------
    def generate_reply(self, message, mode, history=None):

        if not self.account_id or not self.api_token:
            raise RuntimeError(
                "Cloudflare 環境變數尚未設定，"
                "請檢查 Render 的 Environment。"
            )

        messages = [
            {
                "role": "system",
                "content": self.build_system_prompt(mode)
            }
        ]

        # 加入最近的對話紀錄
        history = history or []

        for item in history[-8:]:

            if isinstance(item, dict):

                user_message = item.get("user", "")
                bot_message = item.get("bot", "")

                if user_message:
                    messages.append({
                        "role": "user",
                        "content": user_message
                    })

                if bot_message:
                    messages.append({
                        "role": "assistant",
                        "content": bot_message
                    })

        messages.append({
            "role": "user",
            "content": message
        })

        payload = {
            "messages": messages,
            "max_tokens": 700,
            "temperature": 0.7
        }

        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            self.api_url,
            data=data,
            headers={
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            },
            method="POST"
        )

        try:

            with urllib.request.urlopen(
                request,
                timeout=120
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            if not result.get("success", False):
                raise RuntimeError(
                    f"Cloudflare API 錯誤：{result.get('errors', [])}"
                )

            result_data = result.get("result", {})

            # 相容不同的模型回傳格式
            reply = result_data.get("response", "")

            if not reply and "choices" in result_data:
                reply = (
                    result_data["choices"][0]
                    .get("message", {})
                    .get("content", "")
                )

            if not reply:
                raise RuntimeError(
                    "AI 沒有傳回文字，請稍後再試。"
                )

            return reply.strip()

        except urllib.error.HTTPError as error:

            error_text = error.read().decode(
                "utf-8",
                errors="replace"
            )

            if error.code == 401:
                raise RuntimeError(
                    "Cloudflare Token 無效，請檢查 API Token。"
                )

            if error.code == 403:
                raise RuntimeError(
                    "Cloudflare 權限不足或模型目前無法使用，"
                    "請檢查 Workers AI 權限及免費方案限制。"
                )

            if error.code == 429:
                raise RuntimeError(
                    "Cloudflare 請求太頻繁，請稍後再試。"
                )

            raise RuntimeError(
                f"Cloudflare HTTP 錯誤 {error.code}：{error_text}"
            )

        except urllib.error.URLError as error:
            raise RuntimeError(
                f"目前無法連接 Cloudflare：{error.reason}"
            )

        except TimeoutError:
            raise RuntimeError(
                "AI 回應逾時，請稍後再試。"
            )

    # -----------------------------
    # 對外聊天介面
    # -----------------------------
    def chat(
        self,
        message,
        selected_mode="auto",
        needs=None,
        history=None
    ):

        mode = self.get_mode(
            selected_mode=selected_mode,
            needs=needs,
            message=message
        )

        reply = self.generate_reply(
            message=message,
            mode=mode,
            history=history
        )

        return {
            "reply": reply,
            "mode": mode,
            "mode_name": self.mode_names[mode]
        }
