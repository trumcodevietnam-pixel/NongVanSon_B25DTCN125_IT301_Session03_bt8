# Phân tích và thiết kế: Lazada Voucher Check CLI

## 1. Input / Output và xử lý bẫy

| Chức năng | Input | Output khi hợp lệ | Bẫy và cách xử lý |
|---|---|---|---|
| Xem toàn bộ lô | Chọn `1` ở menu chính, `1` ở menu xem | In từng voucher theo thứ tự phát, sau đó in `Tổng: <n> voucher, giá trị <tổng>k` | Lô rỗng: in `Lô voucher đang trống.` |
| Xem k voucher gần nhất | Chọn `1`, chọn `2`, nhập k | In tối đa k voucher theo thứ tự mới nhất trước | k không phải số nguyên dương: `Lỗi: Số voucher phải là số nguyên dương`; lô rỗng: `Lô voucher đang trống.` |
| Phát thêm | Mã voucher và giá trị dạng chuỗi | Chuẩn hóa mã thành chữ hoa, thêm cuối lô, in mã/giá trị/số lượng mới | Mã sai: `Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ`; giá trị sai: `Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)`. Không thêm dữ liệu khi lỗi. Mã đã tồn tại vẫn được thêm. |
| Kiểm tra mã trùng | Chọn giải pháp 1 hoặc 2 | In các mã có số lần xuất hiện từ 2, theo thứ tự mã tăng dần | Lô rỗng, một voucher hoặc không có mã trùng: `Không có mã trùng.`. Hai hàm không thay đổi lô. |
| Đo hiệu năng | Chọn chức năng 4 | Bảng thời gian (ms) cho n = 1.000, 2.000, 4.000 và tỷ lệ so với dòng trước | Dùng lô giả lập riêng, không ảnh hưởng lô đang thao tác. |
| Thoát | Chọn `5` | `Đã khóa lô voucher. Tạm biệt!` | Menu phụ sai: `Lựa chọn không hợp lệ.`; menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Tạo lô làm việc bằng `make_vouchers()`; đây là bản sao nên thao tác không sửa dữ liệu mẫu gốc.
2. In menu chính và đọc lựa chọn dưới dạng chuỗi để tránh chương trình dừng khi người dùng nhập chữ.
3. Nếu chọn xem lô, mở menu phụ. Xem toàn bộ thì duyệt từ đầu đến cuối và tính tổng; xem gần nhất thì lấy tối đa k phần tử cuối rồi in đảo chiều.
4. Nếu chọn phát, gọi `issue`. Hàm nghiệp vụ kiểm tra mã và giá trị trước khi thêm. Menu bắt `ValueError`, in thông báo rồi tiếp tục vòng lặp.
5. Nếu chọn kiểm tra trùng, gọi một trong hai hàm; chỉ in danh sách kết quả đã sắp xếp hoặc thông báo không có mã trùng.
6. Nếu chọn đo, tạo lô giả lập cho từng kích thước và dùng `timeit` đo hai hàm.
7. Nếu chọn thoát, in lời chào tạm biệt và kết thúc vòng lặp.

## 3. Hai giải pháp tìm mã trùng

Lô mẫu theo thứ tự phát:

```text
LZ8K2Q1A, LZ3M9P0B, LZ8K2Q1A, LZ7T4R2C,
LZ3M9P0B, LZ1X5W6D, LZ8K2Q1A
```

Kết quả chung:

```text
LZ3M9P0B (2 lần), LZ8K2Q1A (3 lần)
```

### Giải pháp 1 — Dò từng mã bằng vòng lặp lồng nhau

- Lần lượt lấy từng mã trong lô.
- Kiểm tra phần đứng trước để biết mã đã được xử lý chưa. Nếu đã có thì bỏ qua.
- Nếu là lần đầu, duyệt cả lô để đếm số lần mã xuất hiện.
- Nếu số lần lớn hơn 1 thì thêm `(mã, số lần)` vào kết quả; cuối cùng sắp xếp kết quả theo mã.

Minh họa:

```text
LZ8K2Q1A -> đếm được 3 -> giữ
LZ3M9P0B -> đếm được 2 -> giữ
LZ8K2Q1A -> đã gặp trước -> bỏ qua
LZ7T4R2C -> đếm được 1 -> bỏ
LZ3M9P0B -> đã gặp trước -> bỏ qua
LZ1X5W6D -> đếm được 1 -> bỏ
LZ8K2Q1A -> đã gặp trước -> bỏ qua
```

Mã giả:

```text
result = danh sách rỗng
for i từ 0 đến n - 1:
    code = vouchers[i].mã
    nếu code xuất hiện trong vouchers[0:i]: bỏ qua
    count = 0
    for voucher trong toàn bộ vouchers:
        nếu voucher.mã == code: count += 1
    nếu count > 1: thêm (code, count) vào result
sắp xếp result theo mã tăng dần
trả result
```

Độ phức tạp thời gian O(n²) do mỗi mã có thể phải dò phần trước và toàn bộ lô. Bộ nhớ phụ O(d) cho kết quả có d mã trùng.

### Giải pháp 2 — Sắp xếp danh sách mã rồi đếm các đoạn liên tiếp

- Tạo một danh sách mới chỉ chứa mã voucher; không sửa lô đầu vào.
- Sắp xếp danh sách mã tăng dần. Các mã giống nhau sẽ nằm cạnh nhau.
- Duyệt một lần, đếm độ dài từng đoạn mã giống nhau. Đoạn dài hơn 1 là mã trùng.

Minh họa:

```text
Trước sắp xếp: LZ8K2Q1A, LZ3M9P0B, LZ8K2Q1A, LZ7T4R2C,
               LZ3M9P0B, LZ1X5W6D, LZ8K2Q1A
Sau sắp xếp:   LZ1X5W6D, LZ3M9P0B, LZ3M9P0B, LZ7T4R2C,
               LZ8K2Q1A, LZ8K2Q1A, LZ8K2Q1A
Đếm đoạn:      1,         2,         1,         3
Kết quả:       LZ3M9P0B (2), LZ8K2Q1A (3)
```

Mã giả:

```text
codes = danh sách mã được sao chép từ vouchers
sắp xếp codes tăng dần
result = danh sách rỗng
i = 0
while i < n:
    j = i + 1
    while j < n và codes[j] == codes[i]: j += 1
    nếu j - i > 1: thêm (codes[i], j - i) vào result
    i = j
trả result
```

Độ phức tạp thời gian O(n log n) do sắp xếp, bước đếm O(n). Bộ nhớ phụ O(n) để chứa danh sách mã đã sao chép. Danh sách gốc không bị thay đổi.

## 4. So sánh hai giải pháp

| Tiêu chí | Giải pháp 1: dò lặp | Giải pháp 2: sắp xếp rồi đếm |
|---|---|---|
| Tốc độ | O(n²); 4.000 phần tử khoảng 491,3 ms trong lần đo | O(n log n); 4.000 phần tử khoảng 0,5 ms |
| Bộ nhớ phụ | O(d), không tạo bản sao toàn bộ mã | O(n), tạo danh sách mã riêng |
| Độ dễ đọc | Ý tưởng đếm trực tiếp, dễ hình dung nhưng có nhiều vòng lặp | Cần hiểu việc sắp xếp gom mã giống nhau, phần đếm sau đó đơn giản |
| Dễ bảo trì | Dễ sửa logic cơ bản; hiệu năng giảm nhanh khi lô tăng | Các bước tách biệt rõ: sao chép, sắp xếp, đếm; dễ kiểm tra |
| Phù hợp lô 200.000 mã | Không phù hợp vì số phép so sánh tăng theo bình phương | Phù hợp; đo thực tế 200.000 voucher hoàn thành khoảng 0,09 giây |

### Số đo benchmark

Máy đo: Python 3.13.5, môi trường Linux x86_64. Dùng `timeit`, `number=1`, mỗi hàm chạy một lần trên cùng một lô giả lập. Số đo có thể thay đổi theo CPU và tải máy.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 1.000 | 38,6 | 0,1 |
| 2.000 | 124,0 (x3,2) | 0,3 (x2,0) |
| 4.000 | 491,3 (x4,0) | 0,5 (x2,0) |

### Lựa chọn

Chọn giải pháp 2 cho lô 200.000 voucher. Giải pháp 1 phải dò lặp nhiều lần nên khi số phần tử tăng gấp đôi, thời gian có xu hướng tăng gần bốn lần. Giải pháp 2 sắp xếp danh sách mã O(n log n), sau đó đếm tuyến tính O(n); phép đo với 200.000 voucher hoàn thành khoảng 0,09 giây, thấp hơn giới hạn 2 giây. Đổi lại, giải pháp 2 dùng thêm bộ nhớ O(n) để sao chép mã. Đây là đánh đổi hợp lý vì yêu cầu ưu tiên thời gian kiểm tra trước giờ mở bán.
