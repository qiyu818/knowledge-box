"""测试脚本"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from feishu_bot import FeishuBot

print("=" * 50)
print("知识盒子 - 功能测试")
print("=" * 50)

bot = FeishuBot()

# 测试1: 保存文字
print("\n[测试1] 保存文字笔记...")
result = bot.handle_message({"content": "今天学习了Python的装饰器，感觉很有用", "message_type": "text"}, "user1")
print(result)

# 测试2: 保存链接
print("\n[测试2] 保存知乎链接...")
result = bot.handle_message({"content": "https://www.zhihu.com/question/123456", "message_type": "text"}, "user1")
print(result)

# 测试3: 搜索
print("\n[测试3] 搜索Python相关内容...")
result = bot.handle_message({"content": "搜 Python", "message_type": "text"}, "user1")
print(result)

# 测试4: 查看最近
print("\n[测试4] 查看最近保存...")
result = bot.handle_message({"content": "最近", "message_type": "text"}, "user1")
print(result)

# 测试5: 统计
print("\n[测试5] 查看统计...")
result = bot.handle_message({"content": "统计", "message_type": "text"}, "user1")
print(result)

print("\n" + "=" * 50)
print("测试完成！")
print("=" * 50)
