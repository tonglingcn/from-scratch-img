# 🔐 鉴权问题解决指南

## 常见鉴权失败原因

1. **密码错误**：输入的是 GitHub 密码，而不是 Personal Access Token
2. **Token 权限不足**：Token 没有 `repo` 权限
3. **Token 已过期**：Token 已过期或被撤销
4. **用户名错误**：用户名不是 `tonglingcn`

---

## ✅ 解决方案

### 方案 1：创建正确的 Personal Access Token（推荐）

1. 访问：https://github.com/settings/tokens
2. 点击 **Generate new token** → **Generate new token (classic)**
3. 填写：
   - **Note**: `from-scratch-img`
   - **Expiration**: `No expiration`（永不过期）
   - **Select scopes**: **必须勾选 `repo`**
4. 点击 **Generate token**
5. **复制生成的 token**（格式：`ghp_xxxxxxxxxxxxxxxxxxxxxx`）

### 方案 2：使用脚本推送

运行：

```bash
cd /home/deepin/Desktop/heic-master/heic-master
./git_commit.sh
```

脚本会提示你输入 Token，然后自动推送。

### 方案 3：手动推送（使用 token）

```bash
cd /home/deepin/Desktop/heic-master/heic-master

# 替换 YOUR_TOKEN 为你的 token
git push https://tonglingcn:YOUR_TOKEN@github.com/tonglingcn/from-scratch-img.git main
```

### 方案 4：使用 SSH（如果有 SSH 密钥）

```bash
# 切换到 SSH URL
git remote set-url origin git@github.com:tonglingcn/from-scratch-img.git

# 推送
git push -u origin main
```

---

## 📋 Token 创建检查清单

- [ ] 访问：https://github.com/settings/tokens
- [ ] 点击：Generate new token (classic)
- [ ] Note: `from-scratch-img`
- [ ] Expiration: `No expiration`
- [ ] **Select scopes**: 勾选 `repo`（必须！）
- [ ] 复制 token：`ghp_xxxxxxxxxxxxxx`
- [ ] Token 格式以 `ghp_` 开头，约 40 字符

---

## 🔍 验证 Token 是否有效

```bash
# 测试 token（替换 YOUR_TOKEN）
curl -H "Authorization: token YOUR_TOKEN" https://api.github.com/user

# 如果返回用户信息，则 token 有效
```

---

## ⚠️ 重要提示

1. **不要使用 GitHub 密码**，必须使用 Personal Access Token
2. Token 必须有 `repo` 权限
3. Token 只会显示一次，必须立即复制保存
4. Token 格式：`ghp_xxxxxxxxxxxxxxxxxxxxxx`

---

## 🚀 推荐操作步骤

1. 按照"方案 1"创建新的 Personal Access Token
2. 复制 Token
3. 运行：

```bash
cd /home/deepin/Desktop/heic-master/heic-master
./git_commit.sh
```

4. 粘贴 Token
5. 等待推送完成

---

**如果仍然失败，请提供具体的错误信息！**
