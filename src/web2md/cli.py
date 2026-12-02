"""命令行入口模块：支持在终端直接运行 web2md 命令。"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

import requests

from web2md import __version__
from web2md.fetcher import fetch_html
from web2md.parser import html_to_article, sanitize_filename


def build_parser() -> argparse.ArgumentParser:
    """构建命令行参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="web2md",
        description="将网页文章一键转换为干净的 Markdown 笔记",
    )
    parser.add_argument("url", help="要转换的网页 URL（以 http:// 或 https:// 开头）")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="输出文件路径（默认自动以文章标题保存为当前目录下的 .md 文件）",
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="直接将转换结果输出到终端，而不保存为文件",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=int,
        default=15,
        help="网络请求超时时间（秒），默认 15",
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """命令行主函数。"""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        html = fetch_html(args.url, timeout=args.timeout)
        article = html_to_article(html, url=args.url)
    except ValueError as exc:
        print(f"参数错误：{exc}", file=sys.stderr)
        return 1
    except requests.RequestException as exc:
        print(f"抓取网页失败：{exc}", file=sys.stderr)
        return 1

    if args.stdout:
        print(article.markdown)
        return 0

    output_path = args.output or Path(f"{sanitize_filename(article.title)}.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(article.markdown, encoding="utf-8")
    print(f"已保存至: {output_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())