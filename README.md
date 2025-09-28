  # AI 英语课本处理工具

  使用流程部分：
  ## 使用流程
  1. **OCR处理**：使用 doc2x 等工具将英语课本扫描件转换为 markdown 文件, 并截取所需部分
  2. **文本处理**：将 markdown 文件输入本工具进行词汇解析

  文件配置部分：
  ## 文件配置
  - **输入文件**：将 markdown 文件放在项目下
  - **配置文件**：修改 `config.yaml` 文件设置参数（API密钥、模型名称与base_url等）
  - **prompt定制** 直接修改prompt.txt即可,可在config.yaml中指定prompt文件

  运行方式部分：
  ## 运行方式
  ```bash
  # 基本使用 (使用默认配置 config.yaml)
  python cli_processor.py input.md

  # 指定配置文件
  python cli_processor.py input.md --config my_config.yaml

  # 查看帮助
  python cli_processor.py --help
  ```
  **主要功能部分：**
  主要功能
  - 中英对照翻译
  - 词汇解析和标注
  - 生成学习笔记和词汇表(词汇表目前不是很完善)

主要代码由 kimi-k2-0905 编写