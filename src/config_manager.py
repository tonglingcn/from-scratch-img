"""
Deepin HEIC 批量转换器 - 模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
配置管理模块
负责加载、保存和管理用户偏好设置
"""
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_dir: Optional[str] = None):
        """
        初始化配置管理器

        Args:
            config_dir: 配置文件目录，默认为 ~/.config/from-scratch-img/
        """
        if config_dir:
            self.config_dir = Path(config_dir)
        else:
            self.config_dir = Path.home() / ".config" / "from-scratch-img"

        self.config_file = self.config_dir / "config.json"
        self.config = self._load_default_config()
        self._ensure_config_dir()
        self.load()

    def _ensure_config_dir(self):
        """确保配置目录存在"""
        self.config_dir.mkdir(parents=True, exist_ok=True)

    def _load_default_config(self) -> Dict[str, Any]:
        """加载默认配置"""
        return {
            # 基础转换配置
            "output_format": "jpg",
            "jpg_quality": 90,
            "preserve_exif": False,
            "output_directory": "",
            "concurrent_threads": 4,
            "window_width": 700,
            "window_height": 500,
            "theme": "System",
            "language": "zh_CN",
            "last_output_dir": "",

            # 压缩配置
            "compress_preset": "document",
            "compress_enabled": False,

            # 尺寸调整配置
            "resize_mode": "width",
            "resize_width": 1920,
            "resize_height": 1080,
            "resize_percentage": 80,
            "resize_maintain_aspect": True,
            "resize_enabled": False,

            # 元数据清理配置
            "metadata_keep_date": False,
            "metadata_clean_enabled": False,

            # 重命名配置
            "rename_pattern": "",
            "rename_counter_start": 1,
            "rename_prefix": "",
            "rename_date_format": "%Y%m%d",
            "rename_time_format": "%H%M%S",
            "rename_counter_digits": 3,
            "rename_enabled": False,

            # 水印配置
            "watermark_type": "text",  # text 或 image
            "watermark_text": "© 2026",
            "watermark_image_path": "",
            "watermark_position": "bottom-right",
            "watermark_opacity": 0.5,
            "watermark_font_size": 24,
            "watermark_font_color": "white",
            "watermark_scale": 0.2,
            "watermark_margin": 20,
            "watermark_enabled": False
        }

    def load(self) -> bool:
        """
        从文件加载配置

        Returns:
            加载成功返回 True，否则返回 False
        """
        if not self.config_file.exists():
            return False

        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                loaded_config = json.load(f)
                # 合并配置，保留默认配置中不存在的键
                self.config.update(loaded_config)
            return True
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return False

    def save(self) -> bool:
        """
        保存配置到文件

        Returns:
            保存成功返回 True，否则返回 False
        """
        try:
            self._ensure_config_dir()
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False

    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项

        Args:
            key: 配置键
            default: 默认值

        Returns:
            配置值
        """
        return self.config.get(key, default)

    def set(self, key: str, value: Any) -> bool:
        """
        设置配置项

        Args:
            key: 配置键
            value: 配置值

        Returns:
            设置成功返回 True
        """
        self.config[key] = value
        return self.save()

    def update(self, config_dict: Dict[str, Any]) -> bool:
        """
        批量更新配置

        Args:
            config_dict: 配置字典

        Returns:
            更新成功返回 True
        """
        self.config.update(config_dict)
        return self.save()

    def reset(self) -> bool:
        """
        重置为默认配置

        Returns:
            重置成功返回 True
        """
        self.config = self._load_default_config()
        return self.save()

    def get_all(self) -> Dict[str, Any]:
        """
        获取所有配置

        Returns:
            配置字典
        """
        return self.config.copy()