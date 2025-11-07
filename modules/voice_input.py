# 麦克风录音,语音识别模块
# voice_input.py
"""
语音输入模块
--------------------
功能：
1. 录制麦克风输入
2. 自动识别静音停止录音
3. 调用 Whisper API 或 SpeechRecognition 引擎识别语音内容
4. 输出识别后的文本
"""

import speech_recognition as sr

class VoiceInput:
    def __init__(self, energy_threshold=300, pause_threshold=2, dynamic_energy=True):
        """
        初始化语音识别器
        :param energy_threshold: 声音阈值（数值越高越不敏感）
        :param pause_threshold: 停顿时长（单位秒），超过此值视为说话结束
        :param dynamic_energy: 是否动态调整能量阈值
        """
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = energy_threshold
        self.recognizer.pause_threshold = pause_threshold
        self.recognizer.dynamic_energy_threshold = dynamic_energy

    def listen_once(self):
        """
        录制一次语音输入，并返回识别到的文字。
        若识别失败，返回 None。
        """
        with sr.Microphone() as source:
            print("请开始说话...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("（录音中，请讲话）")

            # 录音：直到检测到静音
            audio = self.recognizer.listen(source)
            print("录音结束，正在识别中...")

        try:
            # 使用 Whisper 或 Google Web Speech 识别
            text = self.recognizer.recognize_whisper(audio, language="zh")  # Whisper引擎
            #text = self.recognizer.recognize_google(audio, language="zh-CN")  # 如果 Whisper 不可用，可以切换到 Google
            print("识别结果：", text)
            return text

        except sr.UnknownValueError:
            print("无法识别语音，请重试。")
            return None
        except sr.RequestError as e:
            print(f"网络或API请求错误: {e}")
            return None


# 测试：单独运行该文件时，执行语音识别
if __name__ == "__main__":
    vi = VoiceInput()
    result = vi.listen_once()
    if result:
        print("识别文本：", result)
    else:
        print("（未识别到有效语音）")
