"""
智能模型路由器 - 根据用户查询动态选择最适合的大语言模型
"""

import json
import re
import os
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import logging


class ModelRouter:
    """智能模型路由器：分析用户查询，动态选择最适合的模型"""
    
    def __init__(self, config_path: Optional[str] = None, log_manager=None):
        """初始化模型路由器
        
        Args:
            config_path: 路由配置文件路径
            log_manager: 日志管理器
        """
        self.log_manager = log_manager
        self.config_path = config_path or "ai_resources/model_router_config.json"
        self.config = self._load_config()
        self.routing_enabled = self.config.get("model_routing", {}).get("enabled", True)
        self.default_model = self.config.get("model_routing", {}).get("default_model", "llama3:8b")
        self.available_models = self._get_available_models()
        
        if self.log_manager:
            self.log_manager.info(f"模型路由器初始化完成，可用模型: {list(self.available_models.keys())}", module="model_router")
    
    def _load_config(self) -> Dict:
        """加载路由配置"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                if self.log_manager:
                    self.log_manager.warning(f"配置文件不存在: {self.config_path}, 使用默认配置", module="model_router")
                return self._get_default_config()
        except Exception as e:
            if self.log_manager:
                self.log_manager.error(f"加载配置失败: {e}, 使用默认配置", module="model_router")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """获取默认配置"""
        return {
            "model_routing": {
                "enabled": True,
                "default_model": "llama3:8b",
                "fallback_model": "llama3:8b"
            }
        }
    
    def _get_available_models(self) -> Dict[str, Dict]:
        """获取可用的模型列表"""
        models_config = self.config.get("model_routing", {}).get("models", {})
        available = {}
        
        # 检查Ollama中实际可用的模型
        try:
            import subprocess
            result = subprocess.run(["ollama", "list"], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                ollama_models = []
                for line in result.stdout.split('\n')[1:]:  # 跳过标题行
                    if line.strip():
                        model_name = line.split()[0]
                        ollama_models.append(model_name)
                
                # 只保留实际可用的模型
                for model_name, model_config in models_config.items():
                    if model_name in ollama_models:
                        available[model_name] = model_config
                        if self.log_manager:
                            self.log_manager.debug(f"发现可用模型: {model_name}", module="model_router")
                    else:
                        if self.log_manager:
                            self.log_manager.warning(f"模型不可用: {model_name}", module="model_router")
        except Exception as e:
            if self.log_manager:
                self.log_manager.error(f"检查Ollama模型失败: {e}", module="model_router")
            # 降级处理：使用配置中的所有模型
            available = models_config
        
        # 确保至少有默认模型
        if not available and self.default_model:
            available[self.default_model] = {
                "name": self.default_model,
                "description": "默认模型",
                "temperature": 0.3
            }
        
        return available
    
    def classify_query(self, query: str) -> Dict[str, float]:
        """分类用户查询，返回各类型的置信度
        
        Args:
            query: 用户查询文本
            
        Returns:
            Dict[str, float]: 查询类型及其置信度分数
        """
        if not self.routing_enabled:
            return {"general": 1.0}
        
        query_lower = query.lower()
        classification_config = self.config.get("query_classification", {})
        
        if not classification_config.get("enabled", True):
            return {"general": 1.0}
        
        scores = {}
        types_config = classification_config.get("types", {})
        
        for query_type, type_config in types_config.items():
            score = 0.0
            
            # 关键词匹配
            keywords = type_config.get("keywords", [])
            for keyword in keywords:
                if keyword in query_lower:
                    score += 0.3
            
            # 正则模式匹配
            patterns = type_config.get("patterns", [])
            for pattern in patterns:
                try:
                    if re.search(pattern, query, re.IGNORECASE):
                        score += 0.4
                except re.error:
                    continue
            
            # 长度和复杂度因子
            if query_type == "reasoning" and len(query) > 50:
                score += 0.1
            if query_type == "code" and any(symbol in query for symbol in ["()", "{}", "[]", "def ", "function"]):
                score += 0.2
            
            scores[query_type] = min(score, 1.0)
        
        # 如果没有明确分类，默认为general
        if not scores or max(scores.values()) < 0.1:
            scores["general"] = 0.8
        
        if self.log_manager:
            self.log_manager.debug(f"查询分类结果: {scores}", module="model_router")
        
        return scores
    
    def select_model(self, query: str, context: str = "") -> Tuple[str, Dict]:
        """根据查询选择最适合的模型
        
        Args:
            query: 用户查询
            context: 上下文信息
            
        Returns:
            Tuple[str, Dict]: (模型名称, 模型配置)
        """
        if not self.routing_enabled or not self.available_models:
            default_config = self.available_models.get(
                self.default_model, 
                {"name": self.default_model, "temperature": 0.3}
            )
            return self.default_model, default_config
        
        # 分类查询
        query_scores = self.classify_query(query)
        
        if self.log_manager:
            self.log_manager.debug(f"查询分类: {query_scores}", module="model_router")
        
        # 应用路由规则
        routing_rules = self.config.get("model_routing", {}).get("routing_rules", [])
        
        for rule in sorted(routing_rules, key=lambda x: x.get("priority", 999)):
            if self.log_manager:
                self.log_manager.debug(f"检查规则: {rule['name']}", module="model_router")
            
            if self._match_rule(query, query_scores, rule):
                target_model = rule["target_model"]
                if target_model in self.available_models:
                    model_config = self.available_models[target_model]
                    if self.log_manager:
                        self.log_manager.info(f"路由决策: 查询='{query[:30]}...' -> 模型={target_model} (规则: {rule['name']})", module="model_router")
                    return target_model, model_config
        
        # 使用默认模型
        default_config = self.available_models.get(
            self.default_model,
            {"name": self.default_model, "temperature": 0.3}
        )
        
        if self.log_manager:
            self.log_manager.info(f"使用默认模型: {self.default_model}", module="model_router")
        
        return self.default_model, default_config
    
    def _match_rule(self, query: str, query_scores: Dict[str, float], rule: Dict) -> bool:
        """检查查询是否匹配路由规则
        
        Args:
            query: 用户查询
            query_scores: 查询分类分数
            rule: 路由规则
            
        Returns:
            bool: 是否匹配
        """
        conditions = rule.get("conditions", {})
        confidence_threshold = rule.get("confidence_threshold", 0.5)
        
        # 检查是否为默认规则
        if conditions.get("default", False):
            if self.log_manager:
                self.log_manager.debug(f"匹配默认规则: {rule['name']}", module="model_router")
            return True
        
        match_score = 0.0
        total_conditions = 0
        match_details = []
        
        # 关键词匹配
        keywords = conditions.get("keywords", [])
        if keywords:
            total_conditions += 1
            query_lower = query.lower()
            matched_keywords = [keyword for keyword in keywords if keyword in query_lower]
            if matched_keywords:
                keyword_score = len(matched_keywords) / len(keywords)
                match_score += keyword_score
                match_details.append(f"关键词匹配: {matched_keywords} ({keyword_score:.2f})")
        
        # 正则模式匹配
        patterns = conditions.get("patterns", [])
        if patterns:
            total_conditions += 1
            matched_patterns = []
            for pattern in patterns:
                try:
                    if re.search(pattern, query, re.IGNORECASE):
                        matched_patterns.append(pattern)
                except re.error:
                    continue
            if matched_patterns:
                pattern_score = len(matched_patterns) / len(patterns)
                match_score += pattern_score
                match_details.append(f"模式匹配: {matched_patterns} ({pattern_score:.2f})")
        
        # 查询类型匹配
        query_types = conditions.get("query_type", [])
        if query_types:
            total_conditions += 1
            type_scores = [(qt, query_scores.get(qt, 0)) for qt in query_types]
            max_type_score = max(type_scores, key=lambda x: x[1]) if type_scores else (None, 0)
            if max_type_score[1] > 0:
                match_score += max_type_score[1]
                match_details.append(f"类型匹配: {max_type_score[0]}={max_type_score[1]:.2f}")
        
        # 复杂度指标
        complexity_indicators = conditions.get("complexity_indicators", [])
        if complexity_indicators:
            total_conditions += 1
            query_lower = query.lower()
            matched_complexity = [indicator for indicator in complexity_indicators if indicator in query_lower]
            if matched_complexity:
                complexity_score = len(matched_complexity) / len(complexity_indicators)
                match_score += complexity_score
                match_details.append(f"复杂度匹配: {matched_complexity} ({complexity_score:.2f})")
        
        # 计算最终匹配分数
        if total_conditions > 0:
            final_score = match_score / total_conditions
            is_match = final_score >= confidence_threshold
            
            if self.log_manager:
                status = "✅" if is_match else "❌"
                self.log_manager.debug(
                    f"{status} 规则 '{rule['name']}': 分数={final_score:.3f}, 阈值={confidence_threshold}, 详情={match_details}", 
                    module="model_router"
                )
            
            return is_match
        
        return False
    
    def get_model_info(self, model_name: str) -> Dict:
        """获取模型信息
        
        Args:
            model_name: 模型名称
            
        Returns:
            Dict: 模型配置信息
        """
        return self.available_models.get(model_name, {})
    
    def list_available_models(self) -> List[str]:
        """列出所有可用的模型"""
        return list(self.available_models.keys())
    
    def enable_routing(self, enabled: bool = True):
        """启用或禁用智能路由"""
        self.routing_enabled = enabled
        if self.log_manager:
            status = "启用" if enabled else "禁用"
            self.log_manager.info(f"智能模型路由已{status}", module="model_router")
    
    def get_routing_stats(self) -> Dict:
        """获取路由统计信息"""
        return {
            "routing_enabled": self.routing_enabled,
            "available_models": len(self.available_models),
            "default_model": self.default_model,
            "models": list(self.available_models.keys())
        }


def test_model_router():
    """测试模型路由器功能"""
    print("🧪 测试模型路由器功能")
    print("=" * 50)
    
    # 初始化路由器
    router = ModelRouter()
    
    # 测试查询
    test_queries = [
        "计算 15 + 27 的结果",
        "用Python写一个排序算法",
        "分析这个问题的解决方案并制定策略",
        "什么是人工智能？",
        "如何学习机器学习？",
        "请推理一下这个复杂问题的答案",
        "def fibonacci(n): return n if n <= 1 else fibonacci(n-1) + fibonacci(n-2)"
    ]
    
    print(f"📊 可用模型: {router.list_available_models()}")
    print()
    
    for query in test_queries:
        print(f"🔍 查询: {query}")
        
        # 分类查询
        scores = router.classify_query(query)
        print(f"   分类: {scores}")
        
        # 选择模型
        model_name, model_config = router.select_model(query)
        print(f"   选择: {model_name} (温度: {model_config.get('temperature', 0.3)})")
        print()


if __name__ == "__main__":
    test_model_router()