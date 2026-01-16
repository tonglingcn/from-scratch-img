"""
Deepin HEIC 批量转换器 - 批量重命名模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
批量重命名模块
提供按日期、序号、自定义规则批量重命名功能
"""
import os
import re
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
from PIL import Image
import pillow_heif

from .logger import logger

# 注册 HEIF 支持
pillow_heif.register_heif_opener()


class FileRenamer:
    """文件重命名器"""

    # 预设命名模板
    PRESETS = {
        "date_counter": {
            "name": "按日期+序号",
            "description": "按拍摄日期重命名，如：20260107_001.jpg",
            "pattern": "{date}_{counter}",
            "date_format": "%Y%m%d"
        },
        "date_time_counter": {
            "name": "按日期时间+序号",
            "description": "按拍摄日期时间重命名，如：20260107_143022_001.jpg",
            "pattern": "{date}_{time}_{counter}",
            "date_format": "%Y%m%d",
            "time_format": "%H%M%S"
        },
        "counter_only": {
            "name": "仅序号",
            "description": "仅使用序号重命名，如：001.jpg",
            "pattern": "{counter}"
        },
        "prefix_date": {
            "name": "前缀+日期",
            "description": "自定义前缀+日期，如：Photo_20260107.jpg",
            "pattern": "{prefix}_{date}",
            "date_format": "%Y%m%d"
        },
        "name_date": {
            "name": "原名+日期",
            "description": "保留原名+日期，如：IMG_1234_20260107.jpg",
            "pattern": "{name}_{date}",
            "date_format": "%Y%m%d"
        }
    }

    def __init__(self):
        """初始化文件重命名器"""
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

    def extract_date_from_exif(self, image_path: str) -> Optional[datetime]:
        """
        从 EXIF 中提取拍摄日期

        Args:
            image_path: 图片路径

        Returns:
            拍摄日期时间对象
        """
        try:
            with Image.open(image_path) as img:
                if hasattr(img, '_getexif'):
                    exif_data = img._getexif()
                    if exif_data:
                        from PIL.ExifTags import TAGS

                        # 尝试多个日期标签
                        date_tags = [
                            'DateTimeOriginal',  # 原始拍摄日期
                            'DateTime',          # 修改日期
                            'DateTimeDigitized'  # 数字化日期
                        ]

                        for tag_name in date_tags:
                            # 反向查找 tag ID
                            tag_id = None
                            for tid, tname in TAGS.items():
                                if tname == tag_name:
                                    tag_id = tid
                                    break

                            if tag_id and tag_id in exif_data:
                                date_str = exif_data[tag_id]
                                # 解析日期字符串（格式：YYYY:MM:DD HH:MM:SS）
                                try:
                                    return datetime.strptime(date_str, "%Y:%m:%d %H:%M:%S")
                                except ValueError:
                                    continue

                # 如果 EXIF 中没有日期，使用文件修改时间
                file_mtime = os.path.getmtime(image_path)
                return datetime.fromtimestamp(file_mtime)

        except Exception as e:
            logger.warning(f"提取日期失败: {image_path} - {e}")
            # 使用文件修改时间作为后备
            try:
                file_mtime = os.path.getmtime(image_path)
                return datetime.fromtimestamp(file_mtime)
            except:
                return None

        return None

    def generate_filename(
        self,
        pattern: str,
        file_path: str,
        counter: int,
        prefix: str = "",
        date_format: str = "%Y%m%d",
        time_format: str = "%H%M%S",
        counter_digits: int = 3
    ) -> str:
        """
        根据模式生成新文件名

        Args:
            pattern: 命名模式
            file_path: 原文件路径
            counter: 序号
            prefix: 前缀
            date_format: 日期格式
            time_format: 时间格式
            counter_digits: 序号位数

        Returns:
            新文件名（不含扩展名）
        """
        # 提取原文件名（不含扩展名）
        base_name = os.path.splitext(os.path.basename(file_path))[0]

        # 提取日期时间
        date_obj = self.extract_date_from_exif(file_path)
        date_str = date_obj.strftime(date_format) if date_obj else ""
        time_str = date_obj.strftime(time_format) if date_obj else ""

        # 格式化序号
        counter_str = str(counter).zfill(counter_digits)

        # 替换占位符
        try:
            logger.info(f"生成文件名: pattern={pattern}, base_name={base_name}, date_str={date_str}, time_str={time_str}, counter_str={counter_str}, prefix={prefix}")
            new_name = pattern.format(
                name=base_name,
                date=date_str,
                time=time_str,
                counter=counter_str,
                prefix=prefix
            )
            logger.info(f"生成的文件名: {new_name}")
        except KeyError as e:
            logger.error(f"命名模式包含无效的占位符: {e}")
            logger.error(f"模式: {pattern}, 可用占位符: name, date, time, counter, prefix")
            # 如果模式无效，使用默认模式
            new_name = f"{prefix}_{counter}" if prefix else f"{counter}"

        return new_name

    def preview_rename(
        self,
        file_list: list,
        pattern: str,
        start_counter: int = 1,
        prefix: str = "",
        date_format: str = "%Y%m%d",
        time_format: str = "%H%M%S",
        counter_digits: int = 3
    ) -> List[Dict[str, Any]]:
        """
        预览重命名结果

        Args:
            file_list: 文件列表
            pattern: 命名模式
            start_counter: 起始序号
            prefix: 前缀
            date_format: 日期格式
            time_format: 时间格式
            counter_digits: 序号位数

        Returns:
            预览结果列表
        """
        previews = []

        for index, file_path in enumerate(file_list):
            counter = start_counter + index
            original_name = os.path.basename(file_path)
            ext = os.path.splitext(file_path)[1]

            # 生成新文件名
            new_base_name = self.generate_filename(
                pattern,
                file_path,
                counter,
                prefix,
                date_format,
                time_format,
                counter_digits
            )

            new_name = f"{new_base_name}{ext}"

            previews.append({
                "index": index,
                "original_path": file_path,
                "original_name": original_name,
                "new_name": new_name,
                "counter": counter
            })

        return previews

    def batch_rename(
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
        progress_callback: Optional[callable] = None
    ) -> List[Dict[str, Any]]:
        """
        批量重命名并复制文件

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
            结果列表
        """
        results = []
        total = len(file_list)

        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

        for index, file_path in enumerate(file_list):
            try:
                counter = start_counter + index
                original_name = os.path.basename(file_path)
                
                # 确定用于提取日期的文件路径
                # 如果提供了原始文件列表，使用原始文件；否则使用当前文件
                date_source_path = original_files[index] if original_files and index < len(original_files) else file_path
                
                logger.info(f"处理文件 {index+1}/{total}: {file_path} (日期来源: {date_source_path})")

                # 生成新文件名
                new_base_name = self.generate_filename(
                    pattern,
                    date_source_path,  # 使用原始文件路径提取日期
                    counter,
                    prefix,
                    date_format,
                    time_format,
                    counter_digits
                )

                logger.info(f"生成的文件名（不含扩展名）: {new_base_name}")

                # 使用指定的输出格式
                new_name = f"{new_base_name}.{output_format}"
                new_path = os.path.join(output_dir, new_name)

                logger.info(f"最终文件名: {new_name}, 路径: {new_path}")

                # 复制文件
                import shutil
                shutil.copy2(file_path, new_path)

                results.append({
                    "index": index,
                    "input_path": file_path,
                    "output_path": new_path,
                    "original_name": original_name,
                    "new_name": new_name,
                    "success": True,
                    "error": None
                })

                logger.info(f"重命名成功: {original_name} -> {new_name}")

            except Exception as e:
                error_msg = str(e)
                logger.error(f"重命名失败: {file_path} - {error_msg}", exc_info=True)

                results.append({
                    "index": index,
                    "input_path": file_path,
                    "output_path": None,
                    "original_name": original_name,
                    "new_name": None,
                    "success": False,
                    "error": error_msg
                })

            # 调用进度回调
            if progress_callback:
                progress_callback(index + 1, total, results[index])

        return results

    def validate_pattern(self, pattern: str) -> Tuple[bool, Optional[str]]:
        """
        验证命名模式

        Args:
            pattern: 命名模式

        Returns:
            (是否有效, 错误信息)
        """
        # 支持的占位符
        valid_placeholders = {"name", "date", "time", "counter", "prefix"}

        # 提取所有占位符
        placeholders = set(re.findall(r'\{(\w+)\}', pattern))

        # 检查是否有无效的占位符
        invalid = placeholders - valid_placeholders
        if invalid:
            return False, f"无效的占位符: {', '.join(invalid)}"

        # 检查是否为空
        if not pattern:
            return False, "命名模式不能为空"

        return True, None

    def organize_by_date(
        self,
        file_list: list,
        output_dir: str,
        date_format: str = "%Y-%m",
        copy_mode: bool = True,
        progress_callback: Optional[callable] = None
    ) -> List[Dict[str, Any]]:
        """
        按日期组织文件

        Args:
            file_list: 文件列表
            output_dir: 输出目录
            date_format: 日期格式（用于文件夹名）
            copy_mode: True=复制，False=移动
            progress_callback: 进度回调函数

        Returns:
            结果列表
        """
        results = []
        total = len(file_list)

        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

        for index, file_path in enumerate(file_list):
            try:
                # 提取日期
                date_obj = self.extract_date_from_exif(file_path)
                if date_obj:
                    folder_name = date_obj.strftime(date_format)
                else:
                    folder_name = "unknown"

                # 创建目标文件夹
                target_dir = os.path.join(output_dir, folder_name)
                os.makedirs(target_dir, exist_ok=True)

                # 目标路径
                original_name = os.path.basename(file_path)
                target_path = os.path.join(target_dir, original_name)

                # 复制或移动文件
                import shutil
                if copy_mode:
                    shutil.copy2(file_path, target_path)
                else:
                    shutil.move(file_path, target_path)

                results.append({
                    "index": index,
                    "original_path": file_path,
                    "target_path": target_path,
                    "folder": folder_name,
                    "success": True,
                    "error": None
                })

                logger.info(f"组织成功: {original_name} -> {folder_name}/")

            except Exception as e:
                error_msg = str(e)
                logger.error(f"组织失败: {file_path} - {error_msg}", exc_info=True)

                results.append({
                    "index": index,
                    "original_path": file_path,
                    "target_path": None,
                    "folder": None,
                    "success": False,
                    "error": error_msg
                })

            # 调用进度回调
            if progress_callback:
                progress_callback(index + 1, total, results[index])

        return results