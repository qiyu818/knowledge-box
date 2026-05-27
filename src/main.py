"""
飞书知识盒子 - FastAPI服务入口
"""
import json
import base64
from typing import Dict, Optional
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from feishu_bot import get_bot
from config import FEISHU_VERIFICATION_TOKEN, FEISHU_ENCRYPT_KEY

app = FastAPI(title="知识盒子", description="AI驱动的个人知识管理助手")

class FeishuEvent(BaseModel):
    """飞书事件结构"""
    uuid: Optional[str] = None
    token: Optional[str] = None
    ts: Optional[str] = None
    type: Optional[str] = None
    event: Optional[Dict] = None
    challenge: Optional[str] = None  # URL验证用

@app.get("/")
async def root():
    """健康检查"""
    return {"status": "ok", "service": "知识盒子"}

@app.get("/health")
async def health():
    """健康检查端点"""
    return {"status": "healthy"}

@app.post("/webhook/feishu")
async def feishu_webhook(request: Request):
    """
    飞书机器人Webhook入口
    
    处理两种事件：
    1. URL验证（challenge）
    2. 消息事件（im.message.receive_v1）
    """
    try:
        body = await request.body()
        data = json.loads(body)
        
        # 1. URL验证
        if "challenge" in data:
            return JSONResponse({
                "challenge": data["challenge"]
            })
        
        # 2. 验证token（可选的安全检查）
        token = data.get("token")
        if FEISHU_VERIFICATION_TOKEN and token != FEISHU_VERIFICATION_TOKEN:
            # 开发阶段可以跳过验证
            pass
        
        # 3. 处理事件
        event_type = data.get("header", {}).get("event_type")
        
        if event_type == "im.message.receive_v1":
            return await handle_message_event(data)
        
        # 其他事件忽略
        return JSONResponse({"status": "ok"})
        
    except Exception as e:
        print(f"Webhook error: {e}")
        return JSONResponse({"status": "error", "message": str(e)})

async def handle_message_event(data: Dict) -> JSONResponse:
    """处理消息事件"""
    try:
        event = data.get("event", {})
        message = event.get("message", {})
        sender = event.get("sender", {})
        
        # 提取信息
        user_id = sender.get("sender_id", {}).get("user_id", "unknown")
        msg_type = message.get("message_type", "text")
        content_str = message.get("content", "{}")
        
        # 解析内容
        try:
            content_data = json.loads(content_str)
        except:
            content_data = {"text": content_str}
        
        # 提取文本内容
        if msg_type == "text":
            text = content_data.get("text", "").strip()
        elif msg_type == "share_chat" or msg_type == "share_user":
            text = content_data.get("title", "分享内容")
        else:
            text = str(content_data)
        
        # 构建消息数据
        message_data = {
            "content": text,
            "message_type": msg_type,
            "raw_content": content_data
        }
        
        # 调用机器人处理
        bot = get_bot()
        reply_text = bot.handle_message(message_data, user_id)
        
        # 返回回复（飞书需要特定的消息格式）
        return JSONResponse({
            "status": "ok",
            "reply": reply_text
        })
        
    except Exception as e:
        print(f"Message handling error: {e}")
        return JSONResponse({
            "status": "error", 
            "message": str(e)
        })

@app.post("/api/save")
async def api_save(request: Request):
    """
    直接API接口 - 保存内容
    用于测试或第三方集成
    """
    try:
        data = await request.json()
        content = data.get("content", "")
        user_id = data.get("user_id", "api_user")
        
        if not content:
            raise HTTPException(status_code=400, detail="Content is required")
        
        bot = get_bot()
        reply = bot.handle_message(
            {"content": content, "message_type": "text"},
            user_id
        )
        
        return {"status": "ok", "message": reply}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/search")
async def api_search(request: Request):
    """
    直接API接口 - 搜索内容
    """
    try:
        data = await request.json()
        query = data.get("query", "")
        user_id = data.get("user_id", "api_user")
        
        if not query:
            raise HTTPException(status_code=400, detail="Query is required")
        
        bot = get_bot()
        reply = bot.handle_message(
            {"content": f"搜 {query}", "message_type": "text"},
            user_id
        )
        
        return {"status": "ok", "results": reply}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
async def api_stats(user_id: Optional[str] = ""):
    """获取统计信息"""
    try:
        from storage_simple import get_store
        store = get_store()
        stats = store.get_stats(user_id=user_id)
        return {"status": "ok", "data": stats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
