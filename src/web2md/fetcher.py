"""网页抓取模块：负责请求目标 URL 并返回 HTML 源码。"""

from __future__ import annotations

import requests

# 默认请求头，模拟常规浏览器访问，减少被普通网站拦截的概率
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def fetch_html(url: str, timeout: int = 15) -> str:
    """下载指定 URL 的网页 HTML 文本。

    Args:
        url: 目标网页地址（需包含 http:// 或 https://）。
        timeout: 请求超时时间（秒），默认 15 秒。

    Returns:
        解码后的 HTML 字符串。

    Raises:
        ValueError: 当 URL 格式不合法时抛出。
        requests.RequestException: 当网络请求失败或状态码异常时抛出。
    """
    if not url.startswith(("http://", "https://")):
        raise ValueError(f"无效的网址（需以 http:// 或 https:// 开头）: {url}")

    response = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
    response.raise_for_status()

    # 自动推断网页真实编码，避免部分中文网站出现乱码
    if response.apparent_encoding:
        response.encoding = response.apparent_encoding

    return response.text