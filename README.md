<div align="center">

# 🔍 CodeAudit-AI

**AI-powered code audit and intelligent optimization plan generator**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-blue?logo=githubactions)](.github/workflows/ci.yml)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange)](CHANGELOG.md)

**Zero LLM dependency | Multi-language support | Beautiful terminal output**

[English](#english) | [简体中文](#simplified-chinese) | [繁體中文](#traditional-chinese)

</div>

---

<a name="english"></a>
## English

### Project Introduction

CodeAudit-AI is a lightweight, zero-LLM-dependency code auditing tool that helps developers identify security vulnerabilities, performance bottlenecks, and maintainability issues in their codebase. Unlike other tools that require expensive API keys, CodeAudit-AI works entirely offline with built-in intelligent rules, while optionally supporting LLM enhancement for deeper analysis.

Inspired by [shadcn/improve](https://github.com/shadcn/improve), we took a different approach: instead of just auditing, we generate actionable optimization plans with effort estimation and step-by-step instructions.

### Core Features

- **Security Audit**: Detect hardcoded secrets, SQL injection, eval/exec usage, insecure deserialization, debug mode, weak cryptographic hashes
- **Performance Analysis**: Identify inefficient loops, string concatenation in loops, repeated method calls, deeply nested loops
- **Maintainability Check**: Line length, TODO/FIXME tracking, deep nesting, bare except clauses, unused imports, function length, magic numbers
- **Smart Optimization Plans**: Auto-generated prioritized tasks with effort estimates and step-by-step guides
- **Beautiful Terminal Output**: Rich-colored reports with severity icons and code snippets
- **Multiple Formats**: Rich terminal, JSON, SARIF support
- **CI/CD Ready**: GitHub Actions workflow included
- **Multi-language**: Python, JavaScript/TypeScript, Go, Rust, Java

### Quick Start

```bash
# Install
pip install codeaudit-ai

# Analyze current directory
codeaudit .

# Analyze with optimization plan
codeaudit /path/to/project --plan

# Output as JSON
codeaudit . --format json -o report.json

# Filter by severity
codeaudit . --severity high
```

### Detailed Usage

```bash
# Show help
codeaudit --help

# Analyze specific path with custom excludes
codeaudit /path/to/project --exclude "*.min.js" --exclude "vendor/"

# Include only specific file types
codeaudit . --include "*.py" --include "*.js"
```

### Design Philosophy

We believe code auditing should be:
- **Accessible**: No API keys required, works offline
- **Actionable**: Not just finding problems, but telling you how to fix them
- **Fast**: Analyze thousands of lines in milliseconds
- **Beautiful**: Terminal output you'll actually enjoy reading

### Packaging & Deployment

```bash
# Install from source
git clone https://github.com/gitstq/CodeAudit-AI.git
cd CodeAudit-AI
pip install -e ".[dev]"

# Run tests
pytest

# Build package
python -m build
```

### Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="simplified-chinese"></a>
## 简体中文

### 项目介绍

CodeAudit-AI 是一款轻量级、零LLM依赖的代码审计工具，帮助开发者发现代码库中的安全漏洞、性能瓶颈和可维护性问题。与其他需要昂贵API密钥的工具不同，CodeAudit-AI 完全离线工作，内置智能规则引擎，同时可选支持LLM增强分析。

灵感来源于 [shadcn/improve](https://github.com/shadcn/improve)，我们采用了不同的方法：不仅仅是审计，我们还生成可执行的优化计划，包含工作量估算和分步指导。

### 核心特性

- **安全审计**：检测硬编码密钥、SQL注入、eval/exec使用、不安全反序列化、调试模式、弱加密哈希
- **性能分析**：识别低效循环、循环内字符串拼接、重复方法调用、深层嵌套循环
- **可维护性检查**：行长度、TODO/FIXME追踪、深层嵌套、裸except、未使用导入、函数长度、魔法数字
- **智能优化计划**：自动生成带优先级排序的任务，含工作量估算和分步指南
- **精美终端输出**：带严重级别图标和代码片段的彩色报告
- **多格式输出**：Rich终端、JSON、SARIF支持
- **CI/CD就绪**：内置GitHub Actions工作流
- **多语言支持**：Python、JavaScript/TypeScript、Go、Rust、Java

### 快速开始

```bash
# 安装
pip install codeaudit-ai

# 分析当前目录
codeaudit .

# 分析并生成优化计划
codeaudit /path/to/project --plan

# 输出JSON格式
codeaudit . --format json -o report.json

# 按严重级别过滤
codeaudit . --severity high
```

### 详细使用指南

```bash
# 显示帮助
codeaudit --help

# 分析指定路径并排除特定文件
codeaudit /path/to/project --exclude "*.min.js" --exclude "vendor/"

# 仅包含特定文件类型
codeaudit . --include "*.py" --include "*.js"
```

### 设计思路与迭代规划

我们相信代码审计应该是：
- **可访问的**：无需API密钥，离线工作
- **可执行的**：不仅发现问题，还告诉你如何修复
- **快速的**：毫秒级分析数千行代码
- **美观的**：你会喜欢阅读的终端输出

**迭代规划**：
- v1.1: 增加更多语言支持（C/C++、Ruby、PHP）
- v1.2: 添加HTML报告输出
- v1.3: LLM增强模式（自动修复建议）
- v2.0: IDE插件（VS Code、JetBrains）

### 打包与部署指南

```bash
# 从源码安装
git clone https://github.com/gitstq/CodeAudit-AI.git
cd CodeAudit-AI
pip install -e ".[dev]"

# 运行测试
pytest

# 构建包
python -m build
```

### 贡献指南

欢迎贡献！请随时提交Issue和Pull Request。

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 开源协议说明

本项目采用 MIT 协议开源 - 详见 [LICENSE](LICENSE) 文件。

---

<a name="traditional-chinese"></a>
## 繁體中文

### 專案介紹

CodeAudit-AI 是一款輕量級、零LLM依賴的程式碼審計工具，幫助開發者發現程式碼庫中的安全漏洞、效能瓶頸和可維護性問題。與其他需要昂貴API金鑰的工具不同，CodeAudit-AI 完全離線工作，內建智慧規則引擎，同時可選支援LLM增強分析。

靈感來源於 [shadcn/improve](https://github.com/shadcn/improve)，我們採用了不同的方法：不僅僅是審計，我們還生成可執行的優化計劃，包含工作量估算和分步指導。

### 核心特性

- **安全審計**：檢測硬編碼密鑰、SQL注入、eval/exec使用、不安全反序列化、調試模式、弱加密哈希
- **效能分析**：識別低效迴圈、迴圈內字串拼接、重複方法呼叫、深層嵌套迴圈
- **可維護性檢查**：行長度、TODO/FIXME追蹤、深層嵌套、裸except、未使用導入、函數長度、魔法數字
- **智慧優化計劃**：自動生成帶優先級排序的任務，含工作量估算和分步指南
- **精美終端輸出**：帶嚴重級別圖示和程式碼片段的彩色報告
- **多格式輸出**：Rich終端、JSON、SARIF支援
- **CI/CD就緒**：內建GitHub Actions工作流
- **多語言支援**：Python、JavaScript/TypeScript、Go、Rust、Java

### 快速開始

```bash
# 安裝
pip install codeaudit-ai

# 分析當前目錄
codeaudit .

# 分析並生成優化計劃
codeaudit /path/to/project --plan

# 輸出JSON格式
codeaudit . --format json -o report.json

# 按嚴重級別過濾
codeaudit . --severity high
```

### 詳細使用指南

```bash
# 顯示幫助
codeaudit --help

# 分析指定路徑並排除特定檔案
codeaudit /path/to/project --exclude "*.min.js" --exclude "vendor/"

# 僅包含特定檔案型別
codeaudit . --include "*.py" --include "*.js"
```

### 設計思路與迭代規劃

我們相信程式碼審計應該是：
- **可訪問的**：無需API金鑰，離線工作
- **可執行的**：不僅發現問題，還告訴你如何修復
- **快速的**：毫秒級分析數千行程式碼
- **美觀的**：你會喜歡閱讀的終端輸出

**迭代規劃**：
- v1.1: 增加更多語言支援（C/C++、Ruby、PHP）
- v1.2: 新增HTML報告輸出
- v1.3: LLM增強模式（自動修復建議）
- v2.0: IDE外掛（VS Code、JetBrains）

### 打包與部署指南

```bash
# 從原始碼安裝
git clone https://github.com/gitstq/CodeAudit-AI.git
cd CodeAudit-AI
pip install -e ".[dev]"

# 執行測試
pytest

# 構建包
python -m build
```

### 貢獻指南

歡迎貢獻！請隨時提交Issue和Pull Request。

1. Fork 本倉庫
2. 建立功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 建立 Pull Request

### 開源協議說明

本專案採用 MIT 協議開源 - 詳見 [LICENSE](LICENSE) 檔案。
