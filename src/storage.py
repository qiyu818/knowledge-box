"""向量存储模块 - 使用ChromaDB"""
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import hashlib
from datetime import datetime
from typing import List, Dict, Optional
from config import CHROMA_DB_PATH, EMBEDDING_MODEL

class KnowledgeStore:
    def __init__(self):
        # 初始化ChromaDB
        self.client = chromadb.PersistentClient(
            path=CHROMA_DB_PATH,
            settings=Settings(anonymized_telemetry=False)
        )
        # 获取或创建集合
        self.collection = self.client.get_or_create_collection(
            name="knowledge_items",
            metadata={"hnsw:space": "cosine"}
        )
        # 加载嵌入模型（首次会下载，约100MB）
        print("正在加载嵌入模型...")
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        print("模型加载完成！")
    
    def _generate_id(self, content: str) -> str:
        """生成内容唯一ID"""
        return hashlib.md5(content.encode()).hexdigest()[:16]
    
    def _get_embedding(self, text: str) -> List[float]:
        """获取文本嵌入向量"""
        return self.model.encode(text, normalize_embeddings=True).tolist()
    
    def add_item(
        self, 
        content: str, 
        source_type: str,  # text, link, image
        source_url: str = "",
        title: str = "",
        summary: str = "",
        tags: List[str] = None,
        user_id: str = ""
    ) -> str:
        """添加知识条目"""
        item_id = self._generate_id(content)
        
        # 准备元数据
        metadata = {
            "source_type": source_type,
            "source_url": source_url,
            "title": title or content[:50],
            "summary": summary,
            "tags": ",".join(tags) if tags else "",
            "user_id": user_id,
            "created_at": datetime.now().isoformat(),
            "content_preview": content[:200]  # 用于展示
        }
        
        # 生成嵌入（使用标题+摘要+内容前500字）
        embedding_text = f"{title} {summary} {content[:500]}"
        embedding = self._get_embedding(embedding_text)
        
        # 存入ChromaDB
        self.collection.add(
            ids=[item_id],
            embeddings=[embedding],
            metadatas=[metadata],
            documents=[content]
        )
        
        return item_id
    
    def search(
        self, 
        query: str, 
        user_id: str = "",
        n_results: int = 5
    ) -> List[Dict]:
        """语义搜索"""
        query_embedding = self._get_embedding(query)
        
        # 构建过滤条件
        where_filter = {}
        if user_id:
            where_filter["user_id"] = user_id
        
        # 执行搜索
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter if where_filter else None
        )
        
        # 格式化结果
        items = []
        if results['ids'][0]:
            for i, item_id in enumerate(results['ids'][0]):
                items.append({
                    "id": item_id,
                    "content": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i]
                })
        
        return items
    
    def get_recent(self, user_id: str = "", limit: int = 10) -> List[Dict]:
        """获取最近添加的内容"""
        where_filter = {"user_id": user_id} if user_id else None
        
        results = self.collection.get(
            where=where_filter,
            limit=limit
        )
        
        items = []
        if results['ids']:
            for i, item_id in enumerate(results['ids']):
                items.append({
                    "id": item_id,
                    "content": results['documents'][i],
                    "metadata": results['metadatas'][i]
                })
        
        # 按时间倒序
        items.sort(
            key=lambda x: x['metadata'].get('created_at', ''), 
            reverse=True
        )
        return items
    
    def delete_item(self, item_id: str) -> bool:
        """删除条目"""
        try:
            self.collection.delete(ids=[item_id])
            return True
        except Exception:
            return False
    
    def get_stats(self, user_id: str = "") -> Dict:
        """获取统计信息"""
        where_filter = {"user_id": user_id} if user_id else None
        results = self.collection.get(where=where_filter)
        
        total = len(results['ids']) if results['ids'] else 0
        
        # 统计类型分布
        type_counts = {}
        if results['metadatas']:
            for meta in results['metadatas']:
                t = meta.get('source_type', 'unknown')
                type_counts[t] = type_counts.get(t, 0) + 1
        
        return {
            "total": total,
            "type_distribution": type_counts
        }

# 单例模式
_store = None

def get_store() -> KnowledgeStore:
    global _store
    if _store is None:
        _store = KnowledgeStore()
    return _store
