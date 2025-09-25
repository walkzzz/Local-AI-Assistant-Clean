# Scripts 目录说明

本目录包含 Local AI Assistant 项目的所有命令行脚本工具，用于项目管理、测试、监控等自动化操作。

## 📁 脚本列表

### 🚀 [init_project.py](init_project.py) - 项目初始化脚本
**功能**: 检查和配置项目环境、依赖、服务状态

**使用方法**:
```bash
# 运行完整的初始化检查
python scripts/init_project.py

# 或者直接运行
python scripts/init_project.py
```

**检查项目**:
- ✅ Python 版本兼容性
- ✅ Python 依赖包安装状态
- ✅ 环境变量配置（.env 文件）
- ✅ 配置文件格式验证
- ✅ Ollama 服务状态
- ✅ Milvus 服务状态（可选）
- ✅ Node.js 环境和 MCP 包

---

### 🧪 [run_tests.py](run_tests.py) - 测试运行脚本
**功能**: 运行项目测试、生成报告、性能分析

**使用方法**:
```bash
# 运行所有测试
python scripts/run_tests.py

# 运行单个测试文件
python scripts/run_tests.py --file test_codegen_mcp.py

# 详细输出模式
python scripts/run_tests.py --verbose

# 生成覆盖率报告
python scripts/run_tests.py --coverage

# 不使用 pytest
python scripts/run_tests.py --no-pytest
```

**功能特性**:
- 📊 自动发现测试文件
- 📋 生成详细测试报告
- 📈 测试覆盖率分析
- ⏱️ 性能计时统计
- 🔧 支持 pytest 和原生运行

---

### ⚙️ [config_manager.py](config_manager.py) - 配置管理脚本
**功能**: 验证、更新、备份配置文件

**使用方法**:
```bash
# 验证所有配置文件
python scripts/config_manager.py validate

# 备份配置文件
python scripts/config_manager.py backup

# 恢复配置文件
python scripts/config_manager.py restore /path/to/backup

# 列出所有备份
python scripts/config_manager.py list

# 更新模型配置
python scripts/config_manager.py update --model llama3:8b --temperature 0.3
```

**管理配置**:
- 📋 模型配置 (model_config.json)
- 🔧 工具配置 (tool_list.json)
- 🌐 MCP 配置 (mcp_config.json)
- 🔑 环境变量 (.env)

---

### 🔧 [service_manager.py](service_manager.py) - 服务管理脚本
**功能**: 启动、停止、监控依赖服务（Ollama、Qdrant等）

**使用方法**:
```bash
# 检查所有服务状态
python scripts/service_manager.py status

# 启动所有服务
python scripts/service_manager.py start

# 启动特定服务
python scripts/service_manager.py start ollama
python scripts/service_manager.py start milvus

# 停止服务
python scripts/service_manager.py stop
python scripts/service_manager.py stop ollama

# 重启服务
python scripts/service_manager.py restart

# 安装 Ollama 模型
python scripts/service_manager.py install
```

**支持服务**:
- 🤖 Ollama (LLM 服务)
- 🔍 Milvus (向量数据库)
- 📦 自动模型安装

---

### 📊 [log_analyzer.py](log_analyzer.py) - 日志分析脚本
**功能**: 分析日志文件、生成报告、问题诊断

**使用方法**:
```bash
# 分析所有日志
python scripts/log_analyzer.py

# 只分析最近3天的日志
python scripts/log_analyzer.py --days 3

# 指定输出目录
python scripts/log_analyzer.py --output /path/to/reports
```

**分析功能**:
- 📈 日志级别统计
- 🚨 错误模式识别
- 📊 时间线分析
- 💯 系统健康评分
- 📋 详细报告生成

---

### 💾 [backup_project.py](backup_project.py) - 项目备份脚本
**功能**: 完整备份项目文件、配置、数据库

**使用方法**:
```bash
# 创建完整备份
python scripts/backup_project.py create

# 创建配置备份
python scripts/backup_project.py create --type config

# 不包含可选项目
python scripts/backup_project.py create --no-optional

# 压缩备份
python scripts/backup_project.py create --compress zip
python scripts/backup_project.py create --compress tar.gz

# 列出所有备份
python scripts/backup_project.py list

# 清理旧备份（保留最新5个）
python scripts/backup_project.py cleanup --keep 5
```

**备份内容**:
- 💻 核心代码 (core/)
- ⚙️ AI 资源配置 (ai_resources/)
- 📚 项目文档 (docs/)
- 🧪 测试文件 (tests/)
- 📋 配置文件 (.env, requirements.txt等)

---

### 📈 [performance_monitor.py](performance_monitor.py) - 性能监控脚本
**功能**: 监控系统资源使用、API响应时间、服务状态

**使用方法**:
```bash
# 检查当前系统状态
python scripts/performance_monitor.py status

# 开始实时监控
python scripts/performance_monitor.py monitor

# 监控指定时长（60秒）
python scripts/performance_monitor.py monitor --duration 60

# 自定义监控间隔（5秒）
python scripts/performance_monitor.py monitor --interval 5

# 生成性能报告
python scripts/performance_monitor.py report

# 保存报告到文件
python scripts/performance_monitor.py report --save performance_report.md

# 检查服务状态
python scripts/performance_monitor.py services
```

**监控指标**:
- 💻 CPU 和内存使用率
- 💿 磁盘空间使用
- 🌐 网络 I/O 统计
- ⏱️ API 响应时间
- 🔧 服务健康状态

---

## 🚀 快速开始

### 新项目设置
```bash
# 1. 初始化项目环境
python scripts/init_project.py

# 2. 启动必需服务
python scripts/service_manager.py start

# 3. 运行测试验证
python scripts/run_tests.py

# 4. 创建初始备份
python scripts/backup_project.py create
```

### 日常维护
```bash
# 检查系统状态
python scripts/performance_monitor.py status
python scripts/service_manager.py status

# 分析日志
python scripts/log_analyzer.py --days 1

# 验证配置
python scripts/config_manager.py validate

# 运行测试
python scripts/run_tests.py
```

### 问题排查
```bash
# 分析最近的错误日志
python scripts/log_analyzer.py --days 1

# 检查服务状态
python scripts/service_manager.py status

# 验证配置文件
python scripts/config_manager.py validate

# 查看系统性能
python scripts/performance_monitor.py report
```

## 📋 依赖要求

所有脚本都需要以下 Python 包：
- `requests` - HTTP 请求
- `psutil` - 系统监控
- `pathlib` - 路径操作

部分脚本的可选依赖：
- `pytest` - 测试框架（测试脚本）
- `coverage` - 覆盖率报告（测试脚本）

## 🔧 高级用法

### 自动化脚本
可以将多个脚本组合使用，创建自动化工作流：

```bash
#!/bin/bash
# 每日维护脚本

echo "🔍 检查项目状态..."
python scripts/init_project.py

echo "🧪 运行测试..."
python scripts/run_tests.py

echo "📊 分析日志..."
python scripts/log_analyzer.py --days 1

echo "💾 创建备份..."
python scripts/backup_project.py create --type config

echo "🧹 清理旧备份..."
python scripts/backup_project.py cleanup --keep 7

echo "✅ 维护完成！"
```

### 监控脚本
可以设置持续监控：

```bash
# 启动长期监控（后台运行）
nohup python scripts/performance_monitor.py monitor --interval 30 > monitor.log 2>&1 &

# 定期生成报告
python scripts/performance_monitor.py report --save daily_report_$(date +%Y%m%d).md
```

## 🐛 故障排除

### 常见问题

1. **脚本无法运行**
   ```bash
   # 检查 Python 路径
   which python
   
   # 检查依赖
   pip install -r requirements.txt
   ```

2. **权限错误**
   ```bash
   # 确保脚本有执行权限
   chmod +x scripts/*.py
   ```

3. **服务连接失败**
   ```bash
   # 检查服务状态
   python scripts/service_manager.py status
   
   # 重启服务
   python scripts/service_manager.py restart
   ```

4. **配置文件错误**
   ```bash
   # 验证配置
   python scripts/config_manager.py validate
   
   # 恢复备份
   python scripts/config_manager.py restore /path/to/backup
   ```

## 📞 获取帮助

每个脚本都支持 `--help` 参数：

```bash
python scripts/init_project.py --help
python scripts/run_tests.py --help
python scripts/config_manager.py --help
# ... 等等
```

---

**Scripts 工具集让 Local AI Assistant 的管理变得简单高效！** 🚀