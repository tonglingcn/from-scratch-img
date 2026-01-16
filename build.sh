#!/bin/bash
# Debian 包构建脚本

set -e

echo "========================================"
echo "  From Scratch 图片批处理工具 - 构建脚本"
echo "========================================"
echo ""

# 检查必要工具
for cmd in dpkg-buildpackage debhelper; do
    if ! command -v $cmd &> /dev/null; then
        echo "错误: 缺少 $cmd，请安装: sudo apt-get install build-essential debhelper devscripts"
        exit 1
    fi
done

# 检查 debian 目录
if [ ! -d "debian" ]; then
    echo "错误: 找不到 debian 目录"
    exit 1
fi

# 检查必要文件
required_files=("debian/changelog" "debian/control" "debian/rules")
for file in "${required_files[@]}"; do
    if [ ! -f "$file" ]; then
        echo "错误: 缺少文件 $file"
        exit 1
    fi
done

echo "✓ 所有必要文件检查通过"
echo ""

# 构建包
echo "开始构建 Debian 包..."
dpkg-buildpackage -us -uc -b

echo ""
echo "========================================"
echo "  构建完成！"
echo "========================================"
echo ""
echo "生成的文件："
ls -lh ../from-scratch-img_*.deb 2>/dev/null || echo "警告: 未找到 .deb 文件"
echo ""
echo "安装命令："
echo "  sudo dpkg -i ../from-scratch-img_3.0.1_amd64.deb"
echo ""
