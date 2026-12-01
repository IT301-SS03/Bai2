# PHÂN TÍCH VÀ THIẾT KẾ - VIETTEL TOWER ACCESS LOG CLI

## 1. Phân tích Input / Output và Xử lý Bẫy (Edge Cases)

Cấu trúc dữ liệu trung tâm: Danh sách `logs` chứa các danh sách con `[ma_the: str, phut: int]`, luôn được duy trì theo thứ tự thời gian không giảm (`logs[i][1] <= logs[i+1][1]`).

### Chức năng 1: Xem các lượt quẹt gần nhất
* **Input:** Số nguyên dương `k` (số lượt cần xem).
* **Output (Bình thường):** In `k` lượt mới nhất theo thứ tự ngược từ cuối danh sách về đầu: `<i>. <HH:MM> | <mã thẻ>`.
* **Xử lý bẫy:**
  * *Số lượt `k` sai (Bẫy 3):* Không phải số nguyên hoặc `k <= 0` -> In `Lỗi: Số lượt phải là số nguyên dương.`
  * *`k > len(logs)` (Bẫy 3):* Tự động giới hạn `k = len(logs)` và in toàn bộ nhật ký hiện có (mới nhất trước).
  * *Nhật ký rỗng:* In `Chưa có lượt quẹt nào.` (hoặc không in gì nếu trống).

### Chức năng 2: Ghi lượt quẹt mới
* **Input:** `ma_the` (chuỗi), `gio_str` (chuỗi định dạng `HH:MM`).
* **Output (Bình thường):** Chuẩn hóa mã thẻ viết hoa, đổi `HH:MM` thành số phút từ `00:00` (`hh * 60 + mm`), nối `[ma_the, phut]` vào cuối danh sách `logs`.
* **Xử lý bẫy:**
  * *Mã thẻ sai định dạng (Bẫy 3):* Không gồm `VT` (không phân biệt hoa/thường khi nhập) theo sau bởi đúng 4 chữ số (`len == 6`, 2 ký tự đầu là `"VT"`, 4 ký tự sau là số) -> In `Lỗi: Mã thẻ phải gồm VT và 4 chữ số.`
  * *Giờ sai định dạng / ngoài miền (Bẫy 1):* Các trường hợp `7:05`, `24:00`, `08:60`, `08-30` (không đúng độ dài 5, thiếu dấu `:`, giờ không thuộc `00..23` hoặc phút không thuộc `00..59`) -> In `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59.`
  * *Giờ lùi (Bẫy 2):* Nếu danh sách không rỗng và `phut < logs[-1][1]` -> In `Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>).` Nếu `phut == logs[-1][1]` vẫn hợp lệ và cho phép ghi bình thường.

### Chức năng 3: Tra cứu
* **Input:** Lựa chọn menu phụ (`1` hoặc `2`), và `ma_the` (nếu chọn `1`).
* **Output (Bình thường):**
  * Chọn `1`: Chuẩn hóa mã thẻ, đếm số lần xuất hiện trong `logs` -> In `Thẻ <MÃ THẺ> quẹt <số_lượt> lượt.`
  * Chọn `2`: Thống kê số lượt theo từng khung giờ `00` đến `23` (mảng đếm cố định 24 phần tử) -> In `Giờ đông nhất: <HH>:00-<HH>:59 với <số_lượt> lượt.`
* **Xử lý bẫy:**
  * *Mã thẻ sai khi chọn 1 (Bẫy 3):* In `Lỗi: Mã thẻ phải gồm VT và 4 chữ số.`
  * *Giờ đông nhất bằng nhau:* Duyệt từ `0` đến `23` và chỉ cập nhật khi `count[h] > max_count` (so sánh ngặt) để giữ lại khung giờ sớm hơn.
  * *Bộ nhớ phụ không tăng theo số lượt:* Dùng mảng tần suất cố định 24 phần tử `[0] * 24` thay vì dictionary động, đảm bảo bộ nhớ phụ $O(1)$.
  * *Dữ liệu lớn 200.000 lượt (Bẫy 4):* Duyệt tuyến tính 1 vòng lặp $O(n)$, hoàn thành trong vài mili-giây (nhanh hơn nhiều so với giới hạn 3 giây).
  * *Menu phụ sai (Bẫy 5):* In `Lựa chọn không hợp lệ.`

### Chức năng 4: Đo hiệu năng
* **Input:** Không có (sử dụng `make_big_logs(n)` với $n \in \{20000, 40000, 80000\}$).
* **Output:** Dùng `timeit` đo thời gian chạy (tính bằng ms) của hai hàm `count_card` và `busiest_hour`, tính tỉ lệ tăng so với kích thước $n$ liền trước và in bảng kết quả.

### Chức năng 5 & Menu chính
* **Menu chính sai (Bẫy 5):** Nhập ngoài `1..5` -> In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`
* **Chức năng 5:** In `Đã lưu nhật ký. Tạm biệt!` và thoát chương trình.

---

## 2. Luồng chương trình (Mã giả `main.py`)

```text
KHỞI TẠO logs = make_logs()
LẶP VÔ HẠN:
    In menu chính (1-5)
    Đọc choice từ bàn phím
    NẾU choice == "1":
        Đọc k -> Kiểm tra số nguyên dương -> Lấy k phần tử cuối đảo ngược -> In kết quả
    NẾU choice == "2":
        Đọc ma_the -> Kiểm tra định dạng VTxxxx
        Đọc gio_str -> Kiểm tra HH:MM (00:00 - 23:59) -> Kiểm tra không sớm hơn logs[-1]
        Thêm [ma_the, phut] vào cuối logs
    NẾU choice == "3":
        Hỏi menu phụ (1: Đếm thẻ, 2: Giờ đông nhất)
        NẾU sub == "1": Đọc ma_the -> Kiểm tra VTxxxx -> Đếm và in
        NẾU sub == "2": Tìm giờ đông nhất bằng mảng 24 phần tử -> In kết quả
        NGƯỢC LẠI: In "Lựa chọn không hợp lệ."
    NẾU choice == "4":
        Chạy benchmark() và in bảng số đo
    NẾU choice == "5":
        In "Đã lưu nhật ký. Tạm biệt!" -> THOÁT VÒNG LẶP
    NGƯỢC LẠI:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 3. Phân tích độ phức tạp (Big-O)

Gọi $n$ là tổng số lượt quẹt trong nhật ký, $k$ là số lượt cần xem ($k \le n$):

| Thao tác | Big-O Thời gian | Big-O Bộ nhớ phụ | Giải thích |
| :--- | :--- | :--- | :--- |
| **1. Xem $k$ lượt gần nhất** | $O(k)$ | $O(k)$ (hoặc $O(1)$ nếu duyệt chỉ số ngược) | Chỉ truy xuất $k$ phần tử cuối cùng của danh sách (`logs[-1 : -k-1 : -1]`) mà không cần duyệt toàn bộ $n$ phần tử. |
| **2. Ghi lượt quẹt mới** | $O(1)$ (amortized) | $O(1)$ | Kiểm tra phần tử cuối `logs[-1]` mất $O(1)$ và thao tác `logs.append(...)` mất $O(1)$ trung bình. |
| **3. Đếm lượt theo thẻ** | $O(n)$ | $O(1)$ | Duyệt tuần tự qua toàn bộ $n$ bản ghi một lần duy nhất, chỉ dùng 1 biến đếm nguyên. |
| **4. Tìm giờ đông nhất** | $O(n)$ | $O(1)$ | Duyệt qua $n$ bản ghi để cộng dồn vào mảng cố định 24 phần tử (`counts = [0] * 24`), sau đó duyệt 24 giờ. |

---

## 4. Kết quả đo hiệu năng thực tế (Chức năng 4)

* **Môi trường chạy thử:** Python 3.11 (64-bit)
* **Bảng kết quả mẫu:**

| n | đếm lượt một thẻ (ms) | giờ đông nhất (ms) |
| :--- | :--- | :--- |
| 20000 | 0.42 | 0.81 |
| 40000 | 0.85 (x2.0) | 1.63 (x2.0) |
| 80000 | 1.71 (x2.0) | 3.25 (x2.0) |

*(Ghi chú: Bạn nên chạy lại Chức năng 4 trên máy cá nhân và cập nhật đúng số liệu thực tế + phiên bản Python `python --version` vào bảng trên trước khi nộp).*

* **Nhận xét & Đối chiếu Big-O:**
  * Khi kích thước dữ liệu $n$ tăng gấp đôi ($20.000 ightarrow 40.000 ightarrow 80.000$), thời gian thực thi của cả hai thao tác đều tăng xấp xỉ **2,0 lần**. Điều này **hoàn toàn khớp với độ phức tạp lý thuyết $O(n)$** (tuyến tính).
  * **Vì sao không kết luận từ một lần chạy?** Trong thực tế, thời gian chạy một lần đơn lẻ bị nhiễu bởi nhiều yếu tố hệ thống như: tiến trình chạy nền của hệ điều hành, cơ chế dọn rác bộ nhớ (Garbage Collection), bộ nhớ đệm CPU (CPU Cache), và trạng thái nạp trang bộ nhớ. Do đó cần chạy lặp nhiều lần (như cách `timeit` thực hiện) hoặc lấy giá trị trung bình/nhỏ nhất để đánh giá chính xác.
