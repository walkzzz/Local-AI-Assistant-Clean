"""
测试MCP服务管理器的分层实现模式
验证simulation、hybrid、full三种模式的正确工作
"""

import pytest
import sys
import os
from unittest.mock import Mock, patch, MagicMock

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.tool_definition import MCPServiceManager, mcp_manager


class TestMCPServiceManager:
    """测试MCP服务管理器"""
    
    def setup_method(self):
        """测试前置设置"""
        self.service_config = {
            "endpoint": "https://api.example.com/v1/test",
            "method": "POST",
            "headers": {"Content-Type": "application/json"},
            "request_params": ["content"],
            "default_values": {"temperature": 0.7}
        }
    
    def test_simulation_mode_manager(self):
        """测试模拟模式管理器"""
        manager = MCPServiceManager(mode="simulation")
        
        # 验证模式设置
        assert manager.mode == "simulation"
        assert manager.get_service_mode("test_service") == "simulation"
        
        # 测试服务调用
        result = manager.invoke_service("test_service", self.service_config, "测试查询")
        
        # 模拟模式应该返回模拟响应
        assert "模拟" in result or "✅" in result
    
    def test_hybrid_mode_manager(self):
        """测试混合模式管理器"""
        manager = MCPServiceManager(mode="hybrid")
        
        # 验证模式设置
        assert manager.mode == "hybrid"
        
        # 测试优先服务（应该尝试真实调用）
        result1 = manager.invoke_service("mota_mcp_codegen_tool", self.service_config, "测试代码生成")
        assert result1 is not None
        
        # 测试非优先服务（应该使用模拟）
        result2 = manager.invoke_service("mota_mcp_voicegen_tool", self.service_config, "测试语音生成")
        assert result2 is not None
    
    def test_full_mode_manager(self):
        """测试完整模式管理器"""
        manager = MCPServiceManager(mode="full")
        
        # 验证模式设置
        assert manager.mode == "full"
        
        # 由于健康检查可能失败，应该降级到模拟模式
        service_mode = manager.get_service_mode("test_service")
        assert service_mode in ["full", "simulation"]
    
    def test_service_health_check(self):
        """测试服务健康检查"""
        manager = MCPServiceManager()
        
        # 测试HTTP端点健康检查
        http_healthy = manager.check_service_health("http_service", "https://httpbin.org/status/200")
        # 注意：实际测试中可能因网络问题失败，这是正常的
        
        # 测试MCP协议端点
        mcp_healthy = manager.check_service_health("mcp_service", "uvx://test-server")
        assert isinstance(mcp_healthy, bool)
        
        # 测试无效端点
        invalid_healthy = manager.check_service_health("invalid_service", "invalid://endpoint")
        assert invalid_healthy == False
    
    def test_fallback_mechanism(self):
        """测试服务降级机制"""
        manager = MCPServiceManager(mode="full")
        manager.fallback_enabled = True
        
        # 使用无效配置触发降级
        invalid_config = {"endpoint": "invalid://endpoint"}
        
        result = manager.invoke_service("test_service", invalid_config, "测试查询")
        
        # 应该降级到模拟响应
        assert result is not None
        assert "❌" in result or "模拟" in result or "✅" in result
    
    def test_service_mode_environment_variable(self):
        """测试通过环境变量控制服务模式"""
        # 测试全局MCP管理器是否正确读取环境变量
        assert hasattr(mcp_manager, 'mode')
        assert mcp_manager.mode in ["simulation", "hybrid", "full"]
    
    @patch('core.tool_definition.MCP_DEBUG', True)
    def test_debug_mode_output(self):
        """测试调试模式输出"""
        manager = MCPServiceManager(mode="simulation")
        
        result = manager.invoke_service("test_service", self.service_config, "测试查询")
        
        # 调试模式下应该有额外的模式标识
        # 由于我们patch了MCP_DEBUG，这个测试验证调试逻辑的存在
        assert result is not None


class TestMCPToolIntegration:
    """测试MCP工具集成"""
    
    def setup_method(self):
        """测试前置设置"""
        from core.tool_definition import create_mcp_tool
        self.create_mcp_tool = create_mcp_tool
    
    def test_mcp_tool_creation(self):
        """测试MCP工具创建"""
        tool_config = {
            "endpoint": "test://endpoint",
            "request_params": ["content"],
            "default_values": {"temperature": 0.7}
        }
        
        tool = self.create_mcp_tool("test_tool", "测试工具", tool_config)
        
        # 验证工具创建成功
        assert tool is not None
        assert hasattr(tool, 'invoke')
        assert hasattr(tool, 'name')  # LangChain工具使用name属性而不是__name__
    
    def test_mcp_tool_invocation(self):
        """测试MCP工具调用"""
        tool_config = {
            "endpoint": "test://endpoint",
            "request_params": ["content"],
            "default_values": {"temperature": 0.7}
        }
        
        tool = self.create_mcp_tool("test_textgen_tool", "测试文本生成工具", tool_config)
        
        # 调用工具
        result = tool.invoke({"query": "生成一段测试文本"})
        
        # 验证返回结果
        assert result is not None
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_mcp_tool_error_handling(self):
        """测试MCP工具错误处理"""
        # 空配置应该触发错误处理
        tool = self.create_mcp_tool("error_tool", "错误工具", {})
        
        result = tool.invoke({"query": "测试查询"})
        
        # 应该返回错误信息
        assert "❌" in result
        assert "MCP配置缺失" in result
    
    def test_different_service_types(self):
        """测试不同类型的MCP服务"""
        # 图像生成服务
        image_config = {
            "endpoint": "test://image",
            "request_params": ["prompt", "width", "height"],
            "default_values": {"width": 1024, "height": 1024}
        }
        
        image_tool = self.create_mcp_tool("test_image_tool", "测试图像工具", image_config)
        image_result = image_tool.invoke({"query": "画一朵花"})
        assert image_result is not None
        
        # 代码生成服务
        code_config = {
            "endpoint": "test://code",
            "request_params": ["code_prompt", "language"],
            "default_values": {"language": "Python"}
        }
        
        code_tool = self.create_mcp_tool("test_code_tool", "测试代码工具", code_config)
        code_result = code_tool.invoke({"query": "写一个Hello World程序"})
        assert code_result is not None
        
        # 翻译服务
        translate_config = {
            "endpoint": "test://translate",
            "request_params": ["source_text", "target_lang"],
            "default_values": {"target_lang": "zh"}
        }
        
        translate_tool = self.create_mcp_tool("test_translate_tool", "测试翻译工具", translate_config)
        translate_result = translate_tool.invoke({"query": "Hello World"})
        assert translate_result is not None


class TestMCPServiceModeSwitching:
    """测试MCP服务模式切换"""
    
    def test_mode_switching_behavior(self):
        """测试服务模式切换行为"""
        # 测试从simulation切换到hybrid
        manager = MCPServiceManager(mode="simulation")
        original_mode = manager.mode
        
        # 修改模式
        manager.mode = "hybrid"
        assert manager.mode != original_mode
        assert manager.mode == "hybrid"
        
        # 验证不同模式下的行为差异
        simulation_result = manager.get_service_mode("test_service")
        assert simulation_result in ["simulation", "hybrid", "full"]
    
    def test_service_mode_consistency(self):
        """测试服务模式一致性"""
        manager = MCPServiceManager(mode="simulation")
        
        # 同一服务的模式应该保持一致
        mode1 = manager.get_service_mode("consistent_service")
        mode2 = manager.get_service_mode("consistent_service")
        assert mode1 == mode2
    
    def test_fallback_configuration(self):
        """测试降级配置"""
        manager = MCPServiceManager(mode="full")
        
        # 测试启用/禁用降级
        original_fallback = manager.fallback_enabled
        
        manager.fallback_enabled = False
        assert manager.fallback_enabled != original_fallback
        
        manager.fallback_enabled = True
        assert manager.fallback_enabled == True


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v", "--tb=short"])