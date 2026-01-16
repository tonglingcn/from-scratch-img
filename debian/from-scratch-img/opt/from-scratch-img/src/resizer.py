"""
Deepin HEIC 批量转换器 - 尺寸调整模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
尺寸调整模块
提供批量调整图片尺寸功能
"""
import os
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from PIL import Image
import pillow_heif

from .logger import logger
from .image_utils import safe_open_image

# 注册 HEIF 支持
pillow_heif.register_heif_opener()


class ImageResizer:
    """图片尺寸调整器"""

    # 预设尺寸配置
    PRESETS = {
        "id_photo": {
            "name": "证件照",
            "description": "标准证件照尺寸",
            "width": 295,
            "height": 413,
            "maintain_aspect": False
        },
        "id_photo_small": {
            "name": "小证件照",
            "description": "小尺寸证件照",
            "width": 195,
            "height": 273,
            "maintain_aspect": False
        },
        "document_small": {
            "name": "小插图",
            "description": "文档小插图",
            "width": 600,
            "height": 450,
            "maintain_aspect": True
        },
        "document_medium": {
            "name": "中插图",
            "description": "文档中插图",
            "width": 800,
            "height": 600,
            "maintain_aspect": True
        },
        "document_large": {
            "name": "大插图",
            "description": "文档大插图",
            "width": 1200,
            "height": 900,
            "maintain_aspect": True
        },
        "web_thumbnail": {
            "name": "网页缩略图",
            "description": "网页缩略图",
            "width": 320,
            "height": 240,
            "maintain_aspect": True
        },
        "web_banner": {
            "name": "网页横幅",
            "description": "网页横幅图",
            "width": 1920,
            "height": 1080,
            "maintain_aspect": True
        },
        "presentation": {
            "name": "演示文稿",
            "description": "PPT 演示文稿图片",
            "width": 1024,
            "height": 768,
            "maintain_aspect": True
        },
        "social_media": {
            "name": "社交媒体",
            "description": "社交媒体分享图片",
            "width": 1080,
            "height": 1080,
            "maintain_aspect": False
        },
        "print_a4": {
            "name": "A4 打印",
            "description": "A4 纸打印（300 DPI）",
            "width": 2480,
            "height": 3508,
            "maintain_aspect": True
        }
    }

    def __init__(self):
        """初始化尺寸调整器"""
        pass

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

    def resize_with_preset(
        self,
        input_path: str,
        output_path: str,
        preset_name: str,
        quality: int = 90,
        format: str = "jpg"
    ) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
        """
        使用预设调整图片尺寸

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            preset_name: 预设名称
            quality: 输出质量
            format: 输出格式

        Returns:
            (成功状态, 错误信息, 尺寸信息)
        """
        preset = self.get_preset_info(preset_name)
        if not preset:
            return False, f"未找到预设: {preset_name}", None

        return self.resize_image(
            input_path,
            output_path,
            mode="preset",
            width=preset["width"],
            height=preset["height"],
            maintain_aspect=preset["maintain_aspect"],
            quality=quality,
            format=format
        )

    def resize_image(
        self,
        input_path: str,
        output_path: str,
        mode: str = "width",
        width: Optional[int] = None,
        height: Optional[int] = None,
        percentage: Optional[int] = None,
        maintain_aspect: bool = True,
        quality: int = 90,
        format: str = "jpg"
    ) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
        """
        调整图片尺寸

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            mode: 调整模式 (width/height/percentage/preset)
            width: 目标宽度
            height: 目标高度
            percentage: 缩放百分比
            maintain_aspect: 是否保持宽高比
            quality: 输出质量
            format: 输出格式

        Returns:
            (成功状态, 错误信息, 尺寸信息)
        """
        try:
            # 验证文件是否存在
            if not os.path.exists(input_path):
                return False, f"文件不存在: {input_path}", None

            # 验证文件大小
            file_size = os.path.getsize(input_path)
            if file_size == 0:
                return False, f"文件为空: {input_path}", None

            # 验证文件扩展名（可选，仅供参考）
            ext = Path(input_path).suffix.lower()
            if ext not in ['.png', '.jpg', '.jpeg', '.webp', '.heic', '.heif']:
                logger.warning(f"不常见的文件扩展名: {ext}")

            # 使用安全打开函数（自动修复损坏的 PNG）
            img, tried_fix, fixed_path = safe_open_image(input_path, auto_fix_png=True)

            # 使用上下文管理器确保文件正确关闭
            with img:
                original_width, original_height = img.size

                # 计算新尺寸
                if mode == "width":
                    if not width:
                        return False, "宽度模式需要指定宽度参数", None
                    if maintain_aspect:
                        ratio = width / original_width
                        new_width = width
                        new_height = int(original_height * ratio)
                    else:
                        new_width = width
                        new_height = original_height

                elif mode == "height":
                    if not height:
                        return False, "高度模式需要指定高度参数", None
                    if maintain_aspect:
                        ratio = height / original_height
                        new_height = height
                        new_width = int(original_width * ratio)
                    else:
                        new_height = height
                        new_width = original_width

                elif mode == "percentage":
                    if not percentage:
                        return False, "百分比模式需要指定百分比参数", None
                    ratio = percentage / 100.0
                    new_width = int(original_width * ratio)
                    new_height = int(original_height * ratio)

                elif mode == "preset":
                    if not width or not height:
                        return False, "预设模式需要指定宽度和高度", None
                    if maintain_aspect:
                        # 计算缩放比例以适应目标尺寸
                        width_ratio = width / original_width
                        height_ratio = height / original_height
                        ratio = min(width_ratio, height_ratio)
                        new_width = int(original_width * ratio)
                        new_height = int(original_height * ratio)
                    else:
                        new_width = width
                        new_height = height

                else:
                    return False, f"不支持的调整模式: {mode}", None

                # 使用高质量缩放
                resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

                # 准备保存参数
                save_kwargs = {}

                # 根据格式处理
                if format.lower() in ["jpg", "jpeg"]:
                    save_kwargs["quality"] = quality
                    if resized_img.mode == "RGBA":
                        resized_img = resized_img.convert("RGB")
                elif format.lower() == "webp":
                    save_kwargs["quality"] = quality
                elif format.lower() == "png":
                    pass
                else:
                    return False, f"不支持的格式: {format}", None

                # 确保输出目录存在
                output_dir = os.path.dirname(output_path)
                if output_dir:
                    os.makedirs(output_dir, exist_ok=True)

                # 保存文件 - PIL 使用 JPEG 而不是 JPG
                save_format = "JPEG" if format.upper() == "JPG" else format.upper()
                
                # 保留 EXIF 信息（如果格式支持）
                if format.lower() in ["jpg", "jpeg"] and hasattr(img, 'info'):
                    # 对于 JPEG，保留 EXIF 信息
                    exif = img.info.get('exif')
                    if exif:
                        # 检查 EXIF 数据长度（JPEG 最大限制 65535 字节）
                        if len(exif) > 65535:
                            logger.warning(f"EXIF 数据过长 ({len(exif)} 字节)，将被截断")
                            # 截断 EXIF 数据
                            exif = exif[:65000]
                        save_kwargs['exif'] = exif
                
                try:
                    resized_img.save(output_path, format=save_format, **save_kwargs)
                except ValueError as e:
                    if "EXIF data is too long" in str(e):
                        # 如果仍然太长，尝试不保留 EXIF
                        logger.warning(f"EXIF 数据仍然过长，尝试不保留 EXIF: {e}")
                        if 'exif' in save_kwargs:
                            del save_kwargs['exif']
                        resized_img.save(output_path, format=save_format, **save_kwargs)
                    else:
                        raise

                # 尺寸信息
                size_info = {
                    "original_width": original_width,
                    "original_height": original_height,
                    "new_width": new_width,
                    "new_height": new_height,
                    "scale_ratio": new_width / original_width
                }

                logger.info(f"尺寸调整成功: {input_path} -> {output_path}, {original_width}x{original_height} -> {new_width}x{new_height}")

                # 清理临时修复文件
                if tried_fix and fixed_path and os.path.exists(fixed_path):
                    try:
                        os.remove(fixed_path)
                        logger.debug(f"已清理临时修复文件: {fixed_path}")
                    except Exception as cleanup_error:
                        logger.warning(f"清理临时文件失败: {cleanup_error}")

                return True, None, size_info

        except Exception as e:
            error_msg = str(e)
            logger.error(f"尺寸调整失败: {input_path} - {error_msg}", exc_info=True)
            return False, error_msg, None

    def batch_resize(
        self,
        file_list: list,
        output_dir: str,
        mode: str = "width",
        width: Optional[int] = None,
        height: Optional[int] = None,
        percentage: Optional[int] = None,
        maintain_aspect: bool = True,
        quality: int = 90,
        format: str = "jpg",
        progress_callback: Optional[callable] = None
    ) -> list[Dict[str, Any]]:
        """
        批量调整图片尺寸

        Args:
            file_list: 输入文件列表
            output_dir: 输出目录
            mode: 调整模式
            width: 目标宽度
            height: 目标高度
            percentage: 缩放百分比
            maintain_aspect: 是否保持宽高比
            quality: 输出质量
            format: 输出格式
            progress_callback: 进度回调函数

        Returns:
            结果列表
        """
        results = []
        total = len(file_list)

        for index, input_path in enumerate(file_list):
            # 生成输出路径
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            output_path = os.path.join(output_dir, f"{base_name}.{format.lower()}")

            # 执行调整
            success, error, size_info = self.resize_image(
                input_path,
                output_path,
                mode=mode,
                width=width,
                height=height,
                percentage=percentage,
                maintain_aspect=maintain_aspect,
                quality=quality,
                format=format
            )

            # 记录结果
            result = {
                "input_path": input_path,
                "output_path": output_path,
                "success": success,
                "error": error,
                "size_info": size_info
            }
            results.append(result)

            # 调用进度回调
            if progress_callback:
                progress_callback(index + 1, total, result)

        return results

    def get_image_info(self, image_path: str) -> Optional[Dict[str, Any]]:
        """
        获取图片信息

        Args:
            image_path: 图片路径

        Returns:
            图片信息字典
        """
        try:
            with Image.open(image_path) as img:
                width, height = img.size
                file_size = os.path.getsize(image_path)

                return {
                    "width": width,
                    "height": height,
                    "aspect_ratio": width / height,
                    "file_size": file_size,
                    "file_size_mb": file_size / (1024 * 1024),
                    "mode": img.mode,
                    "format": img.format
                }
        except Exception as e:
            logger.error(f"获取图片信息失败: {image_path} - {e}", exc_info=True)
            return None