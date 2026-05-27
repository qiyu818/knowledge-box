# 🚀 知识盒子 - 部署指南

## 方案一：本地演示（最快，5分钟）

适合：比赛现场演示、本地体验

### 步骤

1. **安装Python依赖**
```bash
cd knowledge-box
pip install -r requirements.txt
```

2. **运行演示脚本**
```bash
python demo.py
```

3. **体验功能**
- 输入文字测试保存
- 输入"搜 xxx"测试搜索
- 输入"最近"查看列表

> ⚠️ 首次运行会下载嵌入模型（约100MB），请保持网络畅通

---

## 方案二：部署到云端（推荐，比赛使用）

适合：让他人体验、手机端使用

### 选择免费平台

| 平台 | 优点 | 缺点 |
|------|------|------|
| **Render** | 免费、支持Python、自动部署 | 冷启动慢 |
| **Railway** | 免费额度充足、易用 | 需要绑卡 |
| **Vercel** | 快、免费 | 不适合长运行服务 |

推荐 **Render**（完全免费，无需绑卡）

### Render部署步骤

1. **Fork/上传代码到GitHub**
   - 创建GitHub仓库
   - 上传 `knowledge-box` 文件夹内容

2. **注册Render账号**
   - 访问 https://render.com
   - 用GitHub账号登录

3. **创建Web Service**
   - 点击 "New +" → "Web Service"
   - 选择你的GitHub仓库
   - 配置：
     - **Name**: knowledge-box
     - **Runtime**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `cd src && python main.py`
   - 点击 "Create Web Service"

4. **等待部署完成**
   - 约2-3分钟
   - 获得域名：`https://knowledge-box-xxx.onrender.com`

5. **配置飞书机器人**
   - 见下方「飞书配置」章节

---

## 方案三：飞书机器人完整配置

### 1. 创建飞书应用

1. 访问 https://open.feishu.cn/app
2. 点击「创建企业自建应用」
3. 填写应用名称：「知识盒子」
4. 点击「创建」

### 2. 开启机器人能力

1. 左侧菜单 → 「机器人」
2. 开启「机器人能力」
3. 设置：
   - 机器人名称：知识盒子
   - 描述：你的AI知识管理助手
   - 消息卡片：开启

### 3. 获取凭证

1. 左侧菜单 → 「凭证与基础信息」
2. 复制：
   - App ID
   - App Secret

### 4. 配置事件订阅

1. 左侧菜单 → 「事件订阅」
2. 开启「加密策略」（可选）
3. 设置「请求地址」：
   - 你的Render域名 + `/webhook/feishu`
   - 例如：`https://knowledge-box-xxx.onrender.com/webhook/feishu`
4. 点击「保存」验证URL

### 5. 添加事件

在「事件订阅」页面，添加以下事件：
- ✅ `im.message.receive_v1`（接收消息）

### 6. 配置权限

1. 左侧菜单 → 「权限管理」
2. 开通以下权限：
   - ✅ `im:chat:readonly`（读取群组信息）
   - ✅ `im:message:send`（发送消息）
   - ✅ `im:message.group_msg`（接收群消息）

### 7. 发布应用

1. 左侧菜单 → 「版本管理与发布」
2. 点击「创建版本」
3. 填写版本信息，点击「保存」
4. 点击「申请发布」→「确认发布」

### 8. 使用机器人

1. 在飞书搜索你的应用名称「知识盒子」
2. 点击「添加」→「添加到对话」
3. 选择「我的专属机器人」或某个群聊
4. 开始发送消息测试！

---

## 配置环境变量

在Render（或其他平台）设置环境变量：

```
FEISHU_APP_ID=cli_xxxxxxxxxx
FEISHU_APP_SECRET=xxxxxxxxxx
FEISHU_VERIFICATION_TOKEN=xxxxxxxxxx
```

获取方式：
- `FEISHU_VERIFICATION_TOKEN`：飞书开放平台 → 事件订阅 → Verification Token

---

## 验证部署

部署完成后，访问以下地址测试：

```
https://你的域名/health
```

返回 `{"status": "healthy"}` 表示成功！

---

## 常见问题

### Q: Render免费版会休眠？
A: 是的，15分钟无访问会休眠，下次访问需等待30秒唤醒。比赛前访问一次即可。

### Q: 数据会丢失吗？
A: Render免费版每次部署会重置文件系统。如需持久化，需接入云端数据库（如Supabase免费版）。

### Q: 可以多人使用吗？
A: 可以，每个用户的数据是隔离的（按飞书user_id区分）。

---

## 比赛演示建议

1. **提前准备**：部署好并测试通过
2. **现场演示**：
   - 展示保存一条笔记
   - 展示语义搜索
   - 展示自动标签
3. **让观众扫码体验**：把机器人添加到群聊

祝你比赛顺利！🏆
