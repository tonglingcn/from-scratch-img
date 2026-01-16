"""
Deepin HEIC 批量转换器 - 模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
图像转换核心模块
负责 HEIC/HEIF 到其他格式的转换
"""
import os
import threading
from pathlib import Path
from typing import Optional, Callable, Dict, Any, Set
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image
import pillow_heif

from .logger import logger
from .compressor import ImageCompressor
from .resizer import ImageResizer
from .metadata_cleaner import MetadataCleaner
from .renamer import FileRenamer
from .watermark import WatermarkAdder
from .image_utils import safe_open_image


class ConversionResult:
    """转换结果"""

    def __init__(self, input_path: str, output_path: str, success: bool, error: Optional[str] = None):
        self.input_path = input_path
        self.output_path = output_path
        self.success = success
        self.error = error
        self.start_time = None
        self.end_time = None

    @property
    def duration(self) -> Optional[float]:
        """获取转换耗时（秒）"""
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return None


class Converter:
    """图像转换器"""

    def __init__(self):
        """初始化转换器"""
        # 注册 HEIF 支持
        pillow_heif.register_heif_opener()
        self._lock = threading.Lock()
        self._progress_callbacks: Dict[str, Callable] = {}

        # 初始化新功能模块
        self.compressor = ImageCompressor()
        self.resizer = ImageResizer()
        self.metadata_cleaner = MetadataCleaner()
        self.renamer = FileRenamer()
        self.watermark = WatermarkAdder()

    def convert_file(
        self,
        input_path: str,
        output_path: str,
        format: str = "jpg",
        quality: int = 90,
        preserve_exif: bool = False,
        retry_count: int = 0,
        task_id: Optional[str] = None
    ) -> ConversionResult:
        """
        转换单个文件

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            format: 输出格式（jpg/png/webp）
            quality: JPG 质量（0-100）
            preserve_exif: 是否保留 EXIF 元数据
            retry_count: 重试次数
            task_id: 任务 ID（用于进度回调）

        Returns:
            转换结果
        """
        result = ConversionResult(input_path, output_path, False)
        result.start_time = logger.logger.handlers[0].formatter.converter.time if hasattr(logger.logger.handlers[0].formatter.converter, 'time') else None

        try:
            # 确保输出目录存在
            output_dir = os.path.dirname(output_path)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)

            # 使用安全打开函数（自动修复损坏的 PNG）
            img, tried_fix, fixed_path = safe_open_image(input_path, auto_fix_png=True)

            try:
                # 处理 EXIF 元数据
                if not preserve_exif:
                    img.info = {}

                # 准备保存参数
                save_kwargs = {}

                # 根据格式处理
                if format.lower() == "jpg":
                    save_kwargs["quality"] = quality
                    # JPG 不支持透明度，转换为 RGB
                    if img.mode == "RGBA":
                        img = img.convert("RGB")
                elif format.lower() == "png":
                    # PNG 保留透明通道
                    pass
                elif format.lower() == "webp":
                    save_kwargs["quality"] = quality
                    # WebP 支持透明度
                    pass
                else:
                    raise ValueError(f"不支持的输出格式: {format}")

                # 保存文件
                img.save(output_path, **save_kwargs)

            finally:
                # 关闭图片对象
                img.close()
                # 清理临时修复文件
                if tried_fix and fixed_path and os.path.exists(fixed_path):
                    os.remove(fixed_path)
                    logger.debug(f"已清理临时修复文件: {fixed_path}")

            result.success = True
            logger.log_conversion(input_path, output_path, "success")

        except Exception as e:
            error_msg = str(e)
            result.error = error_msg

            # 清理临时修复文件（如果存在）
            if tried_fix and fixed_path and os.path.exists(fixed_path):
                try:
                    os.remove(fixed_path)
                    logger.debug(f"已清理临时修复文件: {fixed_path}")
                except Exception as cleanup_error:
                    logger.warning(f"清理临时修复文件失败: {cleanup_error}")

            # 如果有重试次数，尝试重试
            if retry_count > 0:
                logger.warning(f"转换失败，剩余重试次数 {retry_count}: {input_path} - {error_msg}")
                return self.convert_file(
                    input_path, output_path, format, quality,
                    preserve_exif, retry_count - 1, task_id
                )

            logger.log_conversion(input_path, output_path, "failed", error_msg)

        result.end_time = logger.logger.handlers[0].formatter.converter.time if hasattr(logger.logger.handlers[0].formatter.converter, 'time') else None
        return result

    def convert_batch(
        self,
        file_list: list,
        output_dir: str,
        format: str = "jpg",
        quality: int = 90,
        preserve_exif: bool = False,
        max_workers: int = 4,
        progress_callback: Optional[Callable] = None,
        rename_pattern: Optional[str] = None,
        counter_start: int = 1
    ) -> list[ConversionResult]:
        """
        批量转换文件

        Args:
            file_list: 输入文件列表
            output_dir: 输出目录
            format: 输出格式
            quality: JPG 质量
            preserve_exif: 是否保留 EXIF
            max_workers: 最大并发线程数
            progress_callback: 进度回调函数
            rename_pattern: 重命名模式（支持 {name}, {counter}, {ext} 占位符）
            counter_start: 计数器起始值

        Returns:
            转换结果列表
        """
        results = []
        total_files = len(file_list)
        completed = 0

        def process_file(index, input_path):
            nonlocal completed

            # 确定输出目录
            if output_dir and output_dir.strip():
                # 使用用户指定的输出目录
                final_output_dir = output_dir
            else:
                # 使用源文件所在目录
                final_output_dir = os.path.dirname(input_path)

            # 生成输出路径
            if rename_pattern:
                # 使用重命名模式
                base_name = os.path.splitext(os.path.basename(input_path))[0]
                ext = format.lower()
                counter = counter_start + index
                output_name = rename_pattern.format(
                    name=base_name,
                    counter=counter,
                    ext=ext
                )
                output_path = os.path.join(final_output_dir, output_name)
            else:
                # 使用原文件名
                base_name = os.path.splitext(os.path.basename(input_path))[0]
                output_path = os.path.join(final_output_dir, f"{base_name}.{format.lower()}")

            # 执行转换
            result = self.convert_file(
                input_path, output_path, format, quality,
                preserve_exif, retry_count=2
            )

            # 更新进度
            with self._lock:
                completed += 1
                if progress_callback:
                    progress_callback(completed, total_files, result)

            return result

        # 使用线程池并发处理
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_index = {
                executor.submit(process_file, i, file_path): i
                for i, file_path in enumerate(file_list)
            }

            for future in as_completed(future_to_index):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"批量转换中发生异常: {e}", exc_info=True)

        return results

    def get_supported_formats(self) -> list[str]:
        """获取支持的输出格式"""
        return ["jpg", "jpeg", "png", "webp"]

    def get_input_formats(self) -> list[str]:
        """获取支持的输入格式"""
        return ["heic", "heif"]

    # ========== 新功能：图片压缩 ==========

    def compress_batch(
        self,
        file_list: list,
        output_dir: str,
        preset_name: str = "document",
        format: str = "jpg",
        progress_callback: Optional[Callable] = None
    ) -> list[Dict[str, Any]]:
        """
        批量压缩图片

        Args:
            file_list: 输入文件列表
            output_dir: 输出目录
            preset_name: 压缩预设名称
            format: 输出格式
            progress_callback: 进度回调函数

        Returns:
            压缩结果列表
        """
        return self.compressor.batch_compress(
            file_list, output_dir, preset_name, format, progress_callback
        )

    # ========== 新功能：尺寸调整 ==========

    def resize_batch(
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
        progress_callback: Optional[Callable] = None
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
            调整结果列表
        """
        return self.resizer.batch_resize(
            file_list, output_dir, mode, width, height, percentage,
            maintain_aspect, quality, format, progress_callback
        )

    # ========== 新功能：元数据清理 ==========

    def clean_metadata_batch(
        self,
        file_list: list,
        output_dir: str,
        keep_date: bool = False,
        keep_fields: Optional[Set[str]] = None,
        format: str = "jpg",
        quality: int = 90,
        progress_callback: Optional[Callable] = None
    ) -> list[Dict[str, Any]]:
        """
        批量清理图片元数据

        Args:
            file_list: 输入文件列表
            output_dir: 输出目录
            keep_date: 是否保留拍摄日期
            keep_fields: 要保留的字段集合
            format: 输出格式
            quality: 输出质量
            progress_callback: 进度回调函数

        Returns:
            清理结果列表
        """
        return self.metadata_cleaner.batch_clean_metadata(
            file_list, output_dir, keep_date, keep_fields, format, quality, progress_callback
        )

    # ========== 新功能：批量重命名 ==========

    def rename_batch(
        self,
        file_list: list,
        output_dir: str,
        pattern: str,
        start_counter: int = 1,
        prefix: str = "",
        date_format: str = "%Y%m%d",
        time_format: str = "%H%M%S",
        counter_digits: int = 3,
        output_format: str = "jpg",
        original_files: Optional[list] = None,
        progress_callback: Optional[Callable] = None
    ) -> list[Dict[str, Any]]:
        """
        批量重命名文件

        Args:
            file_list: 文件列表
            output_dir: 输出目录
            pattern: 命名模式
            start_counter: 起始序号
            prefix: 前缀
            date_format: 日期格式
            time_format: 时间格式
            counter_digits: 序号位数
            output_format: 输出格式（jpg/png/webp）
            original_files: 原始文件列表（用于提取日期）
            progress_callback: 进度回调函数

        Returns:
            重命名结果列表
        """
        return self.renamer.batch_rename(
            file_list, output_dir, pattern, start_counter, prefix,
            date_format, time_format, counter_digits, output_format, original_files, progress_callback
        )

    # ========== 新功能：水印添加 ==========

    def add_text_watermark_batch(
        self,
        file_list: list,
        output_dir: str,
        text: str,
        position: str = "bottom-right",
        opacity: float = 0.5,
        font_size: int = 24,
        font_color: str = "white",
        margin: int = 20,
        quality: int = 90,
        format: str = "jpg",
        progress_callback: Optional[Callable] = None
    ) -> list[Dict[str, Any]]:
        """
        批量添加文字水印

        Args:
            file_list: 输入文件列表
            output_dir: 输出目录
            text: 水印文字
            position: 水印位置
            opacity: 透明度
            font_size: 字体大小
            font_color: 字体颜色
            margin: 边距
            quality: 输出质量
            format: 输出格式
            progress_callback: 进度回调函数

        Returns:
            结果列表
        """
        return self.watermark.batch_add_text_watermark(
            file_list, output_dir, text, position, opacity, font_size,
            font_color, margin, quality, format, progress_callback
        )

    def add_image_watermark_batch(
        self,
        file_list: list,
        output_dir: str,
        watermark_path: str,
        position: str = "bottom-right",
        opacity: float = 0.5,
        scale: float = 0.2,
        margin: int = 20,
        quality: int = 90,
        format: str = "jpg",
        progress_callback: Optional[Callable] = None
    ) -> list[Dict[str, Any]]:
        """
        批量添加图片水印

        Args:
            file_list: 输入文件列表
            output_dir: 输出目录
            watermark_path: 水印图片路径
            position: 水印位置
            opacity: 透明度
            scale: 缩放比例
            margin: 边距
            quality: 输出质量
            format: 输出格式
            progress_callback: 进度回调函数

        Returns:
            结果列表
        """
        return self.watermark.batch_add_image_watermark(
            file_list, output_dir, watermark_path, position, opacity, scale,
            margin, quality, format, progress_callback
        )