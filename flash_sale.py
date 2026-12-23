"""Hợp nhất đơn flash sale từ hai máy chủ của Shopee: hai giải pháp cùng kết quả, đổi giải pháp, đo so sánh."""
import random
import timeit


def make_servers():
    """Có sẵn. Dữ liệu mẫu: hai máy chủ, mỗi máy chủ là list (thời điểm, mã đơn, số lượng) đã xếp theo thời điểm."""
    server_a = [("10:00:01", "SP10001", 2), ("10:00:03", "SP10004", 1), ("10:00:03", "SP10005", 3), ("10:00:07", "SP10008", 1)]
    server_b = [("10:00:02", "SP10002", 1), ("10:00:03", "SP10003", 2), ("10:00:05", "SP10006", 2), ("10:00:06", "SP10007", 1)]
    return server_a, server_b


def merge_step(left, right):
    """Trộn hai list đã xếp theo thời điểm; trả (list MỚI, số phép so sánh). Cùng thời điểm thì lấy bên trái trước."""
    out, count = [], 0
    i = j = 0
    while i < len(left) and j < len(right):
        count += 1
        # Chỉ lấy bên phải khi nó đặt TRƯỚC HẲN, nên trùng thời điểm thì bên trái đi trước
        if right[j][0] < left[i][0]:
            out.append(right[j])
            j += 1
        else:
            out.append(left[i])
            i += 1
    # Một bên đã hết: chép phần còn lại, không cần so sánh nữa
    out.extend(left[i:])
    out.extend(right[j:])
    return out, count


def sort_count(rows):
    """Merge sort ổn định theo thời điểm; trả (list MỚI, số phép so sánh)."""
    if len(rows) <= 1:
        return list(rows), 0
    middle = len(rows) // 2
    left, left_count = sort_count(rows[:middle])
    right, right_count = sort_count(rows[middle:])
    out, merge_count = merge_step(left, right)
    return out, left_count + right_count + merge_count


def merge_v1(server_a, server_b):
    """Giải pháp 1: nối hai máy chủ (A trước) rồi Merge sort tự viết theo thời điểm; trả (list MỚI, số phép so sánh).

    Cùng thời điểm thì đơn của máy chủ A trước; không sửa hai máy chủ.
    """
    # server_a + server_b tạo list mới, đơn của A đứng trước đơn của B
    return sort_count(server_a + server_b)


def merge_v2(server_a, server_b):
    """Giải pháp 2: cùng kết quả với merge_v1 nhưng chỉ đi qua hai máy chủ một lần (không xếp lại); trả (list MỚI, số phép so sánh)."""
    # Hai máy chủ đã xếp sẵn nên chỉ cần một lượt trộn, A đóng vai bên trái
    return merge_step(server_a, server_b)


def choose(which):
    """Trả hàm hợp nhất của giải pháp which ("1" hoặc "2")."""
    solutions = {"1": merge_v1, "2": merge_v2}
    key = which.strip()
    if key not in solutions:
        raise ValueError("Giải pháp phải là 1 hoặc 2")
    return solutions[key]


def allocate(merged, stock_text):
    """Phân bổ stock sản phẩm theo thứ tự đơn: mỗi đơn nhận min(số lượng, hàng còn lại); trả list (mã đơn, số nhận) của các đơn được giao."""
    text = stock_text.strip()
    # Chỉ nhận chữ số 0-9; giới hạn độ dài để chuỗi quá dài không làm int() báo lỗi khác
    if not (text.isascii() and text.isdigit() and len(text) <= 6 and 1 <= int(text) <= 100000):
        raise ValueError("Số hàng phải là số nguyên từ 1 đến 100000")
    stock, delivered = int(text), []
    for _, code, quantity in merged:
        if stock == 0:
            break
        received = min(quantity, stock)
        delivered.append((code, received))
        stock -= received
    return delivered


def benchmark(sizes=(2000, 4000, 8000)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, so sánh giải pháp 1, so sánh giải pháp 2); hai máy chủ n/2 đơn, hạt giống 18."""
    rows = []
    for n in sizes:
        rng = random.Random(18)
        server_a = make_fake_server(rng, n // 2, "A")
        server_b = make_fake_server(rng, n // 2, "B")
        times, counts = [], []
        for merge in (merge_v1, merge_v2):
            # Đo 5 lần, lấy lần nhanh nhất để bớt nhiễu do máy bận
            best = min(timeit.repeat(lambda: merge(server_a, server_b), number=1, repeat=5))
            times.append(best * 1000)
            counts.append(merge(server_a, server_b)[1])
        rows.append((n, times[0], times[1], counts[0], counts[1]))
    return rows


def make_fake_server(rng, count, prefix):
    """Có sẵn. Máy chủ giả: count đơn, thời điểm tăng dần (mỗi đơn cách đơn trước 0 đến 2 giây)."""
    second, out = 36000, []
    for k in range(count):
        second += rng.randint(0, 2)
        out.append(("%02d:%02d:%02d" % (second // 3600, second // 60 % 60, second % 60), prefix + "%06d" % k, rng.randint(1, 3)))
    return out
