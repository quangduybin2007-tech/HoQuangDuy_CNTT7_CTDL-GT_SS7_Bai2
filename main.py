import sys
from sao_ke import make_txs, money, add_tx, latest_first, capacity_steps, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    print()
    print("===== MB BANK - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê gần nhất")
    print("2. Ghi giao dịch")
    print("3. Quan sát dung lượng list")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def read_positive(prompt, message, upper=None):
    try:
        value = int(input(prompt))
    except ValueError:
        raise ValueError(message) from None
    if value < 1 or (upper is not None and value > upper):
        raise ValueError(message)
    return value


def main():
    txs = make_txs()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                k = read_positive("Số giao dịch: ", "Số giao dịch phải là số nguyên dương")
                for code, content, amount in latest_first(txs, k):
                    print(f"{code} | {content} | {money(amount)}")
            elif choice == "2":
                content = input("Nội dung: ")
                amount_text = input("Số tiền (âm là tiền ra): ")
                code, _, amount = add_tx(txs, content, amount_text)
                print(f"Đã ghi {code}: {money(amount)}.")
            elif choice == "3":
                n = read_positive("Số phần tử: ", "Số phần tử phải là số nguyên từ 1 đến 100", 100)
                print("số phần tử | getsizeof (byte)")
                for count, byte_size in capacity_steps(n):
                    print(f"{count} | {byte_size}")
            elif choice == "4":
                print("n | insert(0) (ms) | đọc từ cuối (ms)")
                for n, slow_ms, fast_ms in benchmark(SIZES):
                    print(f"{n} | {slow_ms:.2f} | {fast_ms:.2f}")
            elif choice == "5":
                print("Cảm ơn quý khách đã sử dụng MB Bank!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nCảm ơn quý khách đã sử dụng MB Bank!")
            break


if __name__ == "__main__":
    main()
