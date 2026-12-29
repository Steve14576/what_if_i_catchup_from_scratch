# 规模纪律：八组小实验，目标 < 2 秒。不碰网络。
# 第 15 讲（数据压缩与通信差错）正文引用的全部行为断言。
#   EXP1 游程编码
#   EXP2 LZ77 式字典编码（重复串替换成指针）
#   EXP3 霍夫曼编码（变长码、高频短码）
#   EXP4 压缩率依赖数据分布
#   EXP5 奇偶校验位只检 1 位错（两位错漏检）
#   EXP6 校验和
#   EXP7 CRC 能检出多位错
#   EXP8 汉明码纠 1 位错
import zlib


def rle_encode(s):
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        out.append((s[i], j - i))
        i = j
    return out


def lz77_encode(s, w=8):
    """极简 LZ77：找前文窗口里的最长匹配，换成 (距离, 长度) 指针。"""
    out, i = [], 0
    while i < len(s):
        best_len, best_dist = 0, 0
        for d in range(1, min(w, i) + 1):
            k = 0
            while i + k < len(s) and s[i + k] == s[i - d + k]:
                k += 1
            if k > best_len:
                best_len, best_dist = k, d
        if best_len >= 3:
            out.append(("P", best_dist, best_len))
            i += best_len
        else:
            out.append(("L", s[i]))
            i += 1
    return out


def huffman_lengths(freq):
    """返回每个符号的码长（变长码）。"""
    import heapq
    heap = [[f, [sym]] for sym, f in freq.items()]
    heapq.heapify(heap)
    code = {sym: "" for sym in freq}
    while len(heap) > 1:
        lo = heapq.heappop(heap)
        hi = heapq.heappop(heap)
        for sym in lo[1]:
            code[sym] = "0" + code[sym]
        for sym in hi[1]:
            code[sym] = "1" + code[sym]
        heapq.heappush(heap, [lo[0] + hi[0], lo[1] + hi[1]])
    return {sym: len(c) for sym, c in code.items()}


print("=== EXP1: 游程编码 ===")
s = "AAAAABBBBCCDDDDD"
enc = rle_encode(s)
print(f"原文 {s!r}（{len(s)} 字节）")
print(f"游程编码 = {enc}")
print(f"游程对数 = {len(enc)}，每对至少要 2 字节 -> 约 {len(enc) * 2} 字节")
print("check -> " + str(enc == [("A", 5), ("B", 4), ("C", 2), ("D", 5)]))

print()
print("=== EXP2: LZ77 式字典编码 ===")
t = "abcabcabcabcxyz"
e = lz77_encode(t)
print(f"原文 {t!r}（{len(t)} 字节）")
print(f"编码结果 = {e}")
print("check -> " + str(len(e) < len(t)))

print()
print("=== EXP3: 霍夫曼编码 ===")
freq = {"a": 45, "b": 13, "c": 12, "d": 16, "e": 9, "f": 5}
lens = huffman_lengths(freq)
print(f"各符号码长 = {lens}")
fixed = 3
huff_bits = sum(freq[k] * lens[k] for k in freq)
fixed_bits = sum(freq.values()) * fixed
print(f"定长 3 位需 {fixed_bits} 位；霍夫曼需 {huff_bits} 位")
print("check -> " + str(huff_bits < fixed_bits
                          and lens["a"] == min(lens.values())))

print()
print("=== EXP4: 压缩率依赖数据分布 ===")
for name, data in [("高度重复", b"A" * 1000),
                   ("英文文本", b"the quick brown fox jumps over the lazy dog " * 22),
                   ("随机数据", bytes(range(256)) * 4)]:
    c = zlib.compress(data)
    print(f"{name}：原始 {len(data)} 字节 -> 压缩后 {len(c)} 字节"
          f"（{len(c) / len(data) * 100:.1f}%）")
print("check -> " + str(len(zlib.compress(b"A" * 1000)) < len(
    zlib.compress(bytes(range(256)) * 4))))

print()
print("=== EXP5: 奇偶校验位只检 1 位错 ===")
bits = "1011001"
p = bits.count("1") % 2            # 偶校验位
frame = bits + str(p)
print(f"数据 {bits}，偶校验位 {p}，帧 = {frame}")
one = frame[:3] + ("0" if frame[3] == "1" else "1") + frame[4:]
two = one[:1] + ("0" if one[1] == "1" else "1") + one[2:]
print(f"翻转 1 位 -> {one}，奇偶校验{'发现' if one.count('1') % 2 else '未发现'}")
print(f"再翻转 1 位（共 2 位）-> {two}，奇偶校验"
      f"{'发现' if two.count('1') % 2 else '未发现'}")
print("check -> " + str(one.count("1") % 2 == 1 and two.count("1") % 2 == 0))

print()
print("=== EXP6: 校验和 ===")
data = [10, 20, 30, 40]
ck = sum(data) % 256
print(f"数据 {data}，校验和 = {ck}")
bad = [10, 20, 31, 40]
print(f"收到 {bad}，重算校验和 = {sum(bad) % 256}，"
      f"{'不一致，检出' if sum(bad) % 256 != ck else '一致，漏检'}")
print("check -> " + str(sum(bad) % 256 != ck))

print()
print("=== EXP7: CRC 能检出多位错 ===")
msg = b"hello"
crc = zlib.crc32(msg)
print(f"CRC32({msg!r}) = {crc}")
corrupted = b"hellp"                  # 1 字节变化
print(f"收到 {corrupted!r}，CRC32 = {zlib.crc32(corrupted)}，"
      f"{'不一致，检出' if zlib.crc32(corrupted) != crc else '一致，漏检'}")
print("check -> " + str(zlib.crc32(corrupted) != crc))

print()
print("=== EXP8: 汉明码纠 1 位错 ===")


def hamming_encode(d):
    """4 位数据 -> 7 位码（位置 1/2/4 为校验位）。"""
    code = [0] * 8
    for i, bit in enumerate(d):
        code[[3, 5, 6, 7][i]] = bit
    for pos in (1, 2, 4):
        idx = [i for i in range(1, 8) if i & pos]
        code[pos] = sum(code[i] for i in idx) % 2
    return code[1:]


def hamming_syndrome(code):
    c = [0] + list(code)
    s = 0
    for pos in (1, 2, 4):
        idx = [i for i in range(1, 8) if i & pos]
        if sum(c[i] for i in idx) % 2:
            s += pos
    return s


data_bits = [1, 0, 1, 1]
code = hamming_encode(data_bits)
print(f"数据 {data_bits} -> 码字 {code}")
broken = list(code)
broken[4] ^= 1                        # 翻转第 5 位
print(f"翻转第 5 位后 {broken}，伴随式 = {hamming_syndrome(broken)}"
      f"（指向第 5 位）")
fixed = list(broken)
fixed[hamming_syndrome(broken) - 1] ^= 1
print(f"按伴随式修正后 {fixed}，与原码字一致 = {fixed == code}")
print("check -> " + str(hamming_syndrome(broken) == 5 and fixed == code))
