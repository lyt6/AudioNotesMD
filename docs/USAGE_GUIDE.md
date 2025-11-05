# AudioNotes 使用指南

## 📖 目录
- [功能说明](#功能说明)
- [常见问题](#常见问题)
- [笔记整理不生成的原因](#笔记整理不生成的原因)
- [最佳实践](#最佳实践)

---

## 功能说明

AudioNotes 的核心功能是将**音视频转换为结构化的 Markdown 笔记**，主要流程如下:

```
┌─────────────┐
│ 上传音视频  │
└──────┬──────┘
       │
       ▼
┌─────────────┐     FunASR 语音识别
│ 提取语音    │ ────────────────────→ 📝 转文本
└──────┬──────┘
       │
       ▼
┌─────────────┐     Ollama + Qwen2 大模型
│ 整理笔记    │ ────────────────────→ 📋 结构化 Markdown
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ 展示笔记    │     ✅ 清晰易读的笔记
└─────────────┘
```

### 预期输出

**完整流程应该包含两部分：**

1. **识别结果**：原始语音转文本
2. **整理笔记**：结构化的 Markdown 笔记（包含标题、要点、总结等）

---

## 常见问题

### ❓ 为什么只有识别结果，没有整理笔记？

这个问题通常由以下原因导致：

#### 1. Ollama 服务未启动 ⚠️

**症状：**
- 只显示"## 识别结果"
- 没有"## 📝 整理笔记"部分
- 或显示错误提示

**解决方案：**

```bash
# 检查 Ollama 是否运行
# Windows
tasklist | findstr ollama

# macOS/Linux
ps aux | grep ollama

# 启动 Ollama 服务
ollama serve
```

#### 2. 模型未安装 ⚠️

**症状：**
- 显示 "⚠️ 大模型未返回内容"
- 提示模型不存在

**解决方案：**

```bash
# 查看已安装的模型
ollama list

# 安装 qwen2:7b 模型（根据 .env 配置）
ollama pull qwen2:7b

# 如果需要其他模型
ollama pull qwen2:3b  # 更小更快
ollama pull llama2    # 其他选择
```

#### 3. 模型配置错误 ⚠️

**症状：**
- 日志显示 "HTTP Request: POST http://localhost:11434/v1/chat/completions" 失败

**解决方案：**

检查 `.env` 文件配置：

```env
# 确保配置正确
OLLAMA_BASE_URL=http://localhost:11434/v1
OLLAMA_MODEL=qwen2:7b  # 必须与已安装的模型名称一致
OLLAMA_API_KEY=ollama
```

测试连接：

```bash
# 测试 Ollama 是否可访问
curl http://localhost:11434/api/tags

# 应该返回已安装的模型列表
```

#### 4. Ollama 服务端口被占用 ⚠️

**症状：**
- 连接被拒绝
- 超时错误

**解决方案：**

```bash
# 检查端口是否被占用
# Windows
netstat -ano | findstr :11434

# macOS/Linux
lsof -i :11434

# 如果端口被占用，修改 .env 中的端口
OLLAMA_BASE_URL=http://localhost:11435/v1

# 然后启动 Ollama 时指定端口
OLLAMA_HOST=0.0.0.0:11435 ollama serve
```

---

## 笔记整理不生成的原因

### 📊 诊断流程

按以下步骤排查问题：

#### 步骤 1：检查日志

查看应用日志（`./storage/logs/log.log`）：

```bash
# Windows
Get-Content ./storage/logs/log.log -Tail 50

# macOS/Linux
tail -n 50 ./storage/logs/log.log
```

**关键信息：**

✅ **正常情况：**
```log
开始调用 Ollama: http://localhost:11434/v1, 模型: qwen2:7b
消息内容: [{"role": "system", "content": "..."}, ...]
HTTP Request: POST http://localhost:11434/v1/chat/completions "HTTP/1.1 200 OK"
Ollama 响应完成，总共接收 XX 个片段，内容长度: XXXX
```

❌ **异常情况：**
```log
调用 Ollama 失败: Connection refused
```
→ Ollama 服务未启动

```log
Ollama 返回内容为空！
```
→ 模型未安装或配置错误

#### 步骤 2：检查 Ollama 服务

```bash
# 测试 Ollama API
curl http://localhost:11434/api/tags

# 预期返回（示例）
{
  "models": [
    {
      "name": "qwen2:7b",
      "modified_at": "2024-10-30T10:00:00Z",
      "size": 4370000000
    }
  ]
}
```

#### 步骤 3：手动测试模型

```bash
# 测试模型是否正常工作
ollama run qwen2:7b "你好，请介绍一下自己"

# 如果返回正常响应，说明模型可用
```

#### 步骤 4：检查网络和防火墙

```bash
# 确保 localhost 可以访问
ping localhost

# 检查防火墙是否阻止 11434 端口
# Windows: 控制面板 → Windows Defender 防火墙 → 高级设置
# macOS: 系统偏好设置 → 安全性与隐私 → 防火墙
```

---

## 最佳实践

### ✨ 获得最佳笔记质量的建议

#### 1. 音频质量

- ✅ 使用清晰的音频（减少背景噪音）
- ✅ 语速适中，发音清晰
- ✅ 避免多人同时说话
- ✅ 音频时长建议 1-30 分钟（太长会影响处理速度）

#### 2. 模型选择

不同模型的特点：

| 模型 | 大小 | 速度 | 质量 | 适用场景 |
|------|------|------|------|----------|
| `qwen2:3b` | ~2GB | 快 | 一般 | 快速笔记、简单内容 |
| `qwen2:7b` | ~4GB | 中 | 好 | **推荐**，平衡性能与质量 |
| `qwen2:14b` | ~8GB | 慢 | 优秀 | 重要会议、深度分析 |

**修改模型：**

```env
# .env 文件
OLLAMA_MODEL=qwen2:7b  # 修改为需要的模型
```

```bash
# 拉取对应模型
ollama pull qwen2:7b
```

#### 3. 提示词优化

当前系统已经使用了优化的 Prompt，会生成包含以下结构的笔记：

- **标题层级**：使用 `#` `##` `###` 组织内容
- **核心要点**：提取关键信息
- **逻辑分段**：按主题/时间组织
- **重点标注**：使用**粗体**标注重要概念
- **完整结构**：概述 + 正文 + 总结

#### 4. 系统资源

**推荐配置：**

- **内存**：至少 8GB（qwen2:7b 需要约 4-5GB）
- **CPU**：4 核心以上
- **硬盘**：至少 10GB 可用空间

**性能优化：**

```bash
# 使用较小模型提升速度
ollama pull qwen2:3b

# 限制并发请求（修改代码）
# 避免同时处理多个音频文件
```

---

## 🔍 故障排查清单

在提交问题前，请检查：

- [ ] ✅ Ollama 服务正在运行（`ollama serve`）
- [ ] ✅ 模型已安装（`ollama list` 可以看到）
- [ ] ✅ 模型名称与 `.env` 配置一致
- [ ] ✅ 端口 11434 未被占用或防火墙阻止
- [ ] ✅ 网络连接正常（可以访问 `http://localhost:11434`）
- [ ] ✅ 系统资源充足（内存、CPU）
- [ ] ✅ 日志中没有错误信息

---

## 📝 使用示例

### 正常使用流程

1. **启动 Ollama**
   ```bash
   ollama serve
   ```

2. **启动 AudioNotes**
   ```bash
   chainlit run main.py
   ```

3. **上传音视频文件**
   - 访问 http://localhost:8000
   - 点击上传按钮
   - 选择音频或视频文件

4. **等待处理**
   - 等待语音识别完成
   - 等待笔记整理完成

5. **查看结果**
   - **识别结果**：原始文本
   - **📝 整理笔记**：结构化 Markdown

### 预期输出示例

```markdown
## 识别结果
今天我们讨论了项目的进展情况，主要包括三个方面：
第一是前端开发已完成百分之八十，第二是后端API接口调试中，
第三是数据库优化方案待确定。

---

## 📝 整理笔记

# 项目进展讨论

## 概述
- 会议讨论了项目当前进展
- 涉及前端、后端、数据库三个方面

## 核心要点

### 1. 前端开发
- **进度**：已完成 80%
- **状态**：按计划进行

### 2. 后端开发  
- **任务**：API 接口调试
- **状态**：进行中

### 3. 数据库优化
- **任务**：确定优化方案
- **状态**：待定

## 总结
项目整体进展顺利，前端接近完成，后端和数据库工作持续推进。
```

---

## 🆘 获取帮助

### 查看文档

- [故障排除](TROUBLESHOOTING.md)
- [架构设计](../ARCHITECTURE.md)
- [修复总结](FIX_SUMMARY.md)

### 运行诊断

```bash
# 环境检查
python scripts/check_environment.py

# 查看日志
tail -f ./storage/logs/log.log
```

### 提交问题

如仍无法解决，请提交 Issue 并附带：

1. 操作系统版本
2. Python 版本（`python --version`）
3. Ollama 版本（`ollama --version`）
4. 错误日志（`./storage/logs/log.log` 最后 50 行）
5. 环境检查结果（`python scripts/check_environment.py`）

---

**文档版本**: v1.0  
**最后更新**: 2025-10-31  
**维护者**: AudioNotes Team
