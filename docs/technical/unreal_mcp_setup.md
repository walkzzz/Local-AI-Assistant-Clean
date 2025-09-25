# Unreal MCP 本地插件配置指南

本指南将帮助您配置和使用本地开源 Unreal MCP 插件 (kvick-gaming/unreal-mcp)，实现 AI 助手与 Unreal Engine 的深度集成。

## 🎮 概述

本地 Unreal MCP 插件是一个开源解决方案，允许您：
- **无需 Epic Games 密钥**: 完全本地化，不需要向 Epic 申请任何认证
- **本地 Token 生成**: 插件启动时自动生成一次性认证 Token
- **实时引擎交互**: 支持蓝图脚本生成、C++ 代码辅助、资产管理等
- **开发友好**: 完全开源，支持自定义扩展

## 📦 安装步骤

### 1. 下载插件

从 GitHub 下载最新版本的插件：

```bash
git clone https://github.com/kvick-gaming/unreal-mcp.git
```

或者直接访问 [kvick-gaming/unreal-mcp](https://github.com/kvick-gaming/unreal-mcp) 下载 ZIP 包。

### 2. 安装到 Unreal 项目

1. 将插件文件夹复制到您的 Unreal 项目的 `Plugins` 目录：
   ```
   YourProject/
   ├── Plugins/
   │   └── unreal-mcp/        # 插件文件夹
   └── ...
   ```

2. 如果 `Plugins` 目录不存在，请创建它。

### 3. 启用插件

1. 打开 Unreal Engine 编辑器
2. 导航到 **Edit** > **Plugins**
3. 在插件浏览器中搜索 "MCP" 或 "unreal-mcp"
4. 勾选启用插件
5. 重启 Unreal Engine 编辑器

## 🔑 Token 配置

### 1. 获取 Token

插件启动后会自动生成一次性 Token：

1. 打开 Unreal Engine 编辑器
2. 确保插件已启用并正常加载
3. 打开 **Output Log** 窗口 (**Window** > **Developer Tools** > **Output Log**)
4. 在日志中查找类似以下格式的 Token：

```
[2025-09-25 12:34:56] LogMCP: UE-MCP-Server-Token: a9b3c2d4e5f6789abcdef012345678901234567890abcdef
```

### 2. 配置环境变量

将完整的 Token 字符串复制到项目的 `.env` 文件中：

```env
# Unreal MCP 服务器令牌（本地开源插件: kvick-gaming/unreal-mcp）
# 插件启动后会在 Unreal Engine Output Log 中生成一次性 Token
# 格式: UE-MCP-Server-Token: a9b3c2d4e5f6...
# 将完整的 Token 字符串复制到此处
UNREAL_MCP_TOKEN=UE-MCP-Server-Token:a9b3c2d4e5f6789abcdef012345678901234567890abcdef
```

**注意事项**：
- 必须包含完整的前缀 `UE-MCP-Server-Token:`
- Token 在每次插件重启时会重新生成
- 如果重启了 Unreal Engine，需要更新 Token

## 🛠️ 功能特性

### 支持的操作

1. **蓝图脚本生成**
   - 自动生成 Unreal Engine 蓝图逻辑
   - 支持 UE5 和 UE4 版本
   - 智能识别游戏逻辑需求

2. **C++ 代码辅助**
   - 生成 Unreal C++ 类和函数
   - 性能优化建议
   - 引擎 API 使用指导

3. **资产管理**
   - 材质和贴图配置
   - 动画序列设置
   - 场景物体管理

4. **引擎控制**
   - 实时参数调整
   - 调试信息获取
   - 构建和打包辅助

### 使用示例

在 AI 助手中，您可以使用以下关键词触发 Unreal MCP 功能：

```
MCP写代码：Unreal 蓝图 玩家移动控制
Unreal蓝图：创建第一人称射击游戏的武器系统
MCP代码：UE5 C++ 实现物理弹球效果
```

## 🔧 故障排除

### 常见问题

#### 1. Token 无法生成
**症状**: Output Log 中看不到 Token 信息

**解决方案**:
- 确保插件已正确安装并启用
- 检查插件是否与当前 Unreal Engine 版本兼容
- 重启 Unreal Engine 编辑器

#### 2. 连接失败
**症状**: AI 助手提示无法连接到 Unreal MCP

**解决方案**:
- 验证 Token 格式是否正确（包含前缀）
- 确保 Unreal Engine 正在运行且插件已启用
- 检查防火墙设置

#### 3. 认证失败
**症状**: 提示认证错误或 Token 无效

**解决方案**:
- 从 Output Log 复制最新的 Token
- 确保复制了完整的 Token 字符串
- 重新启动 AI 助手服务

### 调试技巧

1. **启用详细日志**:
   在 Unreal Engine 中设置日志级别为 Verbose：
   ```
   LogMCP VeryVerbose
   ```

2. **验证连接状态**:
   使用项目初始化脚本检查配置：
   ```bash
   python scripts/init_project.py
   ```

3. **手动测试**:
   运行测试脚本验证功能：
   ```bash
   python tests/test_codegen_mcp.py
   ```

## 🔄 Token 更新流程

当您重启 Unreal Engine 时，需要更新 Token：

1. 启动 Unreal Engine 和插件
2. 从 Output Log 复制新的 Token
3. 更新 `.env` 文件中的 `UNREAL_MCP_TOKEN`
4. 重启 AI 助手服务（如果正在运行）

## 📋 支持版本

- **Unreal Engine**: 4.27, 5.2, 5.3, 5.4+
- **操作系统**: Windows, macOS, Linux
- **开发环境**: Blueprint Visual Scripting, C++

## 🔗 相关链接

- [kvick-gaming/unreal-mcp GitHub 仓库](https://github.com/kvick-gaming/unreal-mcp)
- [Unreal Engine 插件开发文档](https://docs.unrealengine.com/5.3/en-US/plugins-in-unreal-engine/)
- [Model Context Protocol 规范](https://modelcontextprotocol.io/)

## 📞 获取帮助

如果您在配置过程中遇到问题：

1. 查看项目的 [故障排除文档](../troubleshooting.md)
2. 检查 [GitHub Issues](https://github.com/kvick-gaming/unreal-mcp/issues)
3. 运行项目诊断脚本：
   ```bash
   python scripts/init_project.py
   ```

---

**注意**: 这是本地开源插件，完全免费使用，无需向 Epic Games 申请任何官方密钥或认证。