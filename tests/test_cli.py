"""命令行与批量转换逻辑的单元测试（纯本地运行，无需联网）。"""

from web2md import cli


def test_load_urls_ignores_blanks_and_comments(tmp_path):
    """应自动跳过空行、# 注释行，并兼容 Windows UTF-8 BOM 签名。"""
    url_file = tmp_path / "urls.txt"
    url_file.write_text(
        "\ufeff# 这是注释\n\n  https://a.example  \nhttps://b.example\n",
        encoding="utf-8",
    )

    assert cli.load_urls(url_file) == ["https://a.example", "https://b.example"]


def test_run_batch_continues_on_error(tmp_path, monkeypatch):
    """批量模式下单篇失败不应中断流程，其余成功篇仍应保存。"""
    url_file = tmp_path / "urls.txt"
    url_file.write_text("https://ok.example\nftp://bad.example\n", encoding="utf-8")
    out_dir = tmp_path / "notes"

    def fake_fetch_html(url: str, timeout: int = 15) -> str:
        if url.startswith("ftp://"):
            raise ValueError("不支持的协议")
        return "<h1>测试文章</h1><p>正文内容</p>"

    monkeypatch.setattr(cli, "fetch_html", fake_fetch_html)

    exit_code = cli.main(["--batch", str(url_file), "-o", str(out_dir)])

    assert exit_code == 1
    assert (out_dir / "测试文章.md").is_file()


def test_main_rejects_conflicting_or_missing_args():
    """同时传 URL 和 --batch，或两者都不传时应返回错误码 1。"""
    assert cli.main([]) == 1
    assert cli.main(["https://example.com", "--batch", "urls.txt"]) == 1