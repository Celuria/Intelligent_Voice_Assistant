# user_GUI/settings_window.py
"""
系统设置界面模块
----------------
功能：
1. 用户可在界面中配置助手样式、显示位置等选项
2. 点击“开始使用”后返回配置字典
"""

import tkinter as tk
from tkinter import ttk


class SettingsWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("智能语音助手 - 设置")
        self.root.geometry("400x350")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e1e")

        # 居中显示
        self.root.eval('tk::PlaceWindow . center')

        # 标题
        title_label = tk.Label(
            self.root,
            text="✨ 智能语音助手 设置中心 ✨",
            font=("微软雅黑", 16, "bold"),
            fg="white",
            bg="#1e1e1e",
        )
        title_label.pack(pady=15)

        # 助手形状
        shape_frame = tk.Frame(self.root, bg="#1e1e1e")
        shape_frame.pack(pady=10)
        tk.Label(shape_frame, text="助手外观：", fg="white", bg="#1e1e1e", font=("微软雅黑", 11)).pack(side="left")
        self.shape_var = tk.StringVar(value="circle")
        ttk.Combobox(
            shape_frame,
            textvariable=self.shape_var,
            values=["circle", "rectangle"],
            width=15,
            state="readonly"
        ).pack(side="left", padx=10)

        # 显示位置
        pos_frame = tk.Frame(self.root, bg="#1e1e1e")
        pos_frame.pack(pady=10)
        tk.Label(pos_frame, text="显示位置：", fg="white", bg="#1e1e1e", font=("微软雅黑", 11)).pack(side="left")
        self.pos_var = tk.StringVar(value="bottom-right")
        ttk.Combobox(
            pos_frame,
            textvariable=self.pos_var,
            values=["bottom-right", "bottom-left", "top-right", "top-left", "center"],
            width=15,
            state="readonly"
        ).pack(side="left", padx=10)

        # 是否启动语音输出
        voice_frame = tk.Frame(self.root, bg="#1e1e1e")
        voice_frame.pack(pady=10)
        self.voice_output_var = tk.BooleanVar(value=True)
        tk.Checkbutton(
            voice_frame,
            text="启用语音输出",
            variable=self.voice_output_var,
            fg="white",
            bg="#1e1e1e",
            selectcolor="#1e1e1e",
            activebackground="#1e1e1e"
        ).pack(side="left", padx=10)

        # 按钮区
        btn_frame = tk.Frame(self.root, bg="#1e1e1e")
        btn_frame.pack(pady=30)
        ttk.Button(btn_frame, text="开始使用", command=self._start).pack(side="left", padx=20)
        ttk.Button(btn_frame, text="退出", command=self._exit).pack(side="left", padx=20)

        self.user_config = None

    def _start(self):
        """保存设置并关闭窗口"""
        self.user_config = {
            "shape": self.shape_var.get(),
            "position": self.pos_var.get(),
            "voice_output": self.voice_output_var.get(),
            "start_now": True
        }
        self.root.destroy()

    def _exit(self):
        """退出"""
        self.user_config = {"start_now": False}
        self.root.destroy()

    def run(self):
        """运行设置窗口"""
        self.root.mainloop()
        return self.user_config
