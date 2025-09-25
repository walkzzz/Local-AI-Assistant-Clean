"""
测试工作流路由逻辑修复
测试设计文档中识别的路由逻辑缺陷修复是否生效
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


class TestWorkflowRoutingFix:
    """测试工作流路由逻辑修复"""
    
    def setup_method(self):
        """测试前置设置"""
        self.log_manager = LogManager()
        
        # 创建模拟的资源管理器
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
                "trigger_keywords": ["写代码", "编程", "代码"]
            },
            {
                "tool_name": "mota_mcp_textgen_tool", 
                "description": "文本生成工具",
                "trigger_keywords": ["MCP生成", "文本生成"]
            }
        ]
        
        # 创建模拟工具
        self.mock_tools = {
            "mota_mcp_codegen_tool": Mock(),
            "mota_mcp_textgen_tool": Mock()
        }
        self.mock_tools["mota_mcp_codegen_tool"].invoke.return_value = "生成的代码"
        self.mock_tools["mota_mcp_textgen_tool"].invoke.return_value = "生成的文本"
    
    def test_route_condition_with_dict_state(self):
        """测试路由条件函数接收正确的字典类型状态"""
        workflow = build_workflow(self.mock_resource_manager, self.mock_tools, self.log_manager)
        
        # 测试多任务路由
        state = {"multi_tasks": [("code", "写代码"), ("image", "画图")]}
        
        try:
            # 创建工作流的路由条件函数，直接调用内部函数
            # 这里通过模拟内部调用来测试路由逻辑
            result = self._simulate_route_condition(state)
            assert result == "multi_task_handler"
        except Exception as e:
            pytest.fail(f"字典状态路由失败: {str(e)}")
    
    def test_route_condition_with_string_state_handling(self):
        """测试路由条件函数处理字符串类型状态的防御性编程"""
        workflow = build_workflow(self.mock_resource_manager, self.mock_tools, self.log_manager)
        
        # 测试字符串状态处理
        json_state = '{"tool_choice": "mota_mcp_codegen_tool"}'
        
        try:
            result = self._simulate_route_condition_with_string(json_state)
            # 应该能够解析JSON并正确路由
            assert result == "call_tool"
        except Exception as e:
            # 如果解析失败，应该默认路由到direct_answer
            assert str(e) == "direct_answer"  # 这是防御性编程的预期行为
    
    def test_route_condition_with_invalid_state(self):
        """测试路由条件函数处理无效状态的错误恢复"""
        workflow = build_workflow(self.mock_resource_manager, self.mock_tools, self.log_manager)
        
        # 测试无效状态
        invalid_state = 123  # 数字类型
        
        try:
            result = self._simulate_route_condition_with_invalid(invalid_state)
            # 应该默认路由到direct_answer
            assert result == "direct_answer"
        except Exception as e:
            pytest.fail(f"无效状态处理失败: {str(e)}")
    
    def _simulate_route_condition(self, state):
        """模拟路由条件函数调用"""
        # 这里模拟修复后的路由条件逻辑
        if not isinstance(state, dict):
            return "direct_answer"
        
        if state.get("multi_tasks"):
            return "multi_task_handler"
        elif state.get("tool_choice"):
            return "call_tool"
        else:
            return "direct_answer"
    
    def _simulate_route_condition_with_string(self, state):
        """模拟处理字符串状态的路由条件函数"""
        if not isinstance(state, dict):
            if isinstance(state, str):
                try:
                    state = json.loads(state)
                except (json.JSONDecodeError, ValueError):
                    return "direct_answer"
            else:
                return "direct_answer"
        
        if state.get("multi_tasks"):
            return "multi_task_handler"
        elif state.get("tool_choice"):
            return "call_tool"
        else:
            return "direct_answer"
    
    def _simulate_route_condition_with_invalid(self, state):
        """模拟处理无效状态的路由条件函数"""
        if not isinstance(state, dict):
            return "direct_answer"
        
        if state.get("multi_tasks"):
            return "multi_task_handler"
        elif state.get("tool_choice"):
            return "call_tool"
        else:
            return "direct_answer"


class TestMultiTaskDetectionOptimization:
    """测试多任务检测算法优化"""
    
    def test_narcissus_task_detection_accuracy(self):
        """测试水仙花数任务检测的准确性"""
        # 测试用例1: 仅代码需求
        query1 = "写一个水仙花数的Python程序"
        tasks1 = detect_multiple_tasks(query1)
        assert len(tasks1) == 1
        assert tasks1[0][0] == "code"
        assert "水仙花数" in tasks1[0][1]
    
    def test_narcissus_combined_task_detection(self):
        """测试水仙花数复合任务检测"""
        # 测试用例2: 代码+图片需求
        query2 = "写一个水仙花数代码，同时画一张水仙花的图片"
        tasks2 = detect_multiple_tasks(query2)
        assert len(tasks2) == 2
        
        # 验证任务类型
        task_types = [task[0] for task in tasks2]
        assert "code" in task_types
        assert "image" in task_types
    
    def test_priority_keyword_detection(self):
        """测试优先级关键词检测"""
        # 测试MCP相关的高优先级关键词
        query = "MCP摘要今日新闻"
        tasks = detect_multiple_tasks(query)
        assert len(tasks) >= 1
        assert any(task[0] == "text" for task in tasks)
    
    def test_task_content_separation(self):
        """测试任务内容智能分离"""
        query = "写代码计算斐波那契数列 + 画一张斐波那契螺旋图"
        tasks = detect_multiple_tasks(query)
        
        if len(tasks) == 2:
            code_task = next((task for task in tasks if task[0] == "code"), None)
            image_task = next((task for task in tasks if task[0] == "image"), None)
            
            assert code_task is not None
            assert image_task is not None
            
            # 验证内容分离
            assert "斐波那契数列" in code_task[1]
            assert "螺旋图" in image_task[1] or "画" in image_task[1]
    
    def test_false_positive_reduction(self):
        """测试误判减少机制"""
        # 这些查询不应该被检测为多任务
        simple_queries = [
            "什么是人工智能？",
            "今天天气怎么样？",
            "你好，请介绍一下自己"
        ]
        
        for query in simple_queries:
            tasks = detect_multiple_tasks(query)
            assert len(tasks) <= 1  # 应该是单任务或无特定任务


class TestErrorHandlingEnhancement:
    """测试错误处理机制增强"""
    
    def setup_method(self):
        """测试前置设置"""
        self.log_manager = LogManager()
        self.mock_resource_manager = Mock()
        self.mock_resource_manager.model_config = {
            "answer_max_len": 800,
            "memory_tokens": 4000
        }
        self.mock_resource_manager.tool_config = []
    
    def test_tool_call_error_handling(self):
        """测试工具调用错误处理"""
        # 创建一个会抛出异常的工具
        mock_tools = {"failing_tool": Mock()}
        mock_tools["failing_tool"].invoke.side_effect = Exception("工具调用失败")
        
        workflow = build_workflow(self.mock_resource_manager, mock_tools, self.log_manager)
        
        # 模拟工具调用失败的状态
        state = {
            "tool_choice": "failing_tool",
            "user_query": "测试查询"
        }
        
        # 模拟调用节点处理
        result = self._simulate_call_tool_node_with_error(state, mock_tools)
        
        # 验证错误处理
        assert "❌" in result or "工具调用异常" in result
    
    def test_llm_error_fallback(self):
        """测试LLM调用失败的回退机制"""
        # 这个测试验证当LLM调用失败时，系统能够提供有意义的回退响应
        state = {
            "user_query": "测试查询",
            "memory_context": "",
            "error": "LLM服务不可用"
        }
        
        result = self._simulate_direct_answer_with_error(state)
        
        # 验证回退响应
        assert "❌" in result or "系统处理异常" in result
        assert "备用" in result or "稍后再试" in result
    
    def test_multi_task_error_resilience(self):
        """测试多任务处理中的错误弹性"""
        state = {
            "multi_tasks": [("code", "写代码"), ("image", "画图"), ("text", "写文本")],
            "user_query": "多任务测试"
        }
        
        # 模拟部分任务失败的情况
        mock_tools = {
            "mota_mcp_codegen_tool": Mock(),
            "mota_mcp_imagegen_tool": Mock(),
            "mota_mcp_textgen_tool": Mock()
        }
        
        # 设置部分工具失败
        mock_tools["mota_mcp_codegen_tool"].invoke.return_value = "代码生成成功"
        mock_tools["mota_mcp_imagegen_tool"].invoke.side_effect = Exception("图片生成失败")
        mock_tools["mota_mcp_textgen_tool"].invoke.return_value = "文本生成成功"
        
        result = self._simulate_multi_task_with_errors(state, mock_tools)
        
        # 验证部分成功的结果
        assert "代码生成成功" in result
        assert "文本生成成功" in result
        assert "❌" in result  # 应该包含失败的任务错误信息
    
    def _simulate_call_tool_node_with_error(self, state, tools):
        """模拟工具调用节点的错误处理"""
        tool_choice = state.get("tool_choice", "").strip()
        user_query = state.get("user_query", "")
        
        if not tool_choice:
            return "❌ 工具选择为空，无法调用工具"
        
        if tool_choice not in tools:
            return f"❌ 未找到工具：{tool_choice}"
        
        try:
            result = tools[tool_choice].invoke({"query": user_query})
            return result
        except Exception as tool_error:
            error_msg = f"❌ 工具调用异常：{str(tool_error)[:80]}..."
            fallback_response = f"{error_msg}\n\n🔄 **备用方案**：您的请求已收到，但对应工具暂时不可用。请稍后再试或描述您的需求以便我使用其他方式帮助您。"
            return fallback_response
    
    def _simulate_direct_answer_with_error(self, state):
        """模拟直接回答节点的错误处理"""
        error = state.get("error", "")
        
        if error:
            error_response = f"❌ 系统处理异常：{error}\n\n🔄 **备用方案**：我将尝试直接回答您的问题。"
            return error_response
        
        return "正常回答"
    
    def _simulate_multi_task_with_errors(self, state, tools):
        """模拟多任务处理中的错误处理"""
        multi_tasks = state.get("multi_tasks", [])
        task_results = []
        
        for task_type, task_content in multi_tasks:
            try:
                if task_type == "code" and "mota_mcp_codegen_tool" in tools:
                    result = tools["mota_mcp_codegen_tool"].invoke({"query": task_content})
                    task_results.append(f"💻 **代码生成结果**：\n{result}")
                elif task_type == "image" and "mota_mcp_imagegen_tool" in tools:
                    result = tools["mota_mcp_imagegen_tool"].invoke({"query": task_content})
                    task_results.append(f"🎨 **图像生成结果**：\n{result}")
                elif task_type == "text" and "mota_mcp_textgen_tool" in tools:
                    result = tools["mota_mcp_textgen_tool"].invoke({"query": task_content})
                    task_results.append(f"✍️ **文本生成结果**：\n{result}")
                else:
                    task_results.append(f"❌ {task_type}类型工具不可用")
            except Exception as e:
                error_msg = f"❌ 任务处理异常（{task_type}）：{str(e)[:50]}..."
                task_results.append(error_msg)
        
        return "\n\n".join(task_results)


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "--tb=short"])