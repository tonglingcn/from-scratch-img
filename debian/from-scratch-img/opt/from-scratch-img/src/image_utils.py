"""
图片工具模块
提供图片处理相关的通用工具函数
"""
import os
import struct
import tempfile
from typing import Optional

from .logger import logger


def fix_broken_png(input_path: str, output_path: Optional[str] = None) -> bool:
    """
    修复损坏的 PNG 文件（移除可能导致问题的 chunk）
    
    某些 PNG 文件包含特殊的 chunk（如 iCCP、zTXt 等），可能导致 Pillow 无法识别。
    此函数会移除这些有问题的 chunk，使文件可以被正常处理。
    
    Args:
        input_path: 输入文件路径
        output_path: 输出文件路径（如果为 None，则自动生成临时文件）
    
    Returns:
        是否修复成功
    """
    try:
        with open(input_path, 'rb') as f:
            data = bytearray(f.read())
        
        # 检查 PNG 签名
        if len(data) < 8 or data[:8] != b'\x89PNG\r\n\x1a\n':
            return False
        
        # 遍历 chunks，移除有问题的 chunk
        pos = 8  # 跳过 PNG 签名
        new_data = bytearray(data[:8])  # 保留签名
        
        # 可能导致问题的 chunk（这些 chunk 可能包含损坏的数据或不兼容的格式）
        problematic_chunks = [
            'zTXt',   # 压缩文本数据
            'iTXt',   # 国际化文本数据
            'tEXt',   # 文本数据
            'eXIf',   # EXIF 数据（可能损坏）
            'iCCP',   # ICC 配置文件（可能损坏）
            'sRGB',   # sRGB 配置
            'gAMA',   # Gamma 值
            'cHRM',   # 色度坐标
        ]
        
        while pos < len(data):
            if pos + 8 > len(data):
                break
            
            # 读取 chunk 头
            chunk_len = struct.unpack('>I', data[pos:pos+4])[0]
            chunk_type = data[pos+4:pos+8]
            
            # 检查 chunk 是否完整
            if pos + 12 + chunk_len > len(data):
                break
            
            # 如果是有问题的 chunk，跳过它
            if chunk_type in [c.encode('latin1') for c in problematic_chunks]:
                logger.warning(f"移除有问题的 PNG chunk: {chunk_type.decode('latin1')}")
                pos += 12 + chunk_len
                continue
            
            # 否则保留这个 chunk
            chunk_data = data[pos:pos+12+chunk_len]
            new_data.extend(chunk_data)
            pos += 12 + chunk_len
        
        # 写入修复后的文件
        if output_path is None:
            # 创建临时文件
            fd, output_path = tempfile.mkstemp(suffix='_fixed.png')
            os.close(fd)
        
        with open(output_path, 'wb') as f:
            f.write(new_data)
        
        return True
        
    except Exception as e:
        logger.error(f"修复 PNG 文件失败: {e}")
        return False


def safe_open_image(input_path: str, auto_fix_png: bool = True):
    """
    安全地打开图片文件，自动尝试修复损坏的 PNG 文件
    
    Args:
        input_path: 输入文件路径
        auto_fix_png: 是否自动尝试修复 PNG 文件
    
    Returns:
        (图片对象, 是否使用了修复后的文件, 修复后的文件路径)
    """
    from PIL import Image
    from pathlib import Path
    
    img = None
    tried_fix = False
    fixed_path = None
    ext = Path(input_path).suffix.lower()
    
    try:
        img = Image.open(input_path)
        img.load()
        return img, False, None
    except Exception as e:
        error_msg = f"无法识别或加载图片文件: {input_path} - {str(e)}"
        logger.error(error_msg)
        
        # 如果是 PNG 文件且启用了自动修复，尝试修复
        if auto_fix_png and ext == '.png':
            logger.info("尝试修复 PNG 文件...")
            try:
                fixed_path = input_path + '_fixed'
                if fix_broken_png(input_path, fixed_path):
                    # 尝试打开修复后的文件
                    img = Image.open(fixed_path)
                    img.load()
                    logger.info("PNG 文件修复成功")
                    tried_fix = True
                    return img, True, fixed_path
            except Exception as fix_error:
                logger.error(f"PNG 文件修复失败: {fix_error}")
                # 清理临时文件
                if fixed_path and os.path.exists(fixed_path):
                    os.remove(fixed_path)
        
        # 修复失败或不支持修复
        raise Exception(error_msg)
