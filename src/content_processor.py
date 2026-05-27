"""内容处理模块 - 使用Claude API进行智能处理"""
import re
import requests
from urllib.parse import urlparse
from typing import Dict, List, Tuple
from bs4 import BeautifulSoup
import base64

from claude_client import get_claude_client

class ContentProcessor:
    """内容处理器 - 提取、摘要、打标签"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.claude = get_claude_client()
    
    def process(self, content: str, content_type: str = "auto") -> Dict:
        """
        处理内容，返回结构化数据
        
        Args:
            content: 原始内容（文字、链接、图片base64等）
            content_type: text, link, image, auto(自动检测)
        """
        # 自动检测类型
        if content_type == "auto":
            content_type = self._detect_type(content)
        
        # 根据不同类型处理
        if content_type == "link":
            return self._process_link(content)
        elif content_type == "image":
            return self._process_image(content)
        else:
            return self._process_text(content)
    
    def _detect_type(self, content: str) -> str:
        """自动检测内容类型"""
        content = content.strip()
        
        # 检测链接
        url_pattern = r'^https?://[^\s<>"{}|\\^`[\]]+$'
        if re.match(url_pattern, content):
            return "link"
        
        # 检测图片base64
        if content.startswith('data:image') or len(content) > 1000 and self._is_base64(content[:100]):
            return "image"
        
        return "text"
    
    def _is_base64(self, s: str) -> bool:
        """检查是否是base64编码"""
        try:
            base64.b64decode(s)
            return True
        except Exception:
            return False
    
    def _process_text(self, text: str) -> Dict:
        """处理纯文本 - 使用Claude生成摘要和标签"""
        # 提取标题（第一行或前30字）
        lines = text.strip().split('\n')
        title = lines[0][:50] if lines else text[:50]
        
        # 使用Claude生成摘要和标签
        result = self.claude.generate_summary_and_tags(text, title)
        
        return {
            "type": "text",
            "title": title,
            "content": text,
            "summary": result["summary"],
            "tags": result["tags"],
            "source_url": ""
        }
    
    def _process_link(self, url: str) -> Dict:
        """处理链接 - 抓取网页内容并用Claude分析"""
        try:
            # 特殊处理常见平台
            if "douyin.com" in url or "iesdouyin.com" in url:
                return self._process_douyin(url)
            elif "bilibili.com" in url or "b23.tv" in url:
                return self._process_bilibili(url)
            elif "xiaohongshu.com" in url or "xhslink.com" in url:
                return self._process_xiaohongshu(url)
            elif "zhihu.com" in url:
                return self._process_zhihu(url)
            
            # 通用网页抓取
            return self._process_generic_link(url)
            
        except Exception as e:
            # 抓取失败，保存链接本身
            return {
                "type": "link",
                "title": f"链接: {url[:50]}...",
                "content": url,
                "summary": f"抓取失败，已保存链接。错误: {str(e)}",
                "tags": ["待整理"],
                "source_url": url
            }
    
    def _process_douyin(self, url: str) -> Dict:
        """处理抖音链接"""
        # 抖音需要特殊处理，这里简化处理
        return {
            "type": "link",
            "title": "抖音视频",
            "content": f"抖音链接: {url}",
            "summary": "抖音视频内容（需手动查看）",
            "tags": ["视频", "抖音"],
            "source_url": url
        }
    
    def _process_bilibili(self, url: str) -> Dict:
        """处理B站链接"""
        return {
            "type": "link",
            "title": "B站视频",
            "content": f"B站链接: {url}",
            "summary": "Bilibili视频内容（需手动查看）",
            "tags": ["视频", "B站"],
            "source_url": url
        }
    
    def _process_xiaohongshu(self, url: str) -> Dict:
        """处理小红书链接"""
        return {
            "type": "link",
            "title": "小红书笔记",
            "content": f"小红书链接: {url}",
            "summary": "小红书笔记内容（需手动查看）",
            "tags": ["小红书", "笔记"],
            "source_url": url
        }
    
    def _process_zhihu(self, url: str) -> Dict:
        """处理知乎链接 - 抓取正文并用Claude分析"""
        try:
            resp = self.session.get(url, timeout=10)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # 提取标题
            title = soup.find('h1', class_='QuestionHeader-title')
            title = title.get_text(strip=True) if title else "知乎内容"
            
            # 提取正文
            content_div = soup.find('div', class_='RichContent-inner')
            if content_div:
                content = content_div.get_text(separator='\n', strip=True)
            else:
                content = title
            
            # 使用Claude分析
            result = self.claude.generate_summary_and_tags(content, title)
            
            return {
                "type": "link",
                "title": title,
                "content": content[:2000],  # 限制长度
                "summary": result["summary"],
                "tags": result["tags"],
                "source_url": url
            }
        except Exception as e:
            return self._process_generic_link(url)
    
    def _process_generic_link(self, url: str) -> Dict:
        """通用网页抓取 - 使用Claude分析"""
        try:
            resp = self.session.get(url, timeout=10)
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # 提取标题
            title = soup.find('title')
            title = title.get_text(strip=True) if title else urlparse(url).netloc
            
            # 提取正文（优先找article或main）
            content_div = soup.find('article') or soup.find('main') or soup.find('body')
            if content_div:
                # 清理脚本和样式
                for script in content_div(["script", "style"]):
                    script.decompose()
                content = content_div.get_text(separator='\n', strip=True)
            else:
                content = title
            
            # 清理空白
            content = re.sub(r'\n+', '\n', content)
            content = content[:3000]  # 限制长度
            
            # 使用Claude分析
            result = self.claude.generate_summary_and_tags(content, title)
            
            return {
                "type": "link",
                "title": title,
                "content": content,
                "summary": result["summary"],
                "tags": result["tags"],
                "source_url": url
            }
        except Exception as e:
            return {
                "type": "link",
                "title": f"网页: {urlparse(url).netloc}",
                "content": url,
                "summary": f"已保存链接",
                "tags": ["待整理"],
                "source_url": url
            }
    
    def _process_image(self, image_data: str) -> Dict:
        """处理图片 - 暂不支持OCR"""
        return {
            "type": "image",
            "title": "图片内容",
            "content": image_data[:100] + "..." if len(image_data) > 100 else image_data,
            "summary": "图片已保存（OCR功能开发中）",
            "tags": ["图片"],
            "source_url": ""
        }

# 单例
_processor = None

def get_processor() -> ContentProcessor:
    global _processor
    if _processor is None:
        _processor = ContentProcessor()
    return _processor
