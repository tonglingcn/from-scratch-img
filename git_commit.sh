#!/bin/bash
# 解决鉴权问题的推送脚本

echo "========================================"
echo "  解决鉴权问题并推送"
echo "========================================"
echo ""

# 方案1: 使用 token URL 方式（推荐）
echo "方案1: 使用 token URL 方式"
echo "----------------------------------------"
echo "请提供你的 Personal Access Token"
echo ""
read -sp "输入 Token: " TOKEN
echo ""

if [ -n "$TOKEN" ]; then
    # 临时添加带有 token 的远程仓库
    git remote add token-origin https://tonglingcn:$TOKEN@github.com/tonglingcn/from-scratch-img.git
    
    echo ""
    echo "推送中..."
    git push -u token-origin main
    
    # 删除临时的 remote
    git remote remove token-origin
    
    echo ""
    echo "推送完成！"
else
    echo "未提供 Token"
    exit 1
fi
