# web2md

[![CI](https://github.com/SDAS123F/web2md/actions/workflows/ci.yml/badge.svg)](https://github.com/SDAS123F/web2md/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

一个轻量级 Python 命令行工具，将网页文章一键提取正文并转换为干净的 **Markdown 笔记**（自带 YAML 元数据头，可直接用于 Obsidian / Typora / Hexo）。

## 核心特性

- 自动剔除导航栏、脚本、页脚等页面噪声，优先提取 `<article>` / `<main>` 正文
- 自动生成标准 YAML Front Matter（包含标题、原链接、保存日期）
- 自动清理标题中的非法文件名字符，兼容 Windows / macOS / Linux
- 支持直接输出到终端预览（`--stdout`）或保存到指定文件路径（`-o`）

## 快速开始

### 安装

```bash
git clone https://github.com/SDAS123F/web2md.git
cd web2md
pip install -e .
```

### 使用示例

```bash
# 1. 自动以文章标题保存为当前目录下的 .md 文件
web2md https://example.com

# 2. 指定输出路径
web2md https://example.com -o notes/example.md

# 3. 直接在终端预览转换结果（不写文件）
web2md https://example.com --stdout

# 4. 查看所有参数说明
web2md --help
```

### 输出效果预览

```markdown
---
title: "Example Domain"
source: "https://example.com"
saved_at: "2026-12-02"
---

# Example Domain

This domain is for use in documentation examples without needing permission.
```

## 本地开发与测试

```bash
pip install -e ".[dev]"
pytest -v
```

## 后续计划（Roadmap）

- [ ] 支持从文本文件批量转换多个 URL
- [ ] 支持下载文章内图片到本地并自动改写相对路径
- [ ] 可选接入大模型为文章自动生成摘要与标签

## License

本项目基于 [MIT License](LICENSE) 开源。