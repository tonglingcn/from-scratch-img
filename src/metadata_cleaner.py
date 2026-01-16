"""
Deepin HEIC 批量转换器 - 元数据清理模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
元数据清理模块
提供批量清理和选择性保留 EXIF 元数据功能
"""
import os
from pathlib import Path
from typing import Dict, Any, Optional, Set, Tuple
from PIL import Image
import pillow_heif
from datetime import datetime

from .logger import logger

# 注册 HEIF 支持
pillow_heif.register_heif_opener()


class MetadataCleaner:
    """元数据清理器"""

    # 常见 EXIF 标签字典
    EXIF_TAGS = {
        "DateTime": "拍摄日期时间",
        "DateTimeOriginal": "原始拍摄日期时间",
        "DateTimeDigitized": "数字化日期时间",
        "Make": "相机制造商",
        "Model": "相机型号",
        "Software": "软件版本",
        "Orientation": "方向",
        "XResolution": "X 分辨率",
        "YResolution": "Y 分辨率",
        "ResolutionUnit": "分辨率单位",
        "ExposureTime": "曝光时间",
        "FNumber": "光圈值",
        "ISOSpeedRatings": "ISO 感光度",
        "FocalLength": "焦距",
        "Flash": "闪光灯",
        "WhiteBalance": "白平衡",
        "GPSLatitude": "GPS 纬度",
        "GPSLongitude": "GPS 经度",
        "GPSAltitude": "GPS 海拔",
        "GPSDateStamp": "GPS 日期",
        "GPSTimeStamp": "GPS 时间",
        "Artist": "摄影师",
        "Copyright": "版权信息",
        "UserComment": "用户注释"
    }

    def __init__(self):
        """初始化元数据清理器"""
        pass

    def get_exif_tags(self) -> Dict[str, str]:
        """获取支持的 EXIF 标签"""
        return self.EXIF_TAGS.copy()

    def extract_metadata(self, image_path: str) -> Optional[Dict[str, Any]]:
        """
        提取图片的元数据

        Args:
            image_path: 图片路径

        Returns:
            元数据字典
        """
        try:
            with Image.open(image_path) as img:
                metadata = {
                    "format": img.format,
                    "mode": img.mode,
                    "size": img.size,
                    "info_keys": list(img.info.keys()),
                    "has_exif": "exif" in img.info or hasattr(img, '_getexif')
                }

                # 尝试获取 EXIF 数据
                if hasattr(img, '_getexif'):
                    exif_data = img._getexif()
                    if exif_data:
                        metadata["exif"] = {}
                        for tag_id, value in exif_data.items():
                            # 尝试获取标签名称
                            tag_name = str(tag_id)
                            try:
                                from PIL.ExifTags import TAGS
                                if tag_id in TAGS:
                                    tag_name = TAGS[tag_id]
                            except:
                                pass

                            metadata["exif"][tag_name] = str(value)

                # 检查 GPS 信息
                if "exif" in metadata:
                    has_gps = any("GPS" in key for key in metadata["exif"].keys())
                    metadata["has_gps"] = has_gps

                return metadata

        except Exception as e:
            logger.error(f"提取元数据失败: {image_path} - {e}", exc_info=True)
            return None

    def clean_metadata(
        self,
        input_path: str,
        output_path: str,
        keep_date: bool = False,
        keep_fields: Optional[Set[str]] = None,
        format: str = "jpg",
        quality: int = 90
    ) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
        """
        清理图片元数据

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            keep_date: 是否保留拍摄日期
            keep_fields: 要保留的字段集合
            format: 输出格式
            quality: 输出质量

        Returns:
            (成功状态, 错误信息, 清理信息)
        """
        try:
            # 先提取原始元数据（用于统计）
            original_metadata = self.extract_metadata(input_path)
            if not original_metadata:
                return False, "无法提取原始元数据", None

            with Image.open(input_path) as img:
                # 提取要保留的日期信息
                date_info = None
                if keep_date and hasattr(img, '_getexif'):
                    exif_data = img._getexif()
                    if exif_data:
                        # 尝试获取拍摄日期
                        date_tags = ['DateTimeOriginal', 'DateTime', 'DateTimeDigitized']
                        for tag in date_tags:
                            from PIL.ExifTags import TAGS
                            # 反向查找 tag ID
                            tag_id = None
                            for tid, tname in TAGS.items():
                                if tname == tag:
                                    tag_id = tid
                                    break

                            if tag_id and tag_id in exif_data:
                                date_info = {
                                    "tag": tag,
                                    "value": exif_data[tag_id]
                                }
                                break

                # 清空所有元数据
                img.info = {}

                # 如果需要保留日期，尝试添加回去
                if date_info:
                    try:
                        from PIL.ExifTags import TAGS
                        tag_id = None
                        for tid, tname in TAGS.items():
                            if tname == date_info["tag"]:
                                tag_id = tid
                                break

                        if tag_id:
                            img.info["exif"] = {tag_id: date_info["value"]}
                    except Exception as e:
                        logger.warning(f"保留日期失败: {e}")

                # 准备保存参数
                save_kwargs = {}

                # 根据格式处理
                format_lower = format.lower()
                if format_lower in ["jpg", "jpeg"]:
                    save_kwargs["quality"] = quality
                    save_kwargs["optimize"] = True
                    if img.mode == "RGBA":
                        img = img.convert("RGB")
                elif format_lower == "webp":
                    save_kwargs["quality"] = quality
                elif format_lower == "png":
                    save_kwargs["optimize"] = True

                # 确保输出目录存在
                output_dir = os.path.dirname(output_path)
                if output_dir:
                    os.makedirs(output_dir, exist_ok=True)

                # 格式映射：将常见格式名称映射到 PIL 识别的格式名称
                format_mapping = {
                    "jpg": "JPEG",
                    "jpeg": "JPEG",
                    "png": "PNG",
                    "webp": "WEBP"
                }
                pil_format = format_mapping.get(format_lower, format.upper())

                # 保存文件（不包含 exif 参数，确保元数据被清理）
                img.save(output_path, format=pil_format, **save_kwargs)

                # 提取清理后的元数据（用于验证）
                cleaned_metadata = self.extract_metadata(output_path)

                # 清理信息
                clean_info = {
                    "original_has_exif": original_metadata.get("has_exif", False),
                    "original_has_gps": original_metadata.get("has_gps", False),
                    "original_info_keys": original_metadata.get("info_keys", []),
                    "cleaned_has_exif": cleaned_metadata.get("has_exif", False) if cleaned_metadata else False,
                    "cleaned_has_gps": cleaned_metadata.get("has_gps", False) if cleaned_metadata else False,
                    "cleaned_info_keys": cleaned_metadata.get("info_keys", []) if cleaned_metadata else [],
                    "date_preserved": keep_date and date_info is not None
                }

                logger.info(f"元数据清理成功: {input_path} -> {output_path}")

                return True, None, clean_info

        except Exception as e:
            error_msg = str(e)
            logger.error(f"元数据清理失败: {input_path} - {error_msg}", exc_info=True)
            return False, error_msg, None

    def batch_clean_metadata(
        self,
        file_list: list,
        output_dir: str,
        keep_date: bool = False,
        keep_fields: Optional[Set[str]] = None,
        format: str = "jpg",
        quality: int = 90,
        progress_callback: Optional[callable] = None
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
            结果列表
        """
        results = []
        total = len(file_list)

        for index, input_path in enumerate(file_list):
            # 生成输出路径
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            output_path = os.path.join(output_dir, f"{base_name}.{format.lower()}")

            # 执行清理
            success, error, clean_info = self.clean_metadata(
                input_path,
                output_path,
                keep_date=keep_date,
                keep_fields=keep_fields,
                format=format,
                quality=quality
            )

            # 记录结果
            result = {
                "input_path": input_path,
                "output_path": output_path,
                "success": success,
                "error": error,
                "clean_info": clean_info
            }
            results.append(result)

            # 调用进度回调
            if progress_callback:
                progress_callback(index + 1, total, result)

        return results

    def analyze_privacy_risk(self, image_path: str) -> Dict[str, Any]:
        """
        分析图片的隐私风险

        Args:
            image_path: 图片路径

        Returns:
            隐私风险分析结果
        """
        metadata = self.extract_metadata(image_path)
        if not metadata:
            return {"error": "无法提取元数据"}

        risks = {
            "total_risk": "low",
            "risk_items": [],
            "recommendations": []
        }

        # 检查 GPS 信息
        if metadata.get("has_gps", False):
            risks["total_risk"] = "high"
            risks["risk_items"].append({
                "type": "gps",
                "level": "high",
                "description": "包含 GPS 定位信息，可能泄露拍摄位置"
            })
            risks["recommendations"].append("强烈建议清除 GPS 信息")

        # 检查相机信息
        if metadata.get("has_exif", False):
            risks["total_risk"] = "medium"
            risks["risk_items"].append({
                "type": "camera",
                "level": "medium",
                "description": "包含相机型号和拍摄参数"
            })
            risks["recommendations"].append("建议清除相机信息以保护隐私")

        # 检查摄影师和版权信息
        if "exif" in metadata:
            if "Artist" in metadata["exif"] or "Copyright" in metadata["exif"]:
                risks["risk_items"].append({
                    "type": "copyright",
                    "level": "low",
                    "description": "包含摄影师或版权信息"
                })

        return risks