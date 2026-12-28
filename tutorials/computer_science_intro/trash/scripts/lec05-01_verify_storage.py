# lec03-01_verify_storage.py
# 规模纪律：目标 < 1 秒。验证第 03 讲：容量单位、地址位数、磁盘容量与访问时间估算。
def main():
    print("=== EXP1 capacity units ===")
    for name, val in [("1 KiB", 1024), ("1 MiB", 1024**2), ("1 GiB", 1024**3),
                      ("1 KB(decimal)", 10**3), ("1 MB(decimal)", 10**6), ("1 GB(decimal)", 10**9)]:
        print(f"{name} = {val} bytes")

    print("=== EXP2 4 GiB address space ===")
    bytes_4gib = 4 * 1024**3
    print("4 GiB bytes =", bytes_4gib)
    print("address bits needed = 32 (2^32 =", 2**32, ")")

    print("=== EXP3 512 GB drive shown in GiB ===")
    gib = 512 * 10**9 / 1024**3
    print(f"512 GB(decimal) = {gib:.2f} GiB")

    print("=== EXP4 disk capacity example ===")
    surfaces, tracks, sectors, sec_size = 6, 1000, 100, 512
    cap = surfaces * tracks * sectors * sec_size
    print(f"6 surfaces * 1000 tracks * 100 sectors * 512 B = {cap} bytes = {cap/1e6:.1f} MB = {cap/1024**3:.3f} GiB")

    print("=== EXP5 disk access time example ===")
    rpm = 7200
    rotation_ms = 60_000 / rpm
    half_rotation = rotation_ms / 2
    seek = 8.0
    total = seek + half_rotation
    print(f"rotation period = {rotation_ms:.3f} ms; half rotation = {half_rotation:.3f} ms")
    print(f"avg random access (seek+half rotation) = {total:.3f} ms")
    print(f"random 512B sectors per second ~ {1000/total:.2f}; data rate ~ {1000/total*512/1024:.1f} KiB/s")

    print("=== EXP6 transfer times ===")
    print(f"12 MB at 150 MB/s = {12e6/150e6:.2f} s")
    print(f"12 MB as 512B sectors: {12e6/512:.2f} sectors; at 10 ms each = {12e6/512*0.01:.1f} s")
    print(f"1 GiB at 100 MB/s = {1024**3/100e6:.2f} s")
    print(f"1 GiB file fits in 2 GB(decimal)? {1024**3 < 2e9}")

if __name__ == "__main__":
    main()
