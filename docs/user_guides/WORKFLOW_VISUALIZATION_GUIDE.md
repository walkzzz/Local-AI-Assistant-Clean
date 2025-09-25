# 🎨 LangGraph 工作流可视化指南

## 📊 概述

Local AI Assistant 现在支持自动生成 LangGraph 工作流的可视化图表，帮助理解系统的执行流程和架构设计。

## 🎯 生成的文件类型

### 1. Mermaid 图表 (`.mmd`)
- **用途**: 标准的流程图格式，可在 GitHub、GitLab 等平台直接渲染
- **特点**: 简洁清晰，支持在线编辑
- **查看方式**: 
  - 在线 Mermaid 编辑器：https://mermaid.live/
  - VS Code Mermaid 插件
  - GitHub/GitLab 直接预览

### 2. ASCII 艺术图 (`.txt`)
- **用途**: 纯文本格式，任何地方都能查看
- **特点**: 详细的流程说明和节点描述
- **查看方式**: 任何文本编辑器

### 3. PNG 图像 (`.png`)
- **用途**: 高质量的图像文件，适合文档嵌入
- **特点**: 直观可视化，适合演示
- **依赖**: 需要 Graphviz 和网络连接

## 🚀 使用方法

### 方法一：独立生成脚本
```bash
python scripts/generate_workflow_graph.py
```

### 方法二：主程序自动生成
```bash
python main.py  # 启动时自动生成
```

### 方法三：命令行快速生成
```bash
python -c "
from core.resource_manager import AIResourceManager
from core.tool_definition import init_tools
from core.workflow_builder import build_workflow, print_workflow_graph
from core.log_manager import LogManager

rm = AIResourceManager()
tools = init_tools(rm)
log_manager = LogManager(log_level='WARNING')
workflow = build_workflow(rm, tools, log_manager)
print_workflow_graph(workflow)
print('✅ 工作流图表生成完成!')
"
```

## 📁 输出目录结构

```
workflow_graphs/
├── langgraph_workflow_YYYYMMDD_HHMMSS.mmd   # Mermaid 流程图
├── langgraph_workflow_YYYYMMDD_HHMMSS.png   # PNG 图像
└── langgraph_workflow_YYYYMMDD_HHMMSS.txt   # ASCII 艺术图
```

## 🔍 工作流节点说明

### 🧠 Router 节点 (路由决策)
- **功能**: 智能分析用户问题，决定处理策略
- **逻辑**: 
  1. 关键词优先匹配
  2. LLM 二次判断
  3. 工具选择或直接回答

### 🔧 Call Tool 节点 (工具调用)
- **功能**: 执行选中的工具
- **支持工具**: 时间查询、翻译、图像生成、语音合成等 8 个工具

### 💬 Direct Answer 节点 (直接回答)
- **功能**: 基于常识和上下文直接生成回答
- **适用**: 日常闲聊、知识问答等

### 🔄 Tool Answer 节点 (结果整合)
- **功能**: 将工具结果转化为用户友好的回答
- **处理**: 智能格式化和上下文结合

## 🎛️ 自定义配置

### 修改输出目录
```python
# 在代码中自定义
print_workflow_graph(workflow, output_dir="./my_graphs")
```

### 添加工具说明
工作流图会自动反映当前配置的工具数量和类型，包括：
- 时间查询工具
- RAG 检索工具  
- MCP 翻译服务
- MCP 图像生成
- MCP 文本生成
- MCP 语音合成
- MCP 代码生成
- MCP RAG 文档

## 🛠️ 故障排除

### PNG 生成失败
- **原因**: 缺少 Graphviz 或网络连接问题
- **解决**: 安装 Graphviz 或使用 Mermaid/ASCII 格式

### 路径问题
- **确保**: 在项目根目录执行命令
- **检查**: Python 路径配置正确

### 权限问题
- **确保**: 有写入 workflow_graphs 目录的权限

## 📝 示例输出

生成成功时会显示：
```
🎨 LangGraph 工作流图生成结果:
  ✅ Mermaid 文件已生成: workflow_graphs/langgraph_workflow_20250925_141953.mmd
  ✅ ASCII 图已生成: workflow_graphs/langgraph_workflow_20250925_141953.txt
  ⚠️  PNG 生成失败: 网络连接问题

📊 工作流信息:
  - 节点数量: 4 个
  - 可用工具: 8 个
  - 支持功能: 智能路由、工具调用、直接回答、结果整合
```

## 🎉 最佳实践

1. **定期生成**: 配置更改后重新生成图表
2. **版本管理**: 保留不同版本的工作流图用于对比
3. **文档嵌入**: 将生成的图表嵌入到项目文档中
4. **团队分享**: 使用 Mermaid 格式便于团队协作

---

🎯 **现在您可以清晰地查看 Local AI Assistant 的完整工作流程！**