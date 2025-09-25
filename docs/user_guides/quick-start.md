# Local AI Assistant 快速开始指南

欢迎使用 Local AI Assistant！本指南将帮助您在5分钟内快速上手这个强大的本地AI助手。

## 🎯 快速概览

Local AI Assistant 是一个基于 LangChain 和 LangGraph 构建的智能AI助手，支持：

- 🤖 **智能对话**: 基于 Ollama 的本地大语言模型
- 🛠️ **多种工具**: 代码生成、图像生成、文本创作、语音合成、翻译等
- 📚 **知识检索**: RAG文档检索和问答
- 🔄 **智能路由**: 自动选择最适合的模型和工具
- 🔧 **本地优先**: 减少外部依赖，保护数据隐私

## 📋 系统要求

### 必需组件
- **Python**: 3.9 或更高版本
- **Ollama**: 用于本地LLM服务
- **操作系统**: Windows 10/11, macOS, Linux

### 推荐配置
- **内存**: 8GB RAM (推荐 16GB)
- **存储**: 10GB 可用空间
- **网络**: 用于下载模型和依赖

## 🚀 5分钟快速安装

### 步骤1: 安装 Ollama

**Windows**:
```bash
# 下载并安装 Ollama
# 访问 https://ollama.ai/download/windows
# 或使用 winget
winget install ollama
```

**macOS**:
```bash
# 使用 Homebrew
brew install ollama
```

**Linux**:
```bash
# 使用官方安装脚本
curl -fsSL https://ollama.ai/install.sh | sh
```

### 步骤2: 下载必需的模型

```bash
# 启动 Ollama 服务
ollama serve

# 在新终端中下载模型
ollama pull llama3:8b
ollama pull qwen:7b
```

### 步骤3: 克隆项目

```bash
git clone https://github.com/your-repo/Local-AI-Assistant.git
cd Local-AI-Assistant
```

### 步骤4: 安装依赖

```bash
# 安装 Python 依赖
pip install -r requirements.txt
```

### 步骤5: 配置环境

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，设置基本配置
# MCP_SERVICE_MODE=simulation  # 开始时使用模拟模式
# MCP_DEBUG=true              # 启用调试模式
```

### 步骤6: 启动系统

```bash
# 启动 Local AI Assistant
python main.py
```

## 🎊 首次使用

### 基本对话测试

启动后，尝试以下对话来测试系统：

```
用户: 你好，请介绍一下自己
助手: 你好！我是 Local AI Assistant，一个本地化的智能AI助手...

用户: 今天天气怎么样？
助手: 我是本地AI助手，无法获取实时天气信息，建议您查看天气应用...

用户: 帮我写一个 Python 的 Hello World 程序
助手: [调用代码生成工具] 好的，我来为您生成一个 Python Hello World 程序...
```

### 功能验证清单

- [ ] ✅ 基本对话功能正常
- [ ] 🛠️ 工具调用功能正常  
- [ ] 🔄 智能路由工作正常
- [ ] 📚 RAG检索功能正常（如果有文档）
- [ ] 🎨 多任务处理正常

## 🔧 核心功能快速体验

### 1. 代码生成功能

```
用户输入示例：
"帮我写一个计算水仙花数的Python程序"

系统响应：
- 自动识别为代码生成需求
- 调用代码生成工具
- 返回完整的、带注释的Python代码
```

### 2. 多任务处理

```
用户输入示例：
"写一个水仙花数的代码，同时画一张水仙花的图片"

系统响应：
- 智能识别为多任务请求
- 分别调用代码生成和图像生成工具
- 并行处理多个任务
- 整合返回完整结果
```

### 3. 智能文本生成

```
用户输入示例：
"MCP生成一个关于人工智能发展的500字摘要"

系统响应：
- 识别为文本生成需求
- 调用MCP文本生成服务
- 返回结构化的专业内容
```

### 4. 知识检索问答

```
用户输入示例：
"Cangjie语言中如何定义数组？"

系统响应：
- 搜索RAG知识库
- 返回相关文档片段
- 结合上下文生成准确回答
```

## ⚙️ 配置优化

### 服务模式选择

根据您的需求选择合适的MCP服务模式：

```bash
# 编辑 .env 文件

# 1. 开发测试模式（推荐新用户）
MCP_SERVICE_MODE=simulation

# 2. 混合模式（有部分API密钥）
MCP_SERVICE_MODE=hybrid

# 3. 完整模式（所有服务都已配置）
MCP_SERVICE_MODE=full
```

### 模型配置调优

编辑 `ai_resources/model_config.json`：

```json
{
  "model_name": "llama3:8b",
  "temperature": 0.3,
  "answer_max_len": 800,
  "memory_tokens": 4000
}
```

## 🐛 常见问题快速解决

### Q1: Ollama 连接失败
```bash
# 检查 Ollama 服务状态
curl http://127.0.0.1:11434/api/tags

# 重启 Ollama 服务
ollama serve
```

### Q2: 模型下载失败
```bash
# 使用国内镜像（中国用户）
export OLLAMA_HOST=0.0.0.0:11434
ollama pull llama3:8b
```

### Q3: 工具调用失败
```
检查 .env 配置：
1. MCP_SERVICE_MODE=simulation （确保使用模拟模式）
2. MCP_DEBUG=true （启用详细日志）
```

### Q4: 内存使用过高
```json
// 编辑 model_config.json
{
  "memory_tokens": 2000,  // 减少记忆容量
  "answer_max_len": 500   // 减少回答长度
}
```

## 📚 下一步学习

恭喜！您已经成功启动了 Local AI Assistant。接下来建议：

1. **深入了解功能**: 阅读 [功能介绍文档](features.md)
2. **查看使用示例**: 探索 [使用示例目录](examples/)
3. **自定义配置**: 参考 [配置指南](configuration.md)
4. **参与开发**: 查看 [开发者指南](../developer/development.md)

## 🆘 获取帮助

如果遇到问题：

1. 查看 [常见问题 FAQ](faq.md)
2. 阅读 [故障排除文档](../technical/troubleshooting.md)
3. 查看项目 Issue 或提交新 Issue
4. 加入社区讨论群

## 🎉 欢迎反馈

您的反馈对我们非常重要：

- ⭐ 如果觉得有用，请给项目点个星
- 🐛 发现问题请及时报告
- 💡 有好的想法欢迎分享
- 📝 完善文档一起来贡献

---

**快速开始指南版本**: v1.0  
**适用系统版本**: v2.0+  
**最后更新**: 2025年9月25日

祝您使用愉快！🚀