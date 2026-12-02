"""HTML 解析与 Markdown 转换模块。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import re

from bs4 import BeautifulSoup
from markdownify import markdownify as html_to_md

# 需要剔除的非正文噪声标签
NOISE_TAGS = ("script", "style", "nav", "header", "footer", "aside", "noscript", "iframe")


@dataclass
class Article:
    """表示一篇转换完成的 Markdown 文章。"""

    title: str
    url: str
    markdown: str


def extract_title(soup: BeautifulSoup) -> str:
    """从页面中优先提取 <h1> 或 <title> 作为文章标题。"""
    h1 = soup.find("h1")
    if h1 and h1.get_text(strip=True):
        return h1.get_text(strip=True)

    if soup.title and soup.title.get_text(strip=True):
        return soup.title.get_text(strip=True)

    return "未命名文章"


def html_to_article(html: str, url: str = "") -> Article:
    """将原始 HTML 解析清洗并转换为带 YAML 元数据头的 Markdown 文章。"""
    soup = BeautifulSoup(html, "html.parser")
    title = extract_title(soup)

    # 1. 删除脚本、样式、导航栏、页脚等干扰元素
    for tag in soup.find_all(NOISE_TAGS):
        tag.decompose()

    # 2. 优先锁定正文区域（<article> 或 <main>），找不到则回退到 <body>
    content_node = soup.find("article") or soup.find("main") or soup.body or soup

    # 3. 转换为 ATX 风格标题（# / ##）的 Markdown，并压缩多余空行
    raw_md = html_to_md(str(content_node), heading_style="ATX")
    clean_body = re.sub(r"\n{3,}", "\n\n", raw_md).strip()

    # 4. 拼接 YAML Front Matter（兼容 Obsidian / Typora / Hexo 等笔记工具）
    safe_title = title.replace('"', '\\"')
    front_matter = (
        "---\n"
        f'title: "{safe_title}"\n'
        f'source: "{url}"\n'
        f'saved_at: "{date.today().isoformat()}"\n'
        "---\n\n"
    )
        # 如果正文开头已经包含同名一级标题，就不重复拼接
    if clean_body.startswith(f"# {title}"):
        full_markdown = f"{front_matter}{clean_body}\n"
    else:
        full_markdown = f"{front_matter}# {title}\n\n{clean_body}\n"
    return Article(title=title, url=url, markdown=full_markdown)


def sanitize_filename(title: str, max_length: int = 80) -> str:
    """将文章标题清理为 Windows/Linux 均合法的文件名（不含后缀）。"""
    # 替换 Windows 禁止出现在文件名中的字符：\ / : * ? " < > |
    cleaned = re.sub(r'[\\/:*?"<>|]+', "_", title)
    cleaned = re.sub(r"\s+", " ", cleaned).strip(" ._")
    if not cleaned:
        return "article"
    return cleaned[:max_length].rstrip(" ._")