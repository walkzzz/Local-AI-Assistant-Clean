#!/usr/bin/env python3
"""
Local AI Assistant 快速验证脚本
针对记忆使用率和核心功能的快速检查
"""
import sys
import time

def main():
    print("🚀 Local AI Assistant 快速验证")
    print("="*50)
    
    try:
        # 导入模块
        print("📦 导入模块...", end="")
        from core.memory_manager import ConversationMemoryManager
        from core.resource_manager import AIResourceManager
        print(" ✅")
        
        # 初始化组件
        print("⚙️ 初始化组件...", end="")
        rm = AIResourceManager()
        memory = ConversationMemoryManager(
            max_memory_tokens=rm.model_config.get('max_memory_tokens', 6000)
        )
        print(" ✅")
        
        # 检查记忆状态
        print("\n🧠 记忆系统状态:")
        summary = memory.get_memory_summary()
        for key, value in summary.items():
            print(f"  - {key}: {value}")
        
        # 记忆优化检查
        print("\n🔧 记忆优化检查:")
        optimization_result = memory.optimize_memory()
        for key, value in optimization_result.items():
            print(f"  - {key}: {value}")
        
        # 配置验证
        print("\n📋 配置验证:")
        print(f"  - 模型: {rm.model_config.get('model_name', '未知')}")
        print(f"  - 记忆容量: {rm.model_config.get('max_memory_tokens', '未知')}令牌")
        print(f"  - 上下文长度: {rm.model_config.get('max_context_length', '未知')}")
        print(f"  - MCP服务数: {len(rm.mcp_config)}")
        
        # 计算健康度分数
        usage_rate = float(summary['使用率'].rstrip('%'))
        if usage_rate < 50:
            health_score = "优秀"
            health_icon = "🟢"
        elif usage_rate < 70:
            health_score = "良好"
            health_icon = "🟡"
        else:
            health_score = "需优化"
            health_icon = "🔴"
        
        print(f"\n{health_icon} 系统健康度: {health_score}")
        print(f"📊 记忆使用率: {summary['使用率']}")
        
        # 输出建议
        if usage_rate > 70:
            print("\n💡 优化建议:")
            print("  - 记忆使用率较高，建议定期清理")
            print("  - 可考虑增加max_memory_tokens配置")
            print("  - 运行 memory.optimize_memory() 进行优化")
        
        print("\n✅ 快速验证完成！")
        return True
        
    except Exception as e:
        print(f"\n❌ 验证失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)