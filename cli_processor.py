#!/usr/bin/env python3
"""
英文Markdown处理工具 - 命令行版本 (简化版)
支持YAML配置文件，简化参数，清晰的目录结构
"""

import argparse
import sys
from pathlib import Path
from config_manager import ConfigManager
from english_processor import EnglishMarkdownProcessor

def process_file(input_file: str, config_file: str = "config.yaml"):
    """处理单个文件"""

    # 加载配置
    config_manager = ConfigManager(config_file)

    # 获取API密钥
    api_key = config_manager.get_api_key()
    if not api_key:
        print("错误: 未提供API密钥")
        print("请通过以下方式提供API密钥:")
        print("1. 在config.yaml中设置api.api_key")
        print("2. 设置环境变量: export MOONSHOT_API_KEY=your_key")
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

    # 获取输出目录
    output_dir = config_manager.get_output_dir(input_file)
    print(f"输入文件: {input_file}")
    print(f"输出目录: {output_dir}")
    print(f"API密钥: {api_key[:5]}..." if len(api_key) > 5 else "API密钥: 已设置")

    try:
        # 创建处理器
        processor = EnglishMarkdownProcessor(
            api_key=api_key,
            base_url=config_manager.get('api', 'base_url'),
            model=config_manager.get('api', 'model'),
            max_workers=config_manager.get('processing', 'max_workers'),
            output_dir=output_dir,
            prompt_file=config_manager.get('prompt', 'file_path', 'prompt.txt')
        )

        # 处理内容
        result = processor.process_markdown(
            content,
            save_files=config_manager.get('output', 'save_files'),
            output_prefix="result",
            parallel=config_manager.get('processing', 'parallel')
        )

        print(f"\n处理完成!")
        print(f"段落数: {result['statistics']['total_paragraphs']}")
        print(f"词汇数: {result['statistics']['total_vocabulary']}")
        print(f"平均难度: {result['statistics']['avg_difficulty']:.1f}")

        return True

    except Exception as e:
        print(f"\n处理过程中出现错误: {str(e)}")
        return False

def main():
    """主函数 - 简化版命令行接口"""
    parser = argparse.ArgumentParser(
        description='英文Markdown智能处理工具 (简化版)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
配置文件:
  默认使用config.yaml，支持以下配置：
  - api.base_url: API基础URL
  - api.api_key: API密钥 (可选，优先使用环境变量)
  - api.model: 使用的模型
  - processing.min_chars: 每段最小字符数
  - processing.parallel: 是否并行处理
  - processing.max_workers: 最大工作线程数
  - output.output_dir: 输出目录
  - output.save_files: 是否保存文件

使用示例:
  # 基本使用 (使用默认配置)
  python cli_processor.py input.md

  # 指定配置文件
  python cli_processor.py input.md --config my_config.yaml

  # 查看帮助
  python cli_processor.py --help
        """
    )

    # 基本参数
    parser.add_argument('input_file',
                       help='输入的markdown文件路径')

    # 配置选项
    parser.add_argument('--config', '-c',
                       default='config.yaml',
                       help='配置文件路径 (默认: config.yaml)')

    args = parser.parse_args()

    # 处理文件
    success = process_file(
        input_file=args.input_file,
        config_file=args.config
    )

    # 退出状态码
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()