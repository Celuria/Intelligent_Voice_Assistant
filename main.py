# main.py
"""
系统主函数
-----------
功能：
1. 启动设置界面
2. 根据用户配置显示助手 GUI
3. 调用 DialogueManager 执行完整语音问答流程
"""

from user_GUI.settings_window import SettingsWindow
from user_GUI.assistant_gui import AssistantGUI
from modules.dialogue_manager import DialogueManager
from config import ACCOUNT_ID, API_TOKEN


def main():
    # 启动设置窗口
    settings = SettingsWindow()
    user_config = settings.run()

    if not user_config or not user_config.get("start_now", False):
        print("用户选择退出系统。")
        return

    # 创建助手 GUI
    gui = AssistantGUI(
        assistant_shape=user_config.get("shape", "circle"),
        position=user_config.get("position", "bottom-right"),
    )

    # 传入 GUI 实例给对话管理器
    manager = DialogueManager(gui=gui, account_id=ACCOUNT_ID, api_token=API_TOKEN)

    # 绑定 GUI 点击事件 → 触发语音对话
    gui.set_on_click(manager.start_async_dialogue)

    # 启动 GUI 主循环
    gui.run()


if __name__ == "__main__":
    print("🎙️ 智能语音助手系统启动中...")
    main()
