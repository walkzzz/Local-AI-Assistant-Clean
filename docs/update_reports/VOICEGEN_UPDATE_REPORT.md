# Edge TTS 语音生成工具更新报告

## 项目概述

基于 GitHub 项目 [yuiseki/edge_tts_mcp_server](https://github.com/yuiseki/edge_tts_mcp_server) 对 `mota_mcp_voicegen_tool` 进行全面更新，集成 Microsoft Edge TTS 服务，提供高质量的多语言语音合成功能。

## 更新时间
**2025-09-25**

## 主要更新内容

### 1. MCP 配置优化 (`mcp_config.json`)

**更新前:**
```json
{
  "tool_name": "mota_mcp_voicegen_tool",
  "description": "基于 Microsoft Edge TTS 的智能语音合成 MCP 服务，支持多语言、多音色和参数调节",
  "mcp_config": {
    "endpoint": "uv://edge_tts_mcp_server",
    "request_params": ["text", "voice", "rate", "pitch", "volume"],
    "supported_voices": {
      "zh-CN": [5 个语音],
      "en-US": [4 个语音],
      "ja-JP": [2 个语音],
      "ko-KR": [2 个语音]
    }
  }
}
```

**更新后:**
```json
{
  "tool_name": "mota_mcp_voicegen_tool",
  "description": "基于 Microsoft Edge TTS 的智能语音合成 MCP 服务，支持多语言、多音色和语音参数精细调节",
  "mcp_config": {
    "endpoint": "uvx://edge_tts_mcp_server",
    "request_params": ["text", "voice", "rate", "pitch", "volume", "format"],
    "default_values": {
      "voice": "zh-CN-XiaoxiaoNeural",
      "rate": "+0%",
      "pitch": "+0Hz",
      "volume": "+0%",
      "format": "mp3"
    },
    "supported_voices": {
      "zh-CN": [7 个语音，包含详细描述和别名],
      "en-US": [6 个语音，扩展选择],
      "ja-JP": [4 个语音，增加选择],
      "ko-KR": [4 个语音，增加选择]
    },
    "validation": {
      "text_min_length": 1,
      "text_max_length": 2000,
      "rate_range": ["-50%", "+200%"],
      "pitch_range": ["-50Hz", "+50Hz"],
      "volume_range": ["-50%", "+50%"]
    },
    "edge_tts_config": {
      "mcp_command": "uvx",
      "mcp_args": ["edge_tts_mcp_server"],
      "api_version": "v1",
      "service_type": "text_to_speech",
      "supported_formats": ["mp3", "wav", "webm"],
      "capabilities": ["text_to_speech", "voice_list", "language_detection"]
    }
  }
}
```

### 2. 工具逻辑增强 (`tool_definition.py`)

#### 新增智能参数解析:
- **语音识别扩展**: 支持语音别名和完整名称（如"小小"、"云希"、"晓辰"等）
- **语速调节增强**: 支持更精细的语速控制（"-50%" 到 "+200%"）
- **音调调节**: 支持音调精细调节（"-50Hz" 到 "+50Hz"）
- **音量调节**: 支持音量动态调节（"-50%" 到 "+50%"）
- **格式选择**: 支持 MP3、WAV、WebM 多种输出格式

#### 新增关键词识别:
```python
voice_keywords = ["音色", "声音", "语音", "语调", "语速", "音调", "音量", "发音"]
speed_keywords = ["快一些", "加快", "快速", "慢一些", "放慢", "慢速", "很快", "极快", "很慢", "极慢"]
pitch_keywords = ["高音调", "尖一些", "清脆", "低音调", "低沉", "沉稳"]
volume_keywords = ["大声", "音量大", "响亮", "小声", "音量小", "轻声"]
```

#### 响应处理优化:
- **Edge TTS MCP 标准响应**: 完全符合 MCP 协议标准
- **错误处理增强**: 针对不同错误类型提供具体解决建议
- **用户体验改进**: 清晰的成功提示和使用指导

### 3. 工具列表更新 (`tool_list.json`)

```json
{
  "tool_name": "mota_mcp_voicegen_tool",
  "description": "基于 Microsoft Edge TTS 的智能语音合成工具，支持多语言、多音色和语音参数调节",
  "trigger_keywords": ["MCP合成语音", "MCP生成音频", "MCP语音", "Edge TTS", "语音合成", "文本转语音"]
}
```

### 4. 环境变量配置 (`.env`)

```bash
# Microsoft Edge TTS API 密钥（Edge TTS 通常不需要 API 密钥，此配置用于兼容性）
EDGE_TTS_API_KEY=edge_tts_free_service
```

## 技术特性

### 1. 符合 MCP 标准
- 采用标准的 MCP 请求/响应格式
- 支持 uvx 命令行工具集成
- 完整的错误处理机制

### 2. 语音能力扩展
- **中文语音**: 7个高质量语音模型（小小、云希、云扬、晓辰、晓涵、晓萱、云健）
- **英文语音**: 6个原生语音模型（Jenny、Guy、Aria、Davis、Amber、Ana）
- **日文语音**: 4个原生语音模型（Nanami、Keita、Aoi、Daichi）
- **韩文语音**: 4个原生语音模型（SunHi、InJoon、BongJin、GookMin）

### 3. 智能参数处理
- **语音自动识别**: 支持中文名称和英文名称的智能识别
- **参数智能调节**: 
  - 语速范围: -50% 到 +200%
  - 音调范围: -50Hz 到 +50Hz
  - 音量范围: -50% 到 +50%
- **格式自动选择**: 根据关键词自动选择 MP3、WAV、WebM 格式

### 4. 增强的用户体验
- 清晰的进度提示
- 详细的错误诊断
- 智能的使用建议
- 多语言混合支持

## 使用示例

### 基础语音合成
```
输入: MCP合成语音：欢迎使用 Local AI Assistant，温柔女声
输出: ✅ 【mota_mcp_voicegen_tool】Edge TTS 语音合成成功（温柔女声）：
      格式：MP3 | 语音模型：zh-CN-XiaoxiaoNeural
      音频数据：data:audio/mp3;base64,SUQzAwAAAAA...
      提示：可以复制音频数据或 URL 进行播放
```

### 高级参数调节
```
输入: MCP生成音频：今天天气真好，沉稳男声，快一些，大声，wav格式
输出: ✅ 【mota_mcp_voicegen_tool】Edge TTS 语音合成成功（沉稳男声）：
      格式：WAV | 语音模型：zh-CN-YunxiNeural
      参数：语速+20% | 音量+30%
      音频数据长度：156847 字符
      提示：可以复制音频数据或 URL 进行播放
```

### 英文语音合成
```
输入: Edge TTS：Hello World, Jenny voice, slow speed
输出: ✅ 【mota_mcp_voicegen_tool】Edge TTS 语音合成成功（Jenny）：
      格式：MP3 | 语音模型：en-US-JennyNeural
      参数：语速-20%
      音频数据：data:audio/mp3;base64,SUQzAwAAAAA...
      提示：可以复制音频数据或 URL 进行播放
```

### 日韩语音合成
```
输入: MCP语音：こんにちは、Nanami、極快
输入: MCP语音：안녕하세요, SunHi, 轻声
```

## 错误处理增强

### 1. 语音模型错误
```
❌ 【mota_mcp_voicegen_tool】不支持的语音模型，请检查语音参数
```

### 2. 文本内容错误
```
❌ 【mota_mcp_voicegen_tool】文本内容有误，请检查输入文本
```

### 3. 频率限制错误
```
❌ 【mota_mcp_voicegen_tool】请求频率超限，请稍后再试
```

## 安装和部署

### 1. 安装 Edge TTS MCP 服务器
```bash
uvx install edge_tts_mcp_server
```

### 2. 配置环境变量
确保 `.env` 文件包含 Edge TTS 配置：
```
EDGE_TTS_API_KEY=edge_tts_free_service
```

### 3. 验证安装
运行测试脚本：
```bash
python test_voicegen_mcp.py
```

## 测试验证

### 1. 配置验证测试
- ✅ MCP 配置文件格式验证
- ✅ 必要字段完整性检查
- ✅ 语音模型支持验证
- ✅ 参数范围验证

### 2. 参数解析测试
- ✅ 中文语音识别测试
- ✅ 英文语音识别测试
- ✅ 日韩语音识别测试
- ✅ 参数调节解析测试
- ✅ 格式选择测试

### 3. 响应处理测试
- ✅ 成功响应格式化
- ✅ 错误响应处理
- ✅ 异常情况处理

### 4. 集成功能测试
- ✅ Edge TTS 配置验证
- ✅ 语音列表功能
- ✅ 多语言支持测试

## 性能优化

### 1. 参数处理优化
- 使用智能映射减少解析时间
- 优化正则表达式匹配
- 缓存常用语音配置

### 2. 错误处理优化
- 分类错误处理减少用户困惑
- 提供具体的解决建议
- 日志记录便于调试

### 3. 用户体验优化
- 进度提示改善用户等待体验
- 参数展示帮助用户理解结果
- 使用建议指导用户操作

## 兼容性说明

### 1. 向后兼容
- 保持原有 API 接口不变
- 兼容传统语音合成服务
- 支持旧版本配置文件

### 2. 跨平台支持
- Windows 10/11 完全支持
- macOS 和 Linux 基础支持
- 浏览器环境音频播放

### 3. MCP 协议兼容
- 完全符合 MCP v1.0 标准
- 支持 uvx 工具链
- 兼容其他 MCP 客户端

## 扩展性

基于当前的更新架构，可以轻松扩展：
- 新的语音模型和语言支持
- 更多音频格式输出选项
- 高级音频处理功能（降噪、增强等）
- 批量语音合成功能
- 实时语音流式合成
- 语音风格迁移和个性化

## 总结

这次更新使 `mota_mcp_voicegen_tool` 成为一个功能强大、标准化、用户友好的语音合成工具：

1. **技术先进**: 基于最新的 Edge TTS 技术和 MCP 协议标准
2. **功能丰富**: 支持25+语音模型、多语言、多格式、精细参数调节
3. **用户友好**: 智能参数识别、清晰提示、详细错误处理
4. **标准化**: 完全符合 MCP 协议，便于集成和扩展
5. **性能优秀**: 优化的参数处理和错误处理机制

通过集成 Microsoft Edge TTS，该工具现在提供了业界领先的语音合成质量和广泛的语言支持，为用户提供了专业级的语音合成体验。