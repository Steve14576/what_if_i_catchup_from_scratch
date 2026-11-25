"""第16讲C11资料核读，使用第15讲归档的N1570原PDF，不修改旧资料。
默认列本讲目标条款的物理页；--export首次写所选页原文，拒绝覆盖。
规模<3秒，PyMuPDF提取；原文表意仍以PDF为准，不声称全标准已读。
"""
import argparse
import hashlib
from pathlib import Path
import pymupdf

COURSE = Path(__file__).resolve().parents[1]
PDF = COURSE / "sources/lec15/n1570.pdf"
SECTIONS = ["6.2.4", "6.3.2.1", "6.4.5", "6.5.3.2", "6.5.6", "6.7.2.1",
            "6.7.3", "6.7.6.2", "6.7.6.3", "6.7.9", "7.21.6.5", "7.24.2.1", "7.24.2.2", "7.24.6.3"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--export", help="逗号分隔的物理页，首次保存原文")
    p.add_argument("--show", help="只读显示指定物理页")
    args = p.parse_args()
    data = PDF.read_bytes()
    if hashlib.sha256(data).hexdigest() != "208969fec021e4f4ce87a1873765298c73e7bbb5209b1c5868967c7adfc8492e":
        raise ValueError("N1570副本指纹与上一讲已归档值不同")
    doc = pymupdf.open(stream=data, filetype="pdf")
    if args.show:
        import sys
        sys.stdout.reconfigure(errors="backslashreplace")
        for n in map(int, args.show.split(",")):
            print(f"PAGE {n}\n{doc[n-1].get_text()}")
    elif args.export:
        dest = COURSE / "sources/lec16/n1570_selected.txt"
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("x", encoding="utf-8") as stream:
            for n in map(int,args.export.split(",")):
                if not 1 <= n <= len(doc):
                    raise ValueError("页码超界")
                stream.write(f"\nPAGE {n}\n{doc[n-1].get_text()}")
        print("[OK] selected pages saved; original PDF untouched")
    else:
        for i,page in enumerate(doc,1):
            text = page.get_text()
            hits = [s for s in SECTIONS if s in text]
            if hits:
                print(f"PAGE {i}: " + " ".join(hits))
    doc.close()


if __name__ == "__main__":
    main()
