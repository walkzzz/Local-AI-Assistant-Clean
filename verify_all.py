#!/usr/bin/env python3
"""
Local AI Assistant 完整功能验证脚本
验证所有核心功能和组件
"""

print("🚀 Local AI Assistant 完整功能验证")
print("="*60)

try:
    # 1. 导入所有模块
    from core.resource_manager import AIResourceManager
    from core.tool_definition import init_tools
    from core.workflow_builder import build_workflow
    from core.log_manager import LogManager
    from core.memory_manager import ConversationMemoryManager
    print("✅ 所有模块导入成功")

    # 2. 初始化系统
    print("\n📦 初始化核心组件...")
    rm = AIResourceManager()
    tools = init_tools(rm)
    log_manager = LogManager(log_level='WARNING')
    workflow = build_workflow(rm, tools, log_manager)
    memory = ConversationMemoryManager(max_memory_tokens=rm.model_config.get('max_memory_tokens', 4000))

    print("✅ 系统初始化完成")
    print(f"  - 模型配置: {rm.model_config['model_name']}")
    print(f"  - 工具数量: {len(tools)}")
    print(f"  - 记忆容量: {memory.max_memory_tokens} 令牌")

    # 3. 验证配置
    print("\n📋 系统配置验证:")
    print(f"  - MCP服务: {len(rm.mcp_config)} 个")
    print(f"  - 工具配置: {len(rm.tool_config)} 个")
    
    # 列出所有工具
    print("\n🔧 可用工具列表:")
    for i, tool_name in enumerate(tools.keys(), 1):
        print(f"  {i}. {tool_name}")

    # 4. 记忆系统测试
    print("\n🧠 记忆系统测试:")
    summary = memory.get_memory_summary()
    print(f"  - 当前轮数: {summary['对话轮数']}")
    print(f"  - 使用率: {summary['使用率']}")
    print(f"  - 最大容量: {summary['最大容量']}")

    # 5. 轻量化功能测试（避免过长输出）
    print("\n⚡ 核心功能快速验证:")
    
    test_results = []
    
    # 测试时间查询
    print("  🕐 测试时间查询...", end="")
    try:
        result = workflow.invoke({
            'user_query': '现在几点?',
            'memory_context': ''
        })
        if result.get('final_answer'):
            print(" ✅")
            test_results.append(("时间查询", "✅ 正常"))
        else:
            print(" ⚠️")
            test_results.append(("时间查询", "⚠️ 无响应"))
    except Exception as e:
        print(" ❌")
        test_results.append(("时间查询", f"❌ 错误"))
    
    # 测试MCP翻译功能（简化）
    print("  🌐 测试MCP翻译...", end="")
    try:
        result = workflow.invoke({
            'user_query': 'MCP翻译为英文：测试',
            'memory_context': ''
        })
        if result.get('final_answer'):
            print(" ✅")
            test_results.append(("MCP翻译", "✅ 正常"))
        else:
            print(" ⚠️")
            test_results.append(("MCP翻译", "⚠️ 无响应"))
    except Exception as e:
        print(" ❌")
        test_results.append(("MCP翻译", f"❌ 错误"))
    
    # 测试记忆管理（轻量）
    print("  🧠 测试记忆管理...", end="")
    try:
        original_count = memory.get_memory_summary()['对话轮数']
        memory.add_message('user', '测试')
        memory.add_message('assistant', '收到')
        new_count = memory.get_memory_summary()['对话轮数']
        if new_count > original_count:
            print(" ✅")
            test_results.append(("记忆管理", "✅ 正常"))
        else:
            print(" ⚠️")
            test_results.append(("记忆管理", "⚠️ 异常"))
    except Exception as e:
        print(" ❌")
        test_results.append(("记忆管理", f"❌ 错误"))
    
    # 测试日志功能
    print("  📝 测试日志功能...", end="")
    try:
        log_manager.info("验证测试", module="verify")
        print(" ✅")
        test_results.append(("日志功能", "✅ 正常"))
    except Exception as e:
        print(" ❌")
        test_results.append(("日志功能", f"❌ 错误"))
    
    # 6. 简化系统状态报告
    print("\n📊 系统状态摘要:")
    print(f"  - 模型: {rm.model_config.get('model_name', '未知')}")
    print(f"  - 记忆容量: {memory.max_memory_tokens}令牌 (当前使用: {summary['使用率']})")
    print(f"  - MCP服务: {len(rm.mcp_config)}个")
    print(f"  - 可用工具: {len(tools)}个")
    
    # 显示测试结果汇总
    print("\n🏆 测试结果汇总:")
    for name, status in test_results:
        print(f"  - {name}: {status}")
    
    success_count = sum(1 for _, status in test_results if "✅" in status)
    total_count = len(test_results)
    success_rate = (success_count / total_count * 100) if total_count > 0 else 0
    
    print(f"\n📊 成功率: {success_count}/{total_count} ({success_rate:.1f}%)")

    print("\n" + "="*60)
    print("🎉 完整验证完成！")
    if success_rate >= 80:
        print("📊 系统状态: 优秀 - 所有核心功能正常")
    elif success_rate >= 60:
        print("📊 系统状态: 良好 - 大部分功能正常")
    else:
        print("📊 系统状态: 需要注意 - 部分功能可能有问题")
    
    print("🚀 可以开始使用 Local AI Assistant")
    print("\n📝 使用提示:")
    print("  - 启动系统: python main.py")
    print("  - 翻译功能: 'MCP翻译为英文：我很中意你'")
    print("  - 图像生成: 'MCP画图：一只柯基在雪地奔跑'")
    print("  - 时间查询: '现在几点？'")

except Exception as e:
    print(f"\n❌ 验证过程中出现错误: {str(e)}")
    import traceback
    traceback.print_exc()