# MCP 服务配置示例

## 🔧 环境变量配置

创建 `.env` 文件（基于 `.env.example`）：

```env
# ====== MCP 服务 API 密钥 ======

# E2B 代码执行沙箱 (可选，用于代码生成和执行)
E2B_API_KEY=your_e2b_api_key_here
# 注册地址: https://e2b.dev/

# 字节跳动豆包大模型 (可选，用于图像生成)  
DOUBAO_API_KEY=your_doubao_api_key_here
# 注册地址: https://console.volcengine.com/ark

# 阿里云DashScope (可选，用于Qwen翻译)
DASHSCOPE_API_KEY=your_dashscope_api_key_here  
# 注册地址: https://dashscope.console.aliyun.com/

# Unreal Engine MCP 插件 Token (可选，用于UE开发)
UNREAL_MCP_TOKEN=UE-MCP-Server-Token:your_plugin_generated_token
# 获取方式: 安装UE插件后从Output Log复制

# ====== 本地服务配置 ======

# Ollama 本地大模型服务 (必需)
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.1:8b

# Milvus 向量数据库 (可选，用于文档检索)
MILVUS_URL=http://127.0.0.1:19530
MILVUS_TOKEN=

# ====== 日志和调试 ======
LOG_LEVEL=INFO
DEBUG_MODE=false
```

## 🛠️ 服务启动脚本

### Windows 启动脚本 (start_services.bat)
```batch
@echo off
echo 启动 Local AI Assistant 服务...

echo 1. 检查 Ollama 服务...
curl -s http://127.0.0.1:11434/api/tags > nul
if %errorlevel% neq 0 (
    echo ❌ Ollama 服务未启动，请先启动 Ollama
    pause
    exit /b 1
)
echo ✅ Ollama 服务正常

echo 2. 启动 Milvus 服务 (可选)...
docker ps | findstr milvus > nul
if %errorlevel% neq 0 (
    echo 启动 Milvus Docker 容器...
    docker run -d -p 6333:19530 --name milvus milvus/milvus
)

echo 3. 检查 Node.js MCP 包...
npm list -g @mcpservers/ragdocs > nul
if %errorlevel% neq 0 (
    echo ❌ MCP 包未安装，请运行: npm install -g @mcpservers/ragdocs
    pause
    exit /b 1
)

echo 4. 启动 AI Assistant...
python main.py

pause
```

### Linux/Mac 启动脚本 (start_services.sh)
```bash
#!/bin/bash

echo "启动 Local AI Assistant 服务..."

# 检查 Ollama 服务
echo "1. 检查 Ollama 服务..."
if ! curl -s http://127.0.0.1:11434/api/tags > /dev/null; then
    echo "❌ Ollama 服务未启动，请先启动 Ollama"
    exit 1
fi
echo "✅ Ollama 服务正常"

# 启动 Milvus 服务
echo "2. 启动 Milvus 服务 (可选)..."
if ! docker ps | grep -q milvus; then
    echo "启动 Milvus Docker 容器..."
    docker run -d -p 6333:19530 --name milvus milvus/milvus
fi

# 检查 MCP 包
echo "3. 检查 Node.js MCP 包..."
if ! npm list -g @mcpservers/ragdocs > /dev/null 2>&1; then
    echo "❌ MCP 包未安装，请运行: npm install -g @mcpservers/ragdocs"
    exit 1
fi

# 启动 AI Assistant
echo "4. 启动 AI Assistant..."
python main.py
```

## 📝 MCP 服务功能映射

| 功能 | 触发关键词 | 所需配置 | 说明 |
|------|------------|----------|------|
| 文本生成 | MCP生成、MCP写文案 | MOTA_TEXTGEN_TOKEN | 基础文本创作 |
| 多语言翻译 | MCP翻译、翻译 | DASHSCOPE_API_KEY | 92种语言互译 |  
| 图像生成 | MCP画图、豆包生图 | DOUBAO_API_KEY | AI文生图 |
| 代码生成 | MCP写代码、MCP代码 | E2B_API_KEY | 代码沙箱执行 |
| 语音合成 | MCP合成语音、MCP语音 | 无需配置 | Edge TTS |
| 文档检索 | 产品手册、技术文档 | Qdrant服务 | RAG检索 |
| UE开发 | Unreal蓝图、C++代码 | UNREAL_MCP_TOKEN | 游戏开发 |

## 🔍 服务状态检查

### API 密钥验证脚本 (check_keys.py)
```python
import os
from dotenv import load_dotenv
import requests

def check_api_keys():
    """检查所有 API 密钥配置状态"""
    load_dotenv()
    
    keys_config = {
        'E2B_API_KEY': {
            'name': 'E2B 代码沙箱',
            'url': 'https://api.e2b.dev/health',
            'required': False
        },
        'DOUBAO_API_KEY': {
            'name': '豆包图像生成', 
            'url': None,  # 需要特殊验证
            'required': False
        },
        'DASHSCOPE_API_KEY': {
            'name': '阿里云翻译',
            'url': 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation',
            'required': False
        },
        'UNREAL_MCP_TOKEN': {
            'name': 'Unreal Engine插件',
            'url': None,  # 本地插件
            'required': False
        }
    }
    
    print("🔍 API 密钥配置检查:")
    print("-" * 50)
    
    for key_name, config in keys_config.items():
        key_value = os.getenv(key_name)
        
        if not key_value:
            status = "❌ 未配置" if config['required'] else "⚠️  未配置 (可选)"
        elif key_value.startswith('your_') or len(key_value) < 10:
            status = "⚠️  似乎是默认值"
        else:
            status = "✅ 已配置"
            
        print(f"{config['name']:<15} | {status}")
    
    print("-" * 50)
    print("💡 提示: 未配置的可选服务不会影响基础功能使用")

if __name__ == "__main__":
    check_api_keys()
```

## 🐳 Docker 快速部署

### Dockerfile
```dockerfile
FROM python:3.11-slim

# 安装 Node.js
RUN apt-get update && apt-get install -y nodejs npm curl

# 设置工作目录
WORKDIR /app

# 复制项目文件
COPY requirements.txt .
COPY . .

# 安装 Python 依赖
RUN pip install -r requirements.txt

# 安装 MCP 包
RUN npm install -g @mcpservers/ragdocs @e2b/mcp-server @modelcontextprotocol/sdk edge-tts-universal

# 安装 uv 工具
RUN pip install uv

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["python", "main.py"]
```

### docker-compose.yml
```yaml
version: '3.8'

services:
  ai-assistant:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OLLAMA_BASE_URL=http://ollama:11434
      - MILVUS_URL=http://milvus:19530
    env_file:
      - .env
    depends_on:
      - ollama
      - milvus
    volumes:
      - ./ai_resources:/app/ai_resources
      - ./conversation_memory.json:/app/conversation_memory.json

  ollama:
    image: ollama/ollama
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama

  milvus:
    image: milvus/milvus
    ports:
      - "6333:19530"
    volumes:
      - qdrant_data:/milvus/storage

volumes:
  ollama_data:
  qdrant_data:
```

---

> 🔑 **安全提示**: 
> - 不要将真实 API 密钥提交到版本控制系统
> - 使用 `.env` 文件存储敏感信息
> - 定期轮换 API 密钥

> 🚀 **性能优化**:
> - Ollama 建议使用 GPU 加速
> - Milvus 可配置持久化存储
> - 根据使用需求调整服务资源分配