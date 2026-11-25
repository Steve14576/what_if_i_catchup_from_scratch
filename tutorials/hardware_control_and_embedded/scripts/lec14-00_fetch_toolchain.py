"""第14讲工具准备：把固定版本w64devkit 2.11.0放进课程tools/目录。

只在首次下载并校验官方发布SHA-256；解压失败会明确报错，不静默挂起。
不安装系统程序、不修改PATH；整目录可随时删除，正文与脚本用绝对路径调用。
压缩包68.8MB，解压后约400MB；网络只用于这一次获取。
"""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
TOOLS = COURSE / "tools"
VERSION = "2.11.0"
ARCHIVE_NAME = f"w64devkit-x64-{VERSION}.7z.exe"
URL = f"https://github.com/skeeto/w64devkit/releases/download/v{VERSION}/{ARCHIVE_NAME}"
EXPECTED_SIZE = 68801240
EXPECTED_SHA = "54c2bb9962e8a30c8270e34c5efc3d5fee579f53087fa7d435b95fbba2af7b2b"
DEST = TOOLS / f"w64devkit-{VERSION}"


def digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            sha.update(block)
    return sha.hexdigest()


def download() -> Path:
    TOOLS.mkdir(parents=True, exist_ok=True)
    archive = TOOLS / ARCHIVE_NAME
    if archive.exists():
        if archive.stat().st_size != EXPECTED_SIZE or digest(archive) != EXPECTED_SHA:
            raise ValueError("已有压缩包与固定版本不符，请人工确认后再决定是否删除")
        print(f"REUSE {ARCHIVE_NAME}: size={EXPECTED_SIZE} sha256=ok")
        return archive
    part = archive.with_suffix(".part")
    if part.exists():
        raise FileExistsError("发现上次未完成的.part；确认无其他下载后再删除它重试")
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    start = time.perf_counter()
    with urllib.request.urlopen(request, timeout=60) as response, part.open("xb") as stream:
        received = 0
        while True:
            block = response.read(1 << 20)
            if not block:
                break
            stream.write(block)
            received += len(block)
            if received % (8 << 20) < (1 << 20):
                print(f"  downloaded {received/1048576:.1f} MiB")
    if part.stat().st_size != EXPECTED_SIZE:
        raise ValueError(f"大小不符：{part.stat().st_size} != {EXPECTED_SIZE}")
    actual = digest(part)
    if actual != EXPECTED_SHA:
        raise ValueError(f"SHA-256不符：{actual}")
    part.rename(archive)
    print(f"FETCH {ARCHIVE_NAME}: seconds={time.perf_counter()-start:.1f} sha256=ok")
    return archive


def gcc_path() -> Path | None:
    for candidate in (DEST / "bin/gcc.exe", DEST / "w64devkit/bin/gcc.exe"):
        if candidate.is_file():
            return candidate
    return None


def flatten_nested() -> None:
    nested = DEST / "w64devkit"
    if (DEST / "bin/gcc.exe").is_file() or not (nested / "bin/gcc.exe").is_file():
        return
    staging = DEST.with_name(DEST.name + "-flatten")
    if staging.exists():
        raise FileExistsError("临时整理目录已存在，拒绝自动合并")
    nested.rename(staging)
    DEST.rmdir()
    staging.rename(DEST)


def extract(archive: Path) -> Path:
    found = gcc_path()
    if found:
        print(f"REUSE toolchain: {found}")
        return found
    if DEST.exists():
        raise FileExistsError("目标目录已存在但未找到gcc；请先人工检查，脚本不自动删除")
    attempts = [
        ([str(archive), "-y", f"-o{DEST}"], "7-Zip SFX"),
        ([str(archive), "/S", f"/D={DEST}"], "NSIS"),
    ]
    for command, label in attempts:
        print(f"EXTRACT try {label}")
        try:
            subprocess.run(command, timeout=180, check=False,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            print(f"  {label} timed out; cleaning partial output")
        flatten_nested()
        found = gcc_path()
        if found:
            print(f"EXTRACT ok via {label}: {found}")
            return found
        if DEST.exists():
            shutil.rmtree(DEST)
    raise RuntimeError("两种静默解压方式都未得到bin/gcc.exe；请改用纯zip的便携gcc")


def verify(gcc: Path) -> None:
    for arguments in (["--version"], ["-dumpmachine"], ["-dumpversion"]):
        result = subprocess.run([str(gcc), *arguments], capture_output=True,
                                text=True, timeout=60, check=True)
        first = (result.stdout or result.stderr).strip().splitlines()[0]
        print(f"  gcc {arguments[0]}: {first}")
    manifest = TOOLS / "TOOLCHAIN.txt"
    if manifest.exists():
        print(f"KEEP manifest: {manifest}")
        return
    manifest.write_text(
        "工具：w64devkit（便携GCC，仅用于本课程PC侧C实验）\n"
        f"版本：{VERSION}\n"
        f"来源：{URL}\n"
        f"压缩包SHA-256：{EXPECTED_SHA}\n"
        f"压缩包字节数：{EXPECTED_SIZE}\n"
        "安装方式：下载自解压包后静默解压到本目录；未安装系统程序、未修改PATH。\n"
        "证据边界：PC(x86-64)上int为32位等结果不代表AVR/STM32目标；\n"
        "本目录可整体删除，删除后第14讲正文与C示例仍可按附带的预期输出阅读。\n",
        encoding="utf-8",
    )
    print(f"WRITE manifest: {manifest}")


def main() -> None:
    sys.stdout.reconfigure(encoding="gbk", errors="backslashreplace")
    start = time.perf_counter()
    archive = download()
    gcc = extract(archive)
    verify(gcc)
    print(f"[OK] toolchain_ready={DEST}; seconds={time.perf_counter()-start:.1f}")
    print("NOTE: not installed system-wide; delete tools/ to remove completely")


if __name__ == "__main__":
    main()
