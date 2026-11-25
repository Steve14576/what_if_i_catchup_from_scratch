"""第15讲资料读取：保存公开C11草案N1570，PyMuPDF提取所用条款。
网络超时30秒、PDF上限5MB；离线提取目标<3秒；不覆盖已有资料。
--fetch首次下载；默认输出包含目标章节标题的物理页号。
--pages首次导出指定页原文到sources/lec15/n1570_selected.txt，供精读。
不是ISO最终版全文背书；正文以本次用到的条款与编译实验分别标证据。
"""
import argparse
import hashlib
import urllib.request
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[1] / "sources/lec15"
PDF = ROOT / "n1570.pdf"
URL = "https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--pages", help="物理页号，逗号分隔")
    args = p.parse_args()
    if args.fetch:
        if PDF.exists():
            raise FileExistsError("标准草案已存在，拒绝覆盖")
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read(5_000_001)
        if len(data) > 5_000_000 or not data.startswith(b"%PDF"):
            raise ValueError("超限或返回不是PDF")
        ROOT.mkdir(parents=True, exist_ok=True)
        with PDF.open("xb") as stream:
            stream.write(data)
    data = PDF.read_bytes()
    print("N1570 sha256=" + hashlib.sha256(data).hexdigest())
    doc = pymupdf.open(stream=data, filetype="pdf")
    if args.pages:
        with (ROOT / "n1570_selected.txt").open("x", encoding="utf-8") as stream:
            for number in map(int, args.pages.split(",")):
                stream.write(f"\nPAGE {number}\n{doc[number-1].get_text()}")
        print("Selected original text saved; original PDF kept")
    else:
        headings = ["Program startup", "Function calls", "Selection statements",
                    "Iteration statements", "Jump statements", "Function definitions",
                    "Storage durations", "Linkages of identifiers", "Scopes of identifiers",
                    "Source file inclusion"]
        for n, page in enumerate(doc, 1):
            text = page.get_text()
            matched = [h for h in headings if h in text]
            if matched:
                print(f"PAGE {n}: " + "; ".join(matched))
    doc.close()


if __name__ == "__main__":
    main()
