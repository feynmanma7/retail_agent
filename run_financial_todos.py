"""
理财待办系统快速启动脚本
"""
import sys


def check_ollama():
    """检查Ollama是否可用"""
    try:
        from ollama import chat
        # 测试连接
        response = chat(
            model='qwen3:0.6b',
            messages=[{'role': 'user', 'content': 'test'}]
        )
        return True
    except Exception as e:
        print(f"⚠ Ollama不可用: {e}")
        return False


def main():
    """主函数"""
    print("="*80)
    print("理财清理智能待办、问答系统")
    print("="*80)
    print()
    
    # 检查Ollama
    ollama_available = check_ollama()
    if ollama_available:
        print("✓ Ollama服务正常")
        print("  模型: qwen3:0.6b")
        print("  智能问答功能已启用")
    else:
        print("⚠ Ollama服务不可用")
        print("  智能问答将使用模拟响应")
        print("  如需使用真实LLM，请:")
        print("  1. 安装Ollama: https://ollama.ai/download")
        print("  2. 拉取模型: ollama pull qwen3:0.6b")
    
    print("\n" + "="*80)
    print()
    
    # 导入并运行主程序
    from financial_todos import main as run_main
    run_main()


if __name__ == "__main__":
    main()
