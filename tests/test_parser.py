"""核心解析与参数校验的单元测试（纯本地运行，无需联网）。"""

import pytest

from web2md.fetcher import fetch_html
from web2md.parser import html_to_article, sanitize_filename


def test_html_to_article_strips_noise_and_extracts_article():
    """应剔除脚本/导航等噪声，并精准提取 <article> 正文。"""
    sample_html = """
    <html>
      <head><title>网页标题</title></head>
      <body>
        <nav>顶部导航菜单</nav>
        <script>alert("广告")</script>
        <article>
          <h1>文章主标题</h1>
          <p>这是第一段正文内容。</p>
        </article>
        <footer>页脚版权信息</footer>
      </body>
    </html>
    """
    article = html_to_article(sample_html, url="https://example.com/post")

    assert article.title == "文章主标题"
    assert 'title: "文章主标题"' in article.markdown
    assert 'source: "https://example.com/post"' in article.markdown
    assert "这是第一段正文内容。" in article.markdown
    # 噪声内容不应出现在最终 Markdown 中
    assert "顶部导航菜单" not in article.markdown
    assert "页脚版权信息" not in article.markdown
    assert "alert" not in article.markdown


def test_html_to_article_no_duplicate_h1():
    """回归测试：确保正文已含 <h1> 时不会输出重复的一级标题。"""
    sample_html = "<h1>你好</h1><p>测试成功</p>"
    article = html_to_article(sample_html, url="https://example.com")

    assert article.markdown.count("# 你好") == 1


def test_sanitize_filename_removes_illegal_chars():
    """应清理 Windows 非法文件名字符，空标题则回退为 article。"""
    assert sanitize_filename('Python: 入门/进阶? "第1课"') == "Python_ 入门_进阶_ _第1课"
    assert sanitize_filename("   ...   ") == "article"


def test_fetch_html_rejects_invalid_url():
    """非 http/https 开头的地址应直接抛出 ValueError。"""
    with pytest.raises(ValueError):
        fetch_html("ftp://example.com/file")