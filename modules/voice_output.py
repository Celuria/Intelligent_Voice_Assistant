"""
语音输出模块
-------------
功能：
1. 将大模型文本回复转换为语音播放
2. 支持音色切换与语速调节
3. 同时保留文本以供 GUI 显示
4. 异步播放避免卡顿
"""

import pyttsx3
import threading
import queue
import time
from modules.response_parser import ResponseParser
from config import ACCOUNT_ID, API_TOKEN


class VoiceOutput:
    def __init__(self, voice_id=None, rate=150, volume=1.0):
        """初始化 TTS 引擎和异步播放系统"""
        self.engine = pyttsx3.init()
        self.set_voice(voice_id)
        self.set_rate(rate)
        self.set_volume(volume)

        # 异步播放相关属性
        self.speech_queue = queue.Queue()
        self.is_playing = False
        self.stop_requested = False
        self.current_engine = None

        # 启动语音消费线程
        self.consumer_thread = threading.Thread(target=self._speech_consumer, daemon=True)
        self.consumer_thread.start()

        print("🔊 语音输出模块已启动（异步模式）")

    def set_voice(self, voice_id=None):
        """设置语音音色（自动选择中文）"""
        voices = self.engine.getProperty("voices")
        if voice_id:
            self.engine.setProperty("voice", voice_id)
        else:
            zh_voice = None
            for v in voices:
                if "zh" in v.id or "chinese" in v.name.lower():
                    zh_voice = v.id
                    break
            self.engine.setProperty("voice", zh_voice or voices[0].id)

    def set_rate(self, rate):
        """设置语速"""
        self.engine.setProperty("rate", rate)

    def set_volume(self, volume):
        """设置音量"""
        self.engine.setProperty("volume", max(0.0, min(volume, 1.0)))

    def _speech_consumer(self):
        """语音消费线程，负责从队列中取出文本并播放"""
        while True:
            try:
                # 从队列获取文本，最多等待1秒
                text = self.speech_queue.get(timeout=1)
                if text is None:  # 终止信号
                    break

                self.is_playing = True
                self._speak_sync(text)
                self.is_playing = False
                self.speech_queue.task_done()

            except queue.Empty:
                # 队列为空时继续等待
                continue
            except Exception as e:
                print(f"⚠️ 语音消费线程出错：{e}")
                self.is_playing = False
                self.speech_queue.task_done()

    def _speak_sync(self, text):
        """同步播放单段文本（在消费线程中调用）"""
        if not text or self.stop_requested:
            return

        try:
            # 创建新的引擎实例，避免线程冲突
            thread_engine = pyttsx3.init()

            # 复制主引擎的设置
            thread_engine.setProperty('voice', self.engine.getProperty('voice'))
            thread_engine.setProperty('rate', self.engine.getProperty('rate'))
            thread_engine.setProperty('volume', self.engine.getProperty('volume'))

            self.current_engine = thread_engine
            thread_engine.say(text)
            thread_engine.runAndWait()
            self.current_engine = None

        except Exception as e:
            print(f"⚠️ 语音播放出错：{e}")
        finally:
            try:
                if self.current_engine:
                    self.current_engine.stop()
                    self.current_engine = None
            except:
                pass

    def speak(self, text):
        """异步播放语音并返回文本（非阻塞）"""
        if not text:
            return ""

        # 如果文本过长，自动分割
        if len(text) > 200:
            chunks = self._split_long_text(text)
            for chunk in chunks:
                if chunk.strip():
                    self.speech_queue.put(chunk.strip())
        else:
            self.speech_queue.put(text)

        return text

    def _split_long_text(self, text, max_length=200):
        """将长文本分割成适合播放的片段"""
        if len(text) <= max_length:
            return [text]

        # 在标点符号处分割
        punctuation = ['。', '！', '？', '；', '，', '.', '!', '?', ';', ',']
        chunks = []
        current_chunk = ""

        for char in text:
            current_chunk += char
            if len(current_chunk) >= max_length and char in punctuation:
                chunks.append(current_chunk)
                current_chunk = ""

        if current_chunk:
            chunks.append(current_chunk)

        return chunks if chunks else [text]

    def speak_immediate(self, text):
        """同步播放语音（阻塞，用于重要提示）"""
        if not text:
            return ""

        try:
            self.engine.stop()
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            print(f"⚠️ 即时语音播放出错：{e}")
        return text

    def stop(self):
        """停止当前播放并清空队列"""
        self.stop_requested = True

        # 清空队列
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
                self.speech_queue.task_done()
            except queue.Empty:
                break

        # 停止当前引擎
        try:
            if self.current_engine:
                self.current_engine.stop()
            self.engine.stop()
        except:
            pass

        self.stop_requested = False
        self.is_playing = False
        print("⏹️ 语音播放已停止")

    def wait_until_done(self, timeout=None):
        """等待所有排队的语音播放完成"""
        try:
            self.speech_queue.join()
            # 额外等待一小段时间确保播放状态更新
            start_time = time.time()
            while self.is_playing:
                if timeout and time.time() - start_time > timeout:
                    break
                time.sleep(0.1)
        except Exception as e:
            print(f"⚠️ 等待播放完成时出错：{e}")

    def is_speaking(self):
        """检查是否正在播放语音"""
        return self.is_playing or not self.speech_queue.empty()

    def get_queue_size(self):
        """获取等待播放的队列长度"""
        return self.speech_queue.qsize()

    def __del__(self):
        """析构函数，确保资源清理"""
        self.stop()


# 测试代码
if __name__ == "__main__":
    print("🔊 语音输出模块测试（异步模式）...")

    # 模拟长文本
    test_text = """
    这是一个测试长文本。语音输出模块现在支持异步播放，不会卡顿主程序。
    这是第一句话。这是第二句话，用来测试连续播放效果。
    现在播放第三句话，观察是否流畅无卡顿。最后，这是结束语。
    """

    tts = VoiceOutput(rate=160)

    print("开始异步播放长文本...")
    display_text = tts.speak(test_text)
    print("\n【文本显示】", display_text)
    print("🔊 播放已开始，主程序继续运行...")

    # 演示非阻塞特性
    for i in range(5):
        print(f"主程序运行中... ({i + 1}/5)")
        time.sleep(1)

    # 等待播放完成
    print("等待播放完成...")
    tts.wait_until_done()
    print("✅ 所有播放任务完成")

    # 测试即时播放（同步）
    print("\n测试即时播放...")
    tts.speak_immediate("这是即时播放的提示音")
    print("✅ 即时播放完成")