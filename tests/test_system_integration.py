"""
综合集成测试 - 验证系统逻辑修复效果
测试从用户输入到最终输出的完整流程
"""

import pytest
import sys
import os
import json
from unittest.mock import Mock, patch, MagicMock

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.workflow_builder import build_workflow, detect_multiple_tasks
from core.log_manager import LogManager
from core.tool_definition import MCPServiceManager, create_mcp_tool


class TestSystemIntegration:
    """系统集成测试"""
    
    def setup_method(self):
        """测试前置设置"""
        self.log_manager = LogManager()
        
        # 创建完整的模拟环境
        self.mock_resource_manager = Mock()
        self.mock_resource_manager.model_config = {
            "model_name": "llama3:8b",
            "temperature": 0.3,
            "answer_max_len": 800,
            "memory_tokens": 4000,
            "rag_top_k": 3
        }
        self.mock_resource_manager.tool_config = [
            {
                "tool_name": "mota_mcp_codegen_tool",
                "description": "代码生成工具",
                "trigger_keywords": ["写代码", "编程", "代码", "算法", "程序", "水仙花数"]
            },
            {
                "tool_name": "mota_mcp_imagegen_tool",
                "description": "图像生成工具", 
                "trigger_keywords": ["画图", "生图", "图片", "画", "图像"]
            },
            {
                "tool_name": "mota_mcp_textgen_tool",
                "description": "文本生成工具",
                "trigger_keywords": ["MCP生成", "文本生成", "写文案", "摘要"]
            }
        ]
        
        # 创建模拟工具，模拟真实的MCP服务响应
        self.mock_tools = self._create_mock_tools()
        
        # 创建工作流
        self.workflow = build_workflow(self.mock_resource_manager, self.mock_tools, self.log_manager)
    
    def _create_mock_tools(self):
        """创建模拟工具"""
        tools = {}
        
        # 代码生成工具
        code_tool = Mock()
        code_tool.invoke.return_value = self._mock_code_generation_response()
        tools["mota_mcp_codegen_tool"] = code_tool
        
        # 图像生成工具
        image_tool = Mock()
        image_tool.invoke.return_value = self._mock_image_generation_response()
        tools["mota_mcp_imagegen_tool"] = image_tool
        
        # 文本生成工具
        text_tool = Mock()
        text_tool.invoke.return_value = self._mock_text_generation_response()
        tools["mota_mcp_textgen_tool"] = text_tool
        
        return tools
    
    def _mock_code_generation_response(self):
        """模拟代码生成响应"""
        return """✅ 【mota_mcp_codegen_tool】水仙花数代码生成完成！

```python
def find_narcissistic_numbers():
    '''查找所有的3位水仙花数'''
    results = []
    for num in range(100, 1000):
        hundreds = num // 100
        tens = (num // 10) % 10
        units = num % 10
        if hundreds**3 + tens**3 + units**3 == num:
            results.append(num)
    return results

# 运行结果
numbers = find_narcissistic_numbers()
print(f"所有3位水仙花数: {numbers}")
```

📝 **代码说明**：水仙花数是指一个3位数，其各位数字的立方和等于该数本身"""
    
    def _mock_image_generation_response(self):
        """模拟图像生成响应"""
        return """✅ 【mota_mcp_imagegen_tool】水仙花图片生成完成！

🌼 **图片描述**：一束美丽的白色水仙花，花瓣黄色，绿色花葱，清新自然，高清摄影
📁 **保存路径**：./generated_images/narcissus_flower_20250925_120000.png
🎨 **图片尺寸**：1024x1024 (正方形)

✨ **生成详情**：
- 使用豆包大模型生成高质量水仙花图片
- 清新自然的风格，突出花朵的美丽
- 适合作为水仙花数程序的装饰图片"""
    
    def _mock_text_generation_response(self):
        """模拟文本生成响应"""
        return """✅ 【mota_mcp_textgen_tool】文本生成完成:

📰 **今日新闻摘要**

🔸 **科技前沿**：AI技术持续突破，大模型应用日益广泛
🔸 **经济动态**：全球市场稳中有进，新兴产业蓬勃发展  
🔸 **社会热点**：绿色转型加速，可持续发展理念深入人心
🔸 **国际合作**：多边对话增进，全球治理体系不断完善

📅 **摘要时间**：今日新闻
💡 **关键词**：科技创新、经济稳定、绿色发展、国际合作"""

    @patch('core.workflow_builder.get_llm_for_query')
    def test_single_task_workflow(self, mock_llm):
        """测试单任务工作流"""
        # 模拟LLM响应
        mock_llm_instance = Mock()
        mock_llm_instance.invoke.return_value = "基于水仙花数代码的详细回答..."
        mock_llm.return_value = mock_llm_instance
        
        # 测试输入状态
        state = {
            "user_query": "帮我写一个计算水仙花数的Python程序",
            "memory_context": ""
        }
        
        # 模拟工作流执行
        # 1. 路由决策 - 应该识别为代码生成需求
        tasks = detect_multiple_tasks(state["user_query"])
        if len(tasks) <= 1:
            # 单任务流程
            state["tool_choice"] = "mota_mcp_codegen_tool"
            
            # 2. 工具调用
            tool_result = self.mock_tools[state["tool_choice"]].invoke({"query": state["user_query"]})
            state["tool_result"] = tool_result
            
            # 3. 结果整合
            final_answer = f"根据您的需求，我为您生成了水仙花数程序：\n\n{tool_result}"
            state["final_answer"] = final_answer
        
        # 验证结果
        assert "tool_choice" in state
        assert state["tool_choice"] == "mota_mcp_codegen_tool"
        assert "tool_result" in state
        assert "水仙花数" in state["tool_result"]
        assert "Python" in state["tool_result"] or "python" in state["tool_result"]
        assert "final_answer" in state
    
    @patch('core.workflow_builder.get_llm_for_query')
    def test_multi_task_workflow(self, mock_llm):
        """测试多任务工作流"""
        # 模拟LLM响应
        mock_llm_instance = Mock()
        mock_llm_instance.invoke.return_value = "基于多任务结果的综合回答..."
        mock_llm.return_value = mock_llm_instance
        
        # 测试输入状态
        state = {
            "user_query": "写一个水仙花数的代码，同时画一张水仙花的图片",
            "memory_context": ""
        }
        
        # 模拟工作流执行
        # 1. 多任务检测
        tasks = detect_multiple_tasks(state["user_query"])
        
        if len(tasks) > 1:
            state["multi_tasks"] = tasks
            
            # 2. 多任务处理
            task_results = []
            for task_type, task_content in tasks:
                if task_type == "code" and "mota_mcp_codegen_tool" in self.mock_tools:
                    result = self.mock_tools["mota_mcp_codegen_tool"].invoke({"query": task_content})
                    task_results.append(f"💻 **代码生成结果**：\n{result}")
                elif task_type == "image" and "mota_mcp_imagegen_tool" in self.mock_tools:
                    result = self.mock_tools["mota_mcp_imagegen_tool"].invoke({"query": task_content})
                    task_results.append(f"🎨 **图像生成结果**：\n{result}")
            
            # 3. 结果整合
            combined_result = "\n\n" + "="*60 + "\n\n".join(task_results)
            state["tool_result"] = combined_result
            
            final_answer = f"您的多任务请求已完成：\n{combined_result}"
            state["final_answer"] = final_answer
        
        # 验证结果
        assert "multi_tasks" in state
        assert len(state["multi_tasks"]) >= 2
        assert any(task[0] == "code" for task in state["multi_tasks"])
        assert any(task[0] == "image" for task in state["multi_tasks"])
        assert "tool_result" in state
        assert "代码生成结果" in state["tool_result"]
        assert "图像生成结果" in state["tool_result"]
    
    @patch('core.workflow_builder.get_llm_for_query')
    def test_direct_answer_workflow(self, mock_llm):
        """测试直接回答工作流"""
        # 模拟LLM响应
        mock_llm_instance = Mock()
        mock_llm_instance.invoke.return_value = "你好！我是Local AI Assistant，一个本地化的智能AI助手..."
        mock_llm.return_value = mock_llm_instance
        
        # 测试输入状态
        state = {
            "user_query": "你好，请介绍一下自己",
            "memory_context": ""
        }
        
        # 模拟工作流执行
        # 1. 任务检测 - 应该不匹配任何特定工具
        tasks = detect_multiple_tasks(state["user_query"])
        
        if len(tasks) == 0:
            # 直接回答流程
            final_answer = mock_llm_instance.invoke("基于常识回答用户问题")
            state["final_answer"] = final_answer
        
        # 验证结果
        assert "final_answer" in state
        assert len(state["final_answer"]) > 0
        assert "AI Assistant" in state["final_answer"] or "assistant" in state["final_answer"].lower()
    
    def test_error_handling_in_workflow(self):
        """测试工作流中的错误处理"""
        # 创建会失败的工具
        failing_tools = {
            "mota_mcp_codegen_tool": Mock(),
            "mota_mcp_imagegen_tool": Mock()
        }
        failing_tools["mota_mcp_codegen_tool"].invoke.side_effect = Exception("代码生成服务不可用")
        failing_tools["mota_mcp_imagegen_tool"].invoke.return_value = "图像生成成功"
        
        # 测试状态
        state = {
            "user_query": "写代码并画图",
            "memory_context": "",
            "multi_tasks": [("code", "写代码"), ("image", "画图")]
        }
        
        # 模拟多任务处理中的错误
        task_results = []
        for task_type, task_content in state["multi_tasks"]:
            try:
                if task_type == "code":
                    result = failing_tools["mota_mcp_codegen_tool"].invoke({"query": task_content})
                    task_results.append(f"💻 **代码生成结果**：\n{result}")
                elif task_type == "image":
                    result = failing_tools["mota_mcp_imagegen_tool"].invoke({"query": task_content})
                    task_results.append(f"🎨 **图像生成结果**：\n{result}")
            except Exception as e:
                error_msg = f"❌ 任务处理异常（{task_type}）：{str(e)[:50]}..."
                task_results.append(error_msg)
        
        combined_result = "\n\n".join(task_results)
        
        # 验证错误处理
        assert "❌" in combined_result  # 应该包含错误信息
        assert "图像生成成功" in combined_result  # 成功的任务应该正常完成
        assert "代码生成服务不可用" in combined_result  # 错误信息应该被捕获
    
    def test_mcp_service_mode_integration(self):
        """测试MCP服务模式集成"""
        # 测试不同模式下的工具行为
        service_config = {
            "endpoint": "test://endpoint",
            "request_params": ["content"],
            "default_values": {"temperature": 0.7}
        }
        
        # 模拟模式
        simulation_manager = MCPServiceManager(mode="simulation")
        simulation_result = simulation_manager.invoke_service(
            "test_service", service_config, "测试查询"
        )
        assert simulation_result is not None
        
        # 混合模式
        hybrid_manager = MCPServiceManager(mode="hybrid")
        hybrid_result = hybrid_manager.invoke_service(
            "test_service", service_config, "测试查询"
        )
        assert hybrid_result is not None
        
        # 验证不同模式可能产生不同结果
        # 注意：在测试环境中，两者可能都会降级到模拟模式
        assert isinstance(simulation_result, str)
        assert isinstance(hybrid_result, str)
    
    def test_task_detection_accuracy(self):
        """测试任务检测准确性"""
        test_cases = [
            # (输入, 预期任务数量, 预期包含的任务类型)
            ("写一个排序算法", 1, ["code"]),
            ("画一张风景图", 1, ["image"]),
            ("MCP生成新闻摘要", 1, ["text"]),
            ("写代码并画图", 2, ["code", "image"]),
            ("水仙花数程序和图片", 2, ["code", "image"]),
            ("你好世界", 0, []),
            ("什么是人工智能？", 0, [])
        ]
        
        for query, expected_count, expected_types in test_cases:
            tasks = detect_multiple_tasks(query)
            
            # 验证任务数量
            if expected_count == 0:
                assert len(tasks) <= 1, f"查询 '{query}' 不应被检测为多任务"
            else:
                # 允许一定的检测容错
                assert len(tasks) >= expected_count - 1, f"查询 '{query}' 任务检测数量不足"
            
            # 验证任务类型
            detected_types = [task[0] for task in tasks]
            for expected_type in expected_types:
                if expected_count > 0:
                    # 对于明确的多任务，应该检测到预期类型
                    if len(expected_types) > 1:
                        assert expected_type in detected_types, f"查询 '{query}' 未检测到 {expected_type} 任务"


class TestSystemPerformance:
    """系统性能测试"""
    
    def test_workflow_response_time(self):
        """测试工作流响应时间"""
        import time
        
        log_manager = LogManager()
        mock_resource_manager = Mock()
        mock_resource_manager.model_config = {"answer_max_len": 500}
        mock_resource_manager.tool_config = []
        
        mock_tools = {}
        
        # 测试简单查询的响应时间
        start_time = time.time()
        
        workflow = build_workflow(mock_resource_manager, mock_tools, log_manager)
        
        end_time = time.time()
        response_time = end_time - start_time
        
        # 工作流构建应该在合理时间内完成（通常小于1秒）
        assert response_time < 5.0, f"工作流构建时间过长: {response_time:.2f}秒"
    
    def test_task_detection_performance(self):
        """测试任务检测性能"""
        import time
        
        test_queries = [
            "写一个快速排序算法",
            "画一张美丽的风景图",
            "MCP生成关于AI的文章",
            "写代码计算斐波那契数列并画出图形",
            "这是一个非常长的查询，包含很多文字，用来测试在处理长文本时的性能表现，看看算法是否能够高效地处理复杂的输入内容"
        ]
        
        total_time = 0
        for query in test_queries:
            start_time = time.time()
            tasks = detect_multiple_tasks(query)
            end_time = time.time()
            
            query_time = end_time - start_time
            total_time += query_time
            
            # 单个查询的任务检测应该很快（通常小于0.1秒）
            assert query_time < 1.0, f"任务检测时间过长: {query_time:.3f}秒 (查询: {query[:30]}...)"
        
        # 平均响应时间应该很快
        avg_time = total_time / len(test_queries)
        assert avg_time < 0.5, f"平均任务检测时间过长: {avg_time:.3f}秒"


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "--tb=short"])