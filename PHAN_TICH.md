# Phân tích và thiết kế: minigame Shopee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Ghi lượt tham gia | Mã người dùng (`str`, chuyển sang `int` từ 0 đến 999999) | Đã ghi lượt của 000999. Tổng 9 lượt. | Lỗi: Mã người dùng phải là số từ 0 đến 999999 (mã âm, vượt giới hạn, chứa chữ hoặc trống). Mã 0 và 999999 hợp lệ; 000003 được lưu thành 3. |
| 2. Danh sách người chơi | List lượt (`list[int]`), lựa chọn giải pháp (`str`: 1 hoặc 2) | 5 người chơi: 100245, 532001, 777777, 000003, 888120 | Mã trùng chỉ xuất hiện một lần, giữ thứ tự lượt đầu; list rỗng trả `[]` và in `0 người chơi: `. Chỉ hiển thị tối đa 10 mã đầu. Menu phụ sai: Lựa chọn không hợp lệ. |
| 3. Số lượt của một người | Mã người dùng (`str`, chuyển sang `int`) | 100245 đã lắc 3 lượt. | Mã không có trong list: 0 lượt. Mã sai: Lỗi: Mã người dùng phải là số từ 0 đến 999999 |
| 4. Đo so sánh hai giải pháp | Không nhập thêm; kích thước 2000, 4000, 8000 | Bảng n, thời gian giải pháp 1 và giải pháp 2 (ms) | Số đo phụ thuộc môi trường thực thi. Giải pháp 2 phải xử lý 300.000 lượt trong 1 giây. |
| 5. Thoát | Lựa chọn `"5"` | Đã khóa minigame. Tạm biệt! | Menu chính sai: Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. |

Các hàm nghiệp vụ:

- `make_turns()` trả bản sao list 8 lượt mẫu; `make_big_turns(n)` trả list n lượt giả lập.
- `add_turn(turns, text)` kiểm tra chuỗi mã, thêm số nguyên vào cuối list và trả mã đó; sai thì phát sinh `ValueError`, không thay đổi list.
- `unique_v1(turns)` và `unique_v2(turns)` nhận `list[int]` hợp lệ, trả list mới gồm các mã khác nhau theo thứ tự xuất hiện lần đầu, rỗng trả `[]`.
- `count_turns(turns, user)` nhận list lượt và mã số nguyên, trả số lần xuất hiện (`int`), không có trả 0.
- `benchmark(sizes, number=1)` nhận các kích thước và số lần đo dương, trả list các tuple `(n, ms1, ms2)`. Mỗi thời gian là số thực tính bằng ms cho một lần gọi trung bình.

## 2. Luồng chương trình

```text
turns ← make_turns()
Lặp cho đến khi thoát:
    Hiển thị menu và đọc lựa chọn
    Thử:
        Nếu chọn 1:
            Nhập mã, gọi add_turn, in mã 6 chữ số và tổng lượt
        Nếu chọn 2:
            Nhập giải pháp 1 hoặc 2
            Gọi unique_v1 hoặc unique_v2 tương ứng
            In số người chơi và tối đa 10 mã đầu
            Nếu lựa chọn sai: in thông báo menu phụ
        Nếu chọn 3:
            Nhập và kiểm tra mã bằng parse_user
            Gọi count_turns, in số lượt
        Nếu chọn 4:
            Gọi benchmark với 2000, 4000, 8000
            In bảng thời gian
        Nếu chọn 5:
            In lời chào và kết thúc vòng lặp
        Nếu lựa chọn khác: in thông báo menu chính
    Nếu gặp ValueError: in "Lỗi: " kèm nội dung lỗi
    Nếu kết thúc luồng nhập hoặc Ctrl+C: thoát
```

## 3. Hai giải pháp

### Giải pháp 1

**Ý tưởng:** Duyệt từng lượt từ đầu đến cuối. Với mỗi mã, dò trong list kết quả; nếu chưa có thì thêm vào cuối. Cách này giữ nguyên thứ tự nhưng mỗi lần dò có thể phải xét tất cả mã đã ghi nhận.

**Mã giả:**

```text
result ← list rỗng
Cho mỗi user trong turns:
    Nếu user chưa có trong result:
        Thêm user vào cuối result
Trả về result
```

**Trường hợp xấu nhất:** Khi tất cả n mã khác nhau (với n không vượt số mã có thể có), số lần kiểm tra bằng 0 + 1 + ... + (n - 1) = n(n - 1)/2. Với 8.000 mã khác nhau, con số này là 31.996.000. Thời gian O(n²); tổng quát O(n min(n, M)) với M là kích thước miền mã. Bộ nhớ phụ ngoài list kết quả O(1); list kết quả O(u), u là số mã khác nhau.

### Giải pháp 2

**Ý tưởng:** Mã người dùng là số nguyên trong miền 0–999999 nên có thể dùng chính mã làm chỉ số của list `seen` gồm 1.000.000 ô Boolean. Khi gặp mã chưa đánh dấu, đánh dấu True rồi thêm mã vào kết quả. Không cần dò list kết quả và không cần sắp xếp.

**Mã giả:**

```text
Nếu turns rỗng: trả list rỗng
seen ← list M phần tử False
result ← list rỗng
Cho mỗi user trong turns:
    Nếu seen[user] là False:
        seen[user] ← True
        Thêm user vào cuối result
Trả về result
```

**Minh họa trên 8 lượt mẫu (chung cho hai giải pháp):**

```text
100245 → 532001 → 100245 → 777777 → 532001 → 100245 → 000003 → 888120
  giữ      giữ       bỏ       giữ       bỏ       bỏ       giữ      giữ
                         ↓
100245 → 532001 → 777777 → 000003 → 888120
```

| Lượt | Mã | GP1: dò trong result | GP2: seen[user] trước khi xét | Kết quả sau lượt |
|---:|---|---|---|---|
| 1 | 100245 | Chưa có | False → True | [100245] |
| 2 | 532001 | Chưa có | False → True | [100245, 532001] |
| 3 | 100245 | Đã có | True | [100245, 532001] |
| 4 | 777777 | Chưa có | False → True | [100245, 532001, 777777] |
| 5 | 532001 | Đã có | True | [100245, 532001, 777777] |
| 6 | 100245 | Đã có | True | [100245, 532001, 777777] |
| 7 | 000003 | Chưa có | False → True | [100245, 532001, 777777, 3] |
| 8 | 888120 | Chưa có | False → True | [100245, 532001, 777777, 3, 888120] |

GP1 thực hiện 14 phép kiểm tra phần tử trên ví dụ (0 + 1 + 1 + 2 + 2 + 1 + 3 + 4). GP2 thực hiện 8 lần đọc ô đánh dấu và 5 lần ghi True, sau khi khởi tạo M ô. Cả hai trả list mới và không sửa turns.

## 4. So sánh

Quy ước: n là số lượt, u là số người chơi khác nhau (u ≤ min(n, M)), M = 1.000.000.

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n²) khi mọi mã khác nhau; 143,272 ms tại 8.000 lượt | O(M + n), gồm cả khởi tạo bảng; 0,914 ms tại 8.000 lượt |
| Bộ nhớ phụ (getsizeof) | O(1) ngoài kết quả; O(u) nếu tính cả kết quả | O(M) ngoài kết quả; bảng đánh dấu 8.000.056 byte; O(M + u) nếu tính cả kết quả |
| Độ dễ đọc | Dễ hiểu nhờ kiểm tra `in` | Dễ hiểu khi biết mã được dùng làm chỉ số |
| Dễ bảo trì | Không phụ thuộc miền mã, nhưng khó đáp ứng tải lớn | Cần duy trì MAX_ID và kiểm tra mã hợp lệ ở đầu vào |
| Phù hợp đợt 12.12 | Không phù hợp với lượng lượt và số người chơi lớn | Phù hợp với miền mã cố định và yêu cầu tốc độ |

Phiên bản Python, máy đo: CPython 3.13.5, Linux x86_64, AMD EPYC 9V74. Đây là môi trường kiểm thử, không phải máy cá nhân của người học.

Dùng `benchmark((2000, 4000, 8000), number=3)`; `timeit` đo tổng 3 lần gọi rồi chia 3 và đổi sang ms. Dữ liệu tạo ngoài phần đo; GP2 được tính cả chi phí khởi tạo list đánh dấu mỗi lần.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---:|---:|
| 2.000 | 8,658 | 0,940 |
| 4.000 | 29,486 | 1,006 |
| 8.000 | 143,272 | 0,914 |

Khi n gấp đôi, GP1 tăng khoảng 3,41 và 4,86 lần. GP2 gần như không đổi với n nhỏ vì phần khởi tạo M ô chiếm đáng kể; số đo cũng chịu ảnh hưởng của hệ thống. Với M cố định và n tăng lớn, phần duyệt tăng tuyến tính. Không kết luận độ phức tạp chỉ từ một phép đo.

Bộ nhớ đo bằng `sys.getsizeof([False] * 1000000)` là 8.000.056 byte (xấp xỉ 7,63 MiB). Đây là kích thước trực tiếp của list đánh dấu, không phải tổng bộ nhớ cả chương trình. Các ô tham chiếu tới đối tượng Boolean dùng chung, không tạo một triệu đối tượng Boolean riêng. List kết quả được cấp phát riêng.

Lựa chọn và lý do: Chọn giải pháp 2 cho lô lớn vì truy cập trực tiếp theo chỉ số tránh việc dò lại các mã đã gặp. Tuy tốn khoảng 8 MB cho bảng đánh dấu, miền mã cố định giúp dự đoán được chi phí này. Trên môi trường kiểm thử, 300.000 lượt được lọc thành 150.001 người chơi trong 0,045983 giây, dưới 1 giây. Hai giải pháp vẫn được giữ để người dùng so sánh.

Kiểm thử độc lập: đạt 7 nhóm điều kiện (hai giải pháp trên dữ liệu mẫu, mã biên và cấm dict/set, 200 bộ ngẫu nhiên và list rỗng, 300.000 lượt, ghi/đếm và dữ liệu sai, benchmark, CLI). Không chạy trực tiếp tệp kiem_tra.py gốc vì môi trường không tải được tệp bằng mạng. Cần chạy lại tệp gốc và đo trên máy cá nhân. Đề quy định AI-0; đây là tài liệu tham khảo để học và tự triển khai.
