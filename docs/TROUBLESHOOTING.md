# AudioNotes 故障排除指南

## 目录
- [常见问题](#常见问题)
- [ffmpeg 缺失问题](#ffmpeg-缺失问题)
- [数据库问题](#数据库问题)
- [环境配置问题](#环境配置问题)

---

## 常见问题

### 问题 1: 系统找不到指定的文件 (ffmpeg)

#### 错误信息
```
FileNotFoundError: [WinError 2] 系统找不到指定的文件。
ImportError: TorchCodec is required for load_with_torchcodec
```

#### 原因分析

**为什么会缺少 ffmpeg？**

1. **Docker vs 本地开发环境差异**
   - Docker 镜像中通过 `Dockerfile` 自动安装了 ffmpeg
   - 本地 Windows 开发环境默认不包含 ffmpeg
   - 开发者忘记在本地安装系统依赖

2. **FunASR 音频处理机制**
   ```
   音频处理流程：
   1. 首先尝试使用 torchcodec（需要额外安装）
   2. 失败后回退到 torchaudio.load()
   3. torchaudio 优先使用 ffmpeg 解码音频
   4. ffmpeg 不存在则报错
   ```

3. **文档不完善**
   - README 中未明确列出本地开发的系统依赖
   - 缺少环境检查脚本

#### 解决方案

##### Windows 系统

**方法一：使用 winget（推荐）**
```powershell
# 安装 ffmpeg
winget install ffmpeg

# 重启 PowerShell 或刷新环境变量
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")

# 验证安装
ffmpeg -version
```

**方法二：使用 Chocolatey**
```powershell
# 安装 Chocolatey (如果未安装)
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))

# 安装 ffmpeg
choco install ffmpeg

# 验证安装
ffmpeg -version
```

**方法三：手动安装**
1. 访问 [FFmpeg 官网](https://ffmpeg.org/download.html#build-windows)
2. 下载 Windows 版本（推荐 gyan.dev 构建）
3. 解压到目录（如 `C:\ffmpeg`）
4. 添加 `C:\ffmpeg\bin` 到系统环境变量 PATH
5. 重启终端验证

##### macOS 系统
```bash
# 使用 Homebrew
brew install ffmpeg

# 验证安装
ffmpeg -version
```

##### Linux 系统
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install ffmpeg

# CentOS/RHEL
sudo yum install ffmpeg

# Arch Linux
sudo pacman -S ffmpeg

# 验证安装
ffmpeg -version
```

#### 预防措施

已在项目中实施以下改进：

1. **添加环境检查脚本** → 见 `scripts/check_environment.py`
2. **完善 README 文档** → 见 `README.md` 系统依赖部分
3. **创建 .env.example** → 见根目录
4. **添加故障排除文档** → 本文档

---

### 问题 2: 数据库列缺失错误

#### 错误信息
```
UndefinedColumnError: column "disableFeedback" of relation "steps" does not exist
UndefinedColumnError: column "defaultOpen" of relation "steps" does not exist
UndefinedColumnError: column e.props does not exist
```

#### 原因分析

**为什么会出现数据库表结构不匹配？**

1. **Chainlit 版本升级**
   - Chainlit 从旧版本升级到 2.8.3
   - 新版本对数据库表结构有新要求
   - 旧的表结构缺少新增的列

2. **数据库迁移机制缺失**
   - 项目使用 `CREATE TABLE IF NOT EXISTS`
   - 仅创建表，不更新已存在表的结构
   - 没有数据库迁移（migration）机制

3. **首次运行 vs 升级运行**
   - 首次运行：创建最新表结构 ✅
   - 升级后运行：保留旧表结构 ❌

#### 解决方案

**方案一：自动修复（已实施）**

项目已在 `data_layer.py` 中添加 `__update_tables()` 函数：

```python
def __update_tables():
    """更新已存在的表结构，添加缺失的列"""
    # 自动添加缺失的列
    # - steps.defaultOpen
    # - steps.disableFeedback (设置默认值)
    # - elements.props
```

应用启动时会自动执行表结构更新。

**方案二：手动修复**

如果自动修复失败，可手动执行 SQL：

```sql
-- 连接到数据库
psql -U username -d audio_notes

-- 添加缺失的列
ALTER TABLE steps ADD COLUMN IF NOT EXISTS "defaultOpen" BOOLEAN DEFAULT FALSE;
ALTER TABLE elements ADD COLUMN IF NOT EXISTS "props" JSONB;
ALTER TABLE steps ALTER COLUMN "disableFeedback" SET DEFAULT FALSE;

-- 更新现有数据的 NULL 值
UPDATE steps SET "disableFeedback" = FALSE WHERE "disableFeedback" IS NULL;
```

**方案三：重建数据库（会丢失数据）**

```bash
# 停止应用
# Ctrl+C

# 连接 PostgreSQL
psql -U username -d postgres

# 删除并重建数据库
DROP DATABASE audio_notes;
CREATE DATABASE audio_notes;

# 重启应用（会自动创建最新表结构）
chainlit run main.py
```

#### 预防措施

1. ✅ **已添加表结构自动更新逻辑**
2. ✅ **使用 DEFAULT 值避免 NOT NULL 约束**
3. 🔄 **考虑引入 Alembic 数据库迁移工具**（未来改进）

---

### 问题 3: Ollama 连接失败

#### 错误信息
```
Connection refused
Failed to connect to Ollama
```

#### 原因分析
- Ollama 服务未启动
- 端口配置错误（默认 11434）
- 防火墙阻止连接

#### 解决方案

```bash
# 检查 Ollama 是否运行
# Windows
tasklist | findstr ollama

# macOS/Linux
ps aux | grep ollama

# 启动 Ollama
ollama serve

# 测试连接
curl http://localhost:11434/api/tags

# 检查模型是否存在
ollama list

# 拉取模型（如果缺失）
ollama pull qwen2:7b
```

---

### 问题 4: PostgreSQL 连接失败

#### 错误信息
```
could not connect to server: Connection refused
FATAL: database "audio_notes" does not exist
```

#### 原因分析
- PostgreSQL 服务未启动
- 数据库凭据错误
- 数据库未创建

#### 解决方案

**检查服务状态**
```bash
# Windows
sc query postgresql-x64-13

# macOS
brew services list | grep postgresql

# Linux
sudo systemctl status postgresql
```

**启动服务**
```bash
# Windows
sc start postgresql-x64-13

# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql
```

**验证配置**

检查 `.env` 文件：
```env
POSTGRES_USER=username
POSTGRES_PASSWORD=password
POSTGRES_DB=audio_notes
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
```

**测试连接**
```bash
psql -U username -h 127.0.0.1 -d postgres
```

---

### 问题 5: Chainlit 认证失败

#### 错误信息
```
Unauthorized: credentialssignin
ValueError: You must provide a JWT secret
```

#### 原因分析
1. `.env` 中缺少 `CHAINLIT_AUTH_SECRET`
2. Windows 环境变量 `USERNAME` 冲突

#### 解决方案

**生成 JWT Secret**
```bash
chainlit create-secret
```

将输出的密钥添加到 `.env`：
```env
CHAINLIT_AUTH_SECRET="your-generated-secret"
```

**避免环境变量冲突**

使用自定义环境变量名：
```env
# ❌ 错误（Windows 系统保留）
USERNAME=admin
PASSWORD=admin

# ✅ 正确
CHAINLIT_USERNAME=admin
CHAINLIT_PASSWORD=admin
```

---

## 环境检查清单

在运行项目前，请确保：

### 系统依赖
- [ ] Python 3.10+
- [ ] PostgreSQL 13+
- [ ] ffmpeg
- [ ] Ollama

### Python 包
- [ ] 已安装 `requirements.txt` 中的所有依赖
```bash
pip install -r requirements.txt
```

### 服务启动
- [ ] PostgreSQL 服务运行中
- [ ] Ollama 服务运行中
- [ ] Ollama 已拉取模型 `qwen2:7b`

### 环境配置
- [ ] `.env` 文件已创建
- [ ] 数据库凭据正确
- [ ] JWT Secret 已配置

### 快速检查命令

运行环境检查脚本：
```bash
python scripts/check_environment.py
```

---

## 日志分析

### 启动日志关键信息

**正常启动**
```
✅ Loaded .env file
✅ Database tables updated successfully
✅ Your app is available at http://localhost:8000
```

**异常启动**
```
❌ FileNotFoundError: [WinError 2] 系统找不到指定的文件
   → 检查 ffmpeg 安装

❌ Connection refused (Ollama)
   → 启动 Ollama 服务

❌ database "audio_notes" does not exist
   → 检查 PostgreSQL 配置

❌ UndefinedColumnError
   → 数据库表结构需要更新
```

---

## 获取帮助

### 日志位置
```
./storage/logs/log.log
```

### 诊断命令
```bash
# 查看最近 50 行日志
tail -n 50 ./storage/logs/log.log

# Windows
Get-Content ./storage/logs/log.log -Tail 50
```

### 问题报告

提交 Issue 时请包含：
1. 操作系统版本
2. Python 版本 (`python --version`)
3. Chainlit 版本 (`chainlit --version`)
4. 完整错误日志
5. 环境配置（隐藏敏感信息）

---

## 更新日志

| 日期 | 问题 | 修复方案 |
|-----|------|---------|
| 2024-10-29 | ffmpeg 缺失 | 添加环境检查脚本、完善文档 |
| 2024-10-29 | 数据库列缺失 | 添加自动表结构更新 |
| 2024-10-29 | Windows 认证失败 | 修改环境变量名避免冲突 |

---

**文档版本**: v1.0  
**最后更新**: 2024-10-29  
**维护者**: AudioNotes Team
