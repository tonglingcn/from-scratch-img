"""
Deepin HEIC 批量转换器 - 测试模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
配置管理器测试
"""
import pytest
import json
import tempfile
import os
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config_manager import ConfigManager


class TestConfigManager:
    """配置管理器测试类"""

    def test_default_config(self):
        """测试默认配置"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = ConfigManager(tmpdir)
            assert config.get("output_format") == "jpg"
            assert config.get("jpg_quality") == 90
            assert config.get("preserve_exif") is False
            assert config.get("concurrent_threads") == 4

    def test_save_and_load(self):
        """测试保存和加载配置"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = ConfigManager(tmpdir)

            # 修改配置
            config.set("output_format", "png")
            config.set("jpg_quality", 85)

            # 创建新的配置管理器实例并加载
            config2 = ConfigManager(tmpdir)
            assert config2.get("output_format") == "png"
            assert config2.get("jpg_quality") == 85

    def test_update_config(self):
        """测试批量更新配置"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = ConfigManager(tmpdir)

            updates = {
                "output_format": "webp",
                "jpg_quality": 95,
                "preserve_exif": True
            }
            config.update(updates)

            assert config.get("output_format") == "webp"
            assert config.get("jpg_quality") == 95
            assert config.get("preserve_exif") is True

    def test_reset_config(self):
        """测试重置配置"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = ConfigManager(tmpdir)

            # 修改配置
            config.set("output_format", "png")

            # 重置配置
            config.reset()

            assert config.get("output_format") == "jpg"

    def test_get_all_config(self):
        """测试获取所有配置"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = ConfigManager(tmpdir)

            all_config = config.get_all()
            assert isinstance(all_config, dict)
            assert "output_format" in all_config
            assert "jpg_quality" in all_config

    def test_get_with_default(self):
        """测试获取配置时使用默认值"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config = ConfigManager(tmpdir)

            # 获取不存在的配置项
            value = config.get("nonexistent_key", "default_value")
            assert value == "default_value"