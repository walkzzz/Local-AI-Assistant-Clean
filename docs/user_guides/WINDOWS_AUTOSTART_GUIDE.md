# Windows 系统自动启动指南

## 🎯 目标
让 Local AI Assistant 在 Windows 系统启动时自动运行

## 📁 相关文件
我已为您创建了以下文件：
- `autostart_windows.bat` - 主启动脚本
- `autostart_silent.vbs` - 静默启动脚本
- `scripts/windows_autostart.py` - 自动配置工具

## 🚀 方法一：启动文件夹（推荐）

### 自动配置
```bash
python scripts/windows_autostart.py
# 选择选项 1：添加到启动文件夹
```

### 手动配置
1. 按 `Win + R` 打开运行对话框
2. 输入 `shell:startup` 并回车
3. 将 `autostart_windows.bat` 复制到打开的文件夹中

## 🔧 方法二：注册表

### 自动配置
```bash
python scripts/windows_autostart.py
# 选择选项 2：添加到注册表
```

### 手动配置
1. 按 `Win + R` 打开运行对话框
2. 输入 `regedit` 并回车
3. 导航到 `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run`
4. 右键 → 新建 → 字符串值
5. 名称：`LocalAIAssistant`
6. 值：`D:\workspace\LangChain\Local-AI-Assistant\autostart_windows.bat`

## ⚙️ 方法三：计划任务

### 自动配置
```bash
python scripts/windows_autostart.py
# 选择选项 3：创建计划任务
```

### 手动配置
1. 按 `Win + R` 打开运行对话框
2. 输入 `taskschd.msc` 并回车
3. 右侧点击"创建基本任务"
4. 名称：`Local AI Assistant`
5. 触发器：选择"当我登录时"
6. 操作：选择"启动程序"
7. 程序/脚本：`D:\workspace\LangChain\Local-AI-Assistant\autostart_windows.bat`

## 🤫 静默启动

如果您不希望看到命令行窗口，使用 VBS 脚本：

1. 将 `autostart_silent.vbs` 添加到启动文件夹
2. 或在注册表中指向 VBS 文件路径

## 📋 启动脚本功能

`autostart_windows.bat` 会自动执行：
- ✅ 检查并启动 Ollama 服务
- ✅ 等待 Ollama 服务就绪
- ✅ 激活 Python 虚拟环境（如果存在）
- ✅ 启动 Local AI Assistant

## 🔍 验证自动启动

### 检查当前状态
```bash
python scripts/windows_autostart.py
# 选择选项 5：仅检查状态
```

### 测试启动脚本
直接双击 `autostart_windows.bat` 测试是否正常工作

## 🛑 移除自动启动

```bash
python scripts/windows_autostart.py
# 选择选项 4：移除所有自动启动设置
```

## 📝 注意事项

1. **路径要求**：确保脚本路径没有空格，或使用引号包围
2. **权限要求**：某些方法可能需要管理员权限
3. **依赖服务**：确保 Ollama 已正确安装并配置
4. **防火墙**：可能需要允许相关程序通过防火墙

## 🎛️ 自定义配置

### 修改启动延迟
在 `autostart_windows.bat` 中修改：
```batch
timeout /t 5 /nobreak >nul  # 修改数字调整延迟秒数
```

### 添加更多服务
在脚本中取消注释 Milvus 启动部分：
```batch
REM docker start milvus-standalone >nul 2>&1
```
改为：
```batch
docker start milvus-standalone >nul 2>&1
```

## ✅ 推荐配置

**最佳实践**：
1. 使用**方法一（启动文件夹）**，简单可靠
2. 如需静默启动，使用 VBS 脚本
3. 定期检查启动状态确保正常工作

---

🎉 配置完成后，重启计算机测试自动启动功能！