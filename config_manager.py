"""
配置文件管理器
处理YAML配置文件的读取和解析
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

class ConfigManager:
    def __init__(self, config_file: str = "config.yaml"):
        self.config_file = Path(config_file)
        self.config = self.load_config()

    def load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if not self.config_file.exists():
            return self.get_default_config()

        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            return self.validate_config(config)
        except Exception as e:
            print(f"警告: 配置文件加载失败 {self.config_file}: {e}")
            return self.get_default_config()

    def get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            'api': {
                'base_url': 'https://api.moonshot.cn/v1',
                'api_key': '',
                'model': 'kimi-k2-0905-preview'
            },
            'processing': {
                'min_chars': 1000,
                'parallel': True,
                'max_workers': 5
            },
            'output': {
                'output_dir': 'output',
                'save_files': True
            },
            'prompt': {
                'difficulty_level': '高中以上'
            }
        }

    def validate_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """验证并补充配置"""
        default_config = self.get_default_config()

        # 确保所有必需的顶级键存在
        for key in default_config:
            if key not in config:
                config[key] = default_config[key]
            elif isinstance(default_config[key], dict):
                # 对于嵌套字典，确保所有子键存在
                for sub_key in default_config[key]:
                    if sub_key not in config[key]:
                        config[key][sub_key] = default_config[key][sub_key]

        return config

    def get_api_key(self) -> str:
        """获取API密钥，优先级：配置 > 环境变量"""
        # 1. 配置文件中指定的API密钥
        config_api_key = self.config['api'].get('api_key', '')
        if config_api_key:
            return config_api_key

        # 2. 环境变量
        env_vars = ['MOONSHOT_API_KEY', 'KIMI_API_KEY', 'OPENAI_API_KEY', 'API_KEY']
        for var in env_vars:
            api_key = os.getenv(var)
            if api_key:
                print(f"使用环境变量: {var}")
                return api_key

        return ''

    def get_output_dir(self, input_file: str) -> Path:
        """根据输入文件获取输出目录"""
        input_path = Path(input_file)
        input_name = input_path.stem

        # 使用配置中的输出目录，默认为 'output'
        base_output_dir = Path(self.config['output']['output_dir'])

        # 为每个输入文件创建独立的子目录
        output_dir = base_output_dir / input_name

        # 确保输出目录存在
        output_dir.mkdir(parents=True, exist_ok=True)

        return output_dir

    def get(self, section: str, key: str = None, default: Any = None) -> Any:
        """获取配置值"""
        if key is None:
            return self.config.get(section, default)
        return self.config.get(section, {}).get(key, default)

    def save_config(self):
        """保存当前配置到文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
            print(f"配置已保存到: {self.config_file}")
        except Exception as e:
            print(f"保存配置文件失败: {e}")