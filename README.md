# AudioNotes

## 基于 FunASR 和 Qwen2 构建的音视频转结构化笔记系统

能够快速提取音视频的内容，并且调用大模型进行整理，成为一份结构化的markdown笔记，方便快速阅读

FunASR: https://github.com/modelscope/FunASR

Qwen2: https://ollama.com/library/qwen2

## 效果展示

### 音视频识别和整理

![image](docs/1.jpg)

### 与音视频内容对话

![image](docs/2.jpg)

## 使用方法

### 📋 前置要求

#### 系统依赖

**所有平台都需要安装：**

1. **FFmpeg**（音频处理）
   - **Windows**: `winget install ffmpeg`
   - **macOS**: `brew install ffmpeg`
   - **Linux**: `sudo apt install ffmpeg`

2. **PostgreSQL** 13+（数据持久化）
   - [下载地址](https://www.postgresql.org/download/)

3. **Python** 3.10+

#### 快速环境检查

在开始部署前，建议运行环境检查脚本：

```bash
python scripts/check_environment.py
```

此脚本会自动检查所有依赖是否正确安装。

### ① 安装 Ollama

下载对应系统的 Ollama 安装包进行安装

https://ollama.com/download

### ② 拉取模型

我以 `阿里的千问2 7b` 为例 https://ollama.com/library/qwen2

```bash
ollama pull qwen2:7b
```

### ③ 部署服务

有两种部署方式，一种是使用 Docker 部署，另一种是本地部署

#### Docker部署（推荐）🐳

```bash
curl -fsSL https://github.com/harry0703/AudioNotes/raw/main/docker-compose.yml -o docker-compose.yml
docker-compose up
```
docker 启动后，访问 http://localhost:15433/

> 登录账号为 admin，密码为 admin （可以在 docker-compose.yml 文件里面修改）

#### 本地部署 📦

**1. 创建 Python 环境**

```bash
conda create -n AudioNotes python=3.10 -y
conda activate AudioNotes
```

**2. 克隆项目**

```bash
git clone https://github.com/harry0703/AudioNotes.git
cd AudioNotes
```

**3. 安装系统依赖**

> ⚠️ **重要**: 必须先安装 FFmpeg，否则音频识别会失败！

```bash
# Windows
winget install ffmpeg

# macOS
brew install ffmpeg

# Linux (Ubuntu/Debian)
sudo apt update
sudo apt install ffmpeg postgresql
```

**4. 安装 Python 依赖**

```bash
pip install -r requirements.txt
```

**5. 配置环境变量**

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，配置数据库和 Ollama 信息
# 必须配置 CHAINLIT_AUTH_SECRET，运行以下命令生成：
chainlit create-secret
```

**6. 启动服务**

```bash
chainlit run main.py
```

服务启动后，访问 http://localhost:8000/

> 登录账号为 admin，密码为 admin （可以在 .env 文件里面修改）

**7. 验证安装（可选）**

```bash
# 运行环境检查脚本
python scripts/check_environment.py
```

---

## 🔧 故障排除

遇到问题？请查看 [故障排除文档](docs/TROUBLESHOOTING.md)

常见问题：
- ❌ **系统找不到指定的文件** → 需要安装 ffmpeg
- ❌ **数据库连接失败** → 检查 PostgreSQL 是否启动
- ❌ **认证失败** → 检查 CHAINLIT_AUTH_SECRET 配置
- ❌ **Ollama 连接失败** → 确保 `ollama serve` 正在运行

详细解决方案请参考 [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)

---

## 📚 文档

- [🚀 快速启动指南](docs/QUICK_START.md) ⚡ **5分钟快速上手**
- [使用指南](docs/USAGE_GUIDE.md) ⭐ **推荐阅读**
- [故障排除指南](docs/TROUBLESHOOTING.md)
- [架构设计文档](ARCHITECTURE.md)
- [API 文档](docs/API.md)（待补充）

---

## 🛠️ 技术栈

- **语音识别**: FunASR (阿里达摩院)
- **大语言模型**: Ollama + Qwen2-7B
- **Web 框架**: Chainlit
- **数据库**: PostgreSQL
- **音频处理**: FFmpeg + torchaudio

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证

MIT License