"""Nghiệp vụ lịch sử giao dịch ví ZaloPay của một người dùng.

Mỗi giao dịch là một list: [mã giao dịch, loại "NAP" hoặc "CHI", số tiền (đồng)]. Lịch sử xếp theo thời gian.
Số dư = tổng NAP - tổng CHI. Có hai cách cài: ĐỆ QUY (theo chỉ số, không cắt list) và VÒNG LẶP.
"""
import timeit

RECURSION_SAFE = 500
SAMPLE_TXS = [
    ["ZP001", "NAP", 500000], ["ZP002", "CHI", 45000], ["ZP003", "CHI", 120000],
    ["ZP004", "NAP", 200000], ["ZP005", "CHI", 89000], ["ZP006", "CHI", 35000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE_TXS]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"ZP{k}", "NAP" if k % 3 == 0 else "CHI", 1000 + k % 9 * 1000] for k in range(n)]


def money(amount):
    """Có sẵn. 411000 -> "411.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def net_rec(txs, i=0):
    """Số dư của txs[i:]. Đệ quy theo chỉ số i (không cắt list), không vòng lặp."""
    if i >= len(txs):
        return 0
    d = txs[i][2] if txs[i][1] == "NAP" else -txs[i][2]
    return d + net_rec(txs, i + 1)


def net_loop(txs):
    """Số dư, viết bằng vòng lặp."""
    s = 0
    for _, k, a in txs:
        s += a if k == "NAP" else -a
    return s


def balance(txs):
    """Trả về bộ (số dư, "đệ quy" hoặc "vòng lặp"): dùng net_rec khi len(txs) <= RECURSION_SAFE, ngược lại dùng net_loop."""
    return (net_rec(txs), "đệ quy") if len(txs) <= RECURSION_SAFE else (net_loop(txs), "vòng lặp")


def largest_spend(txs, i=0):
    """Khoản CHI lớn nhất trong txs[i:] (giao dịch, list) hoặc None; bằng nhau lấy khoản đứng trước.
    Đệ quy theo chỉ số, không vòng lặp, không max()."""
    if i >= len(txs):
        return None
    rest = largest_spend(txs, i + 1)
    if txs[i][1] != "CHI":
        return rest
    return txs[i] if rest is None or txs[i][2] >= rest[2] else rest


def add_tx(txs, kind_text, amount_text):
    """Ghi giao dịch vào cuối lịch sử, mã "ZP" + số thứ tự 3 chữ số; trả về giao dịch. Lỗi (lịch sử giữ nguyên):
    "Loại phải là NAP hoặc CHI", "Số tiền phải là số nguyên dương", "Số dư không đủ: còn <tiền>"."""
    k = kind_text.strip().upper()
    if k not in ("NAP", "CHI"):
        raise ValueError("Loại phải là NAP hoặc CHI")
    s = amount_text.strip()
    if not s.isdigit() or int(s) == 0:
        raise ValueError("Số tiền phải là số nguyên dương")
    amt = int(s)
    cur, _ = balance(txs)
    if k == "CHI" and amt > cur:
        raise ValueError(f"Số dư không đủ: còn {money(cur)}")
    tx = [f"ZP{len(txs) + 1:03d}", k, amt]
    txs.append(tx)
    return tx


def benchmark(sizes, number=20):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần net_rec và net_loop (ms).
    Trả về list bộ (n, ms đệ quy, ms vòng lặp)."""
    rows = []
    for n in sizes:
        d = make_big_txs(n)
        r = timeit.timeit(lambda: net_rec(d), number=number) * 1000 / number
        l = timeit.timeit(lambda: net_loop(d), number=number) * 1000 / number
        rows.append((n, r, l))
    return rows


def recursion_fails(n):
    """True nếu net_rec trên make_big_txs(n) gặp RecursionError, False nếu chạy được."""
    try:
        net_rec(make_big_txs(n))
        return False
    except RecursionError:
        return True
