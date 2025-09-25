#!/usr/bin/env python3
"""
测试动态模型选择功能
验证不同类型查询的模型匹配效果
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.model_router import ModelRouter
from core.resource_manager import AIResourceManager
from core.tool_definition import init_tools
from core.workflow_builder import build_workflow
import time


def test_model_router_standalone():
    """测试模型路由器独立功能"""
    print("🧪 测试模型路由器独立功能")
    print("=" * 60)
    
    # 初始化路由器
    router = ModelRouter()
    
    # 测试查询集合
    test_queries = [
        # 数学计算类
        ("计算 23 + 45 * 2 的结果", "math"),
        ("求解方程 x^2 + 5x + 6 = 0", "math"),
        ("统计这组数据的平均值和标准差", "math"),
        
        # 编程代码类
        ("用Python写一个快速排序算法", "code"),
        ("这段JavaScript代码有什么问题？", "code"),
        ("def fibonacci(n): return n if n <= 1 else fib(n-1) + fib(n-2)", "code"),
        
        # 复杂推理类
        ("分析这个商业问题的解决方案并制定详细策略", "reasoning"),
        ("如何权衡这三个方案的优缺点并做出最佳选择？", "reasoning"),
        ("推理一下为什么这个假设是错误的", "reasoning"),
        
        # 通用对话类
        ("什么是人工智能？", "general"),
        ("如何学习机器学习？", "general"),
        ("介绍一下深度学习的基本概念", "general"),
        
        # 混合类型
        ("用Python实现一个复杂的数据分析算法", "code/math"),
        ("分析这个编程问题的最优解法", "reasoning/code")
    ]
    
    print(f"📊 可用模型: {router.list_available_models()}")
    print(f"🔧 路由状态: {'启用' if router.routing_enabled else '禁用'}")
    print()
    
    # 统计结果
    model_usage = {}
    
    for query, expected_type in test_queries:
        print(f"🔍 查询: {query}")
        print(f"   期望类型: {expected_type}")
        
        # 分类查询
        scores = router.classify_query(query)
        top_type = max(scores.keys(), key=lambda k: scores[k]) if scores else "unknown"
        print(f"   分类结果: {top_type} (置信度: {scores.get(top_type, 0):.2f})")
        
        # 选择模型
        model_name, model_config = router.select_model(query)
        print(f"   选择模型: {model_name} (温度: {model_config.get('temperature', 0.3)})")
        
        # 统计使用次数
        model_usage[model_name] = model_usage.get(model_name, 0) + 1
        print()
    
    # 输出统计结果
    print("📈 模型使用统计:")
    for model, count in model_usage.items():
        percentage = (count / len(test_queries)) * 100
        print(f"   {model}: {count}次 ({percentage:.1f}%)")
    
    return True


def test_workflow_integration():
    """测试工作流集成效果"""
    print("\n🔧 测试工作流集成效果")
    print("=" * 60)
    
    try:
        # 初始化资源管理器
        print("📦 初始化资源管理器...")
        resource_manager = AIResourceManager()
        
        # 初始化工具
        print("🛠️ 初始化工具...")
        tools = init_tools(resource_manager)
        
        # 构建工作流
        print("⚙️ 构建工作流...")
        
        # 创建一个简单的日志管理器
        class SimpleLogger:
            def debug(self, msg, module=None): pass
            def info(self, msg, module=None): pass
            def warning(self, msg, module=None): pass
            def error(self, msg, module=None): pass
        
        log_manager = SimpleLogger()
        workflow = build_workflow(resource_manager, tools, log_manager)
        
        # 测试查询
        test_queries = [
            "计算 15 + 25 * 3 的结果",
            "用Python写一个冒泡排序算法", 
            "分析一下人工智能发展的策略",
            "什么是深度学习？"
        ]
        
        print("🚀 执行工作流测试...")
        for query in test_queries:
            print(f"\n📝 测试查询: {query}")
            
            start_time = time.time()
            try:
                # 执行工作流
                result = workflow.invoke({
                    "user_query": query,
                    "memory_context": ""
                })
                
                execution_time = time.time() - start_time
                
                print(f"   ✅ 执行成功 (耗时: {execution_time:.2f}s)")
                if "final_answer" in result:
                    answer = result["final_answer"][:100] + "..." if len(result.get("final_answer", "")) > 100 else result.get("final_answer", "")
                    print(f"   💬 回答: {answer}")
                else:
                    print(f"   ⚠️ 结果: {result}")
                    
            except Exception as e:
                print(f"   ❌ 执行失败: {str(e)}")
        
        return True
        
    except Exception as e:
        print(f"❌ 工作流集成测试失败: {str(e)}")
        return False


def test_model_performance():
    """测试不同模型的性能表现"""
    print("\n⚡ 测试模型性能表现")
    print("=" * 60)
    
    router = ModelRouter()
    
    # 针对性测试查询
    performance_tests = [
        {
            "query": "计算 123 * 456 + 789",
            "expected_model": "qwen3:8b",
            "test_type": "数学计算"
        },
        {
            "query": "def quicksort(arr): pass  # 实现快速排序",
            "expected_model": "qwen3:8b", 
            "test_type": "代码生成"
        },
        {
            "query": "综合分析这个复杂问题的多种解决方案",
            "expected_model": "deepseek-r1:8b",
            "test_type": "复杂推理"
        },
        {
            "query": "什么是机器学习？请简单介绍",
            "expected_model": "llama3:8b",
            "test_type": "通用问答"
        }
    ]
    
    correct_predictions = 0
    
    for test in performance_tests:
        query = test["query"]
        expected = test["expected_model"]
        test_type = test["test_type"]
        
        model_name, model_config = router.select_model(query)
        
        is_correct = model_name == expected
        status = "✅" if is_correct else "❌"
        
        print(f"{status} {test_type}")
        print(f"   查询: {query}")
        print(f"   期望: {expected}")
        print(f"   实际: {model_name}")
        print()
        
        if is_correct:
            correct_predictions += 1
    
    accuracy = (correct_predictions / len(performance_tests)) * 100
    print(f"🎯 路由准确率: {correct_predictions}/{len(performance_tests)} ({accuracy:.1f}%)")
    
    return accuracy >= 75  # 期望准确率不低于75%


def main():
    """主测试函数"""
    print("🧪 动态模型选择功能完整测试")
    print("=" * 80)
    
    test_results = []
    
    # 测试1：模型路由器独立功能
    try:
        result1 = test_model_router_standalone()
        test_results.append(("模型路由器独立功能", result1))
    except Exception as e:
        print(f"❌ 模型路由器测试失败: {e}")
        test_results.append(("模型路由器独立功能", False))
    
    # 测试2：工作流集成
    try:
        result2 = test_workflow_integration()
        test_results.append(("工作流集成测试", result2))
    except Exception as e:
        print(f"❌ 工作流集成测试失败: {e}")
        test_results.append(("工作流集成测试", False))
    
    # 测试3：模型性能表现
    try:
        result3 = test_model_performance()
        test_results.append(("模型性能表现测试", result3))
    except Exception as e:
        print(f"❌ 模型性能测试失败: {e}")
        test_results.append(("模型性能表现测试", False))
    
    # 输出测试总结
    print("\n📊 测试结果总结")
    print("=" * 80)
    
    passed = 0
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    success_rate = (passed / len(test_results)) * 100
    print(f"\n🎯 总体成功率: {passed}/{len(test_results)} ({success_rate:.1f}%)")
    
    if success_rate >= 80:
        print("🎉 动态模型选择功能测试通过！")
        return True
    else:
        print("⚠️ 动态模型选择功能需要进一步优化")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)