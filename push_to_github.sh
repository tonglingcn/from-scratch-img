#!/bin/bash
# 将项目上传到 GitHub 的脚本

set -e

echo "========================================"
echo "  上传到 GitHub"
echo "========================================"
echo ""

# 检查是否已初始化 Git
if [ ! -d ".git" ]; then
    echo "初始化 Git 仓库..."
    git init
    echo "✓ Git 仓库已初始化"
    echo ""
fi

# 检查远程仓库
if git remote get-url origin &>/dev/null; then
    echo "当前远程仓库:"
    git remote -v
    echo ""
    read -p "是否要更改远程仓库？(y/n): " change_remote
    if [ "$change_remote" = "y" ]; then
        read -p "请输入新的 GitHub 仓库 URL: " repo_url
        git remote set-url origin "$repo_url"
        echo "✓ 远程仓库已更新"
    fi
else
    echo "配置远程仓库..."
    read -p "请输入 GitHub 仓库 URL: " repo_url
    git remote add origin "$repo_url"
    echo "✓ 远程仓库已配置"
    echo ""
fi

# 检查 .gitignore
if [ ! -f ".gitignore" ]; then
    echo "警告: 未找到 .gitignore 文件"
fi

# 添加所有文件
echo "添加文件到暂存区..."
git add .

# 检查状态
echo ""
echo "将要提交的文件:"
git status --short
echo ""

# 提交
read -p "输入提交信息 (默认: 初始提交): " commit_msg
commit_msg=${commit_msg:-"初始提交"}

git commit -m "$commit_msg"
echo "✓ 文件已提交"
echo ""

# 选择分支
branch="main"
if git branch | grep -q "master"; then
    read -p "使用哪个分支? (main/master, 默认: main): " branch
    branch=${branch:-"main"}
fi

# 推送
echo "推送到 GitHub..."
git push -u origin "$branch"

echo ""
echo "========================================"
echo "  上传完成！"
echo "========================================"
echo ""
echo "仓库地址:"
git remote get-url origin
echo ""
