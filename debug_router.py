#!/usr/bin/env python3
"""
调试模型路由器
"""

from core.model_router import ModelRouter
import json

def debug_router():
    print("🔍 调试模型路由器")
    print("=" * 50)
    
    # 创建一个带有简单日志的路由器
    class SimpleLogger:
        def debug(self, msg, module=None):
            print(f"[DEBUG] {msg}")
        def info(self, msg, module=None):
            print(f"[INFO] {msg}")
        def warning(self, msg, module=None):
            print(f"[WARN] {msg}")
        def error(self, msg, module=None):
            print(f"[ERROR] {msg}")
    
    router = ModelRouter(log_manager=SimpleLogger())
    
    # 测试查询
    query = "计算 15 + 25 * 3"
    print(f"\n测试查询: {query}")
    
    # 分类查询
    scores = router.classify_query(query)
    print(f"分类结果: {scores}")
    
    # 选择模型
    model, config = router.select_model(query)
    print(f"选择模型: {model}")
    
    # 检查配置
    print(f"\n配置检查:")
    print(f"- 路由启用: {router.routing_enabled}")
    print(f"- 可用模型: {router.list_available_models()}")
    print(f"- 默认模型: {router.default_model}")
    
    # 检查路由规则
    rules = router.config.get("model_routing", {}).get("routing_rules", [])
    print(f"\n路由规则 ({len(rules)}个):")
    for i, rule in enumerate(rules):
        print(f"  {i+1}. {rule['name']} -> {rule['target_model']}")
        print(f"     关键词: {rule['conditions'].get('keywords', [])}")
        print(f"     阈值: {rule.get('confidence_threshold', 0.5)}")

if __name__ == "__main__":
    debug_router()