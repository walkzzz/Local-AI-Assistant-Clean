#!/usr/bin/env python3
"""
水仙花数多任务处理测试
测试系统对"水仙花数代码+水仙花图片"复合请求的处理能力
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from core.resource_manager import AIResourceManager
from core.tool_definition import init_tools
from core.workflow_builder import build_workflow
from core.memory_manager import ConversationMemoryManager
from core.log_manager import LogManager

def test_narcissus_multi_task():
    """测试水仙花数多任务处理"""
    print("🧪 水仙花数多任务处理测试")
    print("="*60)
    
    # 初始化组件
    log_manager = LogManager(log_level="INFO")
    resource_manager = AIResourceManager()
    tools = init_tools(resource_manager)
    memory_manager = ConversationMemoryManager(max_memory_tokens=2000)
    workflow = build_workflow(resource_manager, tools, log_manager)
    
    # 测试用例：水仙花数代码+水仙花图片
    test_query = "写水仙花数代码+画水仙花图片"
    
    print(f"📝 测试查询: {test_query}")
    print("-"*60)
    
    try:
        # 获取聚焦化记忆上下文
        memory_context = memory_manager.get_focused_memory_context(test_query)
        
        # 执行工作流
        result = workflow.invoke({
            "user_query": test_query,
            "memory_context": memory_context
        })
        
        print("🎯 处理结果:")
        print(result.get("final_answer", "无回答"))
        
        # 验证关键指标
        success_indicators = [
            ("正确识别水仙花数概念", "水仙花数" in result.get("final_answer", "")),
            ("包含代码生成结果", "代码" in result.get("final_answer", "")),
            ("包含图片生成结果", "图片" in result.get("final_answer", "")),
            ("避免概念混淆", "帕斯卡" not in result.get("final_answer", "") and "杨辉" not in result.get("final_answer", "")),
            ("多任务处理", "multi_task" in str(result) or ("代码" in result.get("final_answer", "") and "图片" in result.get("final_answer", "")))
        ]
        
        print("\n📊 验证结果:")
        passed = 0
        for indicator, passed_check in success_indicators:
            status = "✅ 通过" if passed_check else "❌ 失败"
            print(f"  {indicator}: {status}")
            if passed_check:
                passed += 1
        
        success_rate = (passed / len(success_indicators)) * 100
        print(f"\n🎉 总体成功率: {passed}/{len(success_indicators)} ({success_rate:.1f}%)")
        
        return success_rate >= 80
        
    except Exception as e:
        print(f"❌ 测试执行失败: {str(e)}")
        return False

def test_model_routing():
    """测试模型路由优化"""
    print("\n🧠 模型路由测试")
    print("="*60)
    
    from core.model_router import ModelRouter
    
    log_manager = LogManager(log_level="INFO")
    router = ModelRouter(log_manager=log_manager)
    
    test_cases = [
        ("写水仙花数代码", "qwen3:8b"),
        ("水仙花数算法实现", "qwen3:8b"),
        ("编程实现水仙花数", "qwen3:8b"),
        ("什么是人工智能", "llama3:8b"),
        ("分析商业策略", "deepseek-r1:8b")
    ]
    
    print("📝 测试用例:")
    routing_results = []
    
    for query, expected_model in test_cases:
        selected_model, _ = router.select_model(query)
        is_correct = selected_model == expected_model
        status = "✅" if is_correct else "❌"
        
        print(f"  {status} '{query}' -> {selected_model} (期望: {expected_model})")
        routing_results.append(is_correct)
    
    accuracy = (sum(routing_results) / len(routing_results)) * 100
    print(f"\n🎯 路由准确率: {sum(routing_results)}/{len(routing_results)} ({accuracy:.1f}%)")
    
    return accuracy >= 60

def test_memory_filtering():
    """测试记忆过滤优化"""
    print("\n🧠 记忆过滤测试")
    print("="*60)
    
    memory_manager = ConversationMemoryManager(max_memory_tokens=1000)
    
    # 添加一些测试内容（包括应该被过滤的）
    test_messages = [
        ("user", "测试消息"),  # 应该被过滤
        ("assistant", "✅ 测试回复"),  # 应该被过滤
        ("user", "Hello, nice to meet you!"),  # 应该被过滤
        ("assistant", "Nice to meet you! 😊 Based on our conversation history..."),  # 应该被过滤
        ("user", "计算水仙花数"),  # 应该保留
        ("assistant", "水仙花数是指一个3位数，其各位数字的立方和等于该数本身"),  # 应该保留
    ]
    
    print("📝 添加测试消息:")
    for role, content in test_messages:
        memory_manager.add_message(role, content)
        print(f"  {role}: {content[:30]}...")
    
    # 获取聚焦化上下文
    context = memory_manager.get_focused_memory_context("水仙花数代码")
    
    print(f"\n🎯 聚焦化上下文 (长度: {len(context)}):")
    print(context)
    
    # 验证过滤效果
    filtered_well = (
        "测试" not in context and 
        "Nice to meet you" not in context and
        "水仙花数" in context
    )
    
    status = "✅ 通过" if filtered_well else "❌ 失败"
    print(f"\n📊 过滤效果: {status}")
    
    return filtered_well

if __name__ == "__main__":
    print("🚀 Local AI Assistant 多任务处理优化测试")
    print("=" * 80)
    
    # 执行所有测试
    test_results = []
    
    test_results.append(("多任务处理", test_narcissus_multi_task()))
    test_results.append(("模型路由", test_model_routing()))
    test_results.append(("记忆过滤", test_memory_filtering()))
    
    # 生成测试报告
    print("\n" + "="*80)
    print("📋 测试报告")
    print("="*80)
    
    passed_tests = 0
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
        if result:
            passed_tests += 1
    
    overall_success = (passed_tests / len(test_results)) * 100
    print(f"\n🎉 总体成功率: {passed_tests}/{len(test_results)} ({overall_success:.1f}%)")
    
    if overall_success >= 70:
        print("🎊 测试通过！系统优化成功。")
    else:
        print("⚠️ 需要进一步优化。")