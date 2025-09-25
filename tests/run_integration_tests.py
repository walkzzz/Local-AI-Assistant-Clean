#!/usr/bin/env python3
"""
Local AI Assistant 集成测试运行脚本
=====================================

本脚本用于运行完整的集成测试套件，验证项目的所有功能。

功能特点：
- 自动检测测试环境
- 运行核心功能测试
- 生成详细测试报告
- 支持命令行参数

使用方法：
    python tests/run_integration_tests.py
    python tests/run_integration_tests.py --verbose
    python tests/run_integration_tests.py --skip-mcp
"""

import os
import sys
import time
import argparse
import subprocess
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def check_environment():
    """检查测试环境"""
    print("🔍 检查测试环境...")
    
    # 检查Python版本
    python_version = sys.version_info
    if python_version.major < 3 or python_version.minor < 8:
        print(f"❌ Python版本过低：{python_version.major}.{python_version.minor}")
        return False
    print(f"✅ Python版本：{python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # 检查项目文件
    required_files = [
        "core/resource_manager.py",
        "core/tool_definition.py", 
        "core/workflow_builder.py",
        "ai_resources/model_config.json",
        "ai_resources/tool_config/mcp_config.json"
    ]
    
    for file_path in required_files:
        full_path = project_root / file_path
        if not full_path.exists():
            print(f"❌ 缺少文件：{file_path}")
            return False
        print(f"✅ 文件存在：{file_path}")
    
    return True


def run_basic_tests():
    """运行基础功能测试"""
    print("\n🧪 运行基础功能测试...")
    
    try:
        # 导入核心模块进行基础验证
        from core.resource_manager import AIResourceManager
        from core.tool_definition import init_tools
        from core.log_manager import LogManager
        
        # 测试资源管理器
        resource_manager = AIResourceManager()
        assert resource_manager.model_config is not None
        print("✅ 资源管理器初始化成功")
        
        # 测试工具初始化
        tools = init_tools(resource_manager)
        assert len(tools) > 0
        print(f"✅ 工具初始化成功，共 {len(tools)} 个工具")
        
        # 测试日志管理器
        log_manager = LogManager()
        log_manager.info("测试日志消息", module="test")
        print("✅ 日志管理器正常")
        
        return True
        
    except Exception as e:
        print(f"❌ 基础测试失败：{str(e)}")
        return False


def run_mcp_config_tests():
    """运行MCP配置测试"""
    print("\n🔗 测试MCP服务配置...")
    
    try:
        from core.resource_manager import AIResourceManager
        
        resource_manager = AIResourceManager()
        mcp_config = resource_manager.mcp_config
        
        if not mcp_config:
            print("⚠️ MCP配置为空")
            return False
        
        print(f"📋 发现 {len(mcp_config)} 个MCP服务：")
        
        for service_name, config in mcp_config.items():
            if "tool_name" in config and "description" in config:
                print(f"  ✓ {service_name}: {config['tool_name']}")
            else:
                print(f"  ❌ {service_name}: 配置不完整")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ MCP配置测试失败：{str(e)}")
        return False


def run_workflow_tests():
    """运行工作流测试"""
    print("\n⚙️ 测试工作流执行...")
    
    try:
        from core.resource_manager import AIResourceManager
        from core.tool_definition import init_tools
        from core.workflow_builder import build_workflow
        from core.log_manager import LogManager
        
        resource_manager = AIResourceManager()
        tools = init_tools(resource_manager)
        log_manager = LogManager(log_level="WARNING")  # 减少测试时的日志输出
        workflow = build_workflow(resource_manager, tools, log_manager)
        
        # 测试简单查询
        test_queries = ["现在几点？", "今天星期几？"]
        
        for query in test_queries:
            result = workflow.invoke({  # type: ignore
                "user_query": query,
                "memory_context": ""
            })
            
            if "final_answer" in result and len(result["final_answer"]) > 0:
                print(f"  ✓ 查询成功：{query}")
            else:
                print(f"  ❌ 查询失败：{query}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ 工作流测试失败：{str(e)}")
        return False


def check_api_keys():
    """检查API密钥配置"""
    print("\n🔑 检查API密钥配置...")
    
    api_keys = {
        "E2B_API_KEY": "E2B代码沙箱",
        "DOUBAO_API_KEY": "豆包图像生成",
        "DASHSCOPE_API_KEY": "阿里云翻译", 
        "UNREAL_MCP_TOKEN": "Unreal Engine插件",
        "OLLAMA_BASE_URL": "Ollama本地模型"
    }
    
    configured_count = 0
    for key_name, description in api_keys.items():
        value = os.getenv(key_name)
        if value and len(value) > 5:
            if not value.startswith("your_") and not value.startswith("sk-"):
                print(f"  ✓ {description}")
                configured_count += 1
            else:
                print(f"  ⚠️ {description} (默认值)")
        else:
            print(f"  - {description} (未配置)")
    
    print(f"📊 配置完成度：{configured_count}/{len(api_keys)}")
    return True


def run_performance_test():
    """运行性能测试"""
    print("\n⚡ 运行性能测试...")
    
    try:
        from core.resource_manager import AIResourceManager
        
        # 测试初始化时间
        start_time = time.time()
        resource_manager = AIResourceManager()
        init_time = time.time() - start_time
        
        print(f"  ⏱️ 资源管理器初始化时间：{init_time:.2f}s")
        
        if init_time > 10:
            print("  ⚠️ 初始化时间较长，可能影响性能")
        else:
            print("  ✅ 初始化时间正常")
        
        # 检查内存使用（如果psutil可用）
        try:
            import psutil
            process = psutil.Process()
            memory_mb = process.memory_info().rss / 1024 / 1024
            print(f"  💾 当前内存使用：{memory_mb:.1f}MB")
            
            if memory_mb > 1000:
                print("  ⚠️ 内存使用较高")
            else:
                print("  ✅ 内存使用正常")
        except ImportError:
            print("  ℹ️ psutil未安装，跳过内存检查")
        
        return True
        
    except Exception as e:
        print(f"❌ 性能测试失败：{str(e)}")
        return False


def generate_test_summary(results):
    """生成测试总结"""
    print("\n" + "="*60)
    print("📊 Local AI Assistant 集成测试总结")
    print("="*60)
    
    passed_tests = sum(1 for r in results if r["success"])
    total_tests = len(results)
    
    print(f"📈 测试总数：{total_tests}")
    print(f"✅ 通过：{passed_tests}")
    print(f"❌ 失败：{total_tests - passed_tests}")
    
    if total_tests > 0:
        success_rate = passed_tests / total_tests
        print(f"📊 成功率：{success_rate:.1%}")
    
    print("\n📋 详细结果：")
    for result in results:
        icon = "✅" if result["success"] else "❌"
        print(f"{icon} {result['name']}")
    
    print("="*60)
    
    # 根据结果给出建议
    if passed_tests == total_tests:
        print("🎉 所有测试通过！项目可以正常使用。")
        return True
    elif passed_tests >= total_tests * 0.8:
        print("⚠️ 大部分测试通过，但有部分功能可能受限。")
        return True
    else:
        print("🚨 多个测试失败，请检查项目配置和依赖。")
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="Local AI Assistant 集成测试")
    parser.add_argument("--verbose", "-v", action="store_true", help="详细输出")
    parser.add_argument("--skip-mcp", action="store_true", help="跳过MCP测试")
    parser.add_argument("--skip-performance", action="store_true", help="跳过性能测试")
    
    args = parser.parse_args()
    
    if args.verbose:
        print("🔧 启用详细输出模式")
    
    print("🧪 Local AI Assistant 集成测试")
    print("="*60)
    
    # 定义测试用例
    test_results = []
    
    # 环境检查
    result = check_environment()
    test_results.append({"name": "环境检查", "success": result})
    
    if not result:
        print("❌ 环境检查失败，终止测试")
        return 1
    
    # 基础功能测试
    result = run_basic_tests()
    test_results.append({"name": "基础功能测试", "success": result})
    
    # MCP配置测试
    if not args.skip_mcp:
        result = run_mcp_config_tests()
        test_results.append({"name": "MCP配置测试", "success": result})
    
    # 工作流测试
    result = run_workflow_tests()
    test_results.append({"name": "工作流测试", "success": result})
    
    # API密钥检查
    result = check_api_keys()
    test_results.append({"name": "API密钥检查", "success": result})
    
    # 性能测试
    if not args.skip_performance:
        result = run_performance_test()
        test_results.append({"name": "性能测试", "success": result})
    
    # 生成总结
    success = generate_test_summary(test_results)
    
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)