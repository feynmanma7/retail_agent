"""
快速运行脚本 - 自动选择示例模式
"""
import sys


def print_menu():
    """打印菜单"""
    print("=" * 80)
    print("轻量级Agent框架 - 示例程序")
    print("=" * 80)
    print()
    print("请选择运行模式:")
    print("  1. 手动规划模式 (不使用LLM)")
    print("  2. LLM智能规划模式 (需要Ollama服务)")
    print("  3. 查看已加载的Skills")
    print("  q. 退出")
    print()


def show_skills():
    """展示已加载的skills"""
    from agent_core import SkillLoader
    
    loader = SkillLoader(skill_dir="skills")
    loader.load_all_skills()
    
    print("\n已加载的Skills:")
    print("-" * 80)
    for skill_info in loader.list_skills():
        print(f"\n名称: {skill_info['name']}")
        print(f"描述: {skill_info['description']}")
        print(f"参数: {json.dumps(skill_info['parameters'], indent=2, ensure_ascii=False)}")


def run_manual_mode():
    """运行手动规划模式"""
    print("\n正在启动手动规划模式...")
    print("-" * 80)
    from example_manual_agent import main
    main()


def run_llm_mode():
    """运行LLM规划模式"""
    print("\n正在启动LLM智能规划模式...")
    print("-" * 80)
    print("注意: 需要确保Ollama服务已启动，并且已下载qwen3:0.6b模型")
    print("      可以运行: ollama pull qwen3:0.6b")
    print("-" * 80)
    
    # 检查ollama是否可用
    try:
        from ollama import chat
        test_response = chat(model='qwen3:0.6b', 
                            messages=[{'role': 'user', 'content': 'hi'}])
        print("✓ Ollama服务连接成功")
    except Exception as e:
        print(f"✗ Ollama服务连接失败: {e}")
        print("  请先安装Ollama: https://ollama.ai/download")
        print("  然后运行: ollama pull qwen3:0.6b")
        return
    
    from example_llm_agent import main
    main()


if __name__ == "__main__":
    import json
    
    if len(sys.argv) > 1:
        # 命令行参数模式
        mode = sys.argv[1]
        if mode == "1":
            run_manual_mode()
        elif mode == "2":
            run_llm_mode()
        elif mode == "3":
            show_skills()
        else:
            print(f"未知模式: {mode}")
            print("使用方式: python run_example.py [1|2|3]")
    else:
        # 交互式菜单模式
        while True:
            print_menu()
            choice = input("请输入选择: ").strip()
            
            if choice == "1":
                run_manual_mode()
            elif choice == "2":
                run_llm_mode()
            elif choice == "3":
                show_skills()
            elif choice.lower() == "q":
                print("\n退出程序")
                break
            else:
                print("\n无效选择，请重新输入")
            
            input("\n按Enter键继续...")
