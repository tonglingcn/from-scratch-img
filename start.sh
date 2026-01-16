#!/bin/bash

# From scratch 图片批处理工具启动脚本

echo "=========================================="
echo "  From scratch 图片批处理工具 v3.0"
echo "=========================================="

# 检查虚拟环境是否存在
if [ ! -d "venv" ]; then
    echo "✓ 虚拟环境不存在，正在创建..."
    python3 -m venv venv || {
        echo "✗ 创建虚拟环境失败！"
        exit 1
    }
    echo "✓ 正在安装依赖..."
    source venv/bin/activate
    pip install -q -r requirements.txt || {
        echo "✗ 依赖安装失败！"
        exit 1
    }
    echo "✓ 依赖安装完成！"
else
    echo "✓ 激活虚拟环境..."
    source venv/bin/activate
fi

# 检查依赖是否已安装
if ! python -c "import customtkinter" 2>/dev/null || ! python -c "import tkinterdnd2" 2>/dev/null; then
    echo "✓ 正在安装依赖..."
    pip install -q -r requirements.txt || {
        echo "✗ 依赖安装失败！"
        exit 1
    }
fi

# 运行应用
echo "=========================================="
echo "✓ 启动 From scratch 图片批处理工具..."
echo "=========================================="
python main.py

# 应用退出后的提示
echo ""
echo "=========================================="
echo "✓ From scratch 图片批处理工具已退出"
echo "=========================================="