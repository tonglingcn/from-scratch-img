"""
Deepin HEIC 批量转换器 - 测试模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
转换器测试
"""
import pytest
import tempfile
import os
from pathlib import Path
from PIL import Image

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.converter import Converter, ConversionResult


class TestConverter:
    """转换器测试类"""

    def setup_method(self):
        """每个测试方法前的设置"""
        self.converter = Converter()
        self.temp_dir = tempfile.mkdtemp()

    def teardown_method(self):
        """每个测试方法后的清理"""
        import shutil
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)

    def test_supported_formats(self):
        """测试支持的格式"""
        formats = self.converter.get_supported_formats()
        assert "jpg" in formats
        assert "png" in formats
        assert "webp" in formats

    def test_input_formats(self):
        """测试输入格式"""
        formats = self.converter.get_input_formats()
        assert "heic" in formats
        assert "heif" in formats

    def test_convert_jpg(self):
        """测试转换为 JPG"""
        # 创建测试图片
        test_image = Image.new("RGB", (100, 100), color="red")
        test_path = os.path.join(self.temp_dir, "test.jpg")
        test_image.save(test_path)

        # 转换为 JPG
        output_path = os.path.join(self.temp_dir, "output.jpg")
        result = self.converter.convert_file(
            test_path,
            output_path,
            format="jpg",
            quality=90
        )

        assert result.success is True
        assert os.path.exists(output_path)

    def test_convert_png(self):
        """测试转换为 PNG"""
        # 创建测试图片
        test_image = Image.new("RGBA", (100, 100), color=(255, 0, 0, 128))
        test_path = os.path.join(self.temp_dir, "test.png")
        test_image.save(test_path)

        # 转换为 PNG
        output_path = os.path.join(self.temp_dir, "output.png")
        result = self.converter.convert_file(
            test_path,
            output_path,
            format="png"
        )

        assert result.success is True
        assert os.path.exists(output_path)

    def test_convert_rgba_to_jpg(self):
        """测试 RGBA 图片转换为 JPG"""
        # 创建 RGBA 图片
        test_image = Image.new("RGBA", (100, 100), color=(255, 0, 0, 128))
        test_path = os.path.join(self.temp_dir, "test.png")
        test_image.save(test_path)

        # 转换为 JPG（应该自动转换为 RGB）
        output_path = os.path.join(self.temp_dir, "output.jpg")
        result = self.converter.convert_file(
            test_path,
            output_path,
            format="jpg",
            quality=90
        )

        assert result.success is True
        assert os.path.exists(output_path)

        # 验证输出是 RGB 模式
        output_image = Image.open(output_path)
        assert output_image.mode == "RGB"

    def test_convert_nonexistent_file(self):
        """测试转换不存在的文件"""
        output_path = os.path.join(self.temp_dir, "output.jpg")
        result = self.converter.convert_file(
            "/nonexistent/file.jpg",
            output_path,
            format="jpg"
        )

        assert result.success is False
        assert result.error is not None

    def test_batch_convert(self):
        """测试批量转换"""
        # 创建多个测试图片
        file_list = []
        for i in range(3):
            test_image = Image.new("RGB", (50, 50), color="blue")
            test_path = os.path.join(self.temp_dir, f"test_{i}.jpg")
            test_image.save(test_path)
            file_list.append(test_path)

        # 批量转换
        output_dir = os.path.join(self.temp_dir, "output")
        results = self.converter.convert_batch(
            file_list=file_list,
            output_dir=output_dir,
            format="jpg",
            quality=90,
            max_workers=2
        )

        assert len(results) == 3
        assert all(r.success for r in results)
        assert all(os.path.exists(r.output_path) for r in results)

    def test_convert_with_custom_output_dir(self):
        """测试使用自定义输出目录"""
        # 创建测试图片
        test_image = Image.new("RGB", (100, 100), color="green")
        test_path = os.path.join(self.temp_dir, "test.jpg")
        test_image.save(test_path)

        # 使用自定义输出目录
        custom_output_dir = os.path.join(self.temp_dir, "custom_output")
        output_path = os.path.join(custom_output_dir, "output.jpg")
        result = self.converter.convert_file(
            test_path,
            output_path,
            format="jpg",
            quality=90
        )

        assert result.success is True
        assert os.path.exists(output_path)
        assert os.path.exists(custom_output_dir)