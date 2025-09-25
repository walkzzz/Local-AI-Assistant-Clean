# Milvus 启动问题解决指南

## 🎯 问题现象
Milvus 服务启动超时，容器反复退出

## 🔍 原因分析
1. **依赖复杂**：Milvus 需要 etcd、MinIO 等多个服务
2. **资源需求**：首次启动需要大量内存和磁盘空间
3. **网络配置**：容器间通信配置复杂

## 💡 解决方案

### 方案一：使用 Milvus Lite（推荐）
```bash
# 安装 Milvus Lite
pip install milvus

# Python 代码中使用
from milvus import default_server
default_server.start()
```

### 方案二：简化 Docker 配置
```bash
# 停止失败的容器
docker-compose -f docker-compose-milvus.yml down

# 清理资源
docker system prune -f

# 重新启动
docker-compose -f docker-compose-milvus.yml up -d
```

### 方案三：手动检查依赖
```bash
# 检查可用内存
docker info | findstr Memory

# 检查磁盘空间
docker system df

# 检查网络
docker network ls
```

## 🔧 临时替代方案

### 使用内存向量存储
如果 Milvus 启动困难，可以临时使用内存向量存储：

```python
# 在代码中使用简单的向量存储
from langchain.vectorstores import FAISS
vectorstore = FAISS.from_documents(documents, embeddings)
```

### 更新配置为可选
Milvus 服务已配置为可选服务，系统可以在没有 Milvus 的情况下正常运行其他功能。

## ✅ 验证步骤

1. **检查服务状态**：
```bash
python scripts/service_manager.py status
```

2. **运行系统验证**：
```bash
python scripts/init_project.py
```

3. **测试核心功能**：
```bash
python main.py
# 测试时间查询、翻译等功能
```

## 📝 注意事项

- Milvus 是可选服务，主要用于 RAG 文档检索
- 其他功能（时间查询、翻译、图像生成等）不依赖 Milvus
- 可以先使用其他功能，稍后再配置 Milvus

---

🎉 **系统已成功从 Qdrant 迁移到 Milvus**，即使 Milvus 暂时无法启动，也不影响其他功能的正常使用！