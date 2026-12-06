# Phân tích và thiết kế: lịch sử ví ZaloPay

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 | Không nhập | In số dư, cách tính, số giao dịch; `<= 500` in thêm khoản chi lớn nhất | `> 500`: tự dùng vòng lặp; chưa có CHI: `Chưa có khoản chi nào.` |
| 2 | Loại (`str`), tiền (`int > 0`) | Ghi mã `ZP007`..., in số dư mới (chi bằng số dư vẫn được) | Sai loại, tiền `<= 0`/chữ/lẻ, vượt số dư: giữ nguyên list, in `Lỗi: ...` |
| 3 | Không nhập | Ghép thêm 20.000 giao dịch giả lập, in `Đã nạp lịch sử 20006 giao dịch.` | Không có lỗi nhập |
| 4 | Không nhập | Bảng đo thời gian `n = 200, 400, 800` và thử 5.000 giao dịch | 5.000 giao dịch: `gặp RecursionError` |
| Menu | Số 1-5 (`str`) | Chạy mục 1-4 rồi lặp lại; chọn 5 đăng xuất và dừng | Nhập sai: báo không hợp lệ và hỏi lại |

## 2. Luồng chương trình

1. Gán `txs = make_txs()`, lặp `while True` hiện menu và đọc `choice`.
2. Chọn `1`: gọi `summary(txs)` in `balance(txs)` và `largest_spend(txs)` (khi `<= 500` giao dịch).
3. Chọn `2`: nhập loại và tiền, gọi `add_tx` trong `try...except ValueError`.
4. Chọn `3`: gán `txs = make_txs() + make_big_txs(20000)` và in số giao dịch.
5. Chọn `4`: gọi `benchmark_menu()`; chọn `5` chào tạm biệt và `break`.

## 3. Call stack của net_rec

Hình call stack với 3 giao dịch (`+500000`, `-45000`, `-120000`):
`net_rec(txs, 0) -> net_rec(txs, 1) -> net_rec(txs, 2) -> net_rec(txs, 3) = 0`, quay lui: `-120000 -> -165000 -> 335000`.

Số khung cùng lúc với n giao dịch, bộ nhớ phụ: `n + 1` khung, bộ nhớ phụ `O(n)`.

sys.getrecursionlimit() trên máy của bạn: `1000` (5.000 giao dịch cần 5.001 khung, vượt 1.000 nên bị `RecursionError`).

## 4. Đệ quy và vòng lặp

Phiên bản Python, máy đo: Python 3.14.10, Windows 11

| n | Đệ quy (ms) | Vòng lặp (ms) |
|---|---|---|
| 200 | 0.027 | 0.009 |
| 400 | 0.067 | 0.017 |
| 800 | 0.222 | 0.036 |

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | `O(n)`, chậm hơn do gọi hàm | `O(n)`, nhanh hơn |
| Bộ nhớ phụ | `O(n)` trên stack | `O(1)` |
| An toàn với lịch sử dài | Dễ bị `RecursionError` | An toàn mọi độ dài |

Vì sao không tăng giới hạn đệ quy: Vẫn tốn `O(n)` bộ nhớ stack, dễ làm tràn stack hệ điều hành gây sập Python và vượt ngưỡng mới vẫn lỗi lại, trong khi vòng lặp chỉ tốn `O(1)`.
