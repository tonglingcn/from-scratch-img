# 上传到 GitHub 指南

## 方法一：使用自动化脚本（推荐）

```bash
cd /home/deepin/Desktop/heic-master/heic-master
./push_to_github.sh
```

脚本会引导你完成所有步骤。

## 方法二：手动上传

### 1. 初始化 Git 仓库

```bash
cd /home/deepin/Desktop/heic-master/heic-master
git init
```

### 2. 添加远程仓库

**如果你已有 GitHub 仓库**：
```bash
git remote add origin https://github.com/你的用户名/仓库名.git
```

**如果没有，需要先在 GitHub 上创建**：
1. 访问 https://github.com/new
2. 创建新仓库（可以命名为 `heic-converter` 或 `from-scratch-img`）
3. 复制仓库 URL

### 3. 添加文件到暂存区

```bash
git add .
```

### 4. 提交更改

```bash
git commit -m "初始提交: From scratch 图片批处理工具 v3.0.1"
```

### 5. 推送到 GitHub

```bash
# 首次推送
git branch -M main
git push -u origin main
```

## 需要的 GitHub 仓库信息

请提供以下信息：

1. **GitHub 用户名**: `__________`

2. **仓库名称**（建议）:
   - `heic-converter`
   - `from-scratch-img`
   - `heic-processor`
   - 或你喜欢的名称

3. **仓库设置**:
   - Public（公开）或 Private（私有）
   - 不需要初始化 README、.gitignore 或 License（我们已有）

## 示例

假设你的 GitHub 用户名是 `username`，仓库名是 `heic-converter`：

```bash
# 初始化
git init

# 添加远程仓库
git remote add origin https://github.com/username/heic-converter.git

# 添加所有文件
git add .

# 提交
git commit -m "初始提交: From scratch 图片批处理工具 v3.0.1"

# 推送
git branch -M main
git push -u origin main
```

## 如果推送失败

### 问题 1: 认证错误

**使用 Personal Access Token**:
1. 访问 https://github.com/settings/tokens
2. 创建新 Token，选择 `repo` 权限
3. 使用 Token 替代密码：
   ```bash
   git push -u origin main
   # 用户名: 你的 GitHub 用户名
   # 密码: 你的 Personal Access Token
   ```

### 问题 2: 分支冲突

```bash
# 强制推送（谨慎使用）
git push -u origin main --force
```

### 问题 3: SSH vs HTTPS

如果你配置了 SSH 密钥，可以使用 SSH URL：
```bash
git remote set-url origin git@github.com:username/heic-converter.git
git push -u origin main
```

## 推送后的检查

推送成功后，访问你的 GitHub 仓库页面，应该能看到：
- ✅ 所有源代码文件
- ✅ `src/` 目录
- ✅ `debian/` 目录
- ✅ `.github/workflows/build-deb.yml`
- ✅ README.md

## 下一步

1. **查看 GitHub Actions**: 推送后，GitHub Actions 会自动开始构建 Debian 包
2. **设置仓库信息**: 在 GitHub 上添加仓库描述、标签等
3. **创建 Releases**: 可以创建 v3.0.1 发布版本
4. **邀请协作者**: 如果需要团队协作

---

**请提供你的 GitHub 仓库 URL，我可以帮你完成剩余的步骤！**
