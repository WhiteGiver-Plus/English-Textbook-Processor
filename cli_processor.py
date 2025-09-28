#!/usr/bin/env python3
"""
英文Markdown处理工具 - 命令行版本
支持指定文件和环境变量API密钥
"""

import os
import sys
import argparse
from pathlib import Path
from english_processor import EnglishMarkdownProcessor

def get_api_key():
    """获取API密钥，优先顺序：命令行参数 > 环境变量 > 配置文件"""
    # 1. 检查环境变量
    api_key = os.getenv('MOONSHOT_API_KEY')
    if api_key:
        return api_key

    # 2. 检查其他可能的环境变量名称
    env_vars = ['KIMI_API_KEY', 'OPENAI_API_KEY', 'API_KEY']
    for var in env_vars:
        api_key = os.getenv(var)
        if api_key:
            print(f"使用环境变量: {var}")
            return api_key

    return None

def process_file(input_file, api_key=None, min_chars=1000, output_prefix=None, save_files=True, parallel=True, max_workers=16):
    """处理单个文件"""

    # 如果未提供API密钥，尝试获取
    if not api_key:
        api_key = get_api_key()

    if not api_key:
        print("错误: 未提供API密钥")
        print("请通过以下方式提供API密钥:")
        print("1. 命令行参数: --api-key YOUR_KEY")
        print("2. 环境变量: export MOONSHOT_API_KEY=YOUR_KEY")
        print("3. 支持的变量名: MOONSHOT_API_KEY, KIMI_API_KEY, OPENAI_API_KEY, API_KEY")
        return False

    # 检查输入文件
    input_path = Path(input_file)
    if not input_path.exists():
        print(f"错误: 文件 {input_file} 不存在")
        return False

    # 读取文件内容
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"错误: 读取文件失败 - {str(e)}")
        return False

    if not content.strip():
        print("错误: 文件内容为空")
        return False

    # 设置输出文件名
    if not output_prefix:
        output_prefix = input_path.stem + "_processed"

    print(f"正在处理文件: {input_file}")
    print(f"API密钥: {api_key[:8]}..." if len(api_key) > 8 else "API密钥: 已设置")
    print(f"最小字符数: {min_chars}")
    print(f"输出前缀: {output_prefix}")
    print(f"并行处理: {'是' if parallel else '否'}")
    if parallel:
        print(f"最大工作线程数: {max_workers}")

    try:
        # 创建处理器
        processor = EnglishMarkdownProcessor(api_key, "https://api.moonshot.cn/v1", max_workers=max_workers)

        # 处理内容
        result = processor.process_markdown(
            content,
            save_files=save_files,
            output_prefix=output_prefix,
            parallel=parallel
        )

        print(f"\n处理完成!")
        print(f"段落数: {result['statistics']['total_paragraphs']}")
        print(f"词汇数: {result['statistics']['total_vocabulary']}")
        print(f"平均难度: {result['statistics']['avg_difficulty']:.1f}")

        if save_files:
            print(f"\n生成的文件:")
            expected_files = [
                f"{output_prefix}_results.json",
                f"{output_prefix}_notes.md",
                f"{output_prefix}_vocabulary.json"
            ]

            for file in expected_files:
                if os.path.exists(file):
                    print(f"✓ {file}")
                else:
                    print(f"✗ {file} (未生成)")

        return True

    except Exception as e:
        print(f"\n处理过程中出现错误: {str(e)}")
        print("可能的原因:")
        print("- API密钥无效或已过期")
        print("- 网络连接问题")
        print("- API额度不足")
        print("- 文本格式问题")
        return False

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='英文Markdown智能处理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
环境变量设置:
  export MOONSHOT_API_KEY=your_api_key_here

使用示例:
  # 使用环境变量API密钥
  python cli_processor.py input.md

  # 指定API密钥
  python cli_processor.py input.md --api-key YOUR_KEY

  # 自定义最小字符数和输出文件名
  python cli_processor.py input.md --min-chars 1500 --output business_report

  # 只处理不保存文件
  python cli_processor.py input.md --no-save

  # 禁用并行处理
  python cli_processor.py input.md --no-parallel

  # 自定义并行工作线程数
  python cli_processor.py input.md --max-workers 10
        """
    )

    # 基本参数
    parser.add_argument('input_file',
                       help='输入的markdown文件路径')

    # API配置
    parser.add_argument('--api-key', '-k',
                       help='API密钥（也可通过环境变量MOONSHOT_API_KEY设置）')

    # 处理选项
    parser.add_argument('--min-chars', '-m',
                       type=int,
                       default=1000,
                       help='每段最小字符数（默认：1000）')

    # 输出选项
    parser.add_argument('--output', '-o',
                       help='输出文件前缀（默认：输入文件名 + _processed）')

    parser.add_argument('--no-save',
                       action='store_true',
                       help='只处理不保存文件')

    # 并行处理选项
    parser.add_argument('--no-parallel',
                       action='store_true',
                       help='禁用并行处理，使用顺序处理')

    parser.add_argument('--max-workers',
                       type=int,
                       default=5,
                       help='并行处理的最大工作线程数（默认：5）')

    # 其他选项
    parser.add_argument('--verbose', '-v',
                       action='store_true',
                       help='显示详细处理信息')

    args = parser.parse_args()

    # 处理文件
    success = process_file(
        input_file=args.input_file,
        api_key=args.api_key,
        min_chars=args.min_chars,
        output_prefix=args.output,
        save_files=not args.no_save,
        parallel=not args.no_parallel,
        max_workers=args.max_workers
    )

    # 退出状态码
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()