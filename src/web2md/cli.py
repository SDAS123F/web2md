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
    parser.add_argument(
        "url",
        nargs="?",
        help="要转换的网页 URL（以 http:// 或 https:// 开头）",
    )
    parser.add_argument(
        "-b",
        "--batch",
        type=Path,
        default=None,
        help="批量转换：指定包含多个 URL 的文本文件路径（每行一个）",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="输出路径（单篇为 .md 文件路径；批量模式为输出目录，默认 notes/）",
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="直接将转换结果输出到终端，而不保存为文件（仅单篇模式可用）",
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


def save_article_file(markdown: str, output_path: Path) -> Path:
    """将 Markdown 文本写入目标路径（自动创建缺失父目录）。"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")
    return output_path


def load_urls(batch_file: Path) -> list[str]:
    """从文本文件读取 URL 列表，自动忽略空行和 # 开头的注释行。"""
    with batch_file.open("r", encoding="utf-8-sig") as f:
        return [
            line.strip()
            for line in f
            if line.strip() and not line.strip().startswith("#")
        ]


def run_single(url: str, output: Path | None, stdout: bool, timeout: int) -> int:
    """处理单篇网页转换。"""
    try:
        html = fetch_html(url, timeout=timeout)
        article = html_to_article(html, url=url)
    except ValueError as exc:
        print(f"参数错误：{exc}", file=sys.stderr)
        return 1
    except requests.RequestException as exc:
        print(f"抓取网页失败：{exc}", file=sys.stderr)
        return 1

    if stdout:
        print(article.markdown)
        return 0

    output_path = output or Path(f"{sanitize_filename(article.title)}.md")
    save_article_file(article.markdown, output_path)
    print(f"已保存至: {output_path.resolve()}")
    return 0


def run_batch(batch_file: Path, output_dir: Path, timeout: int) -> int:
    """批量读取网址清单并逐篇保存，单篇失败不中断整体流程。"""
    if not batch_file.is_file():
        print(f"找不到网址清单文件：{batch_file}", file=sys.stderr)
        return 1

    urls = load_urls(batch_file)
    if not urls:
        print(f"清单文件为空：{batch_file}", file=sys.stderr)
        return 1

    succeeded = 0
    failed = 0
    for url in urls:
        try:
            html = fetch_html(url, timeout=timeout)
            article = html_to_article(html, url=url)
            target = output_dir / f"{sanitize_filename(article.title)}.md"
            save_article_file(article.markdown, target)
            print(f"[成功] {target}")
            succeeded += 1
        except (ValueError, requests.RequestException) as exc:
            print(f"[失败] {url} -> {exc}", file=sys.stderr)
            failed += 1

    print(f"批量完成：成功 {succeeded} 篇，失败 {failed} 篇")
    return 0 if failed == 0 else 1


def main(argv: list[str] | None = None) -> int:
    """命令行主函数。"""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.url and args.batch:
        print("参数错误：不能同时指定单个 URL 和 --batch", file=sys.stderr)
        return 1
    if not args.url and not args.batch:
        print("参数错误：请提供网页 URL，或使用 --batch 指定网址清单文件", file=sys.stderr)
        return 1

    if args.batch:
        if args.stdout:
            print("参数错误：--stdout 仅支持单篇转换，不能与 --batch 一起使用", file=sys.stderr)
            return 1
        return run_batch(args.batch, args.output or Path("notes"), args.timeout)

    return run_single(args.url, args.output, args.stdout, args.timeout)


if __name__ == "__main__":
    raise SystemExit(main())