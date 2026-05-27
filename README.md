# 📦 知识盒子 - AI个人知识管理助手

> 一个基于飞书的智能知识管理机器人，支持保存、分类、语义搜索你的碎片化知识。

## ✨ 功能特点

- 🤖 **智能保存** - 发送文字、链接自动保存并分类
- 🔍 **语义搜索** - 用自然语言描述就能找到想要的内容
- 🏷️ **自动标签** - AI自动识别内容主题，无需手动整理
- 📱 **随时可用** - 飞书App内直接使用，手机电脑同步

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

> 首次运行会自动下载嵌入模型（约100MB）

### 2. 配置飞书应用

1. 访问 [飞书开放平台](https://open.feishu.cn/)
2. 创建企业自建应用
3. 开启机器人能力
4. 获取 App ID 和 App Secret
5. 复制 `.env.example` 为 `.env`，填入配置

### 3. 启动服务

```bash
cd src
python main.py
```

服务将在 `http://localhost:8000` 启动

### 4. 配置飞书Webhook

1. 在飞书开放平台设置事件订阅URL：`https://你的域名/webhook/feishu`
2. 订阅事件：`im.message.receive_v1`
3. 发布应用并添加机器人到聊天

## 📖 使用指南

### 保存内容
直接发送文字、链接给机器人：
- 文字笔记
- 知乎/小红书/B站链接
- 抖音链接（会保存，需手动查看）

### 查找内容

| 命令 | 说明 |
|------|------|
| `搜 关键词` | 语义搜索知识库 |
| `找 关键词` | 同上 |
| `最近` | 查看最近保存的内容 |
| `统计` | 查看数据统计 |
| `帮助` | 显示使用指南 |

### 示例对话

```
你: 今天看到一篇文章讲Python装饰器的，讲得很好
机器人: ✅ 已收录到知识库
       📌 **今天看到一篇文章讲Python装饰器...**
       🏷️ 标签: 技术, 学习
       📝 摘要: 今天看到一篇文章讲Python装饰器的，讲得很好...
       💡 发送「搜 关键词」可以随时找到它

你: 搜 Python装饰器
机器人: 🔍 找到 3 条相关内容:
       1. **今天看到一篇文章讲Python装饰器...**
          摘要: 今天看到一篇文章讲Python装饰器的...
          标签: 技术, 学习
```

## 🏗️ 技术架构

```
用户消息 → 飞书 → Webhook → FastAPI → 内容处理 → 向量存储(ChromaDB)
                                              ↓
                    回复 ← 格式化 ← 语义搜索/内容检索 ← 查询
```

- **FastAPI** - Web服务框架
- **ChromaDB** - 本地向量数据库
- **Sentence-Transformers** - 文本嵌入模型
- **BeautifulSoup** - 网页内容抓取

## 📁 项目结构

```
knowledge-box/
├── src/
│   ├── main.py              # FastAPI入口
│   ├── feishu_bot.py        # 飞书机器人逻辑
│   ├── storage.py           # 向量存储模块
│   ├── content_processor.py # 内容处理模块
│   └── config.py            # 配置文件
├── data/                    # 数据存储目录
│   └── chroma_db/          # 向量数据库
├── requirements.txt         # 依赖
├── .env.example            # 环境变量示例
└── README.md               # 本文件
```

## 🔧 进阶配置

### 使用云端向量数据库

修改 `config.py` 中的 `CHROMA_DB_PATH` 为云端Chroma实例地址

### 接入OpenAI增强摘要

在 `.env` 中配置 `OPENAI_API_KEY`，会自动使用GPT生成更精准的摘要

## 📝 待办事项

- [ ] 图片OCR识别
- [ ] 语音消息转文字
- [ ] 定期回顾提醒
- [ ] 知识图谱可视化
- [ ] 多设备数据同步

## 📄 License

MIT License
