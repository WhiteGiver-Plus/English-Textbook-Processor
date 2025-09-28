# 英文Markdown智能学习工具

一个基于大语言模型的英文文本处理工具，支持并行翻译、词汇标注和多种格式输出。

## 🌟 功能特性

- **智能翻译**: 使用大模型提供准确的中文翻译
- **词汇标注**: 自动识别高中以上难度的词汇和短语
- **短语支持**: 包含固定搭配、习语、多词动词短语
- **智能分段**: 按1000字符智能合并段落，避免过短片段
- **多格式输出**: 支持JSON、Markdown、词汇表等多种格式
- **自定义配置**: 可自定义提示词和处理参数
- **批量处理**: 支持长文本分段并行处理
- **统计信息**: 提供难度评分和学习统计
- **命令行支持**: 可直接处理markdown文件

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥

#### 方法1：环境变量（推荐）
```bash
export MOONSHOT_API_KEY="your_api_key_here"
```

#### 方法2：命令行参数
```bash
python cli_processor.py input.md --api-key your_api_key_here
```

#### 方法3：在代码中设置
```python
API_KEY = "your_api_key_here"  # 替换为你的API密钥
BASE_URL = "https://api.moonshot.cn/v1"
```

### 3. 命令行使用（新功能）

#### 基础用法
```bash
# 使用环境变量API密钥
python cli_processor.py input.md

# 指定API密钥
python cli_processor.py input.md --api-key YOUR_KEY

# 自定义分段长度（默认1000字符）
python cli_processor.py input.md --min-chars 1500

# 自定义输出文件名
python cli_processor.py input.md --output my_report
```

#### 高级选项
```bash
# 只处理不保存文件
python cli_processor.py input.md --no-save

# 显示详细处理信息
python cli_processor.py input.md --verbose

# 查看帮助信息
python cli_processor.py --help
```

### 4. Python代码使用

```python
from english_processor import EnglishMarkdownProcessor

# 创建处理器
processor = EnglishMarkdownProcessor(API_KEY, BASE_URL)

# 处理文本
english_text = """
The implementation of machine learning algorithms requires meticulous attention to data preprocessing and feature engineering.
"""

# 处理并得到结果
result = processor.process_markdown(english_text)
print(result['formatted_output'])

# 查看统计信息
print(f"词汇数: {result['statistics']['total_vocabulary']}")
print(f"平均难度: {result['statistics']['avg_difficulty']}")
```

## 📋 智能分段功能

### 分段规则
默认按1000字符智能合并段落：
- 合并小段文本直到达到1000字符
- 在段落边界处合并，保持语义完整
- 避免过短片段，提高处理效率
- 可自定义最小字符数

### 示例
```
输入: 多个短段落
段落1 (200字符)
段落2 (300字符)
段落3 (600字符)

输出: 智能合并
合并段1 (500字符) = 段落1 + 段落2
合并段2 (600字符) = 段落3
```

## 📋 输入输出格式

### 输入格式
支持任何英文文本，包括：
- 普通段落文本
- Markdown格式文本
- 学术文章
- 技术文档

### 输出格式

#### 1. 处理结果包含：
```json
{
  "formatted_output": "格式化输出内容",
  "results": [
    {
      "original": "原文",
      "translation": "翻译",
      "vocabulary": ["词汇1", "词汇2"],
      "difficulty_score": 8
    }
  ],
  "statistics": {
    "total_paragraphs": 1,
    "total_vocabulary": 8,
    "avg_difficulty": 8.0
  }
}
```

#### 2. 生成的文件：
- `processed_results.json` - 完整处理数据
- `processed_notes.md` - 可读学习笔记
- `processed_vocabulary.json` - 词汇表

## 📝 使用示例

### 示例1：基础文本处理

```python
# 简单文本
simple_text = """
Artificial intelligence has revolutionized the way we interact with technology.
"""

result = processor.process_markdown(simple_text)
print(result['formatted_output'])
```

**输出示例：**
```
# 英文学习处理结果

**处理时间:** 2024-01-01 12:00:00
**段落数:** 1  |  **词汇数:** 4

## 段落 1

**原文:**
Artificial intelligence has revolutionized the way we interact with technology.

**翻译:**
人工智能已经彻底改变了我们与技术互动的方式。

**词汇解析:**
• artificial - /ˌɑːrtɪˈfɪʃəl/ (adj.) 人工的；人造的
• intelligence - /ɪnˈtelɪdʒəns/ (n.) 智能；智力
• revolutionize - /ˌrevəˈluːʃənaɪz/ (v.) 彻底改变；革命化
• interact - /ˌɪntərˈækt/ (v.) 互动；相互作用
```

### 示例2：学术文本处理

```python
# 学术文本
academic_text = """
The epistemological foundations of quantum mechanics have engendered profound debates within the scientific community.
"""

result = processor.process_markdown(academic_text)
```

### 示例3：自定义提示词

```python
# 使用自定义提示词
from customize_prompt import interactive_prompt_customization

# 运行交互式定制工具
interactive_prompt_customization()

# 然后重新创建处理器以应用新配置
processor = EnglishMarkdownProcessor(API_KEY, BASE_URL)
```

## ⚙️ 配置选项

### 提示词配置 (`prompt_config.json`)

```json
{
  "base_prompt": "自定义提示词内容...",
  "difficulty_level": "高中以上",
  "annotation_style": "详细",
  "additional_requirements": "特殊要求..."
}
```

### 运行交互式配置工具

```bash
python customize_prompt.py
```

选择：
1. 修改难度级别
2. 修改标注风格
3. 添加特殊要求
4. 完全自定义提示词
5. 恢复默认设置

## 🔑 API密钥配置详情

### 环境变量设置
```bash
# Linux/Mac
export MOONSHOT_API_KEY="your_api_key_here"

# Windows
set MOONSHOT_API_KEY=your_api_key_here

# PowerShell
$env:MOONSHOT_API_KEY="your_api_key_here"
```

### 获取API密钥
1. 访问 [Moonshot AI平台](https://platform.moonshot.cn/)
2. 注册账号并登录
3. 进入API密钥管理页面
4. 创建新的API密钥

### 支持的密钥变量名
系统会按以下顺序查找密钥：
1. `MOONSHOT_API_KEY` (推荐)
2. `KIMI_API_KEY`
3. `OPENAI_API_KEY`
4. `API_KEY`

## 📊 词汇标注规则

工具会自动识别以下类型的词汇：

### 1. 单个难词
- 专业术语：`algorithm` (算法)
- 学术词汇：`epistemological` (认识论的)
- 生僻词：`obfuscation` (混淆)
- 抽象概念：`transcendental` (超验的)

### 2. 短语和搭配
- 固定搭配：`take into account` (考虑到)
- 习语：`break the ice` (打破僵局)
- 多词动词：`carry out` (执行)
- 介词短语：`in terms of` (就...而言)

### 3. 标注格式
```
• word - /wɜːrd/ (n.) 单词；词
• take into account - /teɪk ˈɪntə əˈkaʊnt/ (短语) 考虑到；顾及
• artificial intelligence - /ˌɑːrtɪˈfɪʃəl ɪnˈtelɪdʒəns/ (n.) [计算机] 人工智能
```

## 🔧 高级用法

### 批量处理多个文件

```python
import os

# 处理文件夹中的所有文本文件
text_files = [f for f in os.listdir('input_folder') if f.endswith('.txt')]

for file in text_files:
    with open(f'input_folder/{file}', 'r', encoding='utf-8') as f:
        content = f.read()

    result = processor.process_markdown(content, output_prefix=f"output_{file[:-4]}")
    print(f"已处理: {file}")
```

### 仅获取词汇表

```python
# 处理但不保存文件
result = processor.process_markdown(text, save_files=False)

# 获取词汇表数据
vocab_data = processor.create_vocabulary_json(result['results'])
print(f"共识别 {vocab_data['vocabulary_count']} 个词汇")
```

### 自定义输出格式

```python
# 修改输出格式
class CustomProcessor(EnglishMarkdownProcessor):
    def format_comprehensive_output(self, results):
        # 自定义格式逻辑
        pass
```

## 📚 学习建议

1. **循序渐进**: 从简单文本开始，逐步提高难度
2. **重复学习**: 定期复习生成的词汇表
3. **上下文学习**: 结合原文和翻译理解词汇用法
4. **短语积累**: 特别注意固定搭配和习语的学习
5. **难度评估**: 关注平均难度评分，选择合适的学习材料

## 🛠️ 故障排除

### 常见问题

1. **API调用失败**
   - 检查API密钥是否正确
   - 确认网络连接正常
   - 验证API额度是否充足

2. **词汇识别不完整**
   - 调整提示词配置
   - 增加特殊要求说明
   - 检查文本编码格式

3. **格式解析错误**
   - 检查大模型返回格式
   - 调整提示词中的格式要求
   - 查看解析日志

## 📄 输出文件说明

### 1. `processed_results.json`
包含完整的处理数据，适合程序后续处理和分析。

### 2. `processed_notes.md`
格式化的学习笔记，适合人工阅读和学习。

### 3. `processed_vocabulary.json`
结构化的词汇表，包含：
- 词汇基本信息（音标、词性、释义）
- 上下文例句
- 翻译对照
- 适合导入到其他学习工具

## 🤝 贡献建议

欢迎提交Issue和Pull Request来改进这个工具！

## 📄 许可证

MIT License - 详见LICENSE文件