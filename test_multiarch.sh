#!/bin/bash
# 多架构构建测试脚本

set -e

echo "=========================================="
echo "  多架构构建测试"
echo "=========================================="
echo ""

PACKAGE_NAME="from-scratch-img"
VERSION="3.0.1"

# 检查必要的工具
check_tool() {
    if ! command -v $1 &> /dev/null; then
        echo "❌ 缺少工具: $1"
        exit 1
    fi
}

echo "🔍 检查构建工具..."
check_tool dpkg-buildpackage
check_tool python3
check_tool dpkg

echo "✅ 所有必要工具已安装"
echo ""

# 获取当前架构
CURRENT_ARCH=$(dpkg --print-architecture)
echo "📦 当前架构: $CURRENT_ARCH"
echo ""

# 检查 debian/control 配置
echo "🔍 检查 debian/control 配置..."
if grep -q "Architecture: any" debian/control; then
    echo "✅ Architecture 配置正确: any"
else
    echo "❌ Architecture 配置错误"
    exit 1
fi

if grep -q "\${python3:Depends}" debian/control; then
    echo "✅ Python 依赖自动替换已配置"
else
    echo "⚠️  建议添加 \${python3:Depends}"
fi

echo ""

# 检查 debian/rules 配置
echo "🔍 检查 debian/rules 配置..."
if grep -q "pybuild" debian/rules; then
    echo "✅ pybuild 已配置"
else
    echo "⚠️  建议使用 pybuild"
fi

echo ""

# 尝试构建当前架构包
echo "🔨 开始构建当前架构包..."
echo ""

if dpkg-buildpackage -us -uc -b 2>&1 | tee /tmp/build.log; then
    echo ""
    echo "✅ 构建成功！"
    echo ""

    # 列出生成的包
    echo "📦 生成的包:"
    ls -lh ../*.deb ../*.buildinfo 2>/dev/null || echo "未找到包文件"
    echo ""

    # 验证包信息
    echo "🔍 验证包信息..."
    DEB_FILE=$(ls ../*.deb 2>/dev/null | head -1)

    if [ -n "$DEB_FILE" ]; then
        ARCH=$(dpkg --field "$DEB_FILE" Architecture)
        echo "  包名: $DEB_FILE"
        echo "  架构: $ARCH"
        echo "  版本: $(dpkg --field "$DEB_FILE" Version)"
        echo ""

        if [ "$ARCH" = "any" ]; then
            echo "❌ 错误: 架构为 any，应为 $CURRENT_ARCH"
            exit 1
        else
            echo "✅ 包架构正确: $ARCH"
        fi
    fi
else
    echo ""
    echo "❌ 构建失败"
    echo ""
    echo "最后 20 行构建日志:"
    tail -20 /tmp/build.log
    exit 1
fi

echo ""
echo "=========================================="
echo "  测试完成！"
echo "=========================================="
echo ""
echo "下一步："
echo "1. git add ."
echo "2. git commit -m '启用多架构编译'"
echo "3. git push origin main"
echo ""
echo "然后访问 GitHub Actions 查看构建状态"
