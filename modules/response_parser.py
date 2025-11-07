# response_parser.py
"""
语音输入 + Cloudflare Workers AI 回答模块
---------------------------------------
功能：
1. 调用 voice_input 获取用户语音输入
2. 使用 Cloudflare Workers AI 调用大模型（免费）
3. 输出模型回答（命令行 + 返回文本）
"""

import requests
from modules.voice_input import VoiceInput


class ResponseParser:
    def __init__(self, account_id: str, api_token: str, model_name="@cf/meta/llama-3-8b-instruct"):
        """
        初始化
        :param account_id: Cloudflare 账户ID
        :param api_token: Cloudflare API Token
        :param model_name: 使用的模型
        """
        self.account_id = account_id
        self.api_token = api_token
        self.model_name = model_name

        # Cloudflare AI Endpoint
        self.api_url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model_name}"

        # 请求头
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }

    def get_model_response(self, prompt: str) -> str:
        """
        调用 Cloudflare Workers AI 模型
        :param prompt: 用户输入
        :return: 模型回答文本
        """
        print("正在调用 Cloudflare Workers AI 生成回答...")


        payload = {
            "messages": [
                {"role": "system", "content": "你是一个中文智能语音助手，请用简洁自然的中文回答用户。"},
                {"role": "user", "content": prompt}
            ]
        }
        try:
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=60)
            response.raise_for_status()
            data = response.json()

            # Cloudflare返回格式通常是 {"result": {"response": "..."}, ...}
            answer = data.get("result", {}).get("response", "（未获取到模型回答）")

            print("模型回答：", answer)
            return answer.strip()

        except requests.exceptions.RequestException as e:
            print(f"网络或API错误：{e}")
            return "（模型请求失败，请检查网络连接或Token）"

        except Exception as e:
            print(f"解析响应时出错：{e}")
            return "（模型返回内容解析失败）"

    def run_once(self):
        """
        整体流程：语音输入 → 调用模型 → 输出回答
        """
        vi = VoiceInput()
        user_text = vi.listen_once()
        if user_text:
            print("识别文本：", user_text)
        else:
            print("未识别到有效语音输入。")
            return None

        reply = self.get_model_response(user_text)
        return reply


if __name__ == "__main__":
    print("智能语音问答系统（Cloudflare AI版）启动中...")

    # ⚙️ 请在此处填入你自己的 Cloudflare 账户信息
    ACCOUNT_ID = "a359c974978b924df12f5e3ad5e2c24f"
    API_TOKEN = "92qBxfgNqnk-zHD3zflsYnlx4oKxU-AKuJihWCYe"

    parser = ResponseParser(ACCOUNT_ID, API_TOKEN)
    answer = parser.run_once()

    if answer:
        print("\n最终输出：", answer)
    else:
        print("\n未能获取到模型回答。")
