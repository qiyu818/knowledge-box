"""简化版存储模块 - 不使用向量数据库"""
import json
import hashlib
import re
from datetime import datetime
from typing import List, Dict, Optional
from config import DATA_DIR
import os

class SimpleKnowledgeStore:
    """简单知识存储 - JSON文件+关键词搜索"""
    
    def __init__(self):
        self.data_file = os.path.join(DATA_DIR, "knowledge.json")
        self.items = []
        self._load()
    
    def _load(self):
        """加载数据"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.items = json.load(f)
            except:
                self.items = []
        else:
            self.items = []
    
    def _save(self):
        """保存数据"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.items, f, ensure_ascii=False, indent=2)
    
    def _generate_id(self, content: str) -> str:
        """生成唯一ID"""
        return hashlib.md5((content + str(datetime.now())).encode()).hexdigest()[:12]
    
    def add_item(
        self, 
        content: str, 
        source_type: str,
        source_url: str = "",
        title: str = "",
        summary: str = "",
        tags: List[str] = None,
        user_id: str = ""
    ) -> str:
        """添加知识条目"""
        item_id = self._generate_id(content)
        
        item = {
            "id": item_id,
            "content": content,
            "source_type": source_type,
            "source_url": source_url,
            "title": title or content[:50],
            "summary": summary,
            "tags": tags or ["未分类"],
            "user_id": user_id,
            "created_at": datetime.now().isoformat(),
        }
        
        self.items.append(item)
        self._save()
        return item_id
    
    def search(self, query: str, user_id: str = "", n_results: int = 5) -> List[Dict]:
        """关键词搜索"""
        query_lower = query.lower()
        query_keywords = set(re.findall(r'\w+', query_lower))
        
        scored_items = []
        for item in self.items:
            # 用户过滤
            if user_id and item.get("user_id") != user_id:
                continue
            
            # 计算匹配分数
            score = 0
            text = f"{item.get('title', '')} {item.get('content', '')} {' '.join(item.get('tags', []))}".lower()
            
            # 完整短语匹配加分多
            if query_lower in text:
                score += 10
            
            # 关键词匹配
            for kw in query_keywords:
                if kw in text:
                    score += 1
            
            if score > 0:
                scored_items.append((score, item))
        
        # 按分数排序
        scored_items.sort(key=lambda x: x[0], reverse=True)
        return [item for _, item in scored_items[:n_results]]
    
    def get_recent(self, user_id: str = "", limit: int = 10) -> List[Dict]:
        """获取最近内容"""
        items = self.items
        if user_id:
            items = [i for i in items if i.get("user_id") == user_id]
        
        # 按时间倒序
        items.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return items[:limit]
    
    def get_stats(self, user_id: str = "") -> Dict:
        """统计信息"""
        items = self.items
        if user_id:
            items = [i for i in items if i.get("user_id") == user_id]
        
        type_counts = {}
        for item in items:
            t = item.get("source_type", "unknown")
            type_counts[t] = type_counts.get(t, 0) + 1
        
        return {
            "total": len(items),
            "type_distribution": type_counts
        }

# 单例
_store = None

def get_store():
    global _store
    if _store is None:
        _store = SimpleKnowledgeStore()
    return _store
