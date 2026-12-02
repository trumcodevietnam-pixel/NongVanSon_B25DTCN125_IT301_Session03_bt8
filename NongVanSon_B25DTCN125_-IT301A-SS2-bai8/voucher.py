"""Nghiệp vụ kiểm tra mã voucher phát trùng trong một đợt khuyến mãi của Lazada.

Mỗi voucher là một list: [mã voucher, giá trị (nghìn đồng)]. Voucher được phát từ nhiều máy chủ nên một mã có thể bị phát nhiều lần.
"""
import timeit

SAMPLE_VOUCHERS = [
    ["LZ8K2Q1A", 50], ["LZ3M9P0B", 20], ["LZ8K2Q1A", 50], ["LZ7T4R2C", 100],
    ["LZ3M9P0B", 20], ["LZ1X5W6D", 10], ["LZ8K2Q1A", 50],
]
VALUES = (10, 20, 50, 100)


def make_vouchers():
    """Có sẵn. Trả về bản sao lô voucher mẫu."""
    return [v[:] for v in SAMPLE_VOUCHERS]


def make_big_vouchers(n):
    """Có sẵn. Lô giả lập n voucher, khoảng 1% số mã bị phát trùng."""
    return [[f"LZ{(k * 7919) % (n - n // 100):06d}", 10] for k in range(n)]


def issue(vouchers, code_text, value_text):
    """Phát thêm một voucher vào cuối lô (mã trùng vẫn được phát), trả về voucher. Lỗi (lô giữ nguyên):
    "Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ", "Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)"."""
    code = str(code_text).strip().upper()
    if len(code) != 8 or not code.startswith("LZ") or not code.isalnum():
        raise ValueError("Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ")

    value_string = str(value_text).strip()
    if not value_string.isdigit() or int(value_string) not in VALUES:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    voucher = [code, int(value_string)]
    vouchers.append(voucher)
    return voucher


def total_value(vouchers):
    """Tổng giá trị lô (nghìn đồng)."""
    total = 0
    for voucher in vouchers:
        total += voucher[1]
    return total


def find_duplicates_v1(vouchers):
    """Dò từng mã trong lô; trả về các bộ (mã, số lần), theo mã tăng dần."""
    duplicates = []

    # Chỉ đếm mã ở lần xuất hiện đầu tiên.
    for i in range(len(vouchers)):
        code = vouchers[i][0]
        appeared_before = False
        for j in range(i):
            if vouchers[j][0] == code:
                appeared_before = True
                break
        if appeared_before:
            continue

        count = 0
        for voucher in vouchers:
            if voucher[0] == code:
                count += 1
        if count > 1:
            duplicates.append((code, count))

    duplicates.sort(key=lambda item: item[0])
    return duplicates


def find_duplicates_v2(vouchers):
    """Sao chép mã, sắp xếp rồi đếm các đoạn mã giống nhau liên tiếp."""
    # Tạo danh sách riêng để không thay đổi lô voucher ban đầu.
    codes = [voucher[0] for voucher in vouchers]
    codes.sort()

    duplicates = []
    i = 0
    while i < len(codes):
        j = i + 1
        while j < len(codes) and codes[j] == codes[i]:
            j += 1
        if j - i > 1:
            duplicates.append((codes[i], j - i))
        i = j
    return duplicates


def benchmark(sizes, number=1):
    """Đo timeit (ms) hai giải pháp; trả về list bộ (n, ms v1, ms v2)."""
    results = []
    for n in sizes:
        vouchers = make_big_vouchers(n)
        time_v1 = timeit.timeit(lambda: find_duplicates_v1(vouchers), number=number) * 1000
        time_v2 = timeit.timeit(lambda: find_duplicates_v2(vouchers), number=number) * 1000
        results.append((n, time_v1 / number, time_v2 / number))
    return results
