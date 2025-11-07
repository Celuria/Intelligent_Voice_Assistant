# modules/dialogue_manager.py
"""
对话管理模块
-------------
职责：
1. 统一调度语音输入、模型回复与语音输出模块
2. 与 GUI 模块进行交互（表情、文本显示）
3. 提供简洁的接口供 main.py 调用
"""

import threading
from modules.voice_input import VoiceInput
from modules.response_parser import ResponseParser
from modules.voice_output import VoiceOutput


class DialogueManager:
    def __init__(self, gui=None, account_id=None, api_token=None):
        """
        初始化对话管理器
        :param gui: 可选的 GUI 实例
        :param account_id: Cloudflare 账户ID
        :param api_token: Cloudflare API Token
        """
        self.gui = gui
        self.input = VoiceInput()
        self.parser = ResponseParser(account_id, api_token)
        self.output = VoiceOutput(rate=160)

        # 状态标记
        self.is_listening = False
        self.is_thinking = False
        self.is_speaking = False

    def run_dialogue_once(self):
        """执行一次完整的语音问答流程"""
        try:
            # 🎤 开始监听
            self.is_listening = True
            if self.gui:
                self.gui.update_expression("listening")
                self.gui.update_text("🎤 请说话...")

            user_text = self.input.listen_once()
            self.is_listening = False

            if not user_text:
                if self.gui:
                    self.gui.update_text("⚠️ 未识别到语音。")
                    self.gui.update_expression("calm")
                return

            # 🤖 模型思考阶段
            self.is_thinking = True
            if self.gui:
                self.gui.update_expression("thinking")
                self.gui.update_text(f"🧠 正在思考中...\n你说的是：{user_text}")

            reply = self.parser.get_model_response(user_text)
            self.is_thinking = False

            # 🔊 播放回答
            self.is_speaking = True
            if self.gui:
                self.gui.update_expression("smile")
                self.gui.update_text(f"🤖 助手：{reply}")

            self.output.speak(reply)
            self.is_speaking = False

            # 😌 恢复平静
            if self.gui:
                self.gui.update_expression("calm")

        except Exception as e:
            if self.gui:
                self.gui.update_expression("calm")
                self.gui.update_text(f"❌ 出现错误：{e}")
            print(f"[DialogueManager Error] {e}")

    def start_async_dialogue(self):
        """异步执行一次问答，防止GUI阻塞"""
        threading.Thread(target=self.run_dialogue_once, daemon=True).start()
