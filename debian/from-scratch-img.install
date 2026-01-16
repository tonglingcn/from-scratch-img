#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""安装脚本"""
import os
import sys
import shutil
from pathlib import Path

def main():
    """主函数"""
    # 目标目录
    prefix = os.environ.get('DESTDIR', '')
    if prefix:
        prefix = prefix.rstrip('/')
    
    print(f"安装到: {prefix}")
    
    # 安装主程序
    app_dir = os.path.join(prefix, '/opt/from-scratch-img')
    os.makedirs(app_dir, exist_ok=True)
    
    # 复制文件
    files_to_copy = [
        'main.py',
        'requirements.txt',
    ]
    
    dirs_to_copy = [
        'src/',
    ]
    
    for file in files_to_copy:
        if os.path.exists(file):
            shutil.copy2(file, os.path.join(app_dir, file))
            print(f"复制: {file}")
    
    for dir_path in dirs_to_copy:
        if os.path.exists(dir_path):
            target_dir = os.path.join(app_dir, dir_path)
            if os.path.exists(target_dir):
                shutil.rmtree(target_dir)
            shutil.copytree(dir_path, target_dir)
            print(f"复制目录: {dir_path}")
    
    # 安装桌面文件
    desktop_dir = os.path.join(prefix, '/usr/share/applications')
    os.makedirs(desktop_dir, exist_ok=True)
    shutil.copy2('from-scratch-img.desktop', os.path.join(desktop_dir, 'from-scratch-img.desktop'))
    print(f"安装桌面文件: from-scratch-img.desktop")
    
    # 安装图标
    icon_sizes = [16, 32, 48, 64, 128, 256, 512]
    icon_dir = os.path.join(prefix, '/usr/share/icons/hicolor')
    for size in icon_sizes:
        target_path = os.path.join(icon_dir, f'{size}x{size}/apps')
        os.makedirs(target_path, exist_ok=True)
        icon_file = f'icons/{size}x{size}.png'
        if os.path.exists(icon_file):
            shutil.copy2(icon_file, os.path.join(target_path, 'from-scratch-img.png'))
            print(f"安装图标: {size}x{size}")
    
    # 安装启动脚本
    bin_dir = os.path.join(prefix, '/usr/bin')
    os.makedirs(bin_dir, exist_ok=True)
    
    # 创建启动脚本
    launch_script = """#!/bin/bash
cd /opt/from-scratch-img
python3 main.py "$@"
"""
    with open(os.path.join(bin_dir, 'from-scratch-img'), 'w') as f:
        f.write(launch_script)
    os.chmod(os.path.join(bin_dir, 'from-scratch-img'), 0o755)
    print("安装启动脚本: /usr/bin/from-scratch-img")
    
    print("\n安装完成！")

if __name__ == '__main__':
    main()
