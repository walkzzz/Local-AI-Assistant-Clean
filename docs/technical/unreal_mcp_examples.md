# Unreal MCP 本地插件使用示例

本文档展示如何在 Local AI Assistant 中使用本地开源 Unreal MCP 插件 (kvick-gaming/unreal-mcp)。

## 🎯 快速上手

### 1. 安装和配置插件

1. **下载插件**：
   ```bash
   git clone https://github.com/kvick-gaming/unreal-mcp.git
   ```

2. **安装到 Unreal 项目**：
   ```
   YourProject/Plugins/unreal-mcp/
   ```

3. **启用插件**：
   - 在 Unreal Engine 中：Edit > Plugins
   - 搜索并启用 "unreal-mcp"
   - 重启编辑器

4. **获取 Token**：
   - 打开 Output Log (Window > Developer Tools > Output Log)
   - 查找 Token：`UE-MCP-Server-Token: a9b3c2d4e5f6...`
   - 复制完整 Token 到 `.env` 文件

### 2. 配置示例

```env
# .env 文件配置
UNREAL_MCP_TOKEN=UE-MCP-Server-Token:a9b3c2d4e5f6789abcdef012345678901234567890abcdef
```

## 🎮 使用示例

### 蓝图脚本生成

**用户输入**：
```
MCP写代码：Unreal 蓝图 玩家移动控制 WASD
```

**AI 助手响应**：
```
✅ 【代码生成工具】Unreal 蓝图脚本生成成功（ue5）：

🗺️ 蓝图路径：/Game/Blueprints/Player/BP_PlayerMovement

📋 生成的蓝图节点：
- Input Action Events (W, A, S, D)
- Add Movement Input
- Get Forward Vector / Right Vector
- Player Controller Reference

🔧 配置说明：
1. 在 Project Settings > Input 中设置输入映射
2. 将此蓝图添加到 Player Pawn
3. 确保 Movement Component 已配置

💡 优化建议：
- 使用 Enhanced Input System (UE5)
- 添加平滑的加速度和减速度
- 考虑添加跳跃和冲刺功能
```

### C++ 代码生成

**用户输入**：
```
MCP代码：UE5 C++ 实现物理弹球效果
```

**AI 助手响应**：
```
✅ 【代码生成工具】Unreal C++ 代码生成成功（ue5）：

📁 生成的文件：
- Source/YourProject/PhysicsBall.h
- Source/YourProject/PhysicsBall.cpp

```cpp
// PhysicsBall.h
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Components/StaticMeshComponent.h"
#include "PhysicsBall.generated.h"

UCLASS()
class YOURPROJECT_API APhysicsBall : public AActor
{
    GENERATED_BODY()

public:
    APhysicsBall();

protected:
    virtual void BeginPlay() override;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components")
    UStaticMeshComponent* BallMesh;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Physics")
    float BounceStrength = 1000.0f;

public:
    virtual void Tick(float DeltaTime) override;

    UFUNCTION(BlueprintCallable, Category = "Physics")
    void LaunchBall(FVector LaunchVelocity);
};
```

🔧 实现要点：
- 使用 StaticMeshComponent 作为球体
- 启用物理模拟和碰撞
- 可调节弹跳强度参数
- 支持蓝图调用
```

### 游戏逻辑开发

**用户输入**：
```
Unreal蓝图：创建第一人称射击游戏的武器系统
```

**AI 助手响应**：
```
✅ 【代码生成工具】Unreal 蓝图脚本生成成功（ue5）：

🗺️ 蓝图路径：/Game/Blueprints/Weapons/BP_WeaponSystem

📋 武器系统组件：
1. 🔫 武器基类 (BP_WeaponBase)
   - 伤害值、射程、弹匣容量
   - 开火、重装、瞄准功能

2. 🎯 射线检测系统
   - Line Trace 实现命中检测
   - 命中效果和音效

3. 🔄 动画集成
   - 开火动画蒙太奇
   - 重装动画序列

4. 🎨 UI 集成
   - 弹药显示
   - 准心系统

🔧 配置步骤：
1. 创建武器 Static Mesh
2. 设置碰撞检测
3. 绑定输入事件（鼠标左键）
4. 配置音效和粒子效果

💡 扩展建议：
- 添加多种武器类型
- 实现武器切换系统
- 添加后坐力效果
```

## 🔧 高级功能

### 实时引擎交互

**获取场景信息**：
```
MCP代码：获取当前关卡中所有 Actor 的位置信息
```

**响应**：
```cpp
// 自动生成的 C++ 代码
TArray<AActor*> AllActors;
UGameplayStatics::GetAllActorsOfClass(GetWorld(), AActor::StaticClass(), AllActors);

for (AActor* Actor : AllActors)
{
    FVector Location = Actor->GetActorLocation();
    UE_LOG(LogTemp, Warning, TEXT("Actor: %s, Location: %s"), 
           *Actor->GetName(), 
           *Location.ToString());
}
```

### 性能优化建议

**用户输入**：
```
MCP代码：UE5 优化大量 NPC 的渲染性能
```

**AI 响应**：
```
✅ 【代码生成工具】Unreal C++ 性能优化方案：

🚀 LOD (Level of Detail) 系统：
1. 自动 LOD 生成
2. 距离-based culling
3. Instance Static Mesh 组件

⚡ 渲染优化：
- Hierarchical Instanced Static Mesh
- GPU Instancing
- Occlusion Culling

🧠 AI 优化：
- Behavior Tree 分级执行
- 视野 FOV 限制
- 状态机简化

📊 内存管理：
- Object Pooling
- 异步加载
- 垃圾回收优化
```

## 🔄 开发工作流

### 1. 迭代开发流程

```mermaid
graph TB
    A[提出需求] --> B[AI 生成代码]
    B --> C[在 UE 中测试]
    C --> D[提供反馈]
    D --> E[AI 优化代码]
    E --> C
    C --> F[完成开发]
```

### 2. 调试和测试

**调试命令示例**：
```
MCP代码：添加 UE5 调试信息显示，显示 FPS 和内存使用
```

**测试用例生成**：
```
MCP写代码：创建武器系统的自动化测试用例
```

## 📋 最佳实践

### 1. 项目组织
- 按功能模块组织蓝图
- 使用一致的命名约定
- 定期清理未使用的资源

### 2. 性能考虑
- 合理使用 Tick 事件
- 优化材质和贴图
- 实现有效的碰撞检测

### 3. 团队协作
- 使用版本控制 (Git)
- 文档化重要逻辑
- 定期代码审查

## 🛠️ 故障排除

### Token 问题
如果遇到认证失败：
```bash
# 重新获取 Token
1. 重启 Unreal Engine
2. 从 Output Log 复制新 Token
3. 更新 .env 文件
4. 重启 AI 助手
```

### 连接问题
检查网络连接：
```bash
# 运行诊断脚本
python scripts/init_project.py

# 检查具体错误
python tests/test_codegen_mcp.py
```

---

通过这些示例，您可以充分利用本地 Unreal MCP 插件的强大功能，实现高效的游戏开发工作流程。