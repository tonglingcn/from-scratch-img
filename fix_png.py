#!/usr/bin/env python3
"""
PNG 文件修复工具
尝试修复损坏或无法识别的 PNG 文件
"""
import sys
import struct
from pathlib import Path


def fix_png_file(input_path: str, output_path: str = None) -> bool:
    """
    修复 PNG 文件，移除可能导致问题的 chunk
    
    Args:
        input_path: 输入文件路径
        output_path: 输出文件路径（如果为 None，则覆盖原文件）
    
    Returns:
        是否修复成功
    """
    if output_path is None:
        output_path = input_path
    
    try:
        with open(input_path, 'rb') as f:
            data = bytearray(f.read())
        
        # 检查 PNG 签名
        if len(data) < 8 or data[:8] != b'\x89PNG\r\n\x1a\n':
            print(f"错误: 不是有效的 PNG 文件")
            return False
        
        # 遍历 chunks，移除有问题的 chunk
        pos = 8  # 跳过 PNG 签名
        new_data = bytearray(data[:8])  # 保留签名
        
        problematic_chunks = ['zTXt', 'iTXt', 'tEXt', 'eXIf', 'iCCP', 'sRGB', 'gAMA', 'cHRM']  # 可能导致问题的 chunk
        
        while pos < len(data):
            if pos + 8 > len(data):
                print(f"警告: 文件在位置 {pos} 处截断")
                break
            
            # 读取 chunk 头
            chunk_len = struct.unpack('>I', data[pos:pos+4])[0]
            chunk_type = data[pos+4:pos+8]
            
            # 检查 chunk 是否完整
            if pos + 12 + chunk_len > len(data):
                print(f"警告: chunk {chunk_type.decode('latin1')} 不完整")
                break
            
            # 如果是有问题的 chunk，跳过它
            if chunk_type in [c.encode('latin1') for c in problematic_chunks]:
                print(f"移除有问题的 chunk: {chunk_type.decode('latin1')}")
                pos += 12 + chunk_len
                continue
            
            # 否则保留这个 chunk
            chunk_data = data[pos:pos+12+chunk_len]
            new_data.extend(chunk_data)
            pos += 12 + chunk_len
        
        # 写入修复后的文件
        with open(output_path, 'wb') as f:
            f.write(new_data)
        
        print(f"✓ 文件修复成功: {output_path}")
        return True
        
    except Exception as e:
        print(f"✗ 修复失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python fix_png.py <输入文件> [输出文件]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if fix_png_file(input_file, output_file):
        sys.exit(0)
    else:
        sys.exit(1)