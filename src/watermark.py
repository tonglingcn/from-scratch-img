"""
Deepin HEIC 批量转换器 - 水印添加模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
水印添加模块
提供文字水印和图片水印批量添加功能
"""
import os
import struct
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List
from PIL import Image, ImageDraw, ImageFont
import pillow_heif

from .logger import logger

# 注册 HEIF 支持
pillow_heif.register_heif_opener()


def fix_broken_png(input_path: str, output_path: str) -> bool:
    """
    修复损坏的 PNG 文件（删除损坏的 iCCP chunk）
    
    Args:
        input_path: 输入文件路径
        output_path: 输出文件路径
        
    Returns:
        是否成功修复
    """
    try:
        # 读取原始文件
        with open(input_path, 'rb') as f:
            data = bytearray(f.read())
        
        # 检查 PNG 头部
        if data[:8] != b'\x89PNG\r\n\x1a\n':
            logger.error(f"文件不是有效的 PNG: {input_path}")
            return False
        
        # 找到并删除 iCCP chunk
        pos = 8  # 跳过 PNG 头部
        modified = False
        while pos < len(data):
            if pos + 8 > len(data):
                break
                
            chunk_len = struct.unpack('>I', data[pos:pos+4])[0]
            chunk_type = data[pos+4:pos+8]
            
            if chunk_type == b'iCCP':
                logger.info(f"找到损坏的 iCCP chunk，正在删除...")
                # 删除这个 chunk（包括长度、类型、数据和 CRC）
                del data[pos:pos+12+chunk_len]
                modified = True
                # 继续检查，不增加 pos
            else:
                pos += 12 + chunk_len  # 跳过这个 chunk
        
        if not modified:
            logger.info(f"没有找到损坏的 iCCP chunk")
            return False
        
        # 保存修复后的文件
        with open(output_path, 'wb') as f:
            f.write(data)
        
        logger.info(f"已保存修复后的文件: {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"修复 PNG 文件失败: {e}", exc_info=True)
        return False


def fix_image_file(input_path: str, output_path: str) -> Tuple[bool, str]:
    """
    检测并修复图片文件（支持 PNG 和 JPG）
    
    Args:
        input_path: 输入文件路径
        output_path: 输出文件路径
        
    Returns:
        (是否需要修复, 修复说明)
    """
    from .image_utils import fix_broken_png as utils_fix_broken_png
    
    try:
        # 尝试打开原始文件
        with Image.open(input_path) as img:
            # 检查文件是否正常
            img.load()
            
            # 如果文件可以正常打开，重新保存以清理可能的元数据问题
            logger.info(f"重新保存图片文件以清理元数据: {input_path}")
            
            # 根据文件扩展名决定保存格式
            ext = os.path.splitext(input_path)[1].lower()
            
            if ext in ['.png']:
                img.save(output_path, 'PNG', optimize=True)
                return True, "PNG 文件已重新保存，清理了可能的元数据问题"
            elif ext in ['.jpg', '.jpeg']:
                img.save(output_path, 'JPEG', quality=95, optimize=True)
                return True, "JPG 文件已重新保存，清理了可能的元数据问题"
            else:
                # 默认使用 PNG
                img.save(output_path, 'PNG', optimize=True)
                return True, "图片文件已重新保存为 PNG 格式"
                
    except Exception as e:
        error_msg = str(e)
        logger.error(f"修复图片文件失败: {error_msg}", exc_info=True)
        
        ext = os.path.splitext(input_path)[1].lower()
        
        # 如果是 PNG 文件，尝试使用更完善的修复函数
        if ext in ['.png']:
            logger.info(f"尝试修复损坏的 PNG 文件...")
            # 使用 image_utils 中更完善的修复函数（会删除更多有问题的 chunk）
            if utils_fix_broken_png(input_path, output_path):
                return True, "PNG 文件已修复（删除了有问题的元数据 chunk）"
        
        return False, f"无法修复图片文件: {error_msg}"


class WatermarkAdder:
    """水印添加器"""

    # 水印位置（9宫格）
    POSITIONS = {
        "top-left": "左上角",
        "top-center": "顶部居中",
        "top-right": "右上角",
        "center-left": "左侧居中",
        "center": "正中心",
        "center-right": "右侧居中",
        "bottom-left": "左下角",
        "bottom-center": "底部居中",
        "bottom-right": "右下角"
    }

    def __init__(self):
        """初始化水印添加器"""
        pass

    def get_position_names(self) -> list[str]:
        """获取所有位置名称"""
        return list(self.POSITIONS.keys())

    def add_text_watermark(
        self,
        input_path: str,
        output_path: str,
        text: str,
        position: str = "bottom-right",
        opacity: float = 0.5,
        font_size: int = 24,
        font_color: str = "white",
        margin: int = 20,
        quality: int = 90,
        format: str = "jpg"
    ) -> Tuple[bool, Optional[str]]:
        """
        添加文字水印

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            text: 水印文字
            position: 水印位置
            opacity: 透明度 (0.0-1.0)
            font_size: 字体大小
            font_color: 字体颜色
            margin: 边距
            quality: 输出质量
            format: 输出格式

        Returns:
            (成功状态, 错误信息)
        """
        try:
            # 打开图片
            with Image.open(input_path) as img:
                # 转换为 RGBA 模式以支持透明度
                if img.mode != "RGBA":
                    img = img.convert("RGBA")

                # 创建透明图层
                txt_layer = Image.new("RGBA", img.size, (255, 255, 255, 0))
                draw = ImageDraw.Draw(txt_layer)

                # 尝试加载字体（优先使用支持中文的字体）
                font = None
                font_paths = [
                    # 中文字体（优先级从高到低）
                    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",  # 文泉驿正黑
                    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",  # 文泉驿微米黑
                    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",  # Noto Sans CJK
                    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",  # Noto Serif CJK
                    "/usr/share/fonts/opentype/source-han-cjk/SourceHanSansSC-Regular.otf",  # 思源黑体
                    "/usr/share/fonts/opentype/source-han-cjk/SourceHanSerifSC-Regular.otf",  # 思源宋体
                    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",  # Droid Sans Fallback
                    # 英文字体（备用）
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                ]
                
                for font_path in font_paths:
                    try:
                        font = ImageFont.truetype(font_path, font_size)
                        logger.info(f"成功加载字体: {font_path}")
                        break
                    except Exception as e:
                        logger.debug(f"字体加载失败 {font_path}: {e}")
                        continue
                
                if font is None:
                    # 使用默认字体
                    font = ImageFont.load_default()
                    logger.warning("无法加载系统字体，使用默认字体（可能不支持中文）")
                    logger.warning(f"水印文字: {text}")
                    logger.warning("建议：如果水印包含中文，请确保系统安装了中文字体，或使用黑色字体颜色")
                else:
                    logger.info(f"使用字体绘制文字: {text}")

                # 计算文字尺寸
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]

                logger.info(f"水印文字: '{text}' (长度: {len(text)}, 编码: {text.encode('utf-8')})")
                logger.info(f"文字尺寸: {text_width} x {text_height}")

                # 计算水印位置
                x, y = self._calculate_position(
                    img.size[0], img.size[1],
                    text_width, text_height,
                    position, margin
                )

                # 安全检查：确保水印不会超出图片范围
                if x < 0:
                    x = 0
                if y < 0:
                    y = 0
                if x + text_width > img.size[0]:
                    x = img.size[0] - text_width
                if y + text_height > img.size[1]:
                    y = img.size[1] - text_height

                logger.info(f"水印位置: ({x}, {y}), 图片尺寸: {img.size}")

                # 绘制文字（带透明度）
                # 将颜色转换为 RGBA
                if font_color.startswith('#'):
                    r = int(font_color[1:3], 16)
                    g = int(font_color[3:5], 16)
                    b = int(font_color[5:7], 16)
                else:
                    # 简单的颜色名称转换
                    color_map = {
                        "white": (255, 255, 255),
                        "black": (0, 0, 0),
                        "red": (255, 0, 0),
                        "green": (0, 255, 0),
                        "blue": (0, 0, 255),
                        "yellow": (255, 255, 0),
                        "gray": (128, 128, 128)
                    }
                    r, g, b = color_map.get(font_color.lower(), (255, 255, 255))

                alpha = int(255 * opacity)
                draw.text((x, y), text, font=font, fill=(r, g, b, alpha))

                # 合并图层
                watermarked = Image.alpha_composite(img, txt_layer)

                # 转换回 RGB（用于 JPG）
                if format.lower() in ["jpg", "jpeg"]:
                    watermarked = watermarked.convert("RGB")

                # 确保输出目录存在
                output_dir = os.path.dirname(output_path)
                if output_dir:
                    os.makedirs(output_dir, exist_ok=True)

# 保存文件
                save_kwargs = {}
                if format.lower() in ["jpg", "jpeg"]:
                    # 确保 quality 在有效范围内 1-95
                    valid_quality = max(1, min(95, int(quality)))
                    save_kwargs["quality"] = valid_quality
                elif format.lower() == "webp":
                    valid_quality = max(1, min(100, int(quality)))
                    save_kwargs["quality"] = valid_quality

                # PIL 使用 JPEG 而不是 JPG
                save_format = "JPEG" if format.upper() == "JPG" else format.upper()
                
                # 确保文件名有效
                if not output_path or os.path.basename(output_path).startswith('.'):
                    logger.error(f"无效的输出路径: {output_path}")
                    return False, "无效的输出路径"
                
                watermarked.save(output_path, format=save_format, **save_kwargs)

                logger.info(f"文字水印添加成功: {input_path} -> {output_path}")

                return True, None

        except Exception as e:
            error_msg = str(e)
            logger.error(f"文字水印添加失败: {input_path} - {error_msg}", exc_info=True)
            return False, error_msg

    def add_image_watermark(
        self,
        input_path: str,
        output_path: str,
        watermark_path: str,
        position: str = "bottom-right",
        opacity: float = 0.5,
        scale: float = 0.2,
        margin: int = 20,
        quality: int = 90,
        format: str = "jpg"
    ) -> Tuple[bool, Optional[str]]:
        """
        添加图片水印

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            watermark_path: 水印图片路径
            position: 水印位置
            opacity: 透明度 (0.0-1.0)
            scale: 缩放比例 (相对于原图)
            margin: 边距
            quality: 输出质量
            format: 输出格式

        Returns:
            (成功状态, 错误信息)
        """
        try:
            # 打开图片和水印
            # 先打开输入图片
            img = Image.open(input_path)
            
            # 单独打开水印图片，尝试多种方法
            watermark = None
            watermark_error = None
            
            # 方法 1: 直接打开
            try:
                watermark = Image.open(watermark_path)
                watermark.load()
                logger.info(f"成功打开水印图片: {watermark_path}, 尺寸: {watermark.size}, 模式: {watermark.mode}")
            except Exception as e:
                watermark_error = str(e)
                logger.warning(f"方法1失败: {e}")
            
            # 方法 2: 使用文件对象
            if watermark is None:
                try:
                    with open(watermark_path, 'rb') as f:
                        watermark = Image.open(f)
                        watermark.load()
                except Exception as e:
                    watermark_error = str(e)
                    logger.warning(f"方法2失败: {e}")
            
            # 方法 3: 使用 io.BytesIO（如果文件是 PNG）
            if watermark is None and watermark_path.lower().endswith('.png'):
                try:
                    import io
                    with open(watermark_path, 'rb') as f:
                        data = f.read()
                    watermark = Image.open(io.BytesIO(data))
                    watermark.load()
                except Exception as e:
                    watermark_error = str(e)
                    logger.warning(f"方法3失败: {e}")
            
            # 如果所有方法都失败，尝试修复损坏的 PNG
            if watermark is None:
                # 创建临时修复文件
                import tempfile
                temp_fixed = tempfile.mktemp(suffix='_fixed' + os.path.splitext(watermark_path)[1])
                
                # 尝试通用修复功能
                logger.info(f"尝试修复水印图片文件...")
                needs_fix, fix_message = fix_image_file(watermark_path, temp_fixed)
                
                if needs_fix:
                    logger.info(f"修复说明: {fix_message}")
                    try:
                        watermark = Image.open(temp_fixed)
                        watermark.load()
                        logger.info(f"成功打开修复后的水印图片")
                        # 保存修复后的文件到用户目录，方便用户使用
                        user_fixed = os.path.expanduser(f"~/Desktop/{os.path.basename(watermark_path).replace('.', '_fixed.')}")
                        import shutil
                        shutil.copy2(temp_fixed, user_fixed)
                        logger.info(f"修复后的文件已保存到: {user_fixed}")
                    except Exception as e:
                        logger.error(f"修复后仍无法打开: {e}")
                        if os.path.exists(temp_fixed):
                            os.unlink(temp_fixed)
                
                # 如果仍然失败，返回错误
                if watermark is None:
                    error_msg = f"无法打开水印图片"
                    if 'iCCP' in watermark_error or 'checksum' in watermark_error:
                        error_msg += "（图片的 ICC 配置文件损坏，已尝试自动修复但失败）。"
                    elif "identify" in watermark_error or "cannot open" in watermark_error:
                        error_msg += "（图片文件格式可能不兼容或已损坏）。"
                    else:
                        error_msg += f": {watermark_error}"
                    
                    error_msg += "\n\n建议：\n"
                    error_msg += "1. 使用系统自带的图片查看器打开该文件并重新保存\n"
                    error_msg += "2. 尝试使用其他图片编辑工具（如 GIMP）重新导出\n"
                    error_msg += "3. 确保图片格式为 PNG（支持透明）或 JPG\n"
                    
                    logger.error(f"无法打开水印图片 {watermark_path}: {watermark_error}")
                    img.close()
                    return False, error_msg
            
            # 转换为 RGBA 模式
            if img.mode != "RGBA":
                img = img.convert("RGBA")
            if watermark.mode != "RGBA":
                watermark = watermark.convert("RGBA")

            # 计算水印尺寸
            wm_width = int(img.size[0] * scale)
            wm_height = int(watermark.size[1] * (wm_width / watermark.size[0]))
            watermark = watermark.resize((wm_width, wm_height), Image.Resampling.LANCZOS)

            # 调整水印透明度
            if opacity < 1.0:
                watermark = watermark.copy()
                alpha = watermark.split()[3]
                alpha = alpha.point(lambda p: int(p * opacity))
                watermark.putalpha(alpha)

            # 计算水印位置
            x, y = self._calculate_position(
                img.size[0], img.size[1],
                watermark.size[0], watermark.size[1],
                position, margin
            )

            # 创建透明图层
            wm_layer = Image.new("RGBA", img.size, (255, 255, 255, 0))
            wm_layer.paste(watermark, (x, y), watermark)

            # 合并图层
            watermarked = Image.alpha_composite(img, wm_layer)

            # 转换回 RGB（用于 JPG）
            if format.lower() in ["jpg", "jpeg"]:
                watermarked = watermarked.convert("RGB")

            # 确保输出目录存在
            output_dir = os.path.dirname(output_path)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)

            # 保存文件
            save_kwargs = {}
            if format.lower() in ["jpg", "jpeg"]:
                # 确保 quality 在有效范围内 1-95
                valid_quality = max(1, min(95, int(quality)))
                save_kwargs["quality"] = valid_quality
            elif format.lower() == "webp":
                valid_quality = max(1, min(100, int(quality)))
                save_kwargs["quality"] = valid_quality

            # PIL 使用 JPEG 而不是 JPG
            save_format = "JPEG" if format.upper() == "JPG" else format.upper()
            
            # 确保文件名有效
            if not output_path or os.path.basename(output_path).startswith('.'):
                logger.error(f"无效的输出路径: {output_path}")
                img.close()
                watermark.close()
                return False, "无效的输出路径"
            
            watermarked.save(output_path, format=save_format, **save_kwargs)

            logger.info(f"图片水印添加成功: {input_path} -> {output_path}")

            # 关闭图片对象
            img.close()
            watermark.close()

            return True, None

        except Exception as e:
            error_msg = str(e)
            logger.error(f"图片水印添加失败: {input_path} - {error_msg}", exc_info=True)
            # 确保在异常情况下也关闭图片对象
            try:
                if 'img' in locals():
                    img.close()
                if 'watermark' in locals():
                    watermark.close()
            except:
                pass
            return False, error_msg

    def _calculate_position(
        self,
        img_width: int,
        img_height: int,
        obj_width: int,
        obj_height: int,
        position: str,
        margin: int
    ) -> Tuple[int, int]:
        """
        计算水印位置

        Args:
            img_width: 图片宽度
            img_height: 图片高度
            obj_width: 对象宽度
            obj_height: 对象高度
            position: 位置
            margin: 边距

        Returns:
            (x, y) 坐标
        """
        if position == "top-left":
            x = margin
            y = margin
        elif position == "top-center":
            x = (img_width - obj_width) // 2
            y = margin
        elif position == "top-right":
            x = img_width - obj_width - margin
            y = margin
        elif position == "center-left":
            x = margin
            y = (img_height - obj_height) // 2
        elif position == "center":
            x = (img_width - obj_width) // 2
            y = (img_height - obj_height) // 2
        elif position == "center-right":
            x = img_width - obj_width - margin
            y = (img_height - obj_height) // 2
        elif position == "bottom-left":
            x = margin
            y = img_height - obj_height - margin
        elif position == "bottom-center":
            x = (img_width - obj_width) // 2
            y = img_height - obj_height - margin
        elif position == "bottom-right":
            x = img_width - obj_width - margin
            y = img_height - obj_height - margin
        else:
            # 默认右下角
            x = img_width - obj_width - margin
            y = img_height - obj_height - margin

        return x, y

    def batch_add_text_watermark(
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
        progress_callback: Optional[callable] = None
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
        results = []
        total = len(file_list)

        for index, input_path in enumerate(file_list):
            # 生成输出路径
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            output_path = os.path.join(output_dir, f"{base_name}.{format.lower()}")

            # 执行添加水印
            success, error = self.add_text_watermark(
                input_path,
                output_path,
                text,
                position,
                opacity,
                font_size,
                font_color,
                margin,
                quality,
                format
            )

            # 记录结果
            result = {
                "input_path": input_path,
                "output_path": output_path,
                "success": success,
                "error": error
            }
            results.append(result)

            # 调用进度回调
            if progress_callback:
                progress_callback(index + 1, total, result)

        return results

    def batch_add_image_watermark(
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
        progress_callback: Optional[callable] = None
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
        results = []
        total = len(file_list)

        for index, input_path in enumerate(file_list):
            # 生成输出路径
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            output_path = os.path.join(output_dir, f"{base_name}.{format.lower()}")

            # 执行添加水印
            success, error = self.add_image_watermark(
                input_path,
                output_path,
                watermark_path,
                position,
                opacity,
                scale,
                margin,
                quality,
                format
            )

            # 记录结果
            result = {
                "input_path": input_path,
                "output_path": output_path,
                "success": success,
                "error": error
            }
            results.append(result)

            # 调用进度回调
            if progress_callback:
                progress_callback(index + 1, total, result)

        return results