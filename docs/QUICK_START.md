# AudioNotes 快速启动指南

## 🚀 最快启动方式（5分钟）

如果您想快速开始使用，请按照以下步骤操作。

### 前置条件

必须安装以下组件：

1. ✅ **PostgreSQL** 数据库（必需）
2. ✅ **Ollama** + 模型（必需）
3. ⚠️ **FFmpeg**（可选，但建议安装）

---

## 步骤 1：安装 PostgreSQL

### Windows

```powershell
# 使用 winget 安装
winget install -e --id PostgreSQL.PostgreSQL.13

# 安装过程中会提示设置密码，请记住这个密码
```

### macOS

```bash
# 使用 Homebrew
brew install postgresql@13

# 启动服务
brew services start postgresql@13
```

### Linux

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install postgresql-13

# 启动服务
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### 配置 .env 文件

安装完成后，配置项目根目录的 `.env` 文件：

```env
# 数据库配置
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password  # 安装时设置的密码
POSTGRES_DB=audio_notes
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
```

---

## 步骤 2：启动 Ollama

```bash
# 启动 Ollama 服务
ollama serve

# 在另一个终端拉取模型（如果还没有）
ollama pull qwen2:7b

# 验证模型已安装
ollama list
```

---

## 步骤 3：启动 AudioNotes

```bash
# 确保在项目目录
cd AudioNotes

# 直接启动
chainlit run main.py
```

**预期输出：**

```
2025-10-31 12:10:16 - Loaded .env file
Notice: ffmpeg is not installed. torchaudio is used to load audio
开始初始化数据库...
✅ 数据库初始化成功
Your app is available at http://localhost:8000
```

✅ **看到这个就说明启动成功了！**

---

## 步骤 4：使用应用

1. 打开浏览器访问：http://localhost:8000
2. 使用账号 `admin` / 密码 `admin` 登录
3. 上传音视频文件测试

---

## ❓ 常见启动问题

### 问题 1：数据库连接失败

**错误信息：**
```
❌ 数据库连接失败: connection to server at "127.0.0.1", port 5432 failed
💡 解决方案：
   1. 安装 PostgreSQL
   2. 启动 PostgreSQL 服务
   3. 配置 .env 文件中的数据库参数
```

**解决方案：**

1. **检查 PostgreSQL 是否安装**
   ```bash
   # Windows
   Get-Service -Name "*postgresql*"
   
   # macOS
   brew services list | grep postgresql
   
   # Linux
   sudo systemctl status postgresql
   ```

2. **启动 PostgreSQL 服务**
   ```bash
   # Windows
   # 通过服务管理器启动，或重启计算机
   
   # macOS
   brew services start postgresql@13
   
   # Linux
   sudo systemctl start postgresql
   ```

3. **检查 .env 配置**
   - 确保数据库密码正确
   - 确保端口号正确（默认 5432）
   - 确保主机地址正确（默认 127.0.0.1）

### 问题 2：Ollama 连接失败

**错误信息：**
```
调用 Ollama 失败: Connection refused
```

**解决方案：**
```bash
# 检查 Ollama 是否运行
tasklist | findstr ollama  # Windows
ps aux | grep ollama       # macOS/Linux

# 启动 Ollama
ollama serve
```

### 问题 3：模型未安装

**错误信息：**
```
⚠️ 大模型未返回内容
```

**解决方案：**
```bash
# 查看已安装的模型
ollama list

# 安装模型
ollama pull qwen2:7b
```

### 问题 4：端口被占用

**错误信息：**
```
Address already in use
```

**解决方案：**
```bash
# 检查端口占用
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # macOS/Linux

# 方法 1：杀掉占用进程
# 方法 2：修改端口
chainlit run main.py --port 8001
```

### 问题 5：ffmpeg 未安装

**提示信息：**
```
Notice: ffmpeg is not installed. torchaudio is used to load audio
```

**影响：**
- ⚠️ 可能影响某些音频格式的识别
- ✅ 基本功能仍可使用（使用 torchaudio 作为后备方案）

**解决方案：**
```bash
# Windows
winget install ffmpeg

# macOS
brew install ffmpeg

# Linux
sudo apt install ffmpeg
```

---

## 📝 启动检查清单

在启动前，快速检查：

- [ ] ✅ PostgreSQL 已安装并运行（必需）
- [ ] ✅ .env 文件已正确配置数据库信息
- [ ] ✅ Ollama 服务正在运行（`ollama serve`）
- [ ] ✅ qwen2:7b 模型已安装（`ollama list` 查看）
- [ ] ⚠️ FFmpeg 已安装（可选，建议安装）

---

## 🎯 推荐启动流程

### 第一次使用

```bash
# 1. 安装并启动 PostgreSQL
# （参考上面的安装步骤）

# 2. 配置 .env 文件
# 设置数据库连接信息

# 3. 启动 Ollama
ollama serve

# 4. 确保模型已安装
ollama pull qwen2:7b

# 5. 启动 AudioNotes
chainlit run main.py

# 6. 访问应用
# 打开浏览器：http://localhost:8000
```

### 日常使用

```bash
# 1. 确保 PostgreSQL 服务运行中

# 2. 启动 Ollama
ollama serve

# 3. 启动 AudioNotes
chainlit run main.py
```

---

## 🔗 相关文档

- [使用指南](USAGE_GUIDE.md) - 详细使用说明
- [故障排除](TROUBLESHOOTING.md) - 常见问题解决
- [架构文档](../ARCHITECTURE.md) - 系统架构说明

---

## 💡 提示

### 数据持久化

本应用使用 PostgreSQL 数据库保存：
- ✅ 聊天历史记录
- ✅ 用户会话信息
- ✅ 上传的文件元数据

**重要提示**：PostgreSQL 是必需的，应用无法在没有数据库的情况下运行。

### 首次运行

- 💻 内存：至少 8GB（qwen2:7b 需要约 4-5GB）
- 🖥️ CPU：4 核心以上
- 💾 硬盘：至少 10GB 可用空间

---

**文档版本**: v1.0  
**最后更新**: 2025-10-31  
**维护者**: AudioNotes Team
