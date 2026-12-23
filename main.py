"""Chương trình menu dòng lệnh hợp nhất đơn flash sale Shopee. Chạy: python main.py"""
from flash_sale import make_servers, choose, allocate, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== SHOPEE - FLASH SALE 10:00 =====")
    print("1. Xem đơn của hai máy chủ")
    print("2. Chọn giải pháp hợp nhất")
    print("3. Xem danh sách đơn hợp nhất")
    print("4. Phân bổ hàng")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def show_orders(rows):
    """Có sẵn. In từng dòng "1. 10:00:01 | SP10001 | 2 sp"."""
    for k, (time, code, quantity) in enumerate(rows, 1):
        print("%d. %s | %s | %d sp" % (k, time, code, quantity))


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    server_a, server_b = make_servers()
    which = "2"  # giải pháp đang dùng
    while True:
        show_menu()
        try:
            option = input("Chọn chức năng (1-6): ").strip()
            if option == "1":
                print("Máy chủ A:")
                show_orders(server_a)
                print("Máy chủ B:")
                show_orders(server_b)
            elif option == "2":
                print("1. Nối rồi Merge sort")
                print("2. Trộn hai danh sách đã xếp")
                new_which = input("Chọn giải pháp (1-2): ").strip()
                choose(new_which)  # sai thì báo lỗi và giữ giải pháp cũ
                which = new_which
                print("Đang dùng giải pháp " + which)
            elif option == "3":
                merged, count = choose(which)(server_a, server_b)
                show_orders(merged)
                print("Giải pháp %s: %d đơn, %d phép so sánh" % (which, len(merged), count))
            elif option == "4":
                merged = choose(which)(server_a, server_b)[0]
                delivered = allocate(merged, input("Nhập số hàng trong kho: "))
                for code, received in delivered:
                    print("%s nhận %d sp" % (code, received))
                print("Giao cho %d đơn" % len(delivered))
            elif option == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | so sánh 1 | so sánh 2")
                for row in benchmark():
                    print("%d | %.1f | %.1f | %d | %d" % row)
            elif option == "6":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print("Lỗi: %s" % error)
        except (EOFError, KeyboardInterrupt):
            # Hết dữ liệu nhập hoặc bấm Ctrl+C: thoát êm, không in traceback
            print()
            print("Tạm biệt!")
            break


if __name__ == "__main__":
    main()
