from langchain_community.document_loaders import TextLoader, UnstructuredMarkdownLoader, UnstructuredPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from typing import Dict, List
import json
import os
from dotenv import load_dotenv

class AIResourceManager:
    """统一资源管理器：加载模型、工具、RAG文档、魔塔MCP配置（含.env敏感信息）"""
    def __init__(self, resource_root: str = "./ai_resources"):
        self.resource_root = resource_root
        # 路径定义
        self.rag_doc_path = os.path.join(resource_root, "rag_docs")
        self.tool_list_path = os.path.join(resource_root, "tool_config/tool_list.json")
        self.mcp_config_path = os.path.join(resource_root, "tool_config/mcp_config.json")
        self.model_config_path = os.path.join(resource_root, "model_config.json")
        
        # 加载.env敏感信息
        load_dotenv()
        
        # 加载核心资源
        self.model_config = self._load_model_config()
        self.tool_config = self._load_tool_list()
        self.mcp_config = self._load_mcp_config()

    def _load_model_config(self) -> Dict:
        """加载模型配置，默认值兜底"""
        default_config = {
            "model_name": "llama3:8b",
            "temperature": 0.2,
            "max_tokens": 2048,
            "chunk_size": 500,
            "chunk_overlap": 50,
            "rag_top_k": 3,
            "answer_max_len": 300
        }
        if not os.path.exists(self.model_config_path):
            print(f"⚠️  模型配置文件不存在，使用默认配置")
            return default_config
        with open(self.model_config_path, "r", encoding="utf-8") as f:
            return {**default_config, **json.load(f)}

    def _load_tool_list(self) -> List[Dict]:
        """加载工具列表（含触发关键词）"""
        default_tools = [
            {"tool_name": "time_query_tool", "description": "查询当前时间", "trigger_keywords": ["几点", "时间"]},
            {"tool_name": "rag_retrieval_tool", "description": "本地知识库检索", "trigger_keywords": ["文档", "手册"]}
        ]
        if not os.path.exists(self.tool_list_path):
            print(f"⚠️  工具列表文件不存在，使用默认工具")
            return default_tools
        with open(self.tool_list_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _load_mcp_config(self) -> Dict:
        """加载魔塔MCP配置，从.env读取Token替换明文"""
        if not os.path.exists(self.mcp_config_path):
            print(f"⚠️  MCP配置文件不存在，跳过加载")
            return {}
        try:
            with open(self.mcp_config_path, "r", encoding="utf-8") as f:
                mcp_config = json.load(f)
            
            # 遍历MCP服务，注入.env中的Token
            for service_key, service_config in mcp_config.items():
                mcp_conn = service_config.get("mcp_config", {})
                headers = mcp_conn.get("headers", {})
                token_env_key = mcp_conn.get("token_env_key")
                if token_env_key and token_env_key in os.environ:
                    headers["Authorization"] = os.environ[token_env_key]
                    mcp_conn["headers"] = headers
                    print(f"✅ 从.env加载{service_key}的Token")
                else:
                    print(f"⚠️  {service_key}未配置token_env_key或.env中无对应值")
            
            print(f"✅ 加载魔塔MCP配置：{list(mcp_config.keys())}")
            return mcp_config
        except Exception as e:
            print(f"⚠️  加载MCP配置失败：{str(e)}，跳过加载")
            return {}

    def load_rag_documents(self) -> List[Document]:
        """加载RAG文档，自动识别格式（TXT/MD/PDF）"""
        if not os.path.exists(self.rag_doc_path):
            raise FileNotFoundError(f"❌ RAG文档目录不存在：{self.rag_doc_path}")
        
        loader_mapping = {
            ".txt": TextLoader,
            ".md": UnstructuredMarkdownLoader,
            ".pdf": UnstructuredPDFLoader
        }
        documents = []
        
        # 遍历目录中的所有项目
        for item in os.listdir(self.rag_doc_path):
            item_path = os.path.join(self.rag_doc_path, item)
            
            # 跳过目录，只处理文件
            if os.path.isdir(item_path):
                print(f"⚠️  跳过目录：{item}")
                continue
            
            # 检查文件扩展名
            file_ext = os.path.splitext(item)[1].lower()
            if file_ext not in loader_mapping:
                print(f"⚠️  跳过不支持的文件格式：{item}")
                continue
            
            # 加载文档
            try:
                if file_ext == ".txt":
                    # 为 TXT 文件指定 UTF-8 编码
                    loader = TextLoader(item_path, encoding="utf-8")
                else:
                    loader = loader_mapping[file_ext](item_path)
                
                loaded_docs = loader.load()
                documents.extend(loaded_docs)
                print(f"✅ 成功加载文档：{item} ({len(loaded_docs)} 个段落)")
            except Exception as e:
                print(f"❌ 加载文档失败：{item} - {str(e)}")
                continue
        
        if not documents:
            print(f"⚠️  未找到可用的RAG文档")
            return []
        
        # 文本分割
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.model_config["chunk_size"],
            chunk_overlap=self.model_config["chunk_overlap"]
        )
        split_docs = text_splitter.split_documents(documents)
        print(f"✅ RAG文档分割完成，共 {len(split_docs)} 个文本块")
        
        return split_docs