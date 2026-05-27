"""Claude API 客户端"""
import anthropic
from typing import List, Dict
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL

class ClaudeClient:
    """Claude API 封装"""
    
    def __init__(self):
        if not ANTHROPIC_API_KEY:
            raise ValueError("未设置 ANTHROPIC_API_KEY，请在 .env 文件中配置")
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        self.model = CLAUDE_MODEL
    
    def generate_summary_and_tags(self, content: str, title: str = "") -> Dict:
        """
        使用Claude生成摘要和标签
        
        Returns:
            {"summary": str, "tags": List[str]}
        """
        # 截断过长内容
        content = content[:6000] if len(content) > 6000 else content
        
        prompt = f"""请分析以下内容，生成简洁的摘要和合适的标签。

内容：
{content}

要求：
1. 摘要：100字以内，概括核心观点
2. 标签：3-5个，从[技术, AI, 产品, 职场, 学习, 生活, 娱乐, 财经, 心理]中选择，也可添加新标签

请按以下格式回复：
摘要：[摘要内容]
标签：[标签1, 标签2, 标签3]
"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                temperature=0.3,
                messages=[{"role": "user", "content": prompt}]
            )
            
            result_text = response.content[0].text
            return self._parse_result(result_text)
            
        except Exception as e:
            print(f"Claude API 调用失败: {e}")
            # 降级处理：返回简单摘要
            return {
                "summary": content[:150] + "..." if len(content) > 150 else content,
                "tags": ["未分类"]
            }
    
    def _parse_result(self, text: str) -> Dict:
        """解析Claude返回的结果"""
        summary = ""
        tags = []
        
        lines = text.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('摘要：') or line.startswith('摘要:'):
                summary = line[3:].strip()
            elif line.startswith('标签：') or line.startswith('标签:'):
                tags_text = line[3:].strip()
                # 解析标签列表
                tags = [t.strip() for t in tags_text.strip('[]').split(',') if t.strip()]
        
        # 确保有默认值
        if not summary:
            summary = "暂无摘要"
        if not tags:
            tags = ["未分类"]
        
        return {"summary": summary, "tags": tags}
    
    def expand_query(self, query: str) -> str:
        """
        扩展搜索查询，提高语义搜索效果
        例如："那个讲Python的" -> "Python编程 技术学习"
        """
        prompt = f"""请将以下搜索查询扩展为更具体的搜索关键词，帮助找到相关内容。

用户查询：{query}

请分析用户的搜索意图，返回3-5个相关的关键词或短语，用空格分隔。
只返回关键词，不要其他解释。
"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=100,
                temperature=0.3,
                messages=[{"role": "user", "content": prompt}]
            )
            
            expanded = response.content[0].text.strip()
            # 合并原始查询和扩展词
            return f"{query} {expanded}"
            
        except Exception as e:
            print(f"查询扩展失败: {e}")
            return query

# 单例
_client = None

def get_claude_client() -> ClaudeClient:
    global _client
    if _client is None:
        _client = ClaudeClient()
    return _client
