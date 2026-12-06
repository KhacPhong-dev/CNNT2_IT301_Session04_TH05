# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem số dư và khoản chi lớn nhất | Không nhập | In `Số dư: <tiền> (tính bằng <cách>, <n> giao dịch)`; nếu `<= 500` giao dịch in thêm `Khoản chi lớn nhất: <mã> <tiền>` | `> 500` giao dịch: tự chuyển vòng lặp, không in khoản chi lớn nhất. Chưa có khoản chi: `Chưa có khoản chi nào.` |
| 2. Nạp hoặc chi | Loại (`str`), số tiền (`str` -> `int > 0`) | Sinh mã `ZP007`..., thêm cuối list, in `Đã ghi <mã>. Số dư: <tiền>` (chi vừa hết số dư vẫn được) | Khác NAP/CHI: `Lỗi: Loại phải là NAP hoặc CHI`; tiền `<= 0`/chữ/lẻ/rỗng: `Lỗi: Số tiền phải là số nguyên dương`; vượt số dư: `Lỗi: Số dư không đủ: còn <tiền>` |
| 3. Nạp lịch sử dài | Không nhập | Nạp lịch sử mẫu ghép thêm 20.000 giao dịch giả lập, in `Đã nạp lịch sử 20006 giao dịch.` | Không nhập dữ liệu nên không phát sinh lỗi nhập |
| 4. Đo đệ quy và vòng lặp | Không nhập | In bảng thời gian (ms) ứng với `n = 200, 400, 800` và dòng kiểm tra 5.000 giao dịch | Với 5.000 giao dịch: `Đệ quy với 5000 giao dịch: gặp RecursionError` |
| 5 & Menu | Chuỗi chọn `1–5` | Chạy mục 1–4 rồi lặp lại; chọn 5 in `Đã đăng xuất ví. Tạm biệt!` và thoát | Nhập ngoài 1–5, chữ, Enter trống: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hỏi lại |

## 2. Luồng chương trình

1. Gán `txs = make_txs()` lấy 6 giao dịch mẫu ban đầu.
2. Lặp `while True`: in menu và đọc `choice`.
   - Chọn `1`: gọi `summary(txs)` lấy số dư từ `balance(txs)` để in, nếu `len(txs) <= 500` thì gọi thêm `largest_spend(txs)`.
   - Chọn `2`: nhập loại và số tiền, gọi `add_tx` trong `try...except ValueError` để ghi giao dịch hoặc in `Lỗi: ...`.
   - Chọn `3`: gán `txs = make_txs() + make_big_txs(20000)` và in tổng số giao dịch đã nạp.
   - Chọn `4`: gọi `benchmark_menu()` in bảng thời gian đo bằng `timeit` và kết quả `recursion_fails(5000)`.
   - Chọn `5`: in lời chào và `break`; nhập khác `1–5` thì báo không hợp lệ và hỏi lại.

## 3. Call stack của net_rec

Hình call stack với 3 giao dịch đầu (`ZP001` NAP 500.000, `ZP002` CHI 45.000, `ZP003` CHI 120.000):

```
net_rec(txs, 0) -> 500000 + net_rec(txs, 1)
  net_rec(txs, 1) -> -45000 + net_rec(txs, 2)
    net_rec(txs, 2) -> -120000 + net_rec(txs, 3)
      net_rec(txs, 3) -> 0
    <- -120000
  <- -165000
<- 335000
```

Số khung cùng lúc với n giao dịch, bộ nhớ phụ: Có tối đa `n + 1` khung nằm cùng lúc trên call stack (từ `i = 0` đến `i = n`), tốn bộ nhớ phụ `O(n)`.

sys.getrecursionlimit() trên máy của bạn: `1000`. Với 5.000 giao dịch cần 5.001 khung trên stack, vượt quá giới hạn 1.000 nên Python dừng và báo `RecursionError`.

## 4. Đệ quy và vòng lặp

Phiên bản Python, máy đo: Python 3.14.10, Windows 11

| n | Đệ quy (ms) | Vòng lặp (ms) |
|---|---|---|
| 200 | 0.027 | 0.009 |
| 400 | 0.067 | 0.017 |
| 800 | 0.222 | 0.036 |

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | `O(n)`, chậm hơn 3–6 lần do tốn chi phí gọi hàm | `O(n)`, nhanh hơn vì chỉ cộng dồn trực tiếp |
| Bộ nhớ phụ | `O(n)` trên call stack | `O(1)`, chỉ dùng một biến cộng dồn |
| An toàn với lịch sử dài | Không an toàn, dễ chạm giới hạn stack gây `RecursionError` | An toàn cho lịch sử hàng trăm nghìn giao dịch |

Vì sao không tăng giới hạn đệ quy: Tăng `sys.setrecursionlimit` vẫn giữ nguyên mức tốn RAM `O(n)` trên call stack, dễ làm tràn stack của hệ điều hành khiến chương trình bị sập hẳn, và nếu số giao dịch vượt mốc mới thì vẫn lỗi lại; trong khi vòng lặp chỉ tốn `O(1)` bộ nhớ.
