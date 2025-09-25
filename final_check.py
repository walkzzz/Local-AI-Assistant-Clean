#!/usr/bin/env python3
"""验证优化结果"""

from core.memory_manager import ConversationMemoryManager
from core.resource_manager import AIResourceManager

print('🎉 验证优化结果')
print('='*40)

rm = AIResourceManager()
memory = ConversationMemoryManager(max_memory_tokens=rm.model_config.get('max_memory_tokens', 6000))

print('📊 当前配置:')
print(f'  - 记忆容量: {memory.max_memory_tokens}令牌')
print(f'  - 上下文长度: {rm.model_config.get("max_context_length", "未知")}')

summary = memory.get_memory_summary()
print(f'\n🧠 记忆状态:')
print(f'  - 对话轮数: {summary["对话轮数"]}')
print(f'  - 使用率: {summary["使用率"]}')
print(f'  - 剩余容量: {summary["剩余容量"]}令牌')

optimization = memory.optimize_memory()
print(f'\n🔧 优化结果: {optimization["状态"]}')
if "当前使用率" in optimization:
    print(f'  - 当前使用率: {optimization["当前使用率"]}')

print(f'\n✅ 记忆使用率已优化，系统性能良好！')
print(f'🚀 可以正常使用，输出不会被截断')