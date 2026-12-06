import sys
import timeit

SAMPLE = [
    ["MB001", "Lương tháng 10", 15000000],
    ["MB002", "Tiền điện", -650000],
    ["MB003", "Chuyển khoản cho mẹ", -2000000],
    ["MB004", "Hoàn tiền Shopee", 120000],
    ["MB005", "Tiền nhà", -4500000],
]


def make_txs():
    return [t[:] for t in SAMPLE]


def make_big_txs(n):
    return [[f"MB{k + 1:06d}", "Giao dịch", (k % 7 - 3) * 10000] for k in range(n)]


def money(amount):
    return ("+" if amount > 0 else "-") + f"{abs(amount):,}".replace(",", ".") + "đ"


def statement_slow(txs):
    result = []
    for tx in txs:
        result.insert(0, tx)
    return result


def add_tx(txs, content, amount_text):
    content = content.strip()
    if not content:
        raise ValueError("Nội dung không được để trống")
    try:
        amount = int(amount_text)
    except (ValueError, TypeError):
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)") from None
    if amount == 0:
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")
    tx = [f"MB{len(txs) + 1:03d}", content, amount]
    txs.append(tx)
    return tx


def latest_first(txs, k):
    result = []
    n = len(txs)
    count = min(k, n)
    # Mỗi giao dịch chỉ đọc một lần, không dịch các phần tử.
    for i in range(n - 1, n - count - 1, -1):
        result.append(txs[i])
    return result


def capacity_steps(n):
    data = []
    previous_size = sys.getsizeof(data)
    steps = [(0, previous_size)]
    for i in range(1, n + 1):
        data.append(0)
        current_size = sys.getsizeof(data)
        if current_size != previous_size:
            steps.append((i, current_size))
            previous_size = current_size
    return steps


def benchmark(sizes, number=3):
    rows = []
    for n in sizes:
        txs = make_big_txs(n)
        # Tạo dữ liệu ngoài đoạn đo; quy đổi trung bình một lần gọi sang ms.
        slow_ms = timeit.timeit(lambda: statement_slow(txs), number=number) * 1000 / number
        fast_ms = timeit.timeit(lambda: latest_first(txs, n), number=number) * 1000 / number
        rows.append((n, slow_ms, fast_ms))
    return rows
