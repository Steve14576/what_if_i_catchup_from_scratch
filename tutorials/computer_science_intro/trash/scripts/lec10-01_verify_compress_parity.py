# lec08-01_verify_compress_parity.py
# 规模纪律：目标 < 1 秒。验证第 08 讲：游程编码、霍夫曼编码、奇偶校验、汉明纠错码。
import heapq
from collections import Counter

def rle(s):
    out = []
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        out.append(f"{j - i}{s[i]}")
        i = j
    return "".join(out)

def huffman_lengths(text):
    freq = Counter(text)
    heap = [(f, [c]) for c, f in freq.items()]
    heapq.heapify(heap)
    lens = {c: 0 for c in freq}
    while len(heap) > 1:
        f1, n1 = heapq.heappop(heap)
        f2, n2 = heapq.heappop(heap)
        for c in n1 + n2:
            lens[c] += 1
        heapq.heappush(heap, (f1 + f2, n1 + n2))
    return lens

def even_parity(bits):
    return bits + str(bits.count("1") % 2)

def hamming74_encode(data4):
    # positions 1..7; data at 3,5,6,7; parity at 1,2,4
    d = [int(x) for x in data4]
    p1 = d[0] ^ d[1] ^ d[3]
    p2 = d[0] ^ d[2] ^ d[3]
    p4 = d[1] ^ d[2] ^ d[3]
    return f"{p1}{p2}{d[0]}{p4}{d[1]}{d[2]}{d[3]}"

def hamming74_decode(code7):
    c = [int(x) for x in code7]
    # 1-indexed
    s1 = c[0] ^ c[2] ^ c[4] ^ c[6]
    s2 = c[1] ^ c[2] ^ c[5] ^ c[6]
    s4 = c[3] ^ c[4] ^ c[5] ^ c[6]
    pos = s1 * 1 + s2 * 2 + s4 * 4
    if pos:
        c[pos - 1] ^= 1
    return "".join(str(x) for x in c)

def main():
    print("=== EXP1 run-length encoding ===")
    for s in ("AAAABBBCCDAA", "ABABAB"):
        e = rle(s)
        print(f"{s} -> {e}; original {len(s)} chars, encoded {len(e)} chars")

    print("=== EXP2 Huffman code lengths ===")
    text = "AAAAABBBCCDDEE"
    lens = huffman_lengths(text)
    print("text =", text)
    print("lengths =", dict(sorted(lens.items())))
    print("fixed 3-bit total =", len(text) * 3, "; Huffman total =", sum(lens[c] for c in text))

    print("=== EXP3 even parity ===")
    for bits in ("0101", "0111"):
        code = even_parity(bits)
        print(bits, "-> transmitted", code)
    bad1 = "01000"
    print("single flip from 01010 ->", bad1, "ones =", bad1.count("1"), "detected =", bad1.count("1") % 2 != 0)
    bad2 = "00000"
    print("two flips from 01010 ->", bad2, "ones =", bad2.count("1"), "detected =", bad2.count("1") % 2 != 0)

    print("=== EXP4 Hamming(7,4) ===")
    data = "1011"
    code = hamming74_encode(data)
    print("data =", data, "encoded =", code)
    flipped = list(code)
    flipped[2] = "1" if flipped[2] == "0" else "0"
    damaged = "".join(flipped)
    print("flip bit 3 ->", damaged)
    corrected = hamming74_decode(damaged)
    print("corrected =", corrected, "data =", corrected[2] + corrected[4] + corrected[5] + corrected[6])

if __name__ == "__main__":
    main()
