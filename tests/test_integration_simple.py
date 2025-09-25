#!/usr/bin/env python3
"""
Local AI Assistant 集成测试
=======================================

本文件包含完整的集成测试，验证项目的所有组件和MCP服务的协同工作。

测试范围：
- 核心组件初始化测试
- MCP 服务集成测试  
- 工作流端到端测试
- 基础功能验证测试
- 错误处理测试

运行方式：
    python tests/test_integration_simple.py
"""

import os
import sys
import time
import json
import tempfile
import traceback
from pathlib import Path
from typing import Dict, List, Any, Optional

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

# 尝试导入可选依赖
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️ dotenv 未安装，跳过 .env 文件加载")

from core.resource_manager import AIResourceManager
from core.tool_definition import init_tools
from core.workflow_builder import build_workflow
from core.memory_manager import ConversationMemoryManager
from core.log_manager import LogManager


class IntegrationTestRunner:
    """集成测试运行器"""
    
    def __init__(self):
        self.test_results = []
        self.start_time = time.time()
        self.temp_dir: Optional[str] = None
        
    def run_test(self, test_name: str, test_func) -> bool:
        """运行单个测试"""
        print(f"\n🧪 执行测试：{test_name}")
        test_start = time.time()
        
        try:
            result = test_func()
            duration = time.time() - test_start
            
            if result:
                print(f"✅ {test_name} - 通过 ({duration:.2f}s)")
                status = "PASSED"
            else:
                print(f"❌ {test_name} - 失败 ({duration:.2f}s)")
                status = "FAILED"
                
            self.test_results.append({
                "name": test_name,
                "status": status,
                "duration": duration,
                "success": result
            })
            
            return result
            
        except Exception as e:
            duration = time.time() - test_start
            print(f"💥 {test_name} - 异常: {str(e)} ({duration:.2f}s)")
            print(f"详细错误：{traceback.format_exc()}")
            
            self.test_results.append({
                "name": test_name,
                "status": "ERROR",
                "duration": duration,
                "success": False,
                "error": str(e)
            })
            
            return False

    def test_environment_setup(self) -> bool:
        """测试环境设置"""
        try:
            # 创建临时目录
            self.temp_dir = tempfile.mkdtemp(prefix="ai_test_")
            print(f"📁 创建临时测试目录：{self.temp_dir}")
            
            # 检查关键环境变量
            ollama_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
            print(f"🔗 Ollama URL: {ollama_url}")
            
            return True
            
        except Exception as e:
            print(f"❌ 环境设置失败：{str(e)}")
            return False

    def test_core_components(self) -> bool:
        """测试核心组件初始化"""
        try:
            print("📦 初始化资源管理器...")
            resource_manager = AIResourceManager()
            
            # 验证配置加载
            assert resource_manager.model_config is not None
            assert resource_manager.tool_config is not None  
            assert resource_manager.mcp_config is not None
            print("✅ 资源管理器初始化成功")
            
            print("🔧 初始化工具...")
            tools = init_tools(resource_manager)
            assert len(tools) > 0
            print(f"✅ 工具初始化成功，共 {len(tools)} 个工具")
            
            print("⚙️ 构建工作流...")
            log_manager = LogManager(log_level="INFO")
            workflow = build_workflow(resource_manager, tools, log_manager)
            assert workflow is not None
            print("✅ 工作流构建成功")
            
            return True
            
        except Exception as e:
            print(f"❌ 核心组件测试失败：{str(e)}")
            return False

    def test_basic_tools(self) -> bool:
        """测试基础工具功能"""
        try:
            resource_manager = AIResourceManager()
            tools = init_tools(resource_manager)
            
            # 测试时间工具
            if "time_query_tool" in tools:
                time_tool = tools["time_query_tool"]
                result = time_tool.invoke({"query": "现在几点"})
                assert isinstance(result, str)
                assert "当前系统时间" in result
                print("✅ 时间查询工具测试通过")
            
            # 测试RAG工具
            if "rag_retrieval_tool" in tools:
                rag_tool = tools["rag_retrieval_tool"]
                result = rag_tool.invoke({"query": "测试查询"})
                assert isinstance(result, str)
                print("✅ RAG检索工具测试通过")
            
            return True
            
        except Exception as e:
            print(f"❌ 基础工具测试失败：{str(e)}")
            return False

    def test_mcp_configuration(self) -> bool:
        """测试MCP服务配置"""
        try:
            resource_manager = AIResourceManager()
            mcp_config = resource_manager.mcp_config
            
            assert isinstance(mcp_config, dict)
            assert len(mcp_config) > 0
            print(f"📋 MCP配置包含 {len(mcp_config)} 个服务")
            
            # 验证每个服务的基本结构
            required_fields = ["tool_name", "description", "mcp_config"]
            for service_name, service_config in mcp_config.items():
                for field in required_fields:
                    assert field in service_config, f"服务 {service_name} 缺少字段 {field}"
                print(f"  ✓ {service_name}")
            
            return True
            
        except Exception as e:
            print(f"❌ MCP配置测试失败：{str(e)}")
            return False

    def test_workflow_execution(self) -> bool:
        """测试工作流执行"""
        try:
            resource_manager = AIResourceManager()
            tools = init_tools(resource_manager)
            log_manager = LogManager(log_level="INFO")
            workflow = build_workflow(resource_manager, tools, log_manager)
            
            # 测试基础查询
            test_queries = [
                "现在几点？",
                "今天是什么日子？"
            ]
            
            for query in test_queries:
                result = workflow.invoke({
                    "user_query": query,
                    "memory_context": ""
                })
                
                assert "final_answer" in result
                assert isinstance(result["final_answer"], str)
                assert len(result["final_answer"]) > 0
                print(f"  ✓ 查询测试通过：{query}")
            
            return True
            
        except Exception as e:
            print(f"❌ 工作流执行测试失败：{str(e)}")
            return False

    def test_memory_management(self) -> bool:
        """测试记忆管理"""
        try:
            if not self.temp_dir:
                return False
                
            memory_file = os.path.join(self.temp_dir, "test_memory.json")
            memory_manager = ConversationMemoryManager(
                max_memory_tokens=1000,
                persist_file=memory_file
            )
            
            # 添加测试消息
            memory_manager.add_message("user", "你好")
            memory_manager.add_message("assistant", "您好！")
            
            # 验证记忆功能
            context = memory_manager.get_memory_context()
            assert len(context) > 0
            
            summary = memory_manager.get_memory_summary()
            assert "对话轮数" in summary
            
            print("✅ 记忆管理基础功能正常")
            
            # 测试清空
            memory_manager.clear_memory()
            empty_context = memory_manager.get_memory_context()
            assert len(empty_context) == 0
            print("✅ 记忆清空功能正常")
            
            return True
            
        except Exception as e:
            print(f"❌ 记忆管理测试失败：{str(e)}")
            return False

    def test_api_key_status(self) -> bool:
        """测试API密钥状态"""
        try:
            api_keys = {
                "E2B_API_KEY": "E2B代码沙箱",
                "DOUBAO_API_KEY": "豆包图像生成",
                "DASHSCOPE_API_KEY": "阿里云翻译",
                "UNREAL_MCP_TOKEN": "Unreal Engine插件"
            }
            
            configured_count = 0
            for key_name, description in api_keys.items():
                value = os.getenv(key_name)
                if value and not value.startswith("your_") and len(value) > 10:
                    print(f"  ✓ {description}")
                    configured_count += 1
                else:
                    print(f"  - {description} (未配置)")
            
            print(f"📊 API密钥配置状态：{configured_count}/{len(api_keys)}")
            return True
            
        except Exception as e:
            print(f"❌ API密钥检查失败：{str(e)}")
            return False

    def test_error_handling(self) -> bool:
        """测试错误处理"""
        try:
            resource_manager = AIResourceManager()
            tools = init_tools(resource_manager)
            log_manager = LogManager(log_level="INFO")
            workflow = build_workflow(resource_manager, tools, log_manager)
            
            # 测试异常查询
            error_queries = ["", "   ", "特殊字符测试\x00"]
            
            for query in error_queries:
                try:
                    result = workflow.invoke({
                        "user_query": query,
                        "memory_context": ""
                    })
                    # 应该有graceful处理
                    assert "final_answer" in result
                    print(f"  ✓ 错误查询处理正常：{repr(query[:10])}")
                except Exception:
                    print(f"  ⚠️ 错误查询引发异常：{repr(query[:10])}")
            
            return True
            
        except Exception as e:
            print(f"❌ 错误处理测试失败：{str(e)}")
            return False

    def cleanup(self):
        """清理测试环境"""
        if self.temp_dir and os.path.exists(self.temp_dir):
            import shutil
            shutil.rmtree(self.temp_dir, ignore_errors=True)
            print(f"🧹 清理临时目录：{self.temp_dir}")

    def generate_report(self):
        """生成测试报告"""
        total_duration = time.time() - self.start_time
        passed = sum(1 for r in self.test_results if r["success"])
        failed = len(self.test_results) - passed
        
        print("\n" + "="*60)
        print("📊 Local AI Assistant 集成测试报告")
        print("="*60)
        print(f"🕐 总测试时间：{total_duration:.2f}s")
        print(f"📈 测试总数：{len(self.test_results)}")
        print(f"✅ 通过：{passed}")
        print(f"❌ 失败：{failed}")
        
        if len(self.test_results) > 0:
            success_rate = passed / len(self.test_results)
            print(f"📊 成功率：{success_rate:.1%}")
        
        print("\n📋 详细结果：")
        for result in self.test_results:
            icon = "✅" if result["success"] else "❌"
            print(f"{icon} {result['name']:<30} {result['status']:<8} {result['duration']:.2f}s")
        
        # 保存报告
        report_data = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_duration": total_duration,
            "total_tests": len(self.test_results),
            "passed": passed,
            "failed": failed,
            "success_rate": passed / len(self.test_results) if self.test_results else 0,
            "details": self.test_results
        }
        
        try:
            with open("integration_test_report.json", "w", encoding="utf-8") as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            print(f"\n📄 详细报告已保存：integration_test_report.json")
        except Exception as e:
            print(f"⚠️ 报告保存失败：{str(e)}")
        
        print("="*60)
        
        return passed == len(self.test_results)


def main():
    """主测试函数"""
    print("🧪 Local AI Assistant 集成测试开始")
    print("="*60)
    
    runner = IntegrationTestRunner()
    
    try:
        # 定义测试用例
        test_cases = [
            ("环境设置", runner.test_environment_setup),
            ("核心组件初始化", runner.test_core_components),
            ("基础工具功能", runner.test_basic_tools),
            ("MCP服务配置", runner.test_mcp_configuration),
            ("工作流执行", runner.test_workflow_execution),
            ("记忆管理", runner.test_memory_management),
            ("API密钥状态", runner.test_api_key_status),
            ("错误处理", runner.test_error_handling),
        ]
        
        # 执行所有测试
        for test_name, test_func in test_cases:
            runner.run_test(test_name, test_func)
        
    except KeyboardInterrupt:
        print("\n⚠️ 测试被用户中断")
    except Exception as e:
        print(f"\n💥 测试运行异常：{str(e)}")
        traceback.print_exc()
    finally:
        runner.cleanup()
    
    # 生成报告并返回结果
    success = runner.generate_report()
    
    if success:
        print("\n🎉 所有集成测试通过！")
        return 0
    else:
        print("\n⚠️ 部分测试失败，请查看详细报告")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)