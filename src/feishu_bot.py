"""飞书机器人核心逻辑"""
import json
import hmac
import hashlib
import base64
from datetime import datetime
from typing import Dict, Optional
from storage import get_store
from content_processor import get_processor
from claude_client import get_claude_client

class FeishuBot:
    """飞书知识盒子机器人"""
    
    def __init__(self):
        self.store = get_store()
        self.processor = get_processor()
        self.claude = get_claude_client()
    
    def handle_message(self, message_data: Dict, user_id: str) -> str:
        """
        处理用户消息，返回回复内容
        
        支持的命令：
        - 直接发送内容：保存到知识库
        - "搜 xxx" 或 "找 xxx"：搜索知识库
        - "最近"：查看最近保存的内容
        - "统计"：查看数据统计
        - "帮助"：显示帮助信息
        """
        content = message_data.get("content", "").strip()
        msg_type = message_data.get("message_type", "text")
        
        # 处理命令
        if content.startswith("搜 ") or content.startswith("找 "):
            query = content[2:].strip()
            return self._handle_search(query, user_id)
        
        elif content == "最近":
            return self._handle_recent(user_id)
        
        elif content == "统计":
            return self._handle_stats(user_id)
        
        elif content in ["帮助", "help", "?"]:
            return self._handle_help()
        
        elif content.startswith("删除 "):
            item_id = content[3:].strip()
            return self._handle_delete(item_id, user_id)
        
        else:
            # 默认：保存内容
            return self._handle_save(content, msg_type, user_id)
    
    def _handle_save(self, content: str, msg_type: str, user_id: str) -> str:
        """保存内容到知识库"""
        try:
            # 处理内容
            result = self.processor.process(content)
            
            # 存入向量库
            item_id = self.store.add_item(
                content=result["content"],
                source_type=result["type"],
                source_url=result.get("source_url", ""),
                title=result["title"],
                summary=result["summary"],
                tags=result["tags"],
                user_id=user_id
            )
            
            # 构建回复
            reply = f"[已收录到知识库]\n\n"
            reply += f"标题: {result['title'][:50]}\n"
            reply += f"标签: {', '.join(result['tags'])}\n"
            reply += f"摘要: {result['summary'][:100]}...\n"
            if result.get('source_url'):
                reply += f"来源: {result['source_url'][:60]}...\n"
            reply += f"\n提示: 发送「搜 关键词」可以随时找到它"
            
            return reply
            
        except Exception as e:
            return f"[保存失败] {str(e)}\n请稍后重试或直接联系管理员"
    
    def _handle_search(self, query: str, user_id: str) -> str:
        """搜索知识库 - 使用Claude扩展查询提升效果"""
        try:
            # 使用Claude扩展查询
            expanded_query = self.claude.expand_query(query)
            
            results = self.store.search(expanded_query, user_id=user_id, n_results=5)
            
            if not results:
                return f"[未找到] 没有找到与「{query}」相关的内容\n\n试试换个关键词，或发送「最近」查看已保存的内容"
            
            reply = f"[找到 {len(results)} 条相关内容]\n"
            reply += f"(搜索词: {query})\n\n"
            
            for i, item in enumerate(results, 1):
                meta = item["metadata"]
                reply += f"{i}. {meta.get('title', '无标题')[:40]}\n"
                reply += f"   摘要: {meta.get('summary', '')[:60]}...\n"
                tags = meta.get('tags', '')
                if tags:
                    reply += f"   标签: {tags}\n"
                reply += "\n"
            
            reply += "提示: 发送「搜 更具体的关键词」可以精确查找"
            return reply
            
        except Exception as e:
            return f"[搜索失败] {str(e)}"
    
    def _handle_recent(self, user_id: str) -> str:
        """查看最近保存的内容"""
        try:
            items = self.store.get_recent(user_id=user_id, limit=10)
            
            if not items:
                return "[知识库为空]\n\n直接发送文字、链接或图片，我会帮你保存和分类~"
            
            reply = f"[最近保存的 {len(items)} 条内容]\n\n"
            
            for i, item in enumerate(items, 1):
                meta = item["metadata"]
                created = meta.get('created_at', '')
                if created:
                    try:
                        dt = datetime.fromisoformat(created)
                        created = dt.strftime("%m-%d %H:%M")
                    except:
                        pass
                
                reply += f"{i}. {meta.get('title', '无标题')[:35]}\n"
                tags = meta.get('tags', '')
                tags_str = tags if tags else '未分类'
                reply += f"   标签: {tags_str} | 时间: {created}\n"
                reply += "\n"
            
            reply += "提示: 发送「搜 关键词」快速查找"
            return reply
            
        except Exception as e:
            return f"[获取失败] {str(e)}"
    
    def _handle_stats(self, user_id: str) -> str:
        """查看统计信息"""
        try:
            stats = self.store.get_stats(user_id=user_id)
            
            reply = "[知识库统计]\n\n"
            reply += f"总计: {stats['total']} 条内容\n\n"
            
            if stats['type_distribution']:
                reply += "类型分布:\n"
                for t, count in stats['type_distribution'].items():
                    type_name = {"text": "文字", "link": "链接", "image": "图片"}.get(t, t)
                    reply += f"   {type_name}: {count} 条\n"
            
            reply += "\n继续发送内容，让知识库更丰富吧！"
            return reply
            
        except Exception as e:
            return f"[获取统计失败] {str(e)}"
    
    def _handle_delete(self, item_id: str, user_id: str) -> str:
        """删除条目（简化版，实际需要验证权限）"""
        # 为了安全，暂时不支持直接删除
        return "[删除功能暂未开放]\n如需删除请联系管理员"
    
    def _handle_help(self) -> str:
        """显示帮助信息"""
        help_text = """[知识盒子使用指南]

【保存内容】
直接发送文字、链接，我会自动保存并分类

【查找内容】
- 搜 [关键词] - 语义搜索知识库
- 找 [关键词] - 同上
- 最近 - 查看最近保存的内容

【其他命令】
- 统计 - 查看知识库数据
- 帮助 - 显示本指南

【支持的格式】
[OK] 纯文字笔记
[OK] 网页链接（知乎、B站、小红书等）
[OK] 抖音链接（保存链接，需手动查看）
[WIP] 图片（开发中）

【小贴士】
保存的内容会自动打标签，用「搜」命令时，可以用自然语言描述你想找什么，比如「搜 之前那个讲Python的」
"""
        return help_text

# 单例
_bot = None

def get_bot() -> FeishuBot:
    global _bot
    if _bot is None:
        _bot = FeishuBot()
    return _bot
