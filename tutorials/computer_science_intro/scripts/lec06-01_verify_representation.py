# 规模纪律：九组小实验，目标 < 2 秒。
# 第 06 讲（用位模式表示信息）正文引用的全部数值。实验编号与讲义正文一一对应：
#   EXP-A ASCII 编码：字符 <-> 码值 <-> 字节
#   EXP-B ASCII 的容量：7 位 128 个码位，超出即无法表示
#   EXP-C Unicode 码点：ord() 给出统一编号
#   EXP-D UTF-8 编码：码点 -> 1/2/3/4 字节
#   EXP-E 字符数与字节数不是一回事
#   EXP-F 未压缩图像大小：分辨率 x 位深
#   EXP-G 未压缩声音大小：采样率 x 位深 x 声道 x 秒数
#   EXP-H 同一段位模式的四种解释
#   EXP-I 量化级数与最大量化误差
import time

T0 = time.perf_counter()


def utf8_len(code):
    """按 UTF-8 规则判断一个码点占几个字节。"""
    if code < 0x80:
        return 1
    if code < 0x800:
        return 2
    if code < 0x10000:
        return 3
    return 4


print("=== EXP-A: ASCII 编码 ===")
for ch in ["A", "a", "0", " ", "H", "i"]:
    code = ord(ch)
    print(f"字符 {ch!r}: 码值 {code}，十六进制 0x{code:02X}，7 位二进制 {code:07b}")
text = "Hi"
raw = text.encode("ascii")
print(f"文本 {text!r} -> 字节 {raw.hex(' ').upper()}，共 {len(raw)} 字节 = {len(text)} 个字符")
print(f"check -> {ord('A') == 65 and ord('a') == 97 and ord('0') == 48 and ord(' ') == 32}")

print()
print("=== EXP-B: ASCII 的容量 ===")
print(f"7 位可表示 {2 ** 7} 个码位（0..{2 ** 7 - 1}）；8 位扩展为 {2 ** 8} 个（0..{2 ** 8 - 1}）")
for label, ch in [("汉字 中", "中"), ("带尖音符的 e", "\u00e9")]:
    code = ord(ch)
    print(f"{label} 的码值是 {code}，超出 ASCII 的 0..127 -> ASCII 无法表示")
print(f"check -> {2 ** 7 == 128 and ord('中') > 127}")

print()
print("=== EXP-C: Unicode 码点 ===")
for label, ch in [("大写 A", "A"), ("汉字 中", "中"), ("表情符号", "\U0001F600")]:
    code = ord(ch)
    print(f"{label}: 码点 U+{code:04X}（十进制 {code}）")
print(f"Unicode 码点范围上限 U+10FFFF = {0x10FFFF}（约 111 万个码位）")
print(f"check -> {ord('A') == 0x41 and ord('中') == 0x4E2D and ord(chr(0x1F600)) == 0x1F600}")

print()
print("=== EXP-D: UTF-8 编码 ===")
for label, ch in [("大写 A", "A"), ("带尖音符的 e", "\u00e9"), ("汉字 中", "中"), ("表情符号", "\U0001F600")]:
    code = ord(ch)
    enc = ch.encode("utf-8")
    print(f"{label} U+{code:04X} -> {len(enc)} 字节：{enc.hex(' ').upper()}"
          f"（规则判定 {utf8_len(code)} 字节）")
print(f"check -> {len('A'.encode()) == 1 and len('中'.encode()) == 3 and len(chr(0x1F600).encode()) == 4}")

print()
print("=== EXP-E: 字符数与字节数 ===")
text = "A" + "中" + chr(0x1F600)
enc = text.encode("utf-8")
print(f"文本由 A、汉字 中、表情符号三个字符组成：字符数 {len(text)}，"
      f"UTF-8 字节数 {len(enc)}，字节序列 {enc.hex(' ').upper()}")
print(f"check -> {len(text) == 3 and len(enc) == 8}")

print()
print("=== EXP-F: 未压缩图像大小 ===")
w, h = 1920, 1080
for name, bits_per_pixel in [("1 位黑白", 1), ("8 位灰度", 8), ("24 位真彩色", 24)]:
    total_bits = w * h * bits_per_pixel
    total_bytes = total_bits // 8
    print(f"{name}：{w}x{h} x {bits_per_pixel} 位 = {total_bits} 位 = {total_bytes} 字节"
          f" = {total_bytes / 2 ** 20:.2f} MiB")
print(f"check -> {w * h * 24 // 8 == 6220800}")

print()
print("=== EXP-G: 未压缩声音大小 ===")
rate, sample_bytes, channels, seconds = 44100, 2, 2, 60
total = rate * sample_bytes * channels * seconds
print(f"{rate} Hz x {sample_bytes} 字节 x {channels} 声道 x {seconds} 秒 = {total} 字节"
      f" = {total / 10 ** 6:.2f} MB（十进制）= {total / 2 ** 20:.2f} MiB")
print(f"check -> {total == 10584000}")

print()
print("=== EXP-H: 同一段位模式的四种解释 ===")
bits = "01000001"
value = int(bits, 2)
print(f"位模式 {bits}（{len(bits)} 位）")
print(f"  按无符号二进制 -> {value}")
print(f"  按 ASCII -> {chr(value)!r}")
print(f"  按 1 位/像素黑白图 -> {len(bits)} 个像素（0 黑 1 白）")
print("  按机器指令的一部分 -> 含义由指令格式决定（第 11 讲）")
print(f"check -> {value == 65 and chr(value) == 'A'}")

print()
print("=== EXP-I: 量化级数与最大量化误差 ===")
full_scale = 2.0  # 幅度范围 -1.0 .. 1.0
for bits in (8, 16):
    levels = 2 ** bits
    step = full_scale / levels
    max_err = step / 2
    print(f"{bits} 位量化：{levels} 级，步长 {step:.3e}，最大量化误差 {max_err:.3e}（半个步长）")
print("check -> " + str(2 ** 8 == 256 and 2 ** 16 == 65536))

print()
print(f"runtime={time.perf_counter() - T0:.3f}s")
