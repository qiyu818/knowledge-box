"""
知识盒子 - 本地演示脚本
无需飞书，直接在命令行体验核心功能
"""
import sys
import os

# 添加src到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from feishu_bot import FeishuBot

class DemoBot:
    def __init__(self):
        print("正在初始化知识盒子...")
        print("首次运行会下载嵌入模型(约100MB)，请稍等...")
        self.bot = FeishuBot()
        print("初始化完成！\n")
    
    def run(self):
        print("=" * 50)
        print("知识盒子 - 本地演示模式")
        print("=" * 50)
        print("\n支持的命令：")
        print("  - 直接输入文字/链接：保存到知识库")
        print("  - 搜 [关键词]：搜索知识库")
        print("  - 找 [关键词]：同上")
        print("  - 最近：查看最近保存的内容")
        print("  - 统计：查看数据统计")
        print("  - 帮助：显示帮助信息")
        print("  - 退出：结束演示\n")
        
        while True:
            try:
                user_input = input("> ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ["退出", "exit", "quit", "q"]:
                    print("\n再见！")
                    break
                
                # 模拟飞书消息格式
                message_data = {
                    "content": user_input,
                    "message_type": "text"
                }
                
                # 调用机器人处理
                reply = self.bot.handle_message(message_data, "demo_user")
                
                print(f"\n{reply}\n")
                
            except KeyboardInterrupt:
                print("\n\n再见！")
                break
            except Exception as e:
                print(f"\n错误: {e}\n")

if __name__ == "__main__":
    demo = DemoBot()
    demo.run()
