#!/bin/bash
# 推送到 tonglingcn 账号

set -e

echo "========================================"
echo "  推送到 tonglingcn/from-scratch-img"
echo "========================================"
echo ""

# 显示当前配置
echo "当前远程仓库:"
git remote -v
echo ""

echo "分支信息:"
git branch -v
echo ""

echo "准备推送..."
echo "仓库地址: https://github.com/tonglingcn/from-scratch-img.git"
echo "分支: main"
echo ""
echo "注意：你需要提供 GitHub 认证信息"
echo ""
echo "推荐方式："
echo "1. 访问 https://github.com/settings/tokens"
echo "2. 创建 Personal Access Token（选择 repo 权限）"
echo "3. 推送时："
echo "   - Username: tonglingcn"
echo "   - Password: 粘贴你的 token（不是 GitHub 密码）"
echo ""
read -p "按 Enter 继续推送..."

# 执行推送
git push -u origin main

echo ""
echo "========================================"
echo "  推送完成！"
echo "========================================"
echo ""
echo "访问仓库: https://github.com/tonglingcn/from-scratch-img"
echo ""
