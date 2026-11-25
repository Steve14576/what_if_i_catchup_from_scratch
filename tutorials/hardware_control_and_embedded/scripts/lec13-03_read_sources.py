"""第13讲原文读取：单次网络请求超时20秒；离线提取目标<3秒。

--fetch 仅首次保存本讲TI原始PDF与Adafruit两版原理图，拒绝覆盖。
默认列PDF页标题与SHA-256；--name/--pages打印指定物理页文本。
资料用于核对讲义，不表示选定了用户的项目硬件。依赖PyMuPDF。
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import time
import urllib.request
from pathlib import Path

import pymupdf

COURSE = Path(__file__).resolve().parents[1]
OUT = COURSE / "sources" / "lec13"
SOURCES = {
    "ads1115.pdf": "https://www.ti.com/lit/ds/symlink/ads1115.pdf",
    "ads1015.pdf": "https://www.ti.com/lit/ds/symlink/ads1015.pdf",
    "adafruit_original_schematic.png": "https://cdn-learn.adafruit.com/assets/assets/000/036/145/original/sensors_schem.png",
    "adafruit_qt_schematic.png": "https://cdn-learn.adafruit.com/assets/assets/000/112/763/original/arduino_compatibles_schem.png",
}


def fetch():
    # 提前检查所有目标；单次失败留下已成功资料，重跑也不悄悄覆盖。
    targets = [OUT / name for name in SOURCES]
    if any(path.exists() for path in targets):
        raise FileExistsError("本讲资料已存在，拒绝覆盖；默认可离线读取")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=20) as response:
            data = response.read(10_000_001)
        if len(data) > 10_000_000:
            raise ValueError("资料超过本讲单文件10MB规模限制")
        expected = b"%PDF" if name.endswith(".pdf") else b"\x89PNG"
        if not data.startswith(expected):
            raise ValueError(f"{name}未返回预期PDF/PNG格式")
        with (OUT / name).open("xb") as stream:
            stream.write(data)
        print(f"FETCH {name}: bytes={len(data)} sha256={hashlib.sha256(data).hexdigest()}")


def main():
    # 控制台用ASCII转义兜底；全文另存UTF-8供Read精读，不改全局环境。
    sys.stdout.reconfigure(encoding="gbk", errors="backslashreplace")
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--export-text", action="store_true", help="首次保存完整UTF-8原文，拒绝覆盖")
    parser.add_argument("--render", action="store_true", help="首次渲染指定原文页，拒绝覆盖")
    parser.add_argument("--name", choices=["ads1115", "ads1015"])
    parser.add_argument("--pages", help="物理页范围，例如1-8或11,12,20")
    args = parser.parse_args()
    start = time.perf_counter()
    if args.fetch:
        fetch()
    names = [args.name + ".pdf"] if args.name else ["ads1115.pdf", "ads1015.pdf"]
    for name in names:
        path = OUT / name
        data = path.read_bytes()
        document = pymupdf.open(stream=data, filetype="pdf")
        print(f"PDF {name}: pages={len(document)} sha256={hashlib.sha256(data).hexdigest()}")
        if args.export_text:
            with path.with_suffix(".txt").open("x", encoding="utf-8") as stream:
                for number, page in enumerate(document, 1):
                    stream.write(f"\nPAGE {number}\n{page.get_text()}")
        if args.pages:
            pages = []
            for item in args.pages.split(","):
                if "-" in item:
                    a, b = map(int, item.split("-"))
                    pages.extend(range(a, b + 1))
                else:
                    pages.append(int(item))
            for page in pages:
                if not 1 <= page <= len(document):
                    raise ValueError("页码超范围")
                if args.render:
                    image_path = OUT / f"{path.stem}_page{page}.png"
                    if image_path.exists():
                        raise FileExistsError("原文页图片已存在，拒绝覆盖")
                    document[page-1].get_pixmap(matrix=pymupdf.Matrix(1.5, 1.5)).save(image_path)
                    print(f"RENDER {image_path.name}")
                else:
                    print(f"\nPAGE {page}\n{document[page-1].get_text()}")
        else:
            for number, page in enumerate(document, 1):
                lines = [line.strip() for line in page.get_text().splitlines() if line.strip()]
                print(f"  {number}: {' / '.join(lines[:5])}")
        document.close()
    print(f"[OK] source_read_seconds={time.perf_counter()-start:.3f}; no hardware test")


if __name__ == "__main__":
    main()
