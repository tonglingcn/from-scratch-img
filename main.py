"""
From scratch 图片批处理工具 v3.0
主程序入口

Copyright (c) 2026 kookboy (From scratch)
All rights reserved.

本软件采用 GPLv3 开源许可证，同时也提供商业许可证选项。
详见项目根目录的 LICENSE 和 COMMERCIAL_LICENSE.md 文件。
"""
import os
import sys
import threading
from pathlib import Path
from typing import Optional

import customtkinter as ctk
from PIL import Image, ImageTk

# 尝试导入 tkinterdnd2 用于拖拽功能
HAS_DND = False
try:
    from tkinterdnd2 import DND_FILES
    HAS_DND = True
except ImportError:
    HAS_DND = False

# 添加 src 目录到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config_manager import ConfigManager
from src.logger import logger
from src.converter import Converter, ConversionResult
from src.history import HistoryManager


# 初始化 UI 外观
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ToolTip:
    """工具提示类"""

    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None

        # 绑定鼠标事件
        self.widget.bind("<Enter>", self.show_tip)
        self.widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, event=None):
        """显示提示"""
        if self.tip_window or not self.text:
            return

        x, y, cx, cy = self.widget.bbox("insert")
        x = x + self.widget.winfo_rootx() + 25
        y = y + self.widget.winfo_rooty() + 25

        # 创建提示窗口
        self.tip_window = tw = ctk.CTkToplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")

        # 创建提示标签
        label = ctk.CTkLabel(
            tw,
            text=self.text,
            justify="left",
            fg_color=("#FFFFE0", "#3C3C3C"),
            text_color=("black", "white"),
            font=("Microsoft YaHei UI", 9),
            corner_radius=4,
            padx=8,
            pady=4
        )
        label.pack(ipadx=1)

    def hide_tip(self, event=None):
        """隐藏提示"""
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None


class FileItem(ctk.CTkFrame):
    """右侧列表中的单个文件任务项"""

    def __init__(self, master, file_path, on_delete_callback=None, **kwargs):
        # 添加卡片样式
        kwargs.setdefault('fg_color', 'transparent')
        kwargs.setdefault('border_width', 1)
        kwargs.setdefault('border_color', ('#E0E0E0', '#404040'))
        kwargs.setdefault('corner_radius', 12)
        super().__init__(master, **kwargs)
        self.file_path = file_path
        self.filename = os.path.basename(file_path)
        self.thumbnail = None
        self.on_delete_callback = on_delete_callback  # 删除回调函数

        # 布局配置
        self.grid_columnconfigure(1, weight=1)

        # 文件名
        self.name_label = ctk.CTkLabel(
            self,
            text=self.filename,
            anchor="w",
            font=("Microsoft YaHei UI", 11),
            text_color=("black", "white")
        )
        self.name_label.grid(row=0, column=0, columnspan=3, padx=16, pady=(10, 0), sticky="w")

        # 状态和进度
        self.status_label = ctk.CTkLabel(
            self,
            text="等待中",
            text_color=("gray40", "gray60"),
            font=("Microsoft YaHei UI", 10)
        )
        self.status_label.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="w")

        self.progress_bar = ctk.CTkProgressBar(self, width=150, height=8)
        self.progress_bar.set(0)
        self.progress_bar.grid(row=1, column=1, padx=(10, 10), pady=(0, 16), sticky="e")

        # 删除按钮
        self.delete_btn = ctk.CTkButton(
            self,
            text="✕",
            width=32,
            height=40,
            fg_color="transparent",
            text_color=("gray50", "gray70"),
            hover_color=("gray90", "gray20"),
            font=("Microsoft YaHei UI", 14),
            command=self.on_delete
        )
        self.delete_btn.grid(row=0, column=2, rowspan=2, padx=(0, 16), pady=16)

        # 绑定右键菜单
        self.bind("<Button-3>", self.show_context_menu)

    def set_status(self, text, color):
        """设置状态文本"""
        self.after(0, lambda: self.status_label.configure(text=text, text_color=color))

    def set_progress(self, value):
        """设置进度条"""
        self.after(0, lambda: self.progress_bar.set(value))

    def on_delete(self):
        """删除按钮回调"""
        # 调用删除回调（如果存在）
        if self.on_delete_callback:
            self.on_delete_callback(self)
        # 销毁 UI 组件
        self.destroy()

    def show_context_menu(self, event):
        """显示右键菜单"""
        menu = ctk.CTkPopupMenu(self)
        menu.add_label("操作")
        menu.add_command(label="删除", command=self.on_delete)
        menu.add_command(label="移动到顶部", command=lambda: self.move_to_top())
        menu.add_command(label="重新转换", command=lambda: self.retry_conversion())
        menu.post(event.x_root, event.y_root)

    def move_to_top(self):
        """移动到列表顶部"""
        self.master.tk.call(self.master._w, "move", str(self), 0)

    def retry_conversion(self):
        """重新转换（由主程序处理）"""
        self.set_status("等待中", "gray")
        self.set_progress(0)


class ConverterApp(ctk.CTk):
    """转换器主应用"""

    def __init__(self):
        super().__init__()

        # 初始化拖拽支持（如果可用）
        self.drag_drop_enabled = False
        if HAS_DND:
            try:
                from tkinterdnd2 import TkinterDnD
                # 在父类初始化后立即初始化 TkinterDnD
                self.TkdndVersion = TkinterDnD._require(self)
                self.drag_drop_enabled = True
                logger.info("✓ TkinterDnD 初始化成功")
            except Exception as e:
                logger.warning(f"✗ TkinterDnD 初始化失败: {e}")
                self.drag_drop_enabled = False

        # 初始化管理器
        self.config = ConfigManager()
        self.converter = Converter()
        self.history = HistoryManager()

        # --- 窗口设置 ---
        self.title("From scratch 图片批处理工具 v3.0")
        width = self.config.get("window_width", 900)
        height = self.config.get("window_height", 600)
        self.geometry(f"{width}x{height}")
        self.resizable(True, True)

        # --- 布局 ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 左侧侧边栏 (设置)
        self.sidebar = ctk.CTkFrame(self, width=320, corner_radius=0, fg_color=("#FFFFFF", "#2B2B2B"))
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(8, weight=1)

        # 右侧主区域 (列表)
        self.main_frame = ctk.CTkFrame(self, fg_color=("#F5F7FA", "#1E1E1E"))
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=32, pady=16)
        self.main_frame.grid_rowconfigure(1, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        # --- 逻辑状态 ---
        self.file_items = []
        self.is_processing = False
        self.completed_count = 0
        self.failed_count = 0
        self.max_files = 50  # 最大文件数量限制

        # --- 选项卡状态 ---
        self.current_tab = "convert"
        self.tab_content_frames = {}  # 存储各个选项卡的框架

        # --- 侧边栏控件 ---
        self._setup_sidebar()

        # --- 文件列表 ---
        self._setup_file_list()

        # --- 底部状态栏 ---
        self._setup_status_bar()

        # --- 绑定窗口关闭事件 ---
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def _setup_sidebar(self):
        """设置侧边栏控件 - 选项卡式设计"""
        # 标题
        self.logo_label = ctk.CTkLabel(
            self.sidebar,
            text="From scratch",
            font=("Microsoft YaHei UI", 20, "bold"),
            text_color=("black", "white")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # 选项卡切换器
        self.tab_segmented = ctk.CTkSegmentedButton(
            self.sidebar,
            values=["格式转换", "压缩", "尺寸", "元数据", "重命名", "水印"],
            command=self.on_tab_change,
            font=("Microsoft YaHei UI", 10),
            selected_color=("#2D7DD2", "#1E5A9C"),
            selected_hover_color=("#1E5A9C", "#0D3B6E")
        )
        self.tab_segmented.set("格式转换")
        self.tab_segmented.grid(row=1, column=0, padx=16, pady=(10, 16), sticky="ew")

        # 分隔线
        self.separator1 = ctk.CTkFrame(self.sidebar, height=2, fg_color=("gray80", "gray30"))
        self.separator1.grid(row=2, column=0, padx=16, pady=(0, 10), sticky="ew")

        # 选项卡内容区域（可滚动）
        self.tab_scroll_frame = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            label_text=""
        )
        self.tab_scroll_frame.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 10))
        self.sidebar.grid_rowconfigure(3, weight=1)

        # 创建各个选项卡的内容框架
        self._setup_convert_tab()
        self._setup_compress_tab()
        self._setup_resize_tab()
        self._setup_metadata_tab()
        self._setup_rename_tab()
        self._setup_watermark_tab()

        # 显示默认选项卡
        self.show_tab("convert")

        # 分隔线
        self.separator2 = ctk.CTkFrame(self.sidebar, height=2, fg_color=("gray80", "gray30"))
        self.separator2.grid(row=4, column=0, padx=16, pady=(10, 10), sticky="ew")

        # 通用操作区域
        self._setup_common_controls()

    def _setup_convert_tab(self):
        """设置转换选项卡"""
        frame = ctk.CTkFrame(self.tab_scroll_frame, fg_color="transparent")
        self.tab_content_frames["convert"] = frame

        # 输出格式
        label_format = ctk.CTkLabel(
            frame,
            text="输出格式",
            anchor="w",
            font=("Microsoft YaHei UI", 11, "bold"),
            text_color=("black", "white")
        )
        label_format.pack(fill="x", pady=(10, 5))

        self.format_segbtn = ctk.CTkSegmentedButton(
            frame,
            values=["JPG", "PNG", "WebP"],
            command=self.on_format_change,
            font=("Microsoft YaHei UI", 10)
        )
        format_val = self.config.get("output_format", "jpg").upper()
        self.format_segbtn.set(format_val)
        self.format_segbtn.pack(fill="x", pady=(0, 16))

        # 质量选择
        label_quality = ctk.CTkLabel(
            frame,
            text="图片质量",
            anchor="w",
            font=("Microsoft YaHei UI", 11, "bold"),
            text_color=("black", "white")
        )
        label_quality.pack(fill="x", pady=(10, 5))

        self.quality_slider = ctk.CTkSlider(frame, from_=0, to=100, number_of_steps=100)
        quality_val = self.config.get("jpg_quality", 90)
        self.quality_slider.set(quality_val)
        self.quality_slider.pack(fill="x", pady=(0, 5))

        self.quality_label = ctk.CTkLabel(
            frame,
            text=f"{quality_val}",
            font=("Microsoft YaHei UI", 11),
            text_color=("black", "white")
        )
        self.quality_label.pack(pady=(0, 16))
        self.quality_slider.configure(command=self.on_slider_change)

        # EXIF 选项
        self.preserve_exif_var = ctk.BooleanVar(value=self.config.get("preserve_exif", False))
        self.exif_checkbox = ctk.CTkCheckBox(
            frame,
            text="保留 EXIF 信息",
            variable=self.preserve_exif_var,
            command=self.on_exif_change,
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.exif_checkbox.pack(fill="x", pady=(0, 16))

        # 并发线程数
        label_threads = ctk.CTkLabel(
            frame,
            text="并发线程数",
            anchor="w",
            font=("Microsoft YaHei UI", 11, "bold"),
            text_color=("black", "white")
        )
        label_threads.pack(fill="x", pady=(10, 5))

        self.threads_slider = ctk.CTkSlider(frame, from_=1, to=8, number_of_steps=7)
        threads_val = self.config.get("concurrent_threads", 4)
        self.threads_slider.set(threads_val)
        self.threads_slider.pack(fill="x", pady=(0, 5))

        self.threads_label = ctk.CTkLabel(
            frame,
            text=f"{threads_val}",
            font=("Microsoft YaHei UI", 11),
            text_color=("black", "white")
        )
        self.threads_label.pack(pady=(0, 16))
        self.threads_slider.configure(command=self.on_threads_change)

    def _setup_compress_tab(self):
        """设置压缩选项卡"""
        frame = ctk.CTkFrame(self.tab_scroll_frame, fg_color="transparent")
        self.tab_content_frames["compress"] = frame

        # 压缩预设
        label_preset = ctk.CTkLabel(
            frame,
            text="压缩预设",
            anchor="w",
            font=("Microsoft YaHei UI", 11, "bold"),
            text_color=("black", "white")
        )
        label_preset.pack(fill="x", pady=(10, 5))

        compress_presets = ["邮件", "文档", "网页", "高质量", "超轻量"]
        self.compress_preset_segbtn = ctk.CTkSegmentedButton(
            frame,
            values=compress_presets,
            command=self.on_compress_preset_change,
            font=("Microsoft YaHei UI", 9)
        )
        preset_val = self.config.get("compress_preset", "document")
        preset_map = {
            "email": "邮件",
            "document": "文档",
            "web": "网页",
            "high_quality": "高质量",
            "ultra_light": "超轻量"
        }
        self.compress_preset_segbtn.set(preset_map.get(preset_val, "文档"))
        self.compress_preset_segbtn.pack(fill="x", pady=(0, 16))

        # 压缩说明
        self.compress_desc_label = ctk.CTkLabel(
            frame,
            text="适合文档中的图片，质量适中",
            anchor="w",
            font=("Microsoft YaHei UI", 9),
            text_color=("gray50", "gray70"),
            wraplength=180
        )
        self.compress_desc_label.pack(fill="x", pady=(0, 16))

        # 启用压缩
        self.compress_enabled_var = ctk.BooleanVar(value=self.config.get("compress_enabled", False))
        self.compress_enabled_checkbox = ctk.CTkCheckBox(
            frame,
            text="启用压缩优化",
            variable=self.compress_enabled_var,
            command=self.on_compress_enabled_change,
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.compress_enabled_checkbox.pack(fill="x", pady=(0, 16))

    def _setup_resize_tab(self):
        """设置尺寸调整选项卡"""
        frame = ctk.CTkFrame(self.tab_scroll_frame, fg_color="transparent")
        self.tab_content_frames["resize"] = frame

        # 调整模式
        label_mode = ctk.CTkLabel(
            frame,
            text="调整模式",
            anchor="w",
            font=("Microsoft YaHei UI", 11, "bold"),
            text_color=("black", "white")
        )
        label_mode.pack(fill="x", pady=(10, 5))

        self.resize_mode_segbtn = ctk.CTkSegmentedButton(
            frame,
            values=["宽度", "高度", "百分比", "预设"],
            command=self.on_resize_mode_change,
            font=("Microsoft YaHei UI", 9)
        )
        mode_val = self.config.get("resize_mode", "width")
        mode_map = {"width": "宽度", "height": "高度", "percentage": "百分比", "preset": "预设"}
        self.resize_mode_segbtn.set(mode_map.get(mode_val, "宽度"))
        self.resize_mode_segbtn.pack(fill="x", pady=(0, 16))

        # 宽度/高度/百分比输入
        self.resize_value_label = ctk.CTkLabel(
            frame,
            text="目标宽度",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.resize_value_label.pack(fill="x", pady=(10, 5))

        self.resize_value_entry = ctk.CTkEntry(
            frame,
            placeholder_text="1920",
            font=("Microsoft YaHei UI", 10)
        )
        resize_val = self.config.get("resize_width", 1920)
        self.resize_value_entry.insert(0, str(resize_val))
        # 绑定回车键和焦点丢失事件来保存配置
        self.resize_value_entry.bind("<Return>", self.on_resize_value_change)
        self.resize_value_entry.bind("<FocusOut>", self.on_resize_value_change)
        self.resize_value_entry.pack(fill="x", pady=(0, 16))

        # 预设尺寸选择（仅在预设模式下显示）
        self.resize_preset_label = ctk.CTkLabel(
            frame,
            text="预设尺寸",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.resize_preset_label.pack(fill="x", pady=(10, 5))

        # 预设尺寸选项
        preset_options = [
            "4K (3840x2160)",
            "2K (2560x1440)",
            "FHD (1920x1080)",
            "HD (1280x720)",
            "证件照 (295x413)",
            "微信头像 (640x640)",
            "微博配图 (690x388)",
            "文档插图 (800x600)",
            "网页横幅 (1200x628)",
            "Instagram (1080x1080)"
        ]
        self.resize_preset_combobox = ctk.CTkComboBox(
            frame,
            values=preset_options,
            command=self.on_resize_preset_change,
            font=("Microsoft YaHei UI", 10)
        )
        self.resize_preset_combobox.pack(fill="x", pady=(0, 16))
        self.resize_preset_combobox.pack_forget()  # 默认隐藏

        # 保持宽高比
        self.resize_maintain_aspect_var = ctk.BooleanVar(value=self.config.get("resize_maintain_aspect", True))
        self.resize_maintain_aspect_checkbox = ctk.CTkCheckBox(
            frame,
            text="保持宽高比",
            variable=self.resize_maintain_aspect_var,
            command=self.on_resize_maintain_aspect_change,
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.resize_maintain_aspect_checkbox.pack(fill="x", pady=(0, 16))

        # 启用尺寸调整
        self.resize_enabled_var = ctk.BooleanVar(value=self.config.get("resize_enabled", False))
        self.resize_enabled_checkbox = ctk.CTkCheckBox(
            frame,
            text="启用尺寸调整",
            variable=self.resize_enabled_var,
            command=self.on_resize_enabled_change,
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.resize_enabled_checkbox.pack(fill="x", pady=(0, 16))

    def _setup_metadata_tab(self):
        """设置元数据清理选项卡"""
        frame = ctk.CTkFrame(self.tab_scroll_frame, fg_color="transparent")
        self.tab_content_frames["metadata"] = frame

        # 说明
        desc_label = ctk.CTkLabel(
            frame,
            text="清理图片元数据，保护隐私",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("gray50", "gray70"),
            wraplength=180
        )
        desc_label.pack(fill="x", pady=(10, 16))

        # 保留拍摄日期
        self.metadata_keep_date_var = ctk.BooleanVar(value=self.config.get("metadata_keep_date", False))
        self.metadata_keep_date_checkbox = ctk.CTkCheckBox(
            frame,
            text="保留拍摄日期",
            variable=self.metadata_keep_date_var,
            command=self.on_metadata_keep_date_change,
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.metadata_keep_date_checkbox.pack(fill="x", pady=(0, 16))

        # 启用元数据清理
        self.metadata_clean_enabled_var = ctk.BooleanVar(value=self.config.get("metadata_clean_enabled", False))
        self.metadata_clean_enabled_checkbox = ctk.CTkCheckBox(
            frame,
            text="启用元数据清理",
            variable=self.metadata_clean_enabled_var,
            command=self.on_metadata_clean_enabled_change,
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.metadata_clean_enabled_checkbox.pack(fill="x", pady=(0, 16))

    def _setup_rename_tab(self):
        """设置重命名选项卡"""
        frame = ctk.CTkFrame(self.tab_scroll_frame, fg_color="transparent")
        self.tab_content_frames["rename"] = frame

        # 说明
        desc_label = ctk.CTkLabel(
            frame,
            text="使用自定义前缀和序号重命名文件",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("gray50", "gray70"),
            wraplength=180
        )
        desc_label.pack(fill="x", pady=(10, 16))

        # 自定义前缀
        label_prefix = ctk.CTkLabel(
            frame,
            text="文件前缀",
            anchor="w",
            font=("Microsoft YaHei UI", 11, "bold"),
            text_color=("black", "white")
        )
        label_prefix.pack(fill="x", pady=(10, 5))

        self.rename_prefix_entry = ctk.CTkEntry(
            frame,
            placeholder_text="Photo",
            font=("Microsoft YaHei UI", 10)
        )
        prefix_val = self.config.get("rename_prefix", "")
        if prefix_val:
            self.rename_prefix_entry.insert(0, prefix_val)
        # 绑定回车键和焦点丢失事件来保存配置
        self.rename_prefix_entry.bind("<Return>", self.on_rename_prefix_change)
        self.rename_prefix_entry.bind("<FocusOut>", self.on_rename_prefix_change)
        self.rename_prefix_entry.pack(fill="x", pady=(0, 8))

        # 示例
        example_label = ctk.CTkLabel(
            frame,
            text="示例: Photo_001.jpg, Photo_002.jpg, ...",
            anchor="w",
            font=("Microsoft YaHei UI", 9),
            text_color=("gray50", "gray70")
        )
        example_label.pack(fill="x", pady=(0, 16))

        # 启用重命名
        self.rename_enabled_var = ctk.BooleanVar(value=self.config.get("rename_enabled", False))
        self.rename_enabled_checkbox = ctk.CTkCheckBox(
            frame,
            text="启用批量重命名",
            variable=self.rename_enabled_var,
            command=self.on_rename_enabled_change,
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.rename_enabled_checkbox.pack(fill="x", pady=(0, 16))

    def _setup_watermark_tab(self):
        """设置水印选项卡"""
        frame = ctk.CTkFrame(self.tab_scroll_frame, fg_color="transparent")
        self.tab_content_frames["watermark"] = frame

        # 水印类型
        label_type = ctk.CTkLabel(
            frame,
            text="水印类型",
            anchor="w",
            font=("Microsoft YaHei UI", 11, "bold"),
            text_color=("black", "white")
        )
        label_type.pack(fill="x", pady=(10, 5))

        self.watermark_type_segbtn = ctk.CTkSegmentedButton(
            frame,
            values=["文字", "图片"],
            command=self.on_watermark_type_change,
            font=("Microsoft YaHei UI", 10)
        )
        self.watermark_type_segbtn.set("文字")
        self.watermark_type_segbtn.pack(fill="x", pady=(0, 16))

        # 水印内容（文字）
        self.watermark_text_label = ctk.CTkLabel(
            frame,
            text="水印文字",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_text_label.pack(fill="x", pady=(10, 5))

        self.watermark_text_entry = ctk.CTkEntry(
            frame,
            placeholder_text="© 2026",
            font=("Microsoft YaHei UI", 10)
        )
        text_val = self.config.get("watermark_text", "© 2026")
        self.watermark_text_entry.insert(0, text_val)
        # 绑定回车键和焦点丢失事件来保存配置
        self.watermark_text_entry.bind("<Return>", self.on_watermark_text_change)
        self.watermark_text_entry.bind("<FocusOut>", self.on_watermark_text_change)
        self.watermark_text_entry.pack(fill="x", pady=(0, 16))

        # 字体大小
        self.watermark_font_size_label = ctk.CTkLabel(
            frame,
            text="字体大小",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_font_size_label.pack(fill="x", pady=(10, 5))

        self.watermark_font_size_slider = ctk.CTkSlider(frame, from_=12, to=72, number_of_steps=60)
        font_size_val = self.config.get("watermark_font_size", 24)
        self.watermark_font_size_slider.set(font_size_val)
        self.watermark_font_size_slider.pack(fill="x", pady=(0, 5))

        self.watermark_font_size_label_value = ctk.CTkLabel(
            frame,
            text=f"{font_size_val}px",
            font=("Microsoft YaHei UI", 11),
            text_color=("black", "white")
        )
        self.watermark_font_size_label_value.pack(pady=(0, 16))
        self.watermark_font_size_slider.configure(command=self.on_watermark_font_size_change)

        # 字体颜色
        self.watermark_font_color_label = ctk.CTkLabel(
            frame,
            text="字体颜色",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_font_color_label.pack(fill="x", pady=(10, 5))

        self.watermark_font_color_segbtn = ctk.CTkSegmentedButton(
            frame,
            values=["白色", "黑色", "红色", "绿色", "蓝色", "黄色"],
            command=self.on_watermark_font_color_change,
            font=("Microsoft YaHei UI", 9)
        )
        font_color_val = self.config.get("watermark_font_color", "white")
        font_color_map = {
            "white": "白色", "black": "黑色", "red": "红色",
            "green": "绿色", "blue": "蓝色", "yellow": "黄色"
        }
        self.watermark_font_color_segbtn.set(font_color_map.get(font_color_val, "白色"))
        self.watermark_font_color_segbtn.pack(fill="x", pady=(0, 16))

# 文字水印位置
        self.watermark_text_position_label = ctk.CTkLabel(
            frame,
            text="文字位置",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_text_position_label.pack(fill="x", pady=(10, 5))

        text_position_options = [
            "左上角", "顶部居中", "右上角",
            "左侧居中", "正中心", "右侧居中",
            "左下角", "底部居中", "右下角"
        ]
        self.watermark_text_position_combobox = ctk.CTkComboBox(
            frame,
            values=text_position_options,
            command=self.on_watermark_text_position_change,
            font=("Microsoft YaHei UI", 10)
        )
        text_position_val = self.config.get("watermark_text_position", "bottom-right")
        position_map = {
            "top-left": "左上角", "top-center": "顶部居中", "top-right": "右上角",
            "center-left": "左侧居中", "center": "正中心", "center-right": "右侧居中",
            "bottom-left": "左下角", "bottom-center": "底部居中", "bottom-right": "右下角"
        }
        self.watermark_text_position_combobox.set(position_map.get(text_position_val, "右下角"))
        self.watermark_text_position_combobox.pack(fill="x", pady=(0, 16))

        # 文字水印透明度
        self.watermark_text_opacity_label = ctk.CTkLabel(
            frame,
            text="文字透明度",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_text_opacity_label.pack(fill="x", pady=(10, 5))

        self.watermark_text_opacity_slider = ctk.CTkSlider(frame, from_=0, to=1, number_of_steps=10)
        text_opacity_val = self.config.get("watermark_text_opacity", 0.5)
        self.watermark_text_opacity_slider.set(text_opacity_val)
        self.watermark_text_opacity_slider.pack(fill="x", pady=(0, 5))

        self.watermark_text_opacity_label_value = ctk.CTkLabel(
            frame,
            text=f"{int(text_opacity_val * 100)}%",
            font=("Microsoft YaHei UI", 11),
            text_color=("black", "white")
        )
        self.watermark_text_opacity_label_value.pack(pady=(0, 16))
        self.watermark_text_opacity_slider.configure(command=self.on_watermark_text_opacity_change)

        # 水印图片选择（图片类型时显示）
        self.watermark_image_label = ctk.CTkLabel(
            frame,
            text="水印图片",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_image_label.pack(fill="x", pady=(10, 5))

        self.watermark_image_entry = ctk.CTkEntry(
            frame,
            placeholder_text="选择水印图片 (JPG/PNG)",
            font=("Microsoft YaHei UI", 9)
        )
        watermark_image = self.config.get("watermark_image", "")
        if watermark_image:
            self.watermark_image_entry.insert(0, watermark_image)
        self.watermark_image_entry.pack(fill="x", pady=(0, 5))

        self.watermark_image_browse_btn = ctk.CTkButton(
            frame,
            text="浏览...",
            width=80,
            height=36,
            command=self.on_browse_watermark_image,
            font=("Microsoft YaHei UI", 9)
        )
        self.watermark_image_browse_btn.pack(fill="x", pady=(0, 16))

        # 图片大小
        self.watermark_image_size_label = ctk.CTkLabel(
            frame,
            text="图片大小",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_image_size_label.pack(fill="x", pady=(10, 5))

        self.watermark_image_size_slider = ctk.CTkSlider(frame, from_=5, to=50, number_of_steps=45)
        image_size_val = self.config.get("watermark_image_scale", 0.2) * 100
        self.watermark_image_size_slider.set(image_size_val)
        self.watermark_image_size_slider.pack(fill="x", pady=(0, 5))

        self.watermark_image_size_label_value = ctk.CTkLabel(
            frame,
            text=f"{int(image_size_val)}%",
            font=("Microsoft YaHei UI", 11),
            text_color=("black", "white")
        )
        self.watermark_image_size_label_value.pack(pady=(0, 16))
        self.watermark_image_size_slider.configure(command=self.on_watermark_image_size_change)

        # 图片水印位置
        self.watermark_image_position_label = ctk.CTkLabel(
            frame,
            text="图片位置",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_image_position_label.pack(fill="x", pady=(10, 5))

        image_position_options = [
            "左上角", "顶部居中", "右上角",
            "左侧居中", "正中心", "右侧居中",
            "左下角", "底部居中", "右下角"
        ]
        self.watermark_image_position_combobox = ctk.CTkComboBox(
            frame,
            values=image_position_options,
            command=self.on_watermark_image_position_change,
            font=("Microsoft YaHei UI", 10)
        )
        image_position_val = self.config.get("watermark_image_position", "bottom-right")
        position_map = {
            "top-left": "左上角", "top-center": "顶部居中", "top-right": "右上角",
            "center-left": "左侧居中", "center": "正中心", "center-right": "右侧居中",
            "bottom-left": "左下角", "bottom-center": "底部居中", "bottom-right": "右下角"
        }
        self.watermark_image_position_combobox.set(position_map.get(image_position_val, "右下角"))
        self.watermark_image_position_combobox.pack(fill="x", pady=(0, 16))

        # 图片水印透明度
        self.watermark_image_opacity_label = ctk.CTkLabel(
            frame,
            text="图片透明度",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_image_opacity_label.pack(fill="x", pady=(10, 5))

        self.watermark_image_opacity_slider = ctk.CTkSlider(frame, from_=0, to=1, number_of_steps=10)
        image_opacity_val = self.config.get("watermark_image_opacity", 0.5)
        self.watermark_image_opacity_slider.set(image_opacity_val)
        self.watermark_image_opacity_slider.pack(fill="x", pady=(0, 5))

        self.watermark_image_opacity_label_value = ctk.CTkLabel(
            frame,
            text=f"{int(image_opacity_val * 100)}%",
            font=("Microsoft YaHei UI", 11),
            text_color=("black", "white")
        )
        self.watermark_image_opacity_label_value.pack(pady=(0, 16))
        self.watermark_image_opacity_slider.configure(command=self.on_watermark_image_opacity_change)

        # 默认隐藏图片水印控件
        self.watermark_image_label.pack_forget()
        self.watermark_image_entry.pack_forget()
        self.watermark_image_browse_btn.pack_forget()
        self.watermark_image_size_label.pack_forget()
        self.watermark_image_size_slider.pack_forget()
        self.watermark_image_size_label_value.pack_forget()
        self.watermark_image_position_label.pack_forget()
        self.watermark_image_position_combobox.pack_forget()
        self.watermark_image_opacity_label.pack_forget()
        self.watermark_image_opacity_slider.pack_forget()
        self.watermark_image_opacity_label_value.pack_forget()

        # 启用文字水印
        self.watermark_text_enabled_var = ctk.BooleanVar(value=self.config.get("watermark_text_enabled", False))
        self.watermark_text_enabled_checkbox = ctk.CTkCheckBox(
            frame,
            text="启用文字水印",
            variable=self.watermark_text_enabled_var,
            command=self.on_watermark_text_enabled_change,
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_text_enabled_checkbox.pack(fill="x", pady=(0, 8))

        # 启用图片水印
        self.watermark_image_enabled_var = ctk.BooleanVar(value=self.config.get("watermark_image_enabled", False))
        self.watermark_image_enabled_checkbox = ctk.CTkCheckBox(
            frame,
            text="启用图片水印",
            variable=self.watermark_image_enabled_var,
            command=self.on_watermark_image_enabled_change,
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.watermark_image_enabled_checkbox.pack(fill="x", pady=(0, 16))

        # 默认隐藏图片水印控件
        self.watermark_image_label.pack_forget()
        self.watermark_image_entry.pack_forget()
        self.watermark_image_browse_btn.pack_forget()
        self.watermark_image_size_label.pack_forget()
        self.watermark_image_size_slider.pack_forget()
        self.watermark_image_size_label_value.pack_forget()
        self.watermark_image_enabled_checkbox.pack_forget()

    def _setup_common_controls(self):
        """设置通用控制区域"""
        # 输出目录
        label_output = ctk.CTkLabel(
            self.sidebar,
            text="输出目录",
            anchor="w",
            font=("Microsoft YaHei UI", 11, "bold"),
            text_color=("black", "white")
        )
        label_output.grid(row=5, column=0, padx=20, pady=(10, 5), sticky="w")

        self.output_entry = ctk.CTkEntry(
            self.sidebar,
            placeholder_text="与源文件相同",
            font=("Microsoft YaHei UI", 9)
        )
        output_dir = self.config.get("output_directory", "")
        if output_dir:
            self.output_entry.insert(0, output_dir)
        self.output_entry.grid(row=6, column=0, padx=20, pady=(0, 8), sticky="ew")

        self.browse_btn = ctk.CTkButton(
            self.sidebar,
            text="浏览...",
            height=36,
            command=self.on_browse_output,
            font=("Microsoft YaHei UI", 10)
        )
        self.browse_btn.grid(row=7, column=0, padx=20, pady=(0, 16), sticky="ew")

        # 清空按钮
        self.clear_btn = ctk.CTkButton(
            self.sidebar,
            text="清空列表",
            command=self.clear_list,
            fg_color="transparent",
            border_width=2,
            height=40,
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white"),
            hover_color=("gray90", "gray20")
        )
        self.clear_btn.grid(row=8, column=0, padx=20, pady=8, sticky="ew")

        # 开始处理按钮
        self.process_btn = ctk.CTkButton(
            self.sidebar,
            text="开始处理",
            command=self.start_processing,
            height=48,
            font=("Microsoft YaHei UI", 13, "bold"),
            fg_color=("#2D7DD2", "#1E5A9C"),
            hover_color=("#1E5A9C", "#0D3B6E")
        )
        self.process_btn.grid(row=9, column=0, padx=20, pady=(8, 16), sticky="ew")

        # 版权信息
        copyright_label = ctk.CTkLabel(
            self.sidebar,
            text="© 2026 kookboy (From scratch)",
            font=("Microsoft YaHei UI", 9),
            text_color=("gray50", "gray70"),
            anchor="center"
        )
        copyright_label.grid(row=10, column=0, padx=20, pady=(0, 16))

    def _setup_file_list(self):
        """设置文件列表区域"""
        # 标题和添加按钮容器
        self.list_header_frame = ctk.CTkFrame(self.main_frame, fg_color="#2B2B2B")
        self.list_header_frame.grid(row=0, column=0, sticky="ew", padx=16, pady=(10, 5))

        # 标题
        self.list_label = ctk.CTkLabel(
            self.list_header_frame,
            text="文件队列",
            font=("Microsoft YaHei UI", 13, "bold"),
            text_color=("black", "white")
        )
        self.list_label.pack(side="left", padx=(0, 16))

        # 添加文件按钮（始终显示）
        self.add_file_btn = ctk.CTkButton(
            self.list_header_frame,
            text="+ 添加文件",
            command=self.on_add_files,
            width=120,
            height=40,
            font=("Microsoft YaHei UI", 10),
            fg_color=("#2D7DD2", "#1E5A9C"),
            hover_color=("#1E5A9C", "#0D3B6E"),
            text_color="white"
        )
        self.add_file_btn.pack(side="right")

        # 文件计数标签
        self.file_count_label = ctk.CTkLabel(
            self.list_header_frame,
            text="0/50",
            font=("Microsoft YaHei UI", 10),
            text_color=("gray40", "gray60")
        )
        self.file_count_label.pack(side="right", padx=(0, 24))

        # 滚动列表
        self.scroll_frame = ctk.CTkScrollableFrame(self.main_frame)
        self.scroll_frame.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))

        # 启用拖拽功能
        self._enable_drag_drop()

    def _setup_status_bar(self):
        """设置状态栏"""
        self.status_frame = ctk.CTkFrame(self.main_frame, height=36, fg_color=("#FFFFFF", "#2B2B2B"), border_width=0)
        self.status_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 16))

        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="就绪",
            anchor="w",
            font=("Microsoft YaHei UI", 10),
            text_color=("black", "white")
        )
        self.status_label.pack(side="left", padx=16, pady=8)

        self.stats_label = ctk.CTkLabel(
            self.status_frame,
            text="",
            anchor="e",
            font=("Microsoft YaHei UI", 10),
            text_color=("gray40", "gray60")
        )
        self.stats_label.pack(side="right", padx=16, pady=8)

    def _enable_drag_drop(self):
        """启用拖拽功能"""
        if not HAS_DND:
            logger.warning("tkinterdnd2 未安装，拖拽功能不可用")
            return

        try:
            # 尝试在 scroll_frame 上注册拖拽目标
            self.scroll_frame.drop_target_register(DND_FILES)
            self.scroll_frame.dnd_bind('<<Drop>>', self.on_drop)
            self.scroll_frame.dnd_bind('<<DragEnter>>', self.on_drag_enter)
            self.scroll_frame.dnd_bind('<<DragLeave>>', self.on_drag_leave)

            # 同时也在 main_frame 上注册，以增加覆盖范围
            self.main_frame.drop_target_register(DND_FILES)
            self.main_frame.dnd_bind('<<Drop>>', self.on_drop)

            logger.info("✓ 拖拽功能已启用（scroll_frame + main_frame）")
        except Exception as e:
            logger.error(f"✗ 拖拽功能启用失败: {e}", exc_info=True)

    def on_drag_enter(self, event):
        """拖拽进入事件"""
        self.scroll_frame.configure(fg_color=("#E3F2FD", "#1E3A5F"))

    def on_drag_leave(self, event):
        """拖拽离开事件"""
        self.scroll_frame.configure(fg_color="transparent")

    # --- 事件处理 ---

    def get_initial_directory(self):
        """获取文件选择对话框的初始目录"""
        import os

        # 常见的挂载点路径
        mount_points = [
            "/media",           # U盘、移动硬盘等
            "/mnt",             # 手动挂载点
            "/run/media",       # 用户级挂载点
            os.path.expanduser("~"),  # 用户主目录
            "/home",            # /home 目录
        ]

        # 检查哪个挂载点存在且可访问
        for mount_point in mount_points:
            if os.path.exists(mount_point) and os.path.isdir(mount_point):
                try:
                    # 尝试列出目录内容
                    os.listdir(mount_point)
                    return mount_point
                except (PermissionError, OSError):
                    continue

        # 如果都不可用，返回用户主目录
        return os.path.expanduser("~")

    def on_drop(self, event):
        """拖拽文件事件"""
        if not HAS_DND:
            return

        logger.info(f"拖拽事件: {event.data}")

        # 解析拖拽的文件路径
        file_paths = event.data

        # tkinterdnd2 在 Windows 上会返回带大括号的路径
        if isinstance(file_paths, str):
            # 移除大括号
            if file_paths.startswith("{") and file_paths.endswith("}"):
                file_paths = file_paths[1:-1]

            # 使用正则表达式提取路径
            import re
            paths = re.findall(r"'([^']+)'", file_paths)
            if not paths:
                # 如果正则匹配失败，尝试按空格分割
                paths = file_paths.split()
        elif isinstance(file_paths, (list, tuple)):
            paths = list(file_paths)
        else:
            paths = []

        logger.info(f"解析出 {len(paths)} 个文件")

        # 检查当前文件数量
        current_count = len(self.file_items)
        available_slots = self.max_files - current_count

        if available_slots <= 0:
            from tkinter import messagebox
            messagebox.showwarning("文件数量超限", f"已达到最大文件数量限制（{self.max_files}个），请先清空列表或删除一些文件。")
            return

        # 添加文件到列表
        added_count = 0
        skipped_count = 0

        # 获取当前选项卡支持的格式
        supported_formats = self.get_supported_formats()

        for path in paths:
            # 统一转换为小写进行比较
            if any(path.lower().endswith(fmt) for fmt in supported_formats):
                # 检查是否重复
                if any(item.file_path == path for item in self.file_items):
                    skipped_count += 1
                    continue

                # 检查数量限制
                if len(self.file_items) >= self.max_files:
                    break

                item = FileItem(self.scroll_frame, file_path=path, on_delete_callback=self.on_file_item_deleted)
                item.pack(fill="x", pady=8, padx=5)
                self.file_items.append(item)
                added_count += 1
            else:
                skipped_count += 1

        logger.info(f"拖拽添加完成: 成功 {added_count}, 跳过 {skipped_count}")

        # 更新计数显示
        self.update_file_count()

        # 显示提示信息
        if added_count > 0:
            msg = f"成功添加 {added_count} 个文件"
            if skipped_count > 0:
                msg += f"，跳过 {skipped_count} 个"
            if len(self.file_items) >= self.max_files:
                msg += f"\n已达到最大文件数量限制（{self.max_files}个）"
            self.update_status(msg)
        elif skipped_count > 0:
            self.update_status(f"跳过 {skipped_count} 个文件（不支持的格式或重复文件）")

        # 恢复背景色
        self.scroll_frame.configure(fg_color="transparent")

    def on_add_files(self):
        """通过文件选择对话框添加文件"""
        from tkinter import filedialog, messagebox

        # 检查当前文件数量
        current_count = len(self.file_items)
        available_slots = self.max_files - current_count

        if available_slots <= 0:
            messagebox.showwarning("文件数量超限", f"已达到最大文件数量限制（{self.max_files}个），请先清空列表或删除一些文件。")
            return

        # 设置初始目录为常见的挂载点
        initial_dir = self.get_initial_directory()

        # 根据当前选项卡获取文件过滤器
        file_filters = self.get_file_filter_description()
        title = f"选择图片文件（最多可选择 {available_slots} 个）"
        if self.current_tab == "convert":
            title = f"选择 HEIC/HEIF 文件（最多可选择 {available_slots} 个）"

        file_paths = filedialog.askopenfilenames(
            title=title,
            initialdir=initial_dir,
            filetypes=file_filters
        )

        if not file_paths:
            return

        added_count = 0
        skipped_count = 0

        # 获取当前选项卡支持的格式
        supported_formats = self.get_supported_formats()

        for path in file_paths:
            # 统一转换为小写进行比较
            if any(path.lower().endswith(fmt) for fmt in supported_formats):
                # 检查是否重复
                if any(item.file_path == path for item in self.file_items):
                    skipped_count += 1
                    continue

                # 检查数量限制
                if len(self.file_items) >= self.max_files:
                    break

                item = FileItem(self.scroll_frame, file_path=path, on_delete_callback=self.on_file_item_deleted)
                item.pack(fill="x", pady=8, padx=5)
                self.file_items.append(item)
                added_count += 1
            else:
                skipped_count += 1

        # 更新计数显示
        self.update_file_count()

        # 显示提示信息
        if added_count > 0:
            msg = f"成功添加 {added_count} 个文件"
            if skipped_count > 0:
                msg += f"，跳过 {skipped_count} 个"
            if len(self.file_items) >= self.max_files:
                msg += f"\n已达到最大文件数量限制（{self.max_files}个）"
            self.update_status(msg)
        elif skipped_count > 0:
            self.update_status(f"跳过 {skipped_count} 个文件（不支持的格式或重复文件）")

    def on_format_change(self, value):
        """格式选择变化"""
        self.config.set("output_format", value.lower())
        if value == "PNG":
            self.quality_slider.configure(state="disabled")
        else:
            self.quality_slider.configure(state="normal")

    # ========== 选项卡切换 ==========

    def on_tab_change(self, value):
        """选项卡切换"""
        tab_map = {
            "格式转换": "convert",
            "压缩": "compress",
            "尺寸": "resize",
            "元数据": "metadata",
            "重命名": "rename",
            "水印": "watermark"
        }
        tab_key = tab_map.get(value, "convert")
        self.show_tab(tab_key)

        # 更新添加文件按钮的文本
        if tab_key == "convert":
            self.add_file_btn.configure(text="+ 添加 HEIC")
        else:
            self.add_file_btn.configure(text="+ 添加图片")

    def get_supported_formats(self):
        """获取当前选项卡支持的文件格式"""
        if self.current_tab == "convert":
            # 格式转换只支持 HEIC/HEIF
            return [".heic", ".heif"]
        else:
            # 其他功能支持 JPG、PNG、WebP、HEIC/HEIF
            return [".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"]

    def get_file_filter_description(self):
        """获取文件选择对话框的文件过滤器"""
        if self.current_tab == "convert":
            return [
                ("HEIC 文件", "*.heic *.HEIC"),
                ("HEIF 文件", "*.heif *.HEIF"),
                ("所有支持的格式", "*.heic *.HEIC *.heif *.HEIF"),
                ("所有文件", "*.*")
            ]
        else:
            return [
                ("图片文件", "*.jpg *.jpeg *.png *.webp *.heic *.heif *.JPG *.JPEG *.PNG *.WEBP *.HEIC *.HEIF"),
                ("JPG 文件", "*.jpg *.jpeg *.JPG *.JPEG"),
                ("PNG 文件", "*.png *.PNG"),
                ("WebP 文件", "*.webp *.WEBP"),
                ("HEIC 文件", "*.heic *.HEIC"),
                ("HEIF 文件", "*.heif *.HEIF"),
                ("所有文件", "*.*")
            ]

    def show_tab(self, tab_key):
        """显示指定的选项卡"""
        # 隐藏所有选项卡
        for frame in self.tab_content_frames.values():
            frame.pack_forget()

        # 显示指定选项卡
        if tab_key in self.tab_content_frames:
            self.tab_content_frames[tab_key].pack(fill="both", expand=True)
            self.current_tab = tab_key

    # ========== 压缩选项卡事件 ==========

    def on_compress_preset_change(self, value):
        """压缩预设变化"""
        preset_map = {
            "邮件": "email",
            "文档": "document",
            "网页": "web",
            "高质量": "high_quality",
            "超轻量": "ultra_light"
        }
        preset_key = preset_map.get(value, "document")
        self.config.set("compress_preset", preset_key)

        # 更新描述
        desc_map = {
            "邮件": "适合作为邮件附件，文件较小",
            "文档": "适合文档中的图片，质量适中",
            "网页": "适合网站使用，平衡质量和体积",
            "高质量": "保持高质量，仅轻度压缩",
            "超轻量": "极致压缩，文件最小"
        }
        self.compress_desc_label.configure(text=desc_map.get(value, ""))

    def on_compress_enabled_change(self):
        """压缩启用状态变化"""
        self.config.set("compress_enabled", self.compress_enabled_var.get())

    # ========== 尺寸调整选项卡事件 ==========

    def on_resize_mode_change(self, value):
        """尺寸调整模式变化"""
        mode_map = {
            "宽度": "width",
            "高度": "height",
            "百分比": "percentage",
            "预设": "preset"
        }
        mode_key = mode_map.get(value, "width")
        self.config.set("resize_mode", mode_key)

        # 更新标签
        label_map = {
            "宽度": "目标宽度",
            "高度": "目标高度",
            "百分比": "缩放百分比",
            "预设": "预设尺寸"
        }
        self.resize_value_label.configure(text=label_map.get(value, "目标宽度"))

        # 显示/隐藏相应的控件
        if value == "预设":
            # 显示预设选择，隐藏数值输入
            self.resize_value_label.pack_forget()
            self.resize_value_entry.pack_forget()
            self.resize_preset_label.pack(fill="x", pady=(10, 5))
            self.resize_preset_combobox.pack(fill="x", pady=(0, 16))
        else:
            # 显示数值输入，隐藏预设选择
            self.resize_value_label.pack(fill="x", pady=(10, 5))
            self.resize_value_entry.pack(fill="x", pady=(0, 16))
            self.resize_preset_label.pack_forget()
            self.resize_preset_combobox.pack_forget()

            # 根据当前模式更新输入框的值
            self.resize_value_entry.delete(0, "end")
            if value == "宽度":
                default_val = self.config.get("resize_width", 1920)
            elif value == "高度":
                default_val = self.config.get("resize_height", 1080)
            elif value == "百分比":
                default_val = self.config.get("resize_percentage", 50)
            else:
                default_val = 1920
            self.resize_value_entry.insert(0, str(default_val))

    def on_resize_maintain_aspect_change(self):
        """保持宽高比状态变化"""
        self.config.set("resize_maintain_aspect", self.resize_maintain_aspect_var.get())

    def on_resize_preset_change(self, value):
        """预设尺寸选择变化"""
        if not value:
            return

        # 解析预设尺寸
        # 格式: "名称 (宽度x高度)"
        import re
        match = re.search(r'\((\d+)x(\d+)\)', value)
        if match:
            width = int(match.group(1))
            height = int(match.group(2))
            # 保存到配置
            self.config.set("resize_width", width)
            self.config.set("resize_height", height)
            logger.info(f"选择预设尺寸: {value} -> {width}x{height}")

    def on_resize_enabled_change(self):
        """尺寸调整启用状态变化"""
        self.config.set("resize_enabled", self.resize_enabled_var.get())

    def on_resize_value_change(self, event=None):
        """尺寸值变化"""
        value_str = self.resize_value_entry.get().strip()
        if value_str:
            try:
                value = int(value_str)
                # 根据当前模式保存到对应的配置项
                current_mode = self.resize_mode_segbtn.get()
                if current_mode == "宽度":
                    self.config.set("resize_width", value)
                    logger.info(f"宽度值更新: {value}")
                elif current_mode == "高度":
                    self.config.set("resize_height", value)
                    logger.info(f"高度值更新: {value}")
                elif current_mode == "百分比":
                    self.config.set("resize_percentage", value)
                    logger.info(f"百分比值更新: {value}")
            except ValueError:
                logger.warning(f"无效的尺寸值: {value_str}")

    # ========== 元数据清理选项卡事件 ==========

    def on_metadata_keep_date_change(self):
        """保留拍摄日期状态变化"""
        self.config.set("metadata_keep_date", self.metadata_keep_date_var.get())

    def on_metadata_clean_enabled_change(self):
        """元数据清理启用状态变化"""
        self.config.set("metadata_clean_enabled", self.metadata_clean_enabled_var.get())

    # ========== 重命名选项卡事件 ==========

    def on_rename_preset_change(self, value):
        """重命名预设变化"""
        # 更新预设说明
        desc_map = {
            "日期+序号": "按拍摄日期重命名，如：20260107_001.jpg",
            "日期时间+序号": "按日期时间重命名，如：20260107_143022_001.jpg",
            "仅序号": "仅使用序号重命名，如：001.jpg",
            "前缀+日期": "自定义前缀+日期，如：Photo_20260107.jpg",
            "原名+日期": "保留原名+日期，如：IMG_1234_20260107.jpg"
        }
        self.rename_preset_desc_label.configure(text=desc_map.get(value, ""))

        # 保存对应的 pattern 到配置
        pattern_map = {
            "日期+序号": "{date}_{counter}",
            "日期时间+序号": "{date}_{time}_{counter}",
            "仅序号": "{counter}",
            "前缀+日期": "{prefix}_{date}",
            "原名+日期": "{name}_{date}"
        }
        pattern_key = pattern_map.get(value, "{date}_{counter}")
        self.config.set("rename_pattern", pattern_key)
        logger.info(f"重命名预设变更: {value} -> {pattern_key}")

    def on_rename_enabled_change(self):
        """重命名启用状态变化"""
        self.config.set("rename_enabled", self.rename_enabled_var.get())

    def on_rename_prefix_change(self, event=None):
        """重命名前缀变化"""
        prefix = self.rename_prefix_entry.get()
        self.config.set("rename_prefix", prefix)

    # ========== 水印选项卡事件 ==========

    def on_watermark_type_change(self, value):
        """水印类型变化"""
        type_key = "text" if value == "文字" else "image"
        self.config.set("watermark_type", type_key)

        # 显示/隐藏相应的控件
        if value == "文字":
            # 显示文字水印控件，隐藏图片水印控件
            self.watermark_text_label.pack(fill="x", pady=(10, 5))
            self.watermark_text_entry.pack(fill="x", pady=(0, 16))
            self.watermark_font_size_label.pack(fill="x", pady=(10, 5))
            self.watermark_font_size_slider.pack(fill="x", pady=(0, 5))
            self.watermark_font_size_label_value.pack(pady=(0, 16))
            self.watermark_font_color_label.pack(fill="x", pady=(10, 5))
            self.watermark_font_color_segbtn.pack(fill="x", pady=(0, 16))
            self.watermark_text_position_label.pack(fill="x", pady=(10, 5))
            self.watermark_text_position_combobox.pack(fill="x", pady=(0, 16))
            self.watermark_text_opacity_label.pack(fill="x", pady=(10, 5))
            self.watermark_text_opacity_slider.pack(fill="x", pady=(0, 5))
            self.watermark_text_opacity_label_value.pack(pady=(0, 16))
            self.watermark_text_enabled_checkbox.pack(fill="x", pady=(0, 8))
            self.watermark_image_label.pack_forget()
            self.watermark_image_entry.pack_forget()
            self.watermark_image_browse_btn.pack_forget()
            self.watermark_image_size_label.pack_forget()
            self.watermark_image_size_slider.pack_forget()
            self.watermark_image_size_label_value.pack_forget()
            self.watermark_image_position_label.pack_forget()
            self.watermark_image_position_combobox.pack_forget()
            self.watermark_image_opacity_label.pack_forget()
            self.watermark_image_opacity_slider.pack_forget()
            self.watermark_image_opacity_label_value.pack_forget()
            self.watermark_image_enabled_checkbox.pack_forget()
        else:
            # 隐藏文字水印控件，显示图片水印控件
            self.watermark_text_label.pack_forget()
            self.watermark_text_entry.pack_forget()
            self.watermark_font_size_label.pack_forget()
            self.watermark_font_size_slider.pack_forget()
            self.watermark_font_size_label_value.pack_forget()
            self.watermark_font_color_label.pack_forget()
            self.watermark_font_color_segbtn.pack_forget()
            self.watermark_text_position_label.pack_forget()
            self.watermark_text_position_combobox.pack_forget()
            self.watermark_text_opacity_label.pack_forget()
            self.watermark_text_opacity_slider.pack_forget()
            self.watermark_text_opacity_label_value.pack_forget()
            self.watermark_text_enabled_checkbox.pack_forget()
            self.watermark_image_label.pack(fill="x", pady=(10, 5))
            self.watermark_image_entry.pack(fill="x", pady=(0, 5))
            self.watermark_image_browse_btn.pack(fill="x", pady=(0, 16))
            self.watermark_image_size_label.pack(fill="x", pady=(10, 5))
            self.watermark_image_size_slider.pack(fill="x", pady=(0, 5))
            self.watermark_image_size_label_value.pack(pady=(0, 16))
            self.watermark_image_position_label.pack(fill="x", pady=(10, 5))
            self.watermark_image_position_combobox.pack(fill="x", pady=(0, 16))
            self.watermark_image_opacity_label.pack(fill="x", pady=(10, 5))
            self.watermark_image_opacity_slider.pack(fill="x", pady=(0, 5))
            self.watermark_image_opacity_label_value.pack(pady=(0, 16))
            self.watermark_image_enabled_checkbox.pack(fill="x", pady=(0, 16))

    def on_watermark_position_change(self, value):
        """水印位置变化（已废弃，保留兼容性）"""
        pass

    def on_watermark_text_position_change(self, value):
        """文字水印位置变化"""
        position_map = {
            "左上角": "top-left", "顶部居中": "top-center", "右上角": "top-right",
            "左侧居中": "center-left", "正中心": "center", "右侧居中": "center-right",
            "左下角": "bottom-left", "底部居中": "bottom-center", "右下角": "bottom-right"
        }
        position_key = position_map.get(value, "bottom-right")
        self.config.set("watermark_text_position", position_key)

    def on_watermark_image_position_change(self, value):
        """图片水印位置变化"""
        position_map = {
            "左上角": "top-left", "顶部居中": "top-center", "右上角": "top-right",
            "左侧居中": "center-left", "正中心": "center", "右侧居中": "center-right",
            "左下角": "bottom-left", "底部居中": "bottom-center", "右下角": "bottom-right"
        }
        position_key = position_map.get(value, "bottom-right")
        self.config.set("watermark_image_position", position_key)

    def on_watermark_opacity_change(self, value):
        """水印透明度变化（已废弃，保留兼容性）"""
        pass

    def on_watermark_text_opacity_change(self, value):
        """文字水印透明度变化"""
        opacity = float(value)
        self.watermark_text_opacity_label_value.configure(text=f"{int(opacity * 100)}%")
        self.config.set("watermark_text_opacity", opacity)

    def on_watermark_image_opacity_change(self, value):
        """图片水印透明度变化"""
        opacity = float(value)
        self.watermark_image_opacity_label_value.configure(text=f"{int(opacity * 100)}%")
        self.config.set("watermark_image_opacity", opacity)

    def on_watermark_text_change(self, event=None):
        """水印文字变化"""
        text = self.watermark_text_entry.get()
        if text:
            self.config.set("watermark_text", text)

    def on_watermark_font_size_change(self, value):
        """水印字体大小变化"""
        font_size = int(float(value))
        self.watermark_font_size_label_value.configure(text=f"{font_size}px")
        self.config.set("watermark_font_size", font_size)

    def on_watermark_font_color_change(self, value):
        """水印字体颜色变化"""
        color_map = {
            "白色": "white",
            "黑色": "black",
            "红色": "red",
            "绿色": "green",
            "蓝色": "blue",
            "黄色": "yellow"
        }
        color_key = color_map.get(value, "white")
        self.config.set("watermark_font_color", color_key)

    def on_watermark_image_size_change(self, value):
        """水印图片大小变化"""
        size_percent = int(float(value))
        self.watermark_image_size_label_value.configure(text=f"{size_percent}%")
        self.config.set("watermark_image_scale", size_percent / 100)

    def on_watermark_enabled_change(self):
        """水印启用状态变化（已废弃，使用各自的开关）"""
        pass

    def on_watermark_text_enabled_change(self):
        """文字水印启用状态变化"""
        self.config.set("watermark_text_enabled", self.watermark_text_enabled_var.get())

    def on_watermark_image_enabled_change(self):
        """图片水印启用状态变化"""
        self.config.set("watermark_image_enabled", self.watermark_image_enabled_var.get())

    def on_browse_watermark_image(self):
        """浏览水印图片"""
        from tkinter import filedialog, messagebox

        # 获取初始目录
        initial_dir = self.get_initial_directory()

        file_path = filedialog.askopenfilename(
            title="选择水印图片",
            initialdir=initial_dir,
            filetypes=[
                ("图片文件", "*.jpg *.jpeg *.png *.JPG *.JPEG *.PNG"),
                ("JPG 文件", "*.jpg *.jpeg *.JPG *.JPEG"),
                ("PNG 文件", "*.png *.PNG"),
                ("所有文件", "*.*")
            ]
        )

        if file_path:
            # 验证图片文件
            try:
                from PIL import Image
                from src.image_utils import safe_open_image
                import shutil
                
                # 使用安全打开函数（自动尝试修复损坏的PNG）
                img, tried_fix, fixed_path = safe_open_image(file_path, auto_fix_png=True)
                
                try:
                    # 检查图片尺寸
                    if img.size[0] < 10 or img.size[1] < 10:
                        messagebox.showwarning(
                            "水印图片尺寸过小",
                            f"水印图片尺寸为 {img.size[0]}x{img.size[1]}，建议使用至少 32x32 像素的图片。\n\n是否继续使用？",
                            icon='warning'
                        )
                    
                    # 检查图片格式
                    ext = os.path.splitext(file_path)[1].lower()
                    if ext == '.jpg' or ext == '.jpeg':
                        result = messagebox.askyesno(
                            "JPG 格式提示",
                            "JPG 格式不支持透明背景，水印会有白色背景。\n\n建议使用 PNG 格式以获得最佳效果。\n\n是否继续使用 JPG 格式？",
                            icon='question'
                        )
                        if not result:
                            return
                    
                    # 图片验证通过
                    actual_path = fixed_path if tried_fix else file_path
                    self.watermark_image_entry.delete(0, "end")
                    self.watermark_image_entry.insert(0, actual_path)
                    self.config.set("watermark_image", actual_path)
                    
                    status_msg = f"已选择水印图片: {os.path.basename(file_path)} ({img.size[0]}x{img.size[1]})"
                    if tried_fix:
                        status_msg += " [已自动修复]"
                        
                        # 将修复后的文件复制到桌面
                        user_fixed = os.path.expanduser(f"~/Desktop/{os.path.basename(file_path).replace('.', '_fixed.')}")
                        shutil.copy2(fixed_path, user_fixed)
                        logger.info(f"修复后的文件已保存到: {user_fixed}")
                        
                        # 使用桌面上的修复后文件作为水印
                        actual_path = user_fixed
                        self.watermark_image_entry.delete(0, "end")
                        self.watermark_image_entry.insert(0, actual_path)
                        self.config.set("watermark_image", actual_path)
                        self.update_status(f"✓ 水印图片已修复并保存到桌面: {os.path.basename(user_fixed)}")
                    else:
                        self.update_status(status_msg)
                    
                finally:
                    # 关闭图片对象
                    img.close()
                    # 清理临时修复文件（如果使用了修复）
                    if tried_fix and fixed_path and os.path.exists(fixed_path):
                        os.remove(fixed_path)
                        logger.debug(f"已清理临时修复文件: {fixed_path}")
                    
            except Exception as e:
                error_msg = str(e)
                logger.error(f"水印图片验证失败: {error_msg}")
                
                # 提供修复建议
                if 'iCCP' in error_msg or 'checksum' in error_msg:
                    messagebox.showerror(
                        "水印图片损坏",
                        f"水印图片的 ICC 配置文件损坏。\n\n系统已尝试自动修复但失败。\n\n错误详情: {error_msg}",
                        icon='error'
                    )
                else:
                    messagebox.showerror(
                        "水印图片无效",
                        f"无法打开水印图片文件。\n\n可能的原因：\n"
                        f"1. 文件格式不兼容\n"
                        f"2. 文件已损坏\n"
                        f"3. 文件不是有效的图片文件\n\n"
                        f"错误详情: {error_msg}\n\n"
                        f"建议：使用其他图片编辑工具重新保存该文件。",
                        icon='error'
                    )
                return

    def on_slider_change(self, value):
        """质量滑块变化"""
        quality = int(float(value))
        self.quality_label.configure(text=str(quality))
        self.config.set("jpg_quality", quality)

    def on_exif_change(self):
        """EXIF 选项变化"""
        self.config.set("preserve_exif", self.preserve_exif_var.get())

    def on_threads_change(self, value):
        """线程数滑块变化"""
        threads = int(float(value))
        self.threads_label.configure(text=str(threads))
        self.config.set("concurrent_threads", threads)

    def on_browse_output(self):
        """浏览输出目录"""
        from tkinter import filedialog

        # 获取初始目录
        initial_dir = self.output_entry.get().strip()
        logger.info(f"当前输出目录: {initial_dir}")

        if not initial_dir or not os.path.exists(initial_dir):
            initial_dir = self.get_initial_directory()
            logger.info(f"使用初始目录: {initial_dir}")

        directory = filedialog.askdirectory(
            title="选择输出目录",
            initialdir=initial_dir
        )

        logger.info(f"选择的目录: {directory}")

        if directory:
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, directory)
            logger.info(f"更新输入框: {self.output_entry.get()}")
            saved = self.config.set("output_directory", directory)
            logger.info(f"保存配置: {saved}")
            logger.info(f"配置文件中的输出目录: {self.config.get('output_directory')}")

    def on_file_item_deleted(self, file_item):
        """文件项删除回调"""
        # 从 file_items 列表中移除该项
        if file_item in self.file_items:
            self.file_items.remove(file_item)
        # 更新文件计数显示
        self.update_file_count()
        # 更新状态
        self.update_status("已移除文件")

    def clear_list(self):
        """清空文件列表"""
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        self.file_items = []
        self.completed_count = 0
        self.failed_count = 0
        self.update_file_count()
        self.update_status("列表已清空")

    def update_file_count(self):
        """更新文件计数显示"""
        count = len(self.file_items)
        self.file_count_label.configure(text=f"{count}/{self.max_files}")

    def start_processing(self):
        """开始处理（根据当前选项卡执行不同功能）"""
        if not self.file_items:
            self.update_status("没有文件需要处理")
            return

        if self.is_processing:
            self.update_status("处理正在进行中...")
            return

        # 禁用处理按钮
        self.process_btn.configure(state="disabled")
        self.is_processing = True
        self.completed_count = 0
        self.failed_count = 0

        # 检查哪些功能被启用，并按顺序执行
        # 处理顺序：压缩 -> 尺寸 -> 元数据 -> 重命名 -> 水印 -> 转换
        threading.Thread(target=self.process_all_features, daemon=True).start()

    def start_conversion(self):
        """开始转换（保留兼容性）"""
        self.start_processing()

    def process_all_features(self):
        """按顺序执行所有启用的功能"""
        try:
            # 获取配置
            output_format = self.format_segbtn.get().lower()
            quality = int(self.quality_slider.get())
            preserve_exif = self.preserve_exif_var.get()
            output_dir = self.output_entry.get().strip()
            max_workers = int(self.threads_slider.get())

            # 清理 file_items 列表
            self.file_items = [item for item in self.file_items if item.winfo_exists()]
            self.update_file_count()

            # 准备文件列表
            file_list = [item.file_path for item in self.file_items]

            # 检查哪些功能被启用
            compress_enabled = self.compress_enabled_var.get()
            resize_enabled = self.resize_enabled_var.get()
            metadata_enabled = self.metadata_clean_enabled_var.get()
            rename_enabled = self.rename_enabled_var.get()
            watermark_text_enabled = self.watermark_text_enabled_var.get()
            watermark_image_enabled = self.watermark_image_enabled_var.get()
            watermark_enabled = watermark_text_enabled or watermark_image_enabled

            logger.info(f"启用的功能: 压缩={compress_enabled}, 尺寸={resize_enabled}, "
                       f"元数据={metadata_enabled}, 重命名={rename_enabled}, "
                       f"水印文字={watermark_text_enabled}, 水印图片={watermark_image_enabled}")

            # 处理顺序：压缩 -> 尺寸 -> 元数据 -> 水印 -> 重命名（重命名在最后）

            # 如果没有启用任何功能，只执行格式转换
            if not any([compress_enabled, resize_enabled, metadata_enabled, rename_enabled, watermark_enabled]):
                logger.info("没有启用任何额外功能，仅执行格式转换")
                threading.Thread(target=self.process_queue, daemon=True).start()
                return

            # 创建临时目录用于中间处理
            import tempfile
            temp_dir = tempfile.mkdtemp(prefix="heic_processor_")
            logger.info(f"创建临时目录: {temp_dir}")

            # 当前文件列表
            current_files = file_list.copy()

            # 进度回调
            def progress_callback(completed, total, result):
                self.after(0, lambda: self.on_progress_update(completed, total, result))

            # 1. 压缩
            if compress_enabled:
                logger.info("开始压缩处理...")
                self.after(0, lambda: self.update_status("正在压缩..."))
                preset = self.config.get("compress_preset", "document")
                results = self.converter.compress_batch(
                    current_files, temp_dir, preset, output_format, progress_callback
                )
                # 更新当前文件列表为压缩后的文件
                current_files = [r["output_path"] for r in results if r["success"]]
                if not current_files:
                    raise Exception("压缩失败，没有成功处理的文件")

            # 2. 尺寸调整
            if resize_enabled:
                logger.info("开始尺寸调整...")
                self.after(0, lambda: self.update_status("正在调整尺寸..."))
                mode = self.config.get("resize_mode", "width")

                # 从输入框中读取最新的值
                value_str = self.resize_value_entry.get().strip()
                if not value_str:
                    value_str = "1920"
                try:
                    value = int(value_str)
                except ValueError:
                    value = 1920

                # 根据模式设置参数
                if mode == "width":
                    width = value
                    height = 0
                    percentage = 0
                elif mode == "height":
                    width = 0
                    height = value
                    percentage = 0
                elif mode == "percentage":
                    width = 0
                    height = 0
                    percentage = value
                else:  # preset
                    width = self.config.get("resize_width", 1920)
                    height = self.config.get("resize_height", 1080)
                    percentage = 0

                maintain_aspect = self.config.get("resize_maintain_aspect", True)

                logger.info(f"尺寸调整参数: mode={mode}, width={width}, height={height}, percentage={percentage}, maintain_aspect={maintain_aspect}")

                results = self.converter.resize_batch(
                    current_files, temp_dir, mode, width, height, percentage,
                    maintain_aspect, quality, output_format, progress_callback
                )
                current_files = [r["output_path"] for r in results if r["success"]]
                if not current_files:
                    raise Exception("尺寸调整失败，没有成功处理的文件")

            # 3. 元数据清理
            if metadata_enabled:
                logger.info("开始元数据清理...")
                self.after(0, lambda: self.update_status("正在清理元数据..."))
                keep_date = self.config.get("metadata_keep_date", False)

                results = self.converter.clean_metadata_batch(
                    current_files, temp_dir, keep_date, None, output_format, quality, progress_callback
                )
                current_files = [r["output_path"] for r in results if r["success"]]
                if not current_files:
                    raise Exception("元数据清理失败，没有成功处理的文件")

            # 4. 水印添加
            if watermark_enabled:
                logger.info("开始添加水印...")
                self.after(0, lambda: self.update_status("正在添加水印..."))

                # 为水印创建临时文件列表，使用索引跟踪原始文件
                watermark_files = []
                for idx, file_path in enumerate(current_files):
                    # 使用索引获取原始文件名
                    original_name = os.path.basename(file_list[idx]) if idx < len(file_list) else os.path.basename(file_path)
                    name_without_ext = os.path.splitext(original_name)[0]

                    # 确保文件名有效
                    if not name_without_ext or name_without_ext.startswith('.'):
                        logger.warning(f"无效的原始文件名: {original_name}，使用默认名称")
                        name_without_ext = f"image_{idx+1}"

                    watermark_file = os.path.join(temp_dir, f"{name_without_ext}_watermark.{output_format}")
                    watermark_files.append({
                        "input": file_path,
                        "output": watermark_file,
                        "original_name": original_name,
                        "index": idx
                    })

                # 处理文字水印
                if watermark_text_enabled:
                    # 从输入框中读取最新的水印文字
                    text = self.watermark_text_entry.get().strip()
                    if not text:
                        text = "© 2026"  # 如果输入框为空，使用默认值
                    position = self.config.get("watermark_text_position", "bottom-right")
                    opacity = self.config.get("watermark_text_opacity", 0.5)
                    font_size = self.config.get("watermark_font_size", 24)
                    font_color = self.config.get("watermark_font_color", "white")

                    logger.info(f"文字水印参数: text={text}, position={position}, opacity={opacity}, font_size={font_size}, font_color={font_color}")

                    results = []
                    for i, file_info in enumerate(watermark_files):
                        try:
                            success, error = self.converter.watermark.add_text_watermark(
                                file_info["input"], file_info["output"], text, position, opacity,
                                font_size, font_color, 20, int(quality), output_format
                            )
                        except Exception as e:
                            logger.error(f"水印添加异常: {e}", exc_info=True)
                            success, error = False, str(e)

                        result = {
                            "input_path": file_info["input"],
                            "output_path": file_info["output"],
                            "success": success,
                            "error": error,
                            "original_name": file_info["original_name"],
                            "index": file_info["index"]
                        }
                        results.append(result)
                        progress_callback(i + 1, len(watermark_files), result)

                    current_files = [r["output_path"] for r in results if r["success"]]
                    # 更新 watermark_files 的 input 为文字水印后的文件
                    for i, file_info in enumerate(watermark_files):
                        if i < len(results) and results[i]["success"]:
                            file_info["input"] = results[i]["output_path"]

                # 处理图片水印
                if watermark_image_enabled:
                    watermark_path = self.config.get("watermark_image", "")
                    if not watermark_path or not os.path.exists(watermark_path):
                        raise Exception("请先选择水印图片")

                    position = self.config.get("watermark_image_position", "bottom-right")
                    opacity = self.config.get("watermark_image_opacity", 0.5)
                    scale = self.config.get("watermark_image_scale", 0.2)
                    margin = 20

                    # 如果同时启用了文字水印，图片水印应该基于文字水印后的文件
                    if watermark_text_enabled:
                        # 使用文字水印后的文件作为输入
                        input_files = current_files
                    else:
                        # 使用原始文件作为输入
                        input_files = [wf["input"] for wf in watermark_files]

                    results = []
                    for i, (file_info, input_file) in enumerate(zip(watermark_files, input_files)):
                        success, error = self.converter.watermark.add_image_watermark(
                            input_file, file_info["output"], watermark_path, position,
                            opacity, scale, margin, int(quality), output_format
                        )
                        result = {
                            "input_path": input_file,
                            "output_path": file_info["output"],
                            "success": success,
                            "error": error,
                            "original_name": file_info["original_name"],
                            "index": file_info["index"]
                        }
                        results.append(result)
                        progress_callback(i + 1, len(watermark_files), result)

                    current_files = [r["output_path"] for r in results if r["success"]]

            # 5. 重命名（在最后一步）
            if rename_enabled:
                logger.info("开始重命名...")
                self.after(0, lambda: self.update_status("正在重命名..."))
                # 固定使用前缀+序号模式
                pattern = "{prefix}_{counter}"
                start_counter = self.config.get("rename_counter_start", 1)
                # 从输入框中读取最新的前缀
                prefix = self.rename_prefix_entry.get()
                counter_digits = self.config.get("rename_counter_digits", 3)

                logger.info(f"重命名参数: prefix={prefix}, start_counter={start_counter}, output_format={output_format}")

                # 传递原始文件列表用于提取日期（虽然现在不需要日期，但保留参数以备将来使用）
                original_files = file_list if len(file_list) == len(current_files) else None
                results = self.converter.rename_batch(
                    current_files, output_dir, pattern, start_counter, prefix,
                    "", "", counter_digits, output_format, original_files, progress_callback
                )
                current_files = [r.get("output_path") for r in results if r.get("success")]
            else:
                # 如果没有重命名，将文件复制到最终输出目录
                logger.info("复制文件到最终输出目录...")
                self.after(0, lambda: self.update_status("正在保存文件..."))
                for i, file_path in enumerate(current_files):
                    # 提取原始文件名
                    original_name = os.path.basename(file_list[i]) if i < len(file_list) else os.path.basename(file_path)
                    name_without_ext = os.path.splitext(original_name)[0]

                    # 确保文件名有效
                    if not name_without_ext or name_without_ext.startswith('.'):
                        logger.warning(f"无效的原始文件名: {original_name}，使用默认名称")
                        name_without_ext = f"image_{i+1}"

                    final_name = f"{name_without_ext}.{output_format}"
                    final_path = os.path.join(output_dir, final_name)

                    import shutil
                    shutil.copy2(file_path, final_path)

                    # 创建结果对象
                    result = {
                        "input_path": file_list[i] if i < len(file_list) else file_path,
                        "output_path": final_path,
                        "success": True,
                        "error": None
                    }
                    progress_callback(i + 1, len(current_files), result)

            # 如果没有重命名且没有水印，将文件复制到最终输出目录（保持原文件名）
            if not rename_enabled and not watermark_enabled:
                logger.info("复制文件到最终输出目录...")
                self.after(0, lambda: self.update_status("正在保存文件..."))
                for i, file_path in enumerate(current_files):
                    # 提取原始文件名
                    original_name = os.path.basename(file_list[i]) if i < len(file_list) else os.path.basename(file_path)
                    name_without_ext = os.path.splitext(original_name)[0]
                    
                    # 确保文件名有效
                    if not name_without_ext or name_without_ext.startswith('.'):
                        logger.warning(f"无效的原始文件名: {original_name}，使用默认名称")
                        name_without_ext = f"image_{i+1}"
                    
                    final_name = f"{name_without_ext}.{output_format}"
                    final_path = os.path.join(output_dir, final_name)
                    
                    import shutil
                    shutil.copy2(file_path, final_path)
                    
                    # 创建结果对象
                    result = {
                        "input_path": file_list[i] if i < len(file_list) else file_path,
                        "output_path": final_path,
                        "success": True,
                        "error": None
                    }
                    progress_callback(i + 1, len(current_files), result)

            # 清理临时目录
            try:
                import shutil
                shutil.rmtree(temp_dir)
                logger.info(f"已清理临时目录: {temp_dir}")
            except Exception as e:
                logger.warning(f"清理临时目录失败: {e}")

            logger.info("所有处理完成")
            self.after(0, lambda: self.update_status("处理完成"))

        except Exception as error:
            error_msg = str(error)
            logger.error(f"处理过程中发生错误: {error_msg}", exc_info=True)
            self.after(0, lambda: self.update_status(f"错误: {error_msg}"))

        finally:
            self.is_processing = False
            self.after(0, lambda: self.process_btn.configure(state="normal"))

    def process_queue(self):
        """处理转换队列"""
        try:
            # 获取配置
            output_format = self.format_segbtn.get().lower()
            quality = int(self.quality_slider.get())
            preserve_exif = self.preserve_exif_var.get()
            output_dir = self.output_entry.get().strip()
            max_workers = int(self.threads_slider.get())

            # 记录输出目录信息
            logger.info(f"转换配置 - 格式: {output_format}, 质量: {quality}")
            logger.info(f"输出目录: '{output_dir}'")
            logger.info(f"输出目录长度: {len(output_dir)}")
            logger.info(f"输出目录是否为空: {not output_dir}")

            # 清理 file_items 列表，移除已被销毁的 UI 组件
            # 这修复了用户点击删除按钮后，文件仍被转换的 bug
            self.file_items = [item for item in self.file_items if item.winfo_exists()]

            # 更新文件计数显示
            self.update_file_count()

            # 准备文件列表
            file_list = [item.file_path for item in self.file_items]

            # 进度回调
            def progress_callback(completed, total, result):
                self.after(0, lambda: self.on_progress_update(completed, total, result))

            # 执行批量转换
            results = self.converter.convert_batch(
                file_list=file_list,
                output_dir=output_dir,
                format=output_format,
                quality=quality,
                preserve_exif=preserve_exif,
                max_workers=max_workers,
                progress_callback=progress_callback
            )

            # 记录历史
            for result in results:
                self.history.add_record(
                    input_path=result.input_path,
                    output_path=result.output_path,
                    format=output_format,
                    quality=quality,
                    success=result.success,
                    error=result.error,
                    duration=result.duration
                )

        except Exception as e:
            logger.error(f"转换过程中发生错误: {e}", exc_info=True)
            self.after(0, lambda: self.update_status(f"错误: {str(e)}"))

        finally:
            self.is_processing = False
            self.after(0, lambda: self.process_btn.configure(state="normal"))

    def on_progress_update(self, completed, total, result):
        """进度更新回调"""
        # 处理字典和对象两种格式
        if isinstance(result, dict):
            input_path = result.get("input_path")
            success = result.get("success")
            error = result.get("error")
        else:
            input_path = getattr(result, "input_path", None)
            success = getattr(result, "success", False)
            error = getattr(result, "error", None)

        # 找到对应的文件项
        for item in self.file_items:
            if item.file_path == input_path:
                if success:
                    item.set_status("完成", "green")
                    item.set_progress(1.0)
                    self.completed_count += 1
                else:
                    error_msg = error[:30] + "..." if error and len(error) > 30 else (error or "未知错误")
                    item.set_status(f"失败: {error_msg}", "red")
                    item.set_progress(0)
                    self.failed_count += 1
                break

        # 更新状态栏
        self.update_status(
            f"进度: {completed}/{total}",
            f"成功: {self.completed_count} | 失败: {self.failed_count}"
        )

    # ========== 新功能处理队列 ==========

    def process_compress_queue(self):
        """处理压缩队列"""
        try:
            # 获取配置
            preset_name = self.config.get("compress_preset", "document")
            output_format = self.format_segbtn.get().lower()
            output_dir = self.output_entry.get().strip()
            max_workers = int(self.threads_slider.get())

            logger.info(f"压缩配置 - 预设: {preset_name}, 格式: {output_format}")

            # 清理 file_items 列表
            self.file_items = [item for item in self.file_items if item.winfo_exists()]
            self.update_file_count()

            # 准备文件列表
            file_list = [item.file_path for item in self.file_items]

            # 进度回调
            def progress_callback(completed, total, result):
                self.after(0, lambda: self.on_progress_update(completed, total, result))

            # 执行批量压缩
            results = self.converter.compress_batch(
                file_list=file_list,
                output_dir=output_dir,
                preset_name=preset_name,
                format=output_format,
                progress_callback=progress_callback
            )

            # 记录历史
            for result in results:
                if result.get("success"):
                    self.history.add_record(
                        input_path=result["input_path"],
                        output_path=result["output_path"],
                        format=output_format,
                        quality=85,
                        success=True,
                        error=None,
                        duration=0
                    )

        except Exception as e:
            logger.error(f"压缩过程中发生错误: {e}", exc_info=True)
            self.after(0, lambda: self.update_status(f"错误: {str(e)}"))

        finally:
            self.is_processing = False
            self.after(0, lambda: self.process_btn.configure(state="normal"))

    def process_resize_queue(self):
        """处理尺寸调整队列"""
        try:
            # 获取配置
            mode = self.config.get("resize_mode", "width")
            width = self.config.get("resize_width", 1920)
            height = self.config.get("resize_height", 1080)
            maintain_aspect = self.config.get("resize_maintain_aspect", True)
            output_format = self.format_segbtn.get().lower()
            quality = int(self.quality_slider.get())
            output_dir = self.output_entry.get().strip()
            max_workers = int(self.threads_slider.get())

            logger.info(f"尺寸调整配置 - 模式: {mode}, 格式: {output_format}")

            # 清理 file_items 列表
            self.file_items = [item for item in self.file_items if item.winfo_exists()]
            self.update_file_count()

            # 准备文件列表
            file_list = [item.file_path for item in self.file_items]

            # 进度回调
            def progress_callback(completed, total, result):
                self.after(0, lambda: self.on_progress_update(completed, total, result))

            # 执行批量尺寸调整
            results = self.converter.resize_batch(
                file_list=file_list,
                output_dir=output_dir,
                mode=mode,
                width=width,
                height=height,
                maintain_aspect=maintain_aspect,
                quality=quality,
                format=output_format,
                progress_callback=progress_callback
            )

        except Exception as e:
            logger.error(f"尺寸调整过程中发生错误: {e}", exc_info=True)
            self.after(0, lambda: self.update_status(f"错误: {str(e)}"))

        finally:
            self.is_processing = False
            self.after(0, lambda: self.process_btn.configure(state="normal"))

    def process_metadata_queue(self):
        """处理元数据清理队列"""
        try:
            # 获取配置
            keep_date = self.config.get("metadata_keep_date", False)
            output_format = self.format_segbtn.get().lower()
            quality = int(self.quality_slider.get())
            output_dir = self.output_entry.get().strip()
            max_workers = int(self.threads_slider.get())

            logger.info(f"元数据清理配置 - 保留日期: {keep_date}, 格式: {output_format}")

            # 清理 file_items 列表
            self.file_items = [item for item in self.file_items if item.winfo_exists()]
            self.update_file_count()

            # 准备文件列表
            file_list = [item.file_path for item in self.file_items]

            # 进度回调
            def progress_callback(completed, total, result):
                self.after(0, lambda: self.on_progress_update(completed, total, result))

            # 执行批量元数据清理
            results = self.converter.clean_metadata_batch(
                file_list=file_list,
                output_dir=output_dir,
                keep_date=keep_date,
                format=output_format,
                quality=quality,
                progress_callback=progress_callback
            )

        except Exception as e:
            logger.error(f"元数据清理过程中发生错误: {e}", exc_info=True)
            self.after(0, lambda: self.update_status(f"错误: {str(e)}"))

        finally:
            self.is_processing = False
            self.after(0, lambda: self.process_btn.configure(state="normal"))

    def process_rename_queue(self):
        """处理重命名队列"""
        try:
            # 获取配置
            pattern = self.config.get("rename_pattern", "{date}_{counter}")
            start_counter = self.config.get("rename_counter_start", 1)
            prefix = self.config.get("rename_prefix", "")
            date_format = self.config.get("rename_date_format", "%Y%m%d")
            time_format = self.config.get("rename_time_format", "%H%M%S")
            counter_digits = self.config.get("rename_counter_digits", 3)
            output_dir = self.output_entry.get().strip()

            logger.info(f"重命名配置 - 模式: {pattern}")

            # 清理 file_items 列表
            self.file_items = [item for item in self.file_items if item.winfo_exists()]
            self.update_file_count()

            # 准备文件列表
            file_list = [item.file_path for item in self.file_items]

            # 进度回调
            def progress_callback(completed, total, result):
                self.after(0, lambda: self.on_progress_update(completed, total, result))

            # 执行批量重命名
            results = self.converter.rename_batch(
                file_list=file_list,
                output_dir=output_dir,
                pattern=pattern,
                start_counter=start_counter,
                prefix=prefix,
                date_format=date_format,
                time_format=time_format,
                counter_digits=counter_digits,
                progress_callback=progress_callback
            )

        except Exception as e:
            logger.error(f"重命名过程中发生错误: {e}", exc_info=True)
            self.after(0, lambda: self.update_status(f"错误: {str(e)}"))

        finally:
            self.is_processing = False
            self.after(0, lambda: self.process_btn.configure(state="normal"))

    def process_watermark_queue(self):
        """处理水印添加队列"""
        try:
            # 获取配置
            watermark_type = self.config.get("watermark_type", "text")
            text = self.config.get("watermark_text", "© 2026")
            font_size = self.config.get("watermark_font_size", 24)
            font_color = self.config.get("watermark_font_color", "white")
            output_format = self.format_segbtn.get().lower()
            quality = int(self.quality_slider.get())
            output_dir = self.output_entry.get().strip()
            max_workers = int(self.threads_slider.get())

            # 根据水印类型获取相应的位置和透明度配置
            if watermark_type == "text":
                position = self.config.get("watermark_text_position", "bottom-right")
                opacity = self.config.get("watermark_text_opacity", 0.5)
            else:  # image
                position = self.config.get("watermark_image_position", "bottom-right")
                opacity = self.config.get("watermark_image_opacity", 0.5)

            logger.info(f"水印配置 - 类型: {watermark_type}, 位置: {position}, 透明度: {opacity}")

            # 清理 file_items 列表
            self.file_items = [item for item in self.file_items if item.winfo_exists()]
            self.update_file_count()

            # 准备文件列表
            file_list = [item.file_path for item in self.file_items]

            # 进度回调
            def progress_callback(completed, total, result):
                self.after(0, lambda: self.on_progress_update(completed, total, result))

            # 执行批量水印添加
            if watermark_type == "text":
                results = self.converter.add_text_watermark_batch(
                    file_list=file_list,
                    output_dir=output_dir,
                    text=text,
                    position=position,
                    opacity=opacity,
                    font_size=font_size,
                    font_color=font_color,
                    quality=quality,
                    format=output_format,
                    progress_callback=progress_callback
                )
            else:
                # 图片水印
                watermark_image = self.config.get("watermark_image", "")
                if not watermark_image or not os.path.exists(watermark_image):
                    self.after(0, lambda: self.update_status("请先选择水印图片"))
                    return

                scale = self.config.get("watermark_image_scale", 0.2)
                margin = self.config.get("watermark_image_margin", 20)

                results = self.converter.add_image_watermark_batch(
                    file_list=file_list,
                    output_dir=output_dir,
                    watermark_path=watermark_image,
                    position=position,
                    opacity=opacity,
                    scale=scale,
                    margin=margin,
                    quality=quality,
                    format=output_format,
                    progress_callback=progress_callback
                )

        except Exception as e:
            logger.error(f"水印添加过程中发生错误: {e}", exc_info=True)
            self.after(0, lambda: self.update_status(f"错误: {str(e)}"))

        finally:
            self.is_processing = False
            self.after(0, lambda: self.process_btn.configure(state="normal"))

    def update_status(self, status=None, stats=None):
        """更新状态栏"""
        if status:
            self.status_label.configure(text=status)
        if stats:
            self.stats_label.configure(text=stats)

    def on_closing(self):
        """窗口关闭事件"""
        # 保存窗口大小
        self.config.set("window_width", self.winfo_width())
        self.config.set("window_height", self.winfo_height())

        # 保存输出目录
        output_dir = self.output_entry.get().strip()
        if output_dir:
            self.config.set("output_directory", output_dir)

        # 清理日志
        logger.cleanup_old_logs(days=30)

        # 清理历史记录
        self.history.cleanup_old_records(days=30)

        self.destroy()


def main():
    """主函数"""
    print("=" * 50)
    print("Deepin 图片处理工具 v3.0")
    print("=" * 50)
    print("功能：转换、压缩、尺寸、元数据、重命名、水印")
    print("=" * 50)
    print("Copyright (c) 2026 kookboy (From scratch)")
    print("All rights reserved.")
    print()
    print("本软件仅供学习和个人使用。")
    print("未经作者书面许可，不得用于商业目的。")
    print("=" * 50)
    print()

    logger.info("启动图片处理工具应用")
    app = ConverterApp()
    app.mainloop()
    logger.info("退出图片处理工具应用")


if __name__ == "__main__":
    main()
