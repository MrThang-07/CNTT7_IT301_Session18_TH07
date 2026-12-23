# Phân tích và thiết kế: hợp nhất đơn flash sale Shopee

## 1. Input / Output

Mỗi đơn là `(thời điểm: str "HH:MM:SS", mã đơn: str, số lượng: int)`.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem đơn hai máy chủ | Không | `Máy chủ A:`, `Máy chủ B:` và từng đơn `k. thời điểm \| mã \| số lượng sp` | Không có; dữ liệu chỉ được đọc |
| 2. Chọn giải pháp | Chuỗi `"1"` hoặc `"2"` (bỏ khoảng trắng hai đầu) | `Đang dùng giải pháp <g>` | Giá trị khác: `Lỗi: Giải pháp phải là 1 hoặc 2`, giữ giải pháp cũ |
| 3. Xem danh sách hợp nhất | Không | Danh sách đã hợp nhất và `Giải pháp <g>: <n> đơn, <c> phép so sánh` | Bẫy 1: cùng thời điểm thì đơn của A trước. Bẫy 3: hai máy chủ giữ nguyên |
| 4. Phân bổ hàng | Chuỗi số nguyên từ 1 đến 100000 | Từng dòng `<mã> nhận <k> sp`, rồi `Giao cho <n> đơn` | Sai kiểu hoặc ngoài khoảng: `Lỗi: Số hàng phải là số nguyên từ 1 đến 100000`. Bẫy 4: đơn cuối nhận phần còn lại, các đơn sau không xuất hiện |
| 5. Đo so sánh | Không | Bảng `n \| ms 1 \| ms 2 \| so sánh 1 \| so sánh 2` với n = 2000, 4000, 8000 | Bẫy 5: dữ liệu lớn, giải pháp 2 không xếp lại |
| 6. Thoát | Không | `Tạm biệt!` | Hết dữ liệu nhập hoặc Ctrl+C cũng thoát, không in traceback |
| Menu | Chuỗi | Thực hiện chức năng tương ứng | Giá trị khác: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Hàm hợp nhất nhận hai list và trả `(list mới, số phép so sánh)`:

- Một máy chủ rỗng: kết quả là bản sao của máy chủ còn lại (Bẫy 2, 3).
- Cả hai rỗng: `([], 0)`.

## 2. Luồng chương trình

```
lấy server_a, server_b từ make_servers()
which = "2"
lặp:
    in menu, đọc lựa chọn
    1: in hai máy chủ
    2: đọc new_which; choose(new_which); nếu hợp lệ thì which = new_which
    3: merged, count = choose(which)(server_a, server_b); in kết quả
    4: hợp nhất, đọc số hàng, allocate, in kết quả
    5: benchmark(), in bảng
    6: in "Tạm biệt!", dừng
    khác: báo lựa chọn không hợp lệ
    nếu có ValueError: in "Lỗi: <thông báo>", quay lại menu
```

Hàm nghiệp vụ nằm trong `flash_sale.py`, không gọi `input()` hay `print()`. Phần nhập, xuất nằm trong `main.py`.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

Cả hai dùng chung `merge_step(left, right)`: trộn hai list đã xếp, mỗi lần so thời điểm tính 1 phép.

```
merge_step(left, right):
    out = rỗng; count = 0; i = j = 0
    trong khi i < len(left) và j < len(right):
        count += 1
        nếu right[j].thời_điểm < left[i].thời_điểm:
            thêm right[j] vào out; j += 1
        ngược lại:
            thêm left[i] vào out; i += 1
    thêm phần còn lại của left và right vào out
    trả (out, count)
```

### Giải pháp 1: nối rồi Merge sort

Ý tưởng: coi dữ liệu như chưa xếp. Nối A rồi B, chia đôi đến khi còn 1 đơn, sau đó trộn lại.

```
merge_v1(A, B):  trả sort_count(A + B)

sort_count(rows):
    nếu len(rows) <= 1: trả (bản sao rows, 0)
    chia đôi, sort_count từng nửa
    merge_step hai nửa, cộng số phép so sánh
```

Hình trên 8 đơn mẫu (viết 2 số cuối của mã đơn, trong ngoặc là giây):

```
Nối:     [01(01) 04(03) 05(03) 08(07) | 02(02) 03(03) 06(05) 07(06)]
Chia:    [01] [04] [05] [08] [02] [03] [06] [07]
Trộn 1:  [01 04]   [05 08]   [02 03]   [06 07]          4 phép
Trộn 2:  [01 04 05 08]       [02 03 06 07]              4 phép
Trộn 3:  [01 02 04 05 03 06 07 08]                      7 phép
                                                 Tổng: 15 phép
```

### Giải pháp 2: trộn thẳng hai danh sách đã xếp

Ý tưởng: A và B đã xếp sẵn, nên chỉ cần một lần `merge_step`.

```
merge_v2(A, B):  trả merge_step(A, B)
```

| Bước | Đầu A | Đầu B | Lấy |
|---|---|---|---|
| 1 | 01 (:01) | 02 (:02) | 01 |
| 2 | 04 (:03) | 02 (:02) | 02 |
| 3 | 04 (:03) | 03 (:03) | 04 (trùng giờ, A trước) |
| 4 | 05 (:03) | 03 (:03) | 05 (trùng giờ, A trước) |
| 5 | 08 (:07) | 03 (:03) | 03 |
| 6 | 08 (:07) | 06 (:05) | 06 |
| 7 | 08 (:07) | 07 (:06) | 07 |
| Cuối | 08 | hết | chép 08, không so sánh |

Tổng: 7 phép.

## 4. Số phép so sánh; tính ổn định của giải pháp 1

| n | Giải pháp 1 | Giải pháp 2 | Tỉ lệ |
|---|---|---|---|
| 8 (mẫu) | 15 | 7 | 2,1 lần |
| 2000 | 11795 | 1931 | 6,1 lần |
| 4000 | 25699 | 3971 | 6,5 lần |
| 8000 | 55451 | 7995 | 6,9 lần |

- **Giải pháp 2:** nhiều nhất `n - 1` phép, tức O(n). Mỗi phép so sánh đưa được 1 đơn vào kết quả.
- **Giải pháp 1:** O(n log n). Với hai máy chủ bằng nhau, lần chia đầu tiên tách đúng thành A và B. Thuật toán tốn công xếp lại từng nửa (vốn đã xếp) rồi mới trộn như giải pháp 2. Đó là phần làm thừa: với n = 2000 là 11795 - 1931 = 9864 phép.

**Vì sao giải pháp 1 vẫn giữ "cùng thời điểm thì A trước":**

1. Nối theo thứ tự `server_a + server_b`, nên mọi đơn của A đứng trước đơn của B.
2. Merge sort ở đây ổn định: chỉ lấy bên phải khi thời điểm của nó **nhỏ hơn hẳn**. Bằng nhau thì lấy bên trái.

Vì vậy các đơn trùng thời điểm giữ nguyên thứ tự ban đầu: `SP10004`, `SP10005` (A) rồi mới tới `SP10003` (B). Nếu đổi điều kiện thành "bên phải `<=` bên trái thì lấy bên phải", quy định này bị sai.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | O(n log n); 9,4 ms với n = 8000 | O(n); 0,9 ms với n = 8000, nhanh hơn khoảng 10 lần |
| Bộ nhớ | O(n) cộng ngăn xếp đệ quy O(log n), nhiều list tạm; đỉnh khoảng 204 KB (n = 8000) | O(n) cho list kết quả; đỉnh khoảng 66 KB (n = 8000) |
| Độ dễ đọc | Ý tưởng quen thuộc nhưng có thêm đệ quy | Một vòng lặp, dễ theo dõi |
| Dễ bảo trì | Không phụ thuộc thứ tự đầu vào; phải giữ tính ổn định | Ít mã hơn, nhưng phụ thuộc giả định mỗi máy chủ đã xếp |
| Phù hợp bối cảnh | Làm thừa khi dữ liệu đã xếp | Đúng với mô tả: mỗi máy chủ ghi đơn theo thời điểm |

Số đo chức năng 5 (mỗi giá trị là lần nhanh nhất trong 5 lần chạy):

```
n | giải pháp 1 (ms) | giải pháp 2 (ms) | so sánh 1 | so sánh 2
2000 | 2.0 | 0.2 | 11795 | 1931
4000 | 4.3 | 0.4 | 25699 | 3971
8000 | 9.4 | 0.9 | 55451 | 7995
```

Với 200.000 đơn: giải pháp 1 mất khoảng 303 ms, giải pháp 2 khoảng 24 ms.

Phiên bản Python, máy đo: Python 3.13.18, Linux (máy ảo đám mây), Intel Xeon 2.10 GHz, 2 nhân. Bộ nhớ đo bằng `tracemalloc`.

## 6. Lựa chọn

**Chọn giải pháp 2** (mặc định của chương trình):

- Cho cùng kết quả với giải pháp 1 khi hai máy chủ đã xếp.
- Số phép so sánh ít hơn khoảng 6 đến 7 lần, thời gian nhanh hơn khoảng 10 lần với n từ 2000 đến 8000.
- Tốn ít bộ nhớ hơn và mã đơn giản hơn.

**Khi nào giải pháp 1 vẫn cần:** khi máy chủ gửi dữ liệu chưa xếp, ví dụ do lệch đồng hồ, gói tin đến trễ hoặc ghi log từ nhiều luồng. Khi đó giải pháp 2 cho kết quả **sai mà không báo lỗi**. Ví dụ A = `[10:00:05, 10:00:01]`, B = `[10:00:03]`: giải pháp 2 trả `03, 05, 01`, còn giải pháp 1 trả đúng `01, 03, 05`. Nếu không chắc dữ liệu đã xếp, nên kiểm tra thứ tự (tốn O(n)) rồi mới chọn giải pháp.
