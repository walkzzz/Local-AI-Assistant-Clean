from typing import List, Dict
import time
import json
import os

class ConversationMemoryManager:
    """多轮对话记忆：支持持久化存储、容量控制、上下文提取"""
    def __init__(self, 
                 max_memory_tokens: int = 6000,  # 保持原容量，但优化使用率
                 persist_file: str = "./conversation_memory.json"):
        self.max_memory_tokens = max_memory_tokens
        self.persist_file = persist_file
        self.memory_store: List[Dict] = self._load_persisted_memory()
        print(f"✅ 对话记忆加载完成，历史轮数：{len(self.memory_store)//2}（文件：{self.persist_file}）")

    def _load_persisted_memory(self) -> List[Dict]:
        """加载本地持久化的对话记录"""
        if not os.path.exists(self.persist_file):
            return []
        try:
            with open(self.persist_file, "r", encoding="utf-8") as f:
                memory = json.load(f)
                # 校验记忆格式（确保每条记录含role/content/time）
                if isinstance(memory, list) and all(
                    all(key in msg for key in ["role", "content", "time"]) for msg in memory
                ):
                    return memory
                print(f"⚠️  对话记忆文件格式错误，重置为空")
                return []
        except Exception as e:
            print(f"⚠️  加载记忆失败：{str(e)}，重置为空")
            return []

    def _save_memory_to_local(self) -> None:
        """将当前对话记忆持久化到本地文件"""
        try:
            with open(self.persist_file, "w", encoding="utf-8") as f:
                json.dump(self.memory_store, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ 保存记忆失败：{str(e)}")

    def add_message(self, role: str, content: str) -> None:
        """添加对话记录（仅支持user/assistant角色），自动截断超容量记忆"""
        if role not in ["user", "assistant"]:
            raise ValueError(f"无效角色：{role}，仅支持'user'或'assistant'")
        
        # 智能过滤无意义内容
        filtered_content = self._filter_meaningless_content(content.strip())
        if not filtered_content:
            print(f"⚠️  过滤无意义内容：{content[:30]}...")
            return
        
        # 构造对话记录
        message = {
            "role": role,
            "content": filtered_content,
            "time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        }
        self.memory_store.append(message)
        
        # 截断超出容量的早期对话
        self._truncate_memory_if_needed()
        # 持久化到本地
        self._save_memory_to_local()

    def _truncate_memory_if_needed(self) -> None:
        """计算总令牌数，超出上限时从头部删除早期对话"""
        total_tokens = sum([len(msg["content"]) * 2 for msg in self.memory_store])
        if total_tokens <= self.max_memory_tokens:
            return
        
        # 记录清理前的状态
        original_count = len(self.memory_store)
        
        # 循环删除早期记录，直到容量达标（保留至少1轮对话）
        while total_tokens > self.max_memory_tokens and len(self.memory_store) > 2:
            removed_msg = self.memory_store.pop(0)
            total_tokens -= len(removed_msg["content"]) * 2
        
        # 计算清理后的使用率
        new_usage_rate = (total_tokens / self.max_memory_tokens) * 100
        removed_count = original_count - len(self.memory_store)
        
        print(f"⚠️  记忆超出上限，已清理{removed_count}条早期记录")
        print(f"📊 当前使用率: {new_usage_rate:.1f}% ({total_tokens}/{self.max_memory_tokens}令牌)")
        print(f"📁 剩余对话: {len(self.memory_store)//2}轮")

    def get_memory_context(self) -> str:
        """获取格式化的历史对话上下文（供LLM参考）"""
        if not self.memory_store:
            return "无历史对话上下文"
        context = ""
        for msg in self.memory_store:
            role_label = "用户" if msg["role"] == "user" else "助手"
            context += f"{role_label}（{msg['time']}）：{msg['content']}\n"
        return context.strip()

    def clear_memory(self) -> None:
        """清空所有对话记忆（含本地持久化文件）"""
        self.memory_store = []
        if os.path.exists(self.persist_file):
            os.remove(self.persist_file)
        print("✅ 已清空所有对话记忆（含本地文件）")

    def optimize_memory(self) -> Dict:
        """优化记忆使用，清理过旧数据，返回优化结果"""
        if not self.memory_store:
            return {"状态": "无记忆数据", "优化量": 0}
        
        original_count = len(self.memory_store)
        original_tokens = sum([len(msg["content"]) * 2 for msg in self.memory_store])
        
        # 如果使用率超过 70%，主动清理到 50%
        if original_tokens > self.max_memory_tokens * 0.7:
            target_tokens = int(self.max_memory_tokens * 0.5)
            while (sum([len(msg["content"]) * 2 for msg in self.memory_store]) > target_tokens 
                   and len(self.memory_store) > 2):
                self.memory_store.pop(0)
            
            # 保存优化后的记忆
            self._save_memory_to_local()
            
            new_count = len(self.memory_store)
            new_tokens = sum([len(msg["content"]) * 2 for msg in self.memory_store])
            
            return {
                "状态": "已优化",
                "优化量": original_count - new_count,
                "优化前使用率": f"{original_tokens/self.max_memory_tokens*100:.1f}%",
                "优化后使用率": f"{new_tokens/self.max_memory_tokens*100:.1f}%"
            }
        
        return {
            "状态": "无需优化", 
            "当前使用率": f"{original_tokens/self.max_memory_tokens*100:.1f}%"
        }

    def get_memory_summary(self) -> Dict:
        """获取对话记忆状态摘要"""
        total_tokens = sum([len(msg["content"]) * 2 for msg in self.memory_store])
        return {
            "对话轮数": len(self.memory_store) // 2,
            "总令牌数": total_tokens,
            "剩余容量": self.max_memory_tokens - total_tokens,
            "最大容量": self.max_memory_tokens,
            "使用率": f"{total_tokens/self.max_memory_tokens*100:.1f}%",
            "最新时间": self.memory_store[-1]["time"] if self.memory_store else "无",
            "持久化文件": self.persist_file
        }

    def _filter_meaningless_content(self, content: str) -> str:
        """智能过滤无意义的对话内容"""
        # 过滤规则：测试消息、空内容、重复内容等
        meaningless_patterns = [
            # 测试相关
            "测试", "test", "hello", "hi", "你好", 
            # 状态符号
            "✅", "❌", "⚠️", "📊", "🔍",
            # 调试相关
            "debug", "print", "echo",
            "调试", "测试消息", "测试一下",
            # 系统提示
            "Nice to meet you", "Based on our conversation",
            "根据历史对话", "历史交互总结"
        ]
        
        # 过滤与当前任务无关的历史内容模式
        irrelevant_patterns = [
            # 英文交互内容过滤
            "Nice to meet you", "conversation history", "previous discussion",
            "our interaction", "we discussed", "earlier conversation",
            # 历史任务反复提及
            "翻译天气句子", "Excel读取代码", "生成图片",
            # 系统状态信息
            "记忆超出上限", "已清理", "清理记录"
        ]
        
        # 如果内容过短或包含无意义关键词，返回空
        if len(content.strip()) < 3:
            return ""
        
        content_lower = content.lower()
        
        # 检查无意义模式
        for pattern in meaningless_patterns + irrelevant_patterns:
            if pattern.lower() in content_lower:
                # 如果内容过短且包含无意义关键词，则过滤
                if len(content.strip()) < 30:
                    return ""
                # 对于较长的内容，如果主要是历史总结，也过滤
                if any(hist_pattern in content for hist_pattern in ["根据历史对话", "Nice to meet you", "交互总结"]):
                    return ""
        
        return content
    
    def get_focused_memory_context(self, current_query: str) -> str:
        """
        获取与当前查询相关的聚焦化记忆上下文
        避免历史记忆干扰当前任务
        """
        if not self.memory_store:
            return "无历史对话上下文"
        
        # 只保留最近的3轮对话，避免过多历史信息干扰
        recent_messages = self.memory_store[-6:] if len(self.memory_store) > 6 else self.memory_store
        
        # 过滤与当前查询相关的对话
        relevant_context = []
        current_keywords = set(current_query.lower().split())
        
        for msg in recent_messages:
            msg_keywords = set(msg["content"].lower().split())
            # 检查是否有共同关键词或是最近的对话
            if (current_keywords & msg_keywords or 
                msg in recent_messages[-4:]):  # 始终保留最近2轮对话
                role_label = "用户" if msg["role"] == "user" else "助手"
                relevant_context.append(f"{role_label}：{msg['content'][:100]}...")
        
        return "\n".join(relevant_context) if relevant_context else "无相关历史上下文"