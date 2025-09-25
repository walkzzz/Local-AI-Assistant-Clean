# Local AI Assistant

一个基于 LangChain 和 LangGraph 构建的本地化智能 AI 助手，集成了魔塔社区多种 MCP (Model Context Protocol) 服务，支持动态模型选择、RAG 文档检索、多模态AI交互等先进功能。

## 🌟 核心亮点

- **🤖 智能模型路由**: 根据查询类型自动选择最适合的大语言模型 (llama3/qwen3/deepseek-r1)
- **🎯 多模态AI服务**: 文本生成、翻译、图像生成、代码生成、语音合成、文档检索
- **🔧 魔塔MCP生态**: 集成6大魔塔社区MCP服务，提供专业AI能力
- **📚 智能文档检索**: 基于 RagDocs MCP 的多格式文档语义检索
- **🏠 本地化部署**: 支持完全本地化的 AI 服务，数据隐私有保障
- **⚙️ 灵活配置**: 通过配置文件轻松管理工具、模型和服务
- **🧠 记忆管理**: 智能对话记忆和上下文管理
- **🚀 性能优化**: 模型缓存、智能路由、异步处理

## 📁 项目结构

```
Local-AI-Assistant/
├── ai_resources/                  # AI 资源文件
│   ├── rag_docs/                 # RAG 文档库
│   ├── tool_config/              # 工具配置
│   │   ├── mcp_config.json      # MCP 服务配置
│   │   └── tool_list.json       # 工具列表
│   └── model_config.json        # 模型配置
├── core/                         # 核心模块
│   ├── __init__.py
│   ├── resource_manager.py      # 资源管理器
│   ├── tool_definition.py       # 工具定义
│   ├── workflow_builder.py      # 工作流构建器
│   ├── memory_manager.py        # 记忆管理器
│   └── log_manager.py           # 日志管理器
├── docs/                         # 文档目录
│   ├── update_reports/          # 更新报告
│   └── technical/               # 技术文档
├── tests/                        # 测试文件
│   ├── test_codegen_mcp.py     # 代码生成测试
│   ├── test_imagegen_mcp.py    # 图像生成测试
│   ├── test_textgen_mcp.py     # 文本生成测试
│   ├── test_translate_mcp.py   # 翻译服务测试
│   └── test_voicegen_mcp.py    # 语音合成测试
├── scripts/                      # 命令行工具脚本
│   ├── init_project.py          # 项目初始化脚本
│   ├── run_tests.py             # 测试运行脚本
│   ├── config_manager.py        # 配置管理脚本
│   ├── service_manager.py       # 服务管理脚本
│   ├── log_analyzer.py          # 日志分析脚本
│   ├── backup_project.py        # 项目备份脚本
│   └── performance_monitor.py   # 性能监控脚本
├── .env                         # 环境变量（敏感信息）
├── .gitignore                   # Git 忽略文件
├── requirements.txt             # Python 依赖
├── main.py                      # 主程序入口
└── README.md                    # 项目说明
```

## 🚀 快速开始

### 使用脚本工具自动化设置

项目提供了完整的命令行工具集，让您能够轻松地管理和维护项目。

```bash
# 1. 项目初始化检查
python scripts/init_project.py

# 2. 启动所有服务
python scripts/service_manager.py start

# 3. 运行测试验证
python scripts/run_tests.py

# 4. 检查系统状态
python scripts/performance_monitor.py status
```

更多脚本使用说明请查看 [scripts/README.md](scripts/README.md)。

### 手动安装指南

如果您希望手动配置项目：

## 🛠️ 安装和配置

### 1. 环境要求

**基础环境**
- Python 3.9+ (推荐 3.11+)
- Node.js 18+ (用于 MCP 服务)
- Git (代码管理)

**AI模型服务**
- **Ollama** (本地LLM服务) - 支持 llama3:8b、qwen3:8b、deepseek-r1:8b
- **Milvus** (向量数据库，RAG功能) - 可选，用于文档检索

**MCP服务依赖**
- **@mcpservers/ragdocs** (文档检索)
- **@e2b/mcp-server** (代码执行) 
- **@modelcontextprotocol/sdk** (协议支持)
- **edge-tts-universal** (语音合成)

**推荐配置**
- RAM: 16GB+ (运行多个大模型)
- GPU: 8GB+ VRAM (模型加速，可选)
- 存储: 50GB+ 可用空间 (模型文件)

### 2. 安装依赖

```bash
# 克隆项目
git clone <repository-url>
cd Local-AI-Assistant

# 创建虚拟环境 (推荐)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate     # Windows

# 安装 Python 依赖
pip install -r requirements.txt

# 安装核心 MCP 服务
npm install -g @mcpservers/ragdocs          # 文档检索
npm install -g @e2b/mcp-server              # 代码执行
npm install -g @modelcontextprotocol/sdk    # 协议支持
npm install -g edge-tts-universal           # 语音合成

# 安装本地模型 (Ollama)
# 访问 https://ollama.ai 下载并安装
# 然后拉取推荐模型:
ollama pull llama3:8b      # 通用对话模型
ollama pull qwen3:8b       # 数学编程模型  
ollama pull deepseek-r1:8b # 推理分析模型
ollama pull nomic-embed-text:latest  # 嵌入模型
```

### 3. 环境配置

复制并配置环境变量文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，添加必要的 API 密钥：

```env
# 🔥 魔塔MCP服务密钥 (核心功能)
MOTA_TEXTGEN_TOKEN=your_textgen_token      # 文本生成服务
MOTA_TRANSLATE_TOKEN=your_translate_token  # 翻译服务
MOTA_IMAGEGEN_TOKEN=your_imagegen_token    # 图像生成服务 
MOTA_CODEGEN_TOKEN=your_codegen_token      # 代码生成服务
MOTA_VOICEGEN_TOKEN=your_voicegen_token    # 语音合成服务
MOTA_RAGDOCS_TOKEN=your_ragdocs_token      # 文档检索服务

# 🔧 E2B 代码沙箱 (高级代码执行)
E2B_API_KEY=your_e2b_api_key

# 🎮 Unreal MCP (本地开源插件)
# 使用 kvick-gaming/unreal-mcp 本地插件
# 插件启动后会在 Unreal Engine Output Log 中生成一次性 Token
# 格式: UE-MCP-Server-Token: a9b3c2d4e5f6...
# 将完整 Token 字符串复制到此处，无需向 Epic Games 申请任何密钥
UNREAL_MCP_TOKEN=UE-MCP-Server-Token:your_generated_token_here

# 🌐 DashScope API (Qwen3-MT 高质量翻译)
DASHSCOPE_API_KEY=your_dashscope_key

# 🎨 Doubao API (豆包图像生成)
DOUBAO_API_KEY=your_doubao_key

# 🤖 本地模型服务 (可选配置)
OLLAMA_BASE_URL=http://127.0.0.1:11434
MILVUS_URL=http://127.0.0.1:19530
EMBEDDING_PROVIDER=ollama
```

### 4. 启动服务

```bash
# 启动 Ollama (如果使用本地 LLM)
ollama serve

# 启动 Milvus (如果使用 RagDocs)
docker run -p 6333:19530 milvus/milvus

# 运行 AI 助手
python main.py
```

## 🔧 核心功能

### 🧠 1. 智能模型路由 (NEW)
**根据查询特点自动选择最适合的模型**
- **数学计算** → `qwen3:8b` (精确计算、代码生成)
- **复杂推理** → `deepseek-r1:8b` (逻辑分析、策略规划)  
- **通用对话** → `llama3:8b` (知识问答、日常交流)
- **智能分类**: 关键词、正则表达式、查询类型多维度匹配
- **性能监控**: 路由决策日志、模型使用统计
- **配置灵活**: 可调节置信度阈值和路由规则

### 💬 2. 智能对话系统
- **多轮对话**: 支持上下文连续对话
- **记忆管理**: 智能对话历史记录
- **动态路由**: 根据问题复杂度选择最佳模型
- **工具协同**: 智能选择并调用专业工具

### 📚 3. 文档检索 (RagDocs MCP)
**基于魔塔RagDocs的智能文档问答**
- **格式支持**: PDF、Word、Markdown、Text、HTML、JSON、CSV、XML
- **语义检索**: Ollama嵌入模型 + Milvus向量数据库
- **智能问答**: 上下文相关的文档问答
- **触发词**: "MCP文档检索"、"RAG文档"、"智能检索"
- **参数配置**: 文档类型、结果数量、相似度阈值自动识别

### 🖼️ 4. 图像生成 (豆包 MCP)
**基于字节跳动豆包大模型的智能图像生成**
- **多种风格**: 写实、卡通、艺术风格
- **灵活尺寸**: 512x512 到 1280x720 多种预设
- **智能解析**: 自动识别风格、尺寸等参数
- **触发词**: "MCP画图"、"MCP生成图片"、"豆包生图"
- **输出管理**: 图片自动保存到 `./generated_images/` 目录

### 🎵 5. 语音合成 (Edge TTS MCP)
**基于Microsoft Edge TTS的多语言语音合成**
- **多语言支持**: 中文、英文、日文、韩文等
- **丰富音色**: 温柔女声、沉稳男声、青年男声等
- **参数调节**: 语速、音调、音量精细控制
- **触发词**: "MCP合成语音"、"MCP语音"、"语音合成"
- **输出格式**: MP3、WAV、WebM 多种格式

### 💻 6. 代码生成 (E2B & Unreal MCP)
**双引擎代码生成与执行**
- **E2B沙箱**: Python、JavaScript 安全执行环境
  - **Python**: pandas、numpy、matplotlib 数据科学
  - **JavaScript**: Node.js、Express、React、Vue
- **Unreal引擎**: 蓝图脚本、C++代码生成
  - **蓝图脚本**: 可视化游戏逻辑
  - **C++代码**: 性能优化、引擎扩展
- **触发词**: "MCP写代码"、"E2B代码"、"Unreal蓝图"

### 🌐 7. 多语言翻译 (Qwen3-MT)
**基于魔塔社区Qwen3-MT的高质量翻译**
- **语言覆盖**: 支持92种语言互译
- **智能检测**: 自动识别源语言
- **风格保持**: 保持原文语气和风格
- **触发词**: "MCP翻译"、"MCP中英文"、"多语言翻译"
- **高质量**: 专业级翻译效果

### ✍️ 8. 文本生成 (魔塔 MCP)
**多任务类型的智能文本创作**
- **任务类型**: 通用、摘要、创意、技术、营销
- **参数智能**: 长度、温度、风格自动调节
- **场景广泛**: 内容创作、文案写作、摘要生成
- **触发词**: "MCP生成"、"MCP写文案"、"内容创作"

## 📝 使用示例

### 🧠 智能模型路由演示
```
用户: "计算 123 * 456 + 789"  
系统: [自动路由] 数学计算 → 选择 qwen3:8b
助手: 使用 qwen3 模型进行精确计算...

用户: "分析这个商业问题的解决策略"
系统: [自动路由] 复杂推理 → 选择 deepseek-r1:8b  
助手: 使用 deepseek-r1 进行深度逻辑分析...

用户: "什么是人工智能？"
系统: [自动路由] 通用问答 → 选择 llama3:8b
助手: 使用 llama3 进行知识解答...
```

### 📚 文档检索
```
用户: "MCP文档检索：人工智能发展趋势"
助手: 🔍 使用RagDocs检索相关文档...
      📊 找到3份相关文档，相似度>0.8
      💡 基于检索结果生成综合回答...
```

### 💻 代码生成
```
用户: "MCP写代码：Python 读取 Excel 文件并统计数据"
助手: 🔧 使用E2B沙箱生成Python代码...
      ✅ 代码已在安全环境中验证
      📁 支持pandas、openpyxl等库
```

### 🖼️ 图像生成
```
用户: "MCP画图：一只戴围巾的柯基在雪地奔跑，风格卡通，尺寸1024x768"
助手: 🎨 使用豆包模型生成图像...
      📐 尺寸: 1024x768 (landscape)
      🎭 风格: 卡通风格
      💾 已保存到 ./generated_images/
```

### 🎵 语音合成
```
用户: "MCP合成语音：欢迎使用 Local AI Assistant，音色温柔女声"
助手: 🔊 使用Edge TTS合成语音...
      🎤 音色: zh-CN-XiaoxiaoNeural (温柔女声)
      📊 参数: 标准语速、音调、音量
      🎵 格式: MP3 高质量输出
```

### 🌐 翻译服务
```
用户: "MCP翻译：你好，世界 → 英文"
助手: 🌐 使用Qwen3-MT翻译...
      🔍 检测源语言: 中文 (zh)
      🎯 目标语言: 英文 (en)  
      ✨ 翻译结果: "Hello, World!"
```

### ✍️ 文本生成
```
用户: "MCP生成：写一篇关于AI发展的200字技术文章"
助手: ✍️ 使用魔塔文本生成...
      📝 任务类型: 技术写作
      📏 长度控制: 200字
      🎯 专业性: 技术导向
```

## 🧪 测试

项目包含完整的测试套件，用于验证各个 MCP 服务的功能。

### 运行测试

```bash
# 运行所有测试
pytest tests/

# 运行单个测试
python tests/test_codegen_mcp.py

# 详细输出模式
pytest tests/ -v
```

### 测试覆盖
- ✅ MCP 服务集成测试
- ✅ 参数验证测试
- ✅ 错误处理测试
- ✅ 响应解析测试
- ✅ 性能测试

详细的测试说明请查看 [tests/README.md](tests/README.md)。

## 📜 命令行工具

项目提供了丰富的命令行工具，用于自动化管理和维护：

### 🚀 主要工具

| 工具 | 功能 | 使用示例 |
|------|------|----------|
| [init_project.py](scripts/init_project.py) | 项目初始化检查 | `python scripts/init_project.py` |
| [service_manager.py](scripts/service_manager.py) | 服务管理 | `python scripts/service_manager.py start` |
| [run_tests.py](scripts/run_tests.py) | 测试运行 | `python scripts/run_tests.py --coverage` |
| [config_manager.py](scripts/config_manager.py) | 配置管理 | `python scripts/config_manager.py validate` |
| [log_analyzer.py](scripts/log_analyzer.py) | 日志分析 | `python scripts/log_analyzer.py --days 3` |
| [backup_project.py](scripts/backup_project.py) | 项目备份 | `python scripts/backup_project.py create` |
| [performance_monitor.py](scripts/performance_monitor.py) | 性能监控 | `python scripts/performance_monitor.py monitor` |

### 🔧 快速命令

```bash
# 项目健康检查
python scripts/init_project.py
python scripts/service_manager.py status
python scripts/performance_monitor.py status

# 日常维护
python scripts/log_analyzer.py --days 1
python scripts/run_tests.py
python scripts/backup_project.py create --type config

# 问题排查
python scripts/service_manager.py restart
python scripts/config_manager.py validate
python scripts/performance_monitor.py report
```

完整的工具说明请查看 [scripts/README.md](scripts/README.md)。

## ⚙️ 配置说明

### 🧠 智能模型路由配置 (NEW)
`ai_resources/model_router_config.json` 配置动态模型选择：

```json
{
  "model_routing": {
    "enabled": true,
    "default_model": "llama3:8b",
    "routing_strategy": "smart",
    "models": {
      "qwen3:8b": {
        "strengths": ["数学计算", "代码生成"],
        "temperature": 0.2,
        "suitable_for": ["编程任务", "数据分析"]
      },
      "deepseek-r1:8b": {
        "strengths": ["复杂推理", "逻辑分析"],
        "temperature": 0.1,
        "suitable_for": ["策略规划", "决策分析"]
      },
      "llama3:8b": {
        "strengths": ["通用对话", "知识问答"],
        "temperature": 0.3,
        "suitable_for": ["日常对话", "文本理解"]
      }
    },
    "routing_rules": [
      {
        "name": "数学计算路由",
        "target_model": "qwen3:8b",
        "confidence_threshold": 0.3,
        "keywords": ["计算", "数学", "编程"]
      }
    ]
  }
}
```

### 🛠️ 工具配置
所有工具的配置都存储在 `ai_resources/tool_config/` 目录中：

- `tool_list.json`: 定义8个可用工具的列表和触发关键词
- `mcp_config.json`: 配置6大魔塔MCP服务的详细参数
- `model_router_config.json`: 智能模型路由规则配置

### 📊 模型配置
`ai_resources/model_config.json` 配置本地 LLM 模型参数：

```json
{
  "model_name": "llama3:8b",
  "temperature": 0.2,
  "chunk_size": 500,
  "chunk_overlap": 50,
  "rag_top_k": 3,
  "answer_max_len": 300,
  "max_memory_tokens": 6000,
  "max_context_length": 12288
}
```

### 🔧 MCP服务配置
每个MCP服务都有独立的配置段，包含：

- **端点配置**: API地址、请求方法、认证方式
- **参数验证**: 输入范围、格式要求
- **默认值**: 智能参数设置
- **能力定义**: 支持的功能和格式

## 🔒 安全特性

- 敏感信息通过 `.env` 文件管理，不提交到代码库
- 代码执行在安全沙箱环境中进行
- 支持本地化部署，数据不离开本地环境
- 完整的日志记录和错误处理

## 📊 性能优化

- 智能缓存机制减少重复请求
- 异步处理提高响应速度
- 内存管理优化长时间运行
- 模块化设计便于扩展和维护

## 🤝 贡献指南

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 📞 支持和反馈

如有问题或建议，请：
1. 提交 [Issue](../../issues)
2. 查看 [技术文档](docs/technical/)
3. 参考 [更新日志](docs/update_reports/)

## 🗺️ 开发路线图

### 🎯 近期目标 (v2.1.0)
- [ ] **模型路由优化**: 自适应学习用户偏好
- [ ] **MCP服务扩展**: 集成更多魔塔社区服务
- [ ] **图形化界面**: Web UI 配置管理面板
- [ ] **性能监控**: 实时模型使用统计和性能分析
- [ ] **插件系统**: 支持自定义MCP服务插件

### 🚀 中期规划 (v3.0.0)
- [ ] **多用户支持**: 用户隔离和权限管理
- [ ] **REST API**: 完整的HTTP API接口
- [ ] **分布式部署**: 微服务架构和负载均衡
- [ ] **云端同步**: 配置和记忆云端备份
- [ ] **移动端支持**: iOS/Android 客户端

### 🌟 长期愿景 (v4.0.0)
- [ ] **AI Marketplace**: MCP服务市场和生态
- [ ] **智能Agent**: 自主任务规划和执行
- [ ] **多模态融合**: 视觉、语音、文本统一交互
- [ ] **企业级功能**: SSO、审计、合规支持
- [ ] **开放平台**: 第三方开发者SDK

---

**Local AI Assistant** - 让 AI 服务触手可及 🚀