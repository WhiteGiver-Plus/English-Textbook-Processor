import json
import re
import os
from datetime import datetime
from typing import List, Dict, Tuple, Any
from openai import OpenAI
import concurrent.futures
import threading

class EnglishMarkdownProcessor:
    def __init__(self, api_key: str, base_url: str, model: str = "kimi-k2-0905-preview", max_workers: int = 5):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.max_workers = max_workers
        self.load_prompt_config()
        # 使用线程本地存储为每个线程创建独立的客户端
        self._local = threading.local()

    def get_client(self):
        """获取线程安全的OpenAI客户端"""
        if not hasattr(self._local, 'client'):
            self._local.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
        return self._local.client

    def load_prompt_config(self):
        """加载提示词配置"""
        try:
            with open('prompt_config.json', 'r', encoding='utf-8') as f:
                config = json.load(f)
            self.base_prompt = config.get('base_prompt', self.get_default_prompt())
            self.difficulty_level = config.get('difficulty_level', '高中以上')
        except FileNotFoundError:
            self.base_prompt = self.get_default_prompt()
            self.difficulty_level = '高中以上'

    def get_default_prompt(self) -> str:
        return """你是一个专业的英文学习助手。我会给你一段英文文本，请严格按照以下格式处理：

1. 提供准确、自然的中文翻译
2. 标注所有高中以上难度的词汇，包括：
   - 单个难词（专业术语、复杂词汇、生僻词、学术词汇等）
   - 固定短语和搭配（如：take into account, in terms of等）
   - 习语和惯用语
   - 多词动词短语
3. 每个词汇/短语需要提供：音标、词性、中文释义
4. 不要遗漏任何难词或难理解的短语

返回格式必须如下，严格使用这个格式（参考示例）：

示例输入：
"The implementation of machine learning algorithms requires meticulous attention to data preprocessing and feature engineering."

示例输出：
机器学习算法的实施需要对数据预处理和特征工程给予细致的关注。

[词汇解析]
• implementation - /ˌɪmplɪmenˈteɪʃən/ (n.) 实施；执行
• machine learning - /məˈʃiːn ˈlɜːrnɪŋ/ (n.) [计算机] 机器学习
• algorithm - /ˈælɡərɪðəm/ (n.) [计算机] 算法
• meticulous - /məˈtɪkjələs/ (adj.) 细致的；一丝不苟的
• attention - /əˈtenʃən/ (n.) 注意；关注
• preprocessing - /ˌpriːˈprəʊsesɪŋ/ (n.) [计算机] 预处理
• feature engineering - /ˈfiːtʃər ˌendʒɪˈnɪrɪŋ/ (n.) [机器学习] 特征工程
• take into account - /teɪk ˈɪntə əˈkaʊnt/ (短语) 考虑到；顾及

注意：
- 词汇解析部分必须完整，不能省略
- 要包含短语和固定搭配
- 专业术语要标注所属领域
- 音标要准确"""

    def split_paragraphs(self, text: str, min_chars: int = 1000) -> List[str]:
        """智能分段：合并小段直到达到最小字符数"""
        # 首先按段落分割
        raw_paragraphs = re.split(r'\n\s*\n', text.strip())
        raw_paragraphs = [p.strip() for p in raw_paragraphs if p.strip()]

        if not raw_paragraphs:
            return []

        # 合并小段直到达到最小字符数
        merged_paragraphs = []
        current_paragraph = raw_paragraphs[0]

        for i in range(1, len(raw_paragraphs)):
            # 如果当前段加上新段不超过限制，就合并
            if len(current_paragraph) + len(raw_paragraphs[i]) < min_chars:
                current_paragraph += "\n\n" + raw_paragraphs[i]
            else:
                # 否则保存当前段，开始新段
                merged_paragraphs.append(current_paragraph)
                current_paragraph = raw_paragraphs[i]

        # 添加最后一段
        merged_paragraphs.append(current_paragraph)

        return merged_paragraphs

    def process_paragraph(self, paragraph: str) -> Dict[str, str]:
        """处理单个段落"""
        messages = [
            {"role": "system", "content": self.base_prompt},
            {"role": "user", "content": paragraph}
        ]

        try:
            client = self.get_client()
            completion = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.3,
                max_tokens=2000
            )

            result = completion.choices[0].message.content
            return self.parse_result(result, paragraph)

        except Exception as e:
            return {
                'original': paragraph,
                'translation': f"翻译失败: {str(e)}",
                'vocabulary': []
            }

    def parse_result(self, result: str, original: str) -> Dict[str, str]:
        """解析大模型返回的结果"""
        lines = result.strip().split('\n')

        parsed = {
            'response': result,
            'original': original,
            'translation': '',
            'vocabulary': [],
            'timestamp': '',
            'difficulty_score': 0
        }

        # 查找各部分
        translation_start = -1
        vocab_start = -1

        for i, line in enumerate(lines):
            if '词汇解析' in line or '词汇：' in line or '生词：' in line:
                vocab_start = i
                break
            elif line.strip() and not line.startswith('[') and translation_start == -1:
                translation_start = i

        # 提取翻译
        if translation_start >= 0 and vocab_start > translation_start:
            parsed['translation'] = '\n'.join(lines[translation_start:vocab_start]).strip()
        elif translation_start >= 0 and vocab_start == -1:
            # 如果没有找到词汇解析部分，但找到了翻译，就把翻译后面的所有内容作为翻译
            parsed['translation'] = '\n'.join(lines[translation_start:]).strip()

        # 提取词汇
        if vocab_start > 0:
            for line in lines[vocab_start + 1:]:
                line = line.strip()
                if line.startswith('•'):
                    vocab_item = line[1:].strip()
                    if vocab_item and len(vocab_item.split('-')) >= 2:
                        parsed['vocabulary'].append(vocab_item)

        parsed['difficulty_score'] = len(parsed['vocabulary'])
        return parsed

    def process_paragraphs_parallel(self, paragraphs: List[str]) -> List[Dict[str, str]]:
        """并行处理多个段落"""
        results = []

        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 提交所有任务
            future_to_para = {executor.submit(self.process_paragraph, para): para for para in paragraphs}

            # 收集结果，保持原始顺序
            completed_results = []
            for future in concurrent.futures.as_completed(future_to_para):
                para = future_to_para[future]
                try:
                    result = future.result()
                    completed_results.append((paragraphs.index(para), result))
                except Exception as e:
                    # 如果某个段落处理失败，记录错误信息
                    completed_results.append((paragraphs.index(para), {
                        'original': para,
                        'translation': f'处理失败: {str(e)}',
                        'vocabulary': []
                    }))

            # 按原始顺序排序结果
            completed_results.sort(key=lambda x: x[0])
            results = [result for _, result in completed_results]

        return results

    def process_markdown(self, content: str, save_files: bool = True, output_prefix: str = "processed", parallel: bool = True) -> Dict[str, Any]:
        """处理完整的markdown内容，支持保存多种格式

        Args:
            content: 要处理的markdown内容
            save_files: 是否保存文件
            output_prefix: 输出文件前缀
            parallel: 是否使用并行处理，默认True
        """
        paragraphs = self.split_paragraphs(content)

        print(f"正在处理 {len(paragraphs)} 个段落...")

        if parallel and len(paragraphs) > 1:
            print(f"使用并行处理，工作线程数: {self.max_workers}")
            results = self.process_paragraphs_parallel(paragraphs)
        else:
            print("使用顺序处理")
            results = []
            for i, para in enumerate(paragraphs, 1):
                print(f"处理第 {i}/{len(paragraphs)} 段...")
                result = self.process_paragraph(para)
                results.append(result)

        # 生成多种输出格式
        formatted_output = self.format_comprehensive_output(results)

        if save_files:
            # 保存JSON格式
            self.save_to_json(results, f"{output_prefix}_results.json")

            # 保存Markdown格式
            self.save_to_markdown(results, f"{output_prefix}_notes.md")

            # 保存词汇表
            vocab_data = self.create_vocabulary_json(results)
            with open(f"{output_prefix}_vocabulary.json", 'w', encoding='utf-8') as f:
                json.dump(vocab_data, f, ensure_ascii=False, indent=2)

            print(f"文件已保存：")
            print(f"- {output_prefix}_results.json (完整数据)")
            print(f"- {output_prefix}_notes.md (可读笔记)")
            print(f"- {output_prefix}_vocabulary.json (词汇表)")

        return {
            'formatted_output': formatted_output,
            'results': results,
            'statistics': {
                'total_paragraphs': len(results),
                'total_vocabulary': sum(len(r['vocabulary']) for r in results),
                'avg_difficulty': sum(r.get('difficulty_score', 0) for r in results) / len(results) if results else 0
            }
        }

    def format_comprehensive_output(self, results: List[Dict[str, Any]]) -> str:
        """格式化综合输出"""
        output_parts = []

        # 标题和统计
        total_vocab = sum(len(r['vocabulary']) for r in results)
        output_parts.append("# 英文学习处理结果\n")
        output_parts.append(f"**处理时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        output_parts.append(f"**段落数:** {len(results)}  |  **词汇数:** {total_vocab}\n")
        output_parts.append("---\n")

        # 详细内容
        for i, result in enumerate(results, 1):
            output_parts.append(f"\n## 段落 {i}\n")
            output_parts.append(f"**原文:**\n{result['original']}\n")
            output_parts.append(f"**翻译:**\n{result['translation']}\n")

            if result['vocabulary']:
                output_parts.append(f"**词汇解析:**")
                for vocab in result['vocabulary']:
                    output_parts.append(f"• {vocab}")
                output_parts.append("")

        # 词汇汇总表
        if total_vocab > 0:
            output_parts.append("\n---\n")
            output_parts.append("## 词汇汇总表\n")

            all_vocabulary = []
            for result in results:
                all_vocabulary.extend(result['vocabulary'])

            unique_vocab = sorted(list(set(all_vocabulary)))

            output_parts.append("| 词汇 | 音标 | 释义 |")
            output_parts.append("|------|------|------|")

            for vocab in unique_vocab:
                parts = vocab.split(' - ')
                if len(parts) >= 3:
                    word = parts[0]
                    pronunciation = parts[1]
                    meaning = ' - '.join(parts[2:])
                    output_parts.append(f"| {word} | {pronunciation} | {meaning} |")

        return '\n'.join(output_parts)

    def format_output(self, result: Dict[str, str]) -> str:
        """格式化输出"""
        output = []
        output.append(f"**原文：**\n{result['original']}")
        output.append(f"\n**翻译：**\n{result['translation']}")

        if result['vocabulary']:
            output.append(f"\n**词汇解析：**")
            for vocab in result['vocabulary']:
                output.append(f"• {vocab}")

        return '\n'.join(output)

    def save_to_json(self, results: List[Dict[str, Any]], filename: str):
        """保存处理结果到JSON文件"""
        output_data = {
            'metadata': {
                'processed_at': datetime.now().isoformat(),
                'total_paragraphs': len(results),
                'total_vocabulary': sum(len(r['vocabulary']) for r in results),
                'avg_difficulty': sum(r.get('difficulty_score', 0) for r in results) / len(results) if results else 0
            },
            'results': results
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)

    def save_to_markdown(self, results: List[Dict[str, Any]], filename: str):
        """保存处理结果到Markdown文件"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"# 英文学习笔记\n\n")
            f.write(f"处理时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            for i, result in enumerate(results, 1):
                f.write(f"### 段落 {i}\n\n")
                f.write(f"**原文:**\n{result['original']}\n\n")
                f.write(f"**翻译:**\n{result['translation']}\n\n")

                if result['vocabulary']:
                    f.write(f"**词汇解析:**\n")
                    for vocab in result['vocabulary']:
                        f.write(f"• {vocab}\n")
                    f.write("\n")

                f.write("-"*15)
                f.write('\n\n')
            # 词汇汇总
            f.write(f"## 词汇汇总表\n\n")
            all_vocabulary = []
            for result in results:
                all_vocabulary.extend(result['vocabulary'])

            # 去重并按字母排序
            unique_vocab = sorted(list(set(all_vocabulary)))

            f.write("| 词汇 | 音标 | 词性 | 释义 |\n")
            f.write("|------|------|------|------|\n")

            for vocab in unique_vocab:
                parts = vocab.split(' - ')
                if len(parts) >= 3:
                    word = parts[0]
                    pronunciation = parts[1]
                    meaning = ' - '.join(parts[2:])
                    f.write(f"| {word} | {pronunciation} | {meaning} |\n")

    def create_vocabulary_json(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """创建词汇学习的JSON数据结构"""
        vocabulary_dict = {}

        for result in results:
            for vocab_item in result['vocabulary']:
                parts = vocab_item.split(' - ')
                if len(parts) >= 3:
                    word = parts[0].strip()
                    pronunciation = parts[1].strip()
                    meaning_parts = ' - '.join(parts[2:]).strip()

                    # 解析词性和释义
                    if '(' in meaning_parts and ')' in meaning_parts:
                        pos_end = meaning_parts.find(')')
                        pos = meaning_parts[:pos_end + 1]
                        meaning = meaning_parts[pos_end + 1:].strip()
                    else:
                        pos = ""
                        meaning = meaning_parts

                    vocabulary_dict[word] = {
                        'pronunciation': pronunciation,
                        'part_of_speech': pos,
                        'meaning': meaning,
                        'context': result['original'][:100] + "..." if len(result['original']) > 100 else result['original'],
                        'translation': result['translation'][:100] + "..." if len(result['translation']) > 100 else result['translation']
                    }

        return {
            'vocabulary_count': len(vocabulary_dict),
            'vocabulary': vocabulary_dict,
            'created_at': datetime.now().isoformat()
        }

    def save_prompt_template(self, custom_prompt: str):
        """保存自定义提示词"""
        config = {
            'base_prompt': custom_prompt,
            'difficulty_level': self.difficulty_level,
            'annotation_style': '详细',
            'additional_requirements': '用户自定义'
        }

        with open('prompt_config.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)

        self.load_prompt_config()

# 使用示例
def main():
    # 配置API
    API_KEY = "your_api_key_here"  # 替换为你的API密钥
    BASE_URL = "https://api.moonshot.cn/v1"

    processor = EnglishMarkdownProcessor(API_KEY, BASE_URL)

    # 示例markdown内容
    sample_text = """
The rapid proliferation of artificial intelligence technologies has precipitated unprecedented challenges in the realm of data privacy and algorithmic transparency. Contemporary machine learning models, particularly deep neural networks, operate as veritable black boxes, rendering their decision-making processes opaque to human scrutiny.

This epistemological opacity engenders profound ethical dilemmas, especially when such systems are deployed in critical domains like healthcare diagnostics or judicial decision-making. The exigency for explainable AI has thus become paramount, demanding interdisciplinary collaboration between computer scientists, ethicists, and policy-makers.
    """

    # 处理内容
    result = processor.process_markdown(sample_text)
    print(result)

    # 保存结果到文件
    with open('processed_output.md', 'w', encoding='utf-8') as f:
        f.write(result)

if __name__ == "__main__":
    main()