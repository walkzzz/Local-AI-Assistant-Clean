# 测试文件说明

本目录包含 Local AI Assistant 项目的所有测试文件，用于验证各个 MCP 服务的功能和性能。

## 📁 测试文件结构

```
tests/
├── README.md                          # 本说明文件
├── test_results_summary.md            # 测试结果汇总报告
├── run_integration_tests.py           # 🆕 集成测试运行脚本
├── test_integration_simple.py         # 🆕 简化版集成测试
├── test_system_integration.py         # 🆕 系统集成测试
├── test_mcp_service_manager.py        # 🆕 MCP服务管理器测试
├── test_workflow_routing_fix.py       # 🆕 工作流路由修复测试
├── test_codegen_mcp.py                # 代码生成 MCP 服务测试
├── test_imagegen_mcp.py               # 图像生成 MCP 服务测试
├── test_textgen_mcp.py                # 文本生成 MCP 服务测试
├── test_translate_mcp.py              # 翻译服务 MCP 测试
├── test_voicegen_mcp.py               # 语音合成 MCP 服务测试
├── test_dynamic_model_selection.py    # 🆕 动态模型选择测试
├── test_memory_cleanup.py             # 🆕 内存清理功能测试
├── test_narcissus_fix.py              # 🆕 水仙花数修复测试
├── test_narcissus_math.py             # 🆕 水仙花数数学计算测试
└── test_user_feedback_fix.py          # 🆕 用户反馈修复测试
```

## 🆕 集成测试（新增）

### run_integration_tests.py
- **功能**: 全面的集成测试运行器
- **特点**: 自动环境检测、模块化测试、详细报告
- **优势**: 无外部依赖、适合生产环境
- **使用**:
  ```bash
  # 基本测试
  python tests/run_integration_tests.py
  
  # 详细输出
  python tests/run_integration_tests.py --verbose
  
  # 跳过MCP测试
  python tests/run_integration_tests.py --skip-mcp
  ```

### test_integration_simple.py
- **功能**: 简化版的集成测试套件
- **测试内容**: 核心组件、基本工具、工作流执行
- **使用**:
  ```bash
  python tests/test_integration_simple.py
  ```

## 🧪 测试说明

### 🆕 新增专项测试

#### test_dynamic_model_selection.py
- **功能**: 测试动态模型选择和切换功能
- **测试内容**: 模型配置、动态切换、性能验证
- **特点**: 支持多种模型后端、智能路由

#### test_memory_cleanup.py
- **功能**: 测试内存管理和清理机制
- **测试内容**: 内存泄漏检测、清理策略、资源释放
- **特点**: 自动内存监控、优雅清理

#### test_narcissus_fix.py
- **功能**: 测试水仙花数计算功能修复
- **测试内容**: 算法正确性、边界条件、性能优化
- **特点**: 完整的数学验证、详细日志

#### test_narcissus_math.py
- **功能**: 测试水仙花数数学计算核心逻辑
- **测试内容**: 数学公式验证、算法效率、结果准确性
- **特点**: 纯数学逻辑测试、无外部依赖

#### test_user_feedback_fix.py
- **功能**: 测试基于用户反馈的修复功能
- **测试内容**: 反馈处理、自动修复、质量验证
- **特点**: 用户体验优化、智能响应

### 🔧 系统集成测试

#### test_system_integration.py
- **功能**: 完整的系统集成测试
- **测试内容**: 端到端流程、组件协调、性能评估
- **特点**: 全面系统验证、生产环境模拟

#### test_mcp_service_manager.py
- **功能**: MCP服务管理器测试
- **测试内容**: 服务发现、负载均衡、故障恢复
- **特点**: 分层服务模式、健康检查

#### test_workflow_routing_fix.py
- **功能**: 工作流路由修复测试
- **测试内容**: 路由逻辑、错误处理、性能优化
- **特点**: 智能路由、容错机制

### 🎯 MCP服务测试

### test_codegen_mcp.py
- **功能**: 测试 E2B 和 Unreal MCP 代码生成服务
- **测试内容**: Python、JavaScript、蓝图脚本、C++ 代码生成
- **依赖**: E2B_API_KEY, UNREAL_MCP_TOKEN

### test_imagegen_mcp.py
- **功能**: 测试豆包图像生成 MCP 服务
- **测试内容**: 多风格图像生成、尺寸配置、参数验证
- **依赖**: DOUBAO_API_KEY

### test_textgen_mcp.py
- **功能**: 测试魔塔文本生成 MCP 服务
- **测试内容**: 文案创作、摘要生成、多种文本类型
- **依赖**: MOTA_TEXTGEN_TOKEN

### test_translate_mcp.py
- **功能**: 测试 Qwen3-MT 翻译 MCP 服务
- **测试内容**: 多语言翻译、语言检测、翻译质量
- **依赖**: DASHSCOPE_API_KEY

### test_voicegen_mcp.py
- **功能**: 测试 Edge TTS 语音合成 MCP 服务
- **测试内容**: 多音色语音合成、参数调节、格式输出
- **依赖**: 无需额外 API 密钥

## 🚀 运行测试

### 准备工作
1. 确保已安装所有依赖:
   ```bash
   pip install -r requirements.txt
   ```

2. 配置环境变量:
   ```bash
   cp .env.example .env
   # 编辑 .env 文件，添加相应的 API 密钥
   ```

### 运行单个测试
```bash
# 运行代码生成测试
python tests/test_codegen_mcp.py

# 运行图像生成测试
python tests/test_imagegen_mcp.py

# 运行文本生成测试
python tests/test_textgen_mcp.py

# 运行翻译服务测试
python tests/test_translate_mcp.py

# 运行语音合成测试
python tests/test_voicegen_mcp.py
```

### 运行所有测试
```bash
# 使用 pytest (推荐)
pytest tests/

# 或者使用 Python 模块方式
python -m pytest tests/

# 详细输出模式
pytest tests/ -v
```

## 📊 测试报告

每个测试文件都会生成详细的测试报告，包括：
- 功能验证结果
- 性能指标
- 错误处理测试
- API 调用统计

## 🔧 测试配置

### 环境变量依赖
确保以下环境变量已正确配置：

```env
# 代码生成服务
E2B_API_KEY=your_e2b_api_key
UNREAL_MCP_TOKEN=your_unreal_token

# 图像生成服务
DOUBAO_API_KEY=your_doubao_key

# 文本生成服务
MOTA_TEXTGEN_TOKEN=Bearer your_textgen_token

# 翻译服务
DASHSCOPE_API_KEY=your_dashscope_key

# 语音合成服务 (使用 Edge TTS，无需额外配置)
```

### 测试数据
测试文件中包含了预定义的测试用例和数据，涵盖：
- 正常功能测试
- 边界条件测试
- 错误处理测试
- 性能压力测试

## 🐛 故障排除

### 常见问题

1. **API 密钥错误**
   ```
   错误: Authentication failed
   解决: 检查 .env 文件中的 API 密钥是否正确
   ```

2. **网络连接问题**
   ```
   错误: Connection timeout
   解决: 检查网络连接和服务可用性
   ```

3. **依赖包缺失**
   ```
   错误: ModuleNotFoundError
   解决: 运行 pip install -r requirements.txt
   ```

### 调试模式
在测试文件中设置调试模式以获得更详细的输出：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 测试覆盖率

当前测试覆盖的功能范围：
- ✅ MCP 服务集成
- ✅ 参数验证
- ✅ 错误处理
- ✅ 响应解析
- ✅ 性能测试
- 🔄 集成测试 (计划中)
- 🔄 端到端测试 (计划中)

## 🤝 贡献测试

### 添加新测试
1. 创建新的测试文件: `test_功能名_mcp.py`
2. 遵循现有测试文件的结构
3. 包含完整的功能验证
4. 添加适当的错误处理测试
5. 更新本 README 文件

### 测试规范
- 使用清晰的测试函数命名
- 添加详细的注释说明
- 验证所有输入输出格式
- 包含边界条件测试
- 记录测试执行时间

## 📞 支持

如果遇到测试相关问题，请：
1. 查看测试输出的错误信息
2. 检查环境配置是否正确
3. 参考相关的技术文档
4. 提交 Issue 报告问题

---

**测试是保证项目质量的重要环节** 🧪✨