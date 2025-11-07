# user_GUI/assistant_gui.py
"""
助手主界面模块
----------------
功能：
1. 显示一个智能助手界面（圆形或矩形）
2. 支持表情变化（calm、listening、thinking、smile）
3. 支持点击事件触发对话（由 DialogueManager 控制）
"""

import tkinter as tk
from PIL import Image, ImageTk
import os


class AssistantGUI:
    def __init__(self, assistant_shape="circle", position="bottom-right"):
        """
        初始化助手界面
        :param assistant_shape: 助手外观形状 ('circle' 或 'rectangle')
        :param position: 显示位置 ('bottom-right'、'top-left'等)
        """
        self.root = tk.Tk()
        self.root.title("智能语音助手")
        self.root.geometry("220x220")
        self.root.resizable(False, False)
        self.root.configure(bg="#222")

        # 居中或根据位置放置窗口
        self._set_position(position)

        # 初始化表情图标
        self.assets_dir = os.path.join("assets", "icons")
        self.expressions = {
            "calm": ImageTk.PhotoImage(Image.open(os.path.join(self.assets_dir, "calm.png")).resize((120, 120))),
            "listening": ImageTk.PhotoImage(Image.open(os.path.join(self.assets_dir, "listening.png")).resize((120, 120))),
            "thinking": ImageTk.PhotoImage(Image.open(os.path.join(self.assets_dir, "thinking.png")).resize((120, 120))),
            "smile": ImageTk.PhotoImage(Image.open(os.path.join(self.assets_dir, "smile.png")).resize((120, 120))),
        }

        # 显示表情
        self.expression_label = tk.Label(self.root, image=self.expressions["calm"], bg="#222")
        self.expression_label.pack(pady=10)

        # 文本显示
        self.text_label = tk.Label(self.root, text="你好，我是你的助手", fg="white", bg="#222", wraplength=180)
        self.text_label.pack(pady=5)

        # 鼠标点击事件
        self.on_click_callback = None
        self.expression_label.bind("<Button-1>", self._on_click)

    def _set_position(self, position):
        """根据设置放置窗口"""
        self.root.update_idletasks()
        w, h = 220, 220
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()

        if position == "bottom-right":
            x, y = sw - w - 20, sh - h - 80
        elif position == "bottom-left":
            x, y = 20, sh - h - 80
        elif position == "top-left":
            x, y = 20, 40
        elif position == "top-right":
            x, y = sw - w - 20, 40
        else:
            x, y = (sw - w) // 2, (sh - h) // 2

        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def update_expression(self, state: str):
        """更新表情"""
        if state in self.expressions:
            self.expression_label.configure(image=self.expressions[state])
            self.root.update()

    def update_text(self, text: str):
        """更新文字内容"""
        self.text_label.configure(text=text)
        self.root.update()

    def set_on_click(self, callback):
        """绑定点击回调"""
        self.on_click_callback = callback

    def _on_click(self, event):
        """点击事件"""
        if self.on_click_callback:
            self.on_click_callback()

    def run(self):
        """启动界面主循环"""
        self.root.mainloop()
