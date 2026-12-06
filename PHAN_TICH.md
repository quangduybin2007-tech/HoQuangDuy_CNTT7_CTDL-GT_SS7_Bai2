# Phân tích và thiết kế: sao kê MB Bank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem sao kê gần nhất | `k`: int dương; `txs`: list giao dịch | Mỗi dòng: `<mã> \| <nội dung> \| <+/-tiền>`; mới nhất trước | k lớn hơn độ dài: in tất cả; lịch sử rỗng: không in giao dịch; k sai: `Lỗi: Số giao dịch phải là số nguyên dương` |
| 2. Ghi giao dịch | `content`: str; `amount_text`: str biểu diễn số nguyên khác 0 | `Đã ghi MB006: -45.000đ.`; mã sinh theo số thứ tự, thêm vào cuối | Nội dung rỗng hoặc toàn khoảng trắng: `Lỗi: Nội dung không được để trống`; số tiền 0, -0, 1.5, chữ, dấu đứng riêng: `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)`; lịch sử giữ nguyên |
| 3. Quan sát dung lượng list | `n`: int từ 1 đến 100 | Bảng số phần tử và `sys.getsizeof` (byte), gồm mốc 0 và các lần dung lượng thay đổi | `Lỗi: Số phần tử phải là số nguyên từ 1 đến 100`; số đo lấy từ máy chạy, không cố định theo đề |
| 4. Đo bản cũ và bản mới | `sizes`: tuple các số nguyên dương, mặc định menu là 20.000, 40.000, 80.000; `number`: int dương | Bảng n, thời gian bản cũ (ms), thời gian bản mới (ms) | 300.000 giao dịch: bản mới phải hoàn thành trong 1 giây; không in số liệu giả định |
| 5. Thoát | Lựa chọn `5` (str) | `Cảm ơn quý khách đã sử dụng MB Bank!` | Menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; quay lại menu |

Mỗi giao dịch có dạng `[mã: str, nội dung: str, số tiền: int]`. Tiền ra mang dấu âm, tiền vào mang dấu dương. `latest_first` trả về list mới chứa tối đa k giao dịch, không sửa lịch sử. `add_tx` trả về giao dịch vừa thêm hoặc phát sinh ValueError trước khi sửa list. `capacity_steps` trả về list các tuple `(int, int)`; `benchmark` trả về list tuple `(n, ms_cũ, ms_mới)` với thời gian kiểu float. Các hàm nghiệp vụ không đọc hoặc in dữ liệu trực tiếp.

## 2. Luồng chương trình

```text
Khởi tạo txs bằng make_txs()
Lặp:
    Hiển thị menu và nhận lựa chọn
    Nếu chọn 1:
        Đọc k, kiểm tra k là số nguyên dương
        Lấy latest_first(txs, k), in từng giao dịch
    Nếu chọn 2:
        Đọc nội dung và số tiền
        Gọi add_tx(txs, content, amount_text)
        In thông báo thành công
    Nếu chọn 3:
        Đọc n, kiểm tra 1 <= n <= 100
        Gọi capacity_steps(n), in bảng mốc dung lượng
    Nếu chọn 4:
        Gọi benchmark((20000, 40000, 80000))
        In bảng thời gian của hai cách
    Nếu chọn 5:
        In lời cảm ơn, thoát vòng lặp
    Nếu lựa chọn khác:
        In thông báo menu không hợp lệ
    Nếu phát sinh ValueError:
        In "Lỗi: " + thông báo, tiếp tục vòng lặp
```

Ví dụ sao kê: `[MB001, MB002, MB003, MB004, MB005]`, k = 3. Duyệt chỉ số 4, 3, 2, lần lượt append vào kết quả: `[MB005]`, `[MB005, MB004]`, `[MB005, MB004, MB003]`. Danh sách gốc giữ nguyên.

## 3. insert(0) và đọc từ cuối

Bản cũ thêm từng giao dịch vào đầu list kết quả. Khi list đang có i phần tử, `insert(0, ...)` phải dịch i tham chiếu sang phải. Tổng số tham chiếu bị dịch là:

`0 + 1 + ... + (n - 1) = n(n - 1) / 2`.

| n | Số tham chiếu bị dịch (chỉ tính dịch do chèn đầu) |
|---:|---:|
| 20.000 | 199.990.000 |
| 40.000 | 799.980.000 |
| 80.000 | 3.199.960.000 |

Bản mới đọc theo chỉ số từ cuối và append vào list kết quả. Không dịch các phần tử đã ghi; khi list kết quả hết chỗ, cấp phát lại có thể phải sao chép tham chiếu. Mỗi append có chi phí trung bình phân bổ O(1).

| Cách | Thời gian | Bộ nhớ kết quả | Bộ nhớ phụ ngoài kết quả |
|---|---|---|---|
| statement_slow | O(n²) | O(n) | O(1) |
| latest_first (k = n) | O(n) | O(n) | O(1) |
| latest_first (k bất kỳ) | O(min(k, n)) | O(min(k, n)) | O(1) |

Các đánh giá bộ nhớ trên tính theo số tham chiếu và không tính bản sao tạm có thể phát sinh bên trong bộ cấp phát list. Tổng bộ nhớ bổ sung kể cả kết quả là O(n) hoặc O(min(k,n)).

Phiên bản Python, máy đo: 3.13.5, Linux x86_64, AMD EPYC 9V74 80-Core Processor (môi trường kiểm thử, không phải máy cá nhân người học).

Phương pháp đo: dùng `timeit.timeit` với `number=3`, tạo lịch sử trước khi đo, lấy tổng thời gian chia 3 và đổi sang ms. Tỉ lệ trong ngoặc là thời gian so với dòng trước.

| n | insert(0) (ms) | Đọc từ cuối (ms) |
|---|---|---|
| 20.000 | 60.456 | 0.516 |
| 40.000 | 185.174 (x3.06) | 1.329 (x2.58) |
| 80.000 | 745.223 (x4.02) | 3.034 (x2.28) |

Nhận xét: Khi n gấp đôi, bản cũ tăng khoảng 3.06 và 4.02 lần; bản mới tăng khoảng 2.58 và 2.28 lần. Xu hướng phù hợp với O(n²) và O(n), nhưng tỉ lệ đo không nhất thiết đúng 4 và 2. Thời gian thực tế còn phụ thuộc CPU, tải hệ thống, bộ nhớ và phiên bản Python. Chọn latest_first cho sao kê vì đáp ứng nhu cầu hiển thị nhanh và không sửa lịch sử. Thử 300.000 giao dịch: 0.016297 giây, dưới 1 giây; giao dịch đầu MB300000, cuối MB000001.

## 4. Mốc dung lượng list (n = 40)

| Số phần tử | getsizeof (byte) | Tăng thêm |
|---|---|---|
| 0 | 56 | — |
| 1 | 88 | +32 |
| 5 | 120 | +32 |
| 9 | 184 | +64 |
| 17 | 248 | +64 |
| 25 | 312 | +64 |
| 33 | 376 | +64 |

Vì sao append tính trung bình vẫn nhanh:

Python cấp phát dư chỗ cho list để không phải mở rộng mỗi khi thêm phần tử. Khi còn chỗ trống, append chỉ ghi một tham chiếu và tăng độ dài, chi phí O(1). Khi hết chỗ, Python có thể cấp phát vùng lớn hơn và sao chép các tham chiếu cũ, chi phí xấu nhất O(n). Do dung lượng tăng theo từng nấc, tổng chi phí của n lần append là O(n), nên chi phí trung bình phân bổ mỗi lần là O(1). `sys.getsizeof` đo kích thước trực tiếp của đối tượng list (gồm vùng chứa tham chiếu), không cộng kích thước của từng đối tượng được tham chiếu; thay đổi kích thước không chứng minh rằng địa chỉ vùng nhớ luôn thay đổi. Bảng được lấy bằng phép đo trên môi trường ghi ở mục 3.

Kiểm tra: 6 nhóm kiểm thử độc lập (đọc từ cuối, 300.000 giao dịch, ghi và xác thực, mốc dung lượng, benchmark, menu) đều đạt. Đã đối chiếu nội dung kiem_tra.py trên GitHub và chạy lại 6 nhóm kiểm thử độc lập; chưa chạy trực tiếp tệp chính thức. Cần tải tệp chính thức, giữ nguyên và chạy lại trên máy cá nhân. Đây là bản tham khảo; đề bài yêu cầu AI-0.
