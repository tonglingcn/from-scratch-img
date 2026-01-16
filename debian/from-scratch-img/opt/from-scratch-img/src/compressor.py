"""
Deepin HEIC 批量转换器 - 图片压缩模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
图片压缩优化模块
提供智能压缩算法和预设压缩等级
"""
import os
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List
from PIL import Image
import pillow_heif

from .logger import logger

# 注册 HEIF 支持
pillow_heif.register_heif_opener()


class ImageCompressor:
    """图片压缩器"""

    # 预设压缩配置
    PRESETS = {
        "email": {
            "name": "邮件附件",
            "description": "适合作为邮件附件，文件较小",
            "quality": 75,
            "max_width": 1200,
            "max_height": 1200,
            "optimize": True
        },
        "document": {
            "name": "文档插图",
            "description": "适合文档中的图片，质量适中",
            "quality": 85,
            "max_width": 1800,
            "max_height": 1800,
            "optimize": True
        },
        "web": {
            "name": "网页图片",
            "description": "适合网站使用，平衡质量和体积",
            "quality": 80,
            "max_width": 1920,
            "max_height": 1080,
            "optimize": True
        },
        "high_quality": {
            "name": "高质量",
            "description": "保持高质量，仅轻度压缩",
            "quality": 95,
            "max_width": None,
            "max_height": None,
            "optimize": False
        },
        "ultra_light": {
            "name": "超轻量",
            "description": "极致压缩，文件最小",
            "quality": 60,
            "max_width": 800,
            "max_height": 800,
            "optimize": True
        }
    }

    def __init__(self):
        """初始化压缩器"""
        self.current_preset = None

    def get_preset_names(self) -> list[str]:
        """获取所有预设名称"""
        return list(self.PRESETS.keys())

    def get_preset_info(self, preset_name: str) -> Optional[Dict[str, Any]]:
        """
        获取预设信息

        Args:
            preset_name: 预设名称

        Returns:
            预设配置字典
        """
        return self.PRESETS.get(preset_name)

    def compress_with_preset(
        self,
        input_path: str,
        output_path: str,
        preset_name: str,
        format: str = "jpg"
    ) -> Tuple[bool, Optional[str], Optional[float]]:
        """
        使用预设压缩图片

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            preset_name: 预设名称
            format: 输出格式

        Returns:
            (成功状态, 错误信息, 压缩率)
        """
        preset = self.get_preset_info(preset_name)
        if not preset:
            return False, f"未找到预设: {preset_name}", None

        return self.compress_image(
            input_path,
            output_path,
            quality=preset["quality"],
            max_width=preset["max_width"],
            max_height=preset["max_height"],
            optimize=preset["optimize"],
            format=format
        )

    def compress_image(
        self,
        input_path: str,
        output_path: str,
        quality: int = 85,
        max_width: Optional[int] = None,
        max_height: Optional[int] = None,
        optimize: bool = True,
        format: str = "jpg"
    ) -> Tuple[bool, Optional[str], Optional[float]]:
        """
        压缩图片

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            quality: 质量参数 (0-100)
            max_width: 最大宽度（None 表示不限制）
            max_height: 最大高度（None 表示不限制）
            optimize: 是否优化
            format: 输出格式

        Returns:
            (成功状态, 错误信息, 压缩率)
        """
        try:
            # 获取原始文件大小
            original_size = os.path.getsize(input_path)

            # 打开图片
            with Image.open(input_path) as img:
                # 调整尺寸（如果需要）
                if max_width or max_height:
                    img = self._resize_to_fit(img, max_width, max_height)

                # 准备保存参数
                save_kwargs = {"optimize": optimize}

                # 根据格式处理
                if format.lower() in ["jpg", "jpeg"]:
                    save_kwargs["quality"] = quality
                    # JPG 不支持透明度，转换为 RGB
                    if img.mode == "RGBA":
                        img = img.convert("RGB")
                elif format.lower() == "webp":
                    save_kwargs["quality"] = quality
                    # WebP 支持透明度
                    pass
                elif format.lower() == "png":
                    # PNG 使用不同的优化方式
                    save_kwargs["optimize"] = True
                    # PNG 不支持 quality 参数
                    pass
                else:
                    return False, f"不支持的格式: {format}", None

                # 确保输出目录存在
                output_dir = os.path.dirname(output_path)
                if output_dir:
                    os.makedirs(output_dir, exist_ok=True)

                # 保存文件 - PIL 使用 JPEG 而不是 JPG
                save_format = "JPEG" if format.upper() == "JPG" else format.upper()
                img.save(output_path, format=save_format, **save_kwargs)

            # 计算压缩率
            compressed_size = os.path.getsize(output_path)
            compression_ratio = (original_size - compressed_size) / original_size * 100

            logger.info(f"压缩成功: {input_path} -> {output_path}, 压缩率: {compression_ratio:.2f}%")

            return True, None, compression_ratio

        except Exception as e:
            error_msg = str(e)
            logger.error(f"压缩失败: {input_path} - {error_msg}", exc_info=True)
            return False, error_msg, None

    def _resize_to_fit(
        self,
        img: Image.Image,
        max_width: Optional[int],
        max_height: Optional[int]
    ) -> Image.Image:
        """
        调整图片尺寸以适应最大宽高

        Args:
            img: PIL Image 对象
            max_width: 最大宽度
            max_height: 最大高度

        Returns:
            调整后的图片
        """
        original_width, original_height = img.size

        # 如果没有限制，直接返回
        if not max_width and not max_height:
            return img

        # 计算缩放比例
        width_ratio = max_width / original_width if max_width else float('inf')
        height_ratio = max_height / original_height if max_height else float('inf')
        ratio = min(width_ratio, height_ratio)

        # 如果不需要缩放，直接返回
        if ratio >= 1:
            return img

        # 计算新尺寸
        new_width = int(original_width * ratio)
        new_height = int(original_height * ratio)

        # 使用高质量缩放
        return img.resize((new_width, new_height), Image.Resampling.LANCZOS)

    def batch_compress(
        self,
        file_list: list,
        output_dir: str,
        preset_name: str,
        format: str = "jpg",
        progress_callback: Optional[callable] = None
    ) -> list[Dict[str, Any]]:
        """
        批量压缩图片

        Args:
            file_list: 输入文件列表
            output_dir: 输出目录
            preset_name: 预设名称
            format: 输出格式
            progress_callback: 进度回调函数

        Returns:
            结果列表，每个元素包含文件名、成功状态、错误信息、压缩率
        """
        results = []
        total = len(file_list)

        for index, input_path in enumerate(file_list):
            # 生成输出路径
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            output_path = os.path.join(output_dir, f"{base_name}.{format.lower()}")

            # 执行压缩
            success, error, ratio = self.compress_with_preset(
                input_path,
                output_path,
                preset_name,
                format
            )

            # 记录结果
            result = {
                "input_path": input_path,
                "output_path": output_path,
                "success": success,
                "error": error,
                "compression_ratio": ratio
            }
            results.append(result)

            # 调用进度回调
            if progress_callback:
                progress_callback(index + 1, total, result)

        return results

    def estimate_compression(
        self,
        input_path: str,
        preset_name: str,
        format: str = "jpg"
    ) -> Dict[str, Any]:
        """
        估算压缩效果（不实际保存文件）

        Args:
            input_path: 输入文件路径
            preset_name: 预设名称
            format: 输出格式

        Returns:
            包含原始大小、估算压缩后大小、估算压缩率的字典
        """
        try:
            preset = self.get_preset_info(preset_name)
            if not preset:
                return {"error": f"未找到预设: {preset_name}"}

            # 获取原始文件大小
            original_size = os.path.getsize(input_path)

            # 简单估算：根据质量和尺寸调整估算
            quality_factor = preset["quality"] / 100.0

            # 尺寸调整因子
            size_factor = 1.0
            if preset["max_width"] or preset["max_height"]:
                with Image.open(input_path) as img:
                    width, height = img.size
                    if preset["max_width"] and width > preset["max_width"]:
                        size_factor = min(size_factor, preset["max_width"] / width)
                    if preset["max_height"] and height > preset["max_height"]:
                        size_factor = min(size_factor, preset["max_height"] / height)

            # 估算压缩率（基于经验值）
            # JPG 格式通常可以压缩到原来的 30-70%
            base_compression = 0.6  # 基础压缩率
            estimated_ratio = base_compression * quality_factor * size_factor

            estimated_size = int(original_size * estimated_ratio)
            compression_ratio = (original_size - estimated_size) / original_size * 100

            return {
                "original_size": original_size,
                "estimated_size": estimated_size,
                "compression_ratio": compression_ratio,
                "original_size_mb": original_size / (1024 * 1024),
                "estimated_size_mb": estimated_size / (1024 * 1024)
            }

        except Exception as e:
            return {"error": str(e)}