# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem danh sách ưu tiên** | Không cần nhập thêm (chọn `1`) | In danh sách hành khách theo thứ tự ưu tiên (hạng thẻ cao → điểm cao → check-in sớm → mã nhỏ), dạng `STT. <mã> <tên> \| <hạng> \| <điểm> điểm \| <giờ>`. Không làm thay đổi danh sách chờ gốc. | Danh sách rỗng: `Danh sách chờ đang trống` |
| **2. Thêm hành khách chờ** | `mã` (`str`), `tên` (`str`), `hạng thẻ` (`str`), `điểm tích lũy` (`str` số nguyên), `giờ check-in` (`str` `HH:MM`) | Chuẩn hóa mã viết hoa, tên gọn khoảng trắng, hạng thẻ chuẩn theo `TIERS`; thêm vào cuối danh sách chờ; in `Đã thêm <mã>` | Kiểm tra theo đúng thứ tự, in `Lỗi: <thông báo>`:<br>1. Mã sai dạng `VN` + 4 chữ số: `Mã hành khách phải có dạng VN và 4 chữ số`<br>2. Trùng mã: `Hành khách đã trong danh sách chờ: <mã>`<br>3. Tên rỗng/toàn khoảng trắng: `Tên hành khách không được để trống`<br>4. Hạng không hợp lệ: `Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường`<br>5. Điểm không phải số nguyên trong `[0, 10000000]`: `Điểm tích lũy phải là số nguyên từ 0 đến 10000000`<br>6. Giờ sai dạng `HH:MM` (00:00–23:59): `Giờ check-in phải có dạng HH:MM` |
| **3. Cấp ghế Thương gia** | `k` (`str` số nguyên — số ghế trống) | Lấy `k` người đầu danh sách ưu tiên, xóa họ khỏi danh sách chờ (người còn lại giữ thứ tự đăng ký); in `Được nâng hạng:`, danh sách `k` người được cấp, và `Còn <n> hành khách chờ` | - Danh sách trống: `Lỗi: Danh sách chờ đang trống`<br>- `k` không phải số nguyên hoặc ngoài `[1, n]`: `Lỗi: Số ghế phải từ 1 đến <n>` |
| **4. Thoát** | Chọn `4` | In `Tạm biệt!` và kết thúc chương trình | Nhập lựa chọn menu khác `1..4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` (không dừng chương trình) |

## 2. Luồng chương trình

```text
Khởi tạo waitlist = make_waitlist()

LẶP VÔ HẠN:
    In menu chính (1-4)
    Đọc choice = input("Chọn chức năng (1-4): ").strip()

    NẾU choice == "1":
        Nếu waitlist rỗng -> in "Danh sách chờ đang trống"
        Ngược lại -> gọi priority_list(waitlist) và in bằng show_rows()

    NẾU choice == "2":
        Đọc lần lượt: code, name, tier_text, points_text, time_text
        Thử gọi add_passenger(waitlist, code, name, tier_text, points_text, time_text)
            Thành công -> in "Đã thêm <mã>"
            Bắt ValueError e -> in "Lỗi: <e>"

    NẾU choice == "3":
        Nếu waitlist rỗng -> in "Lỗi: Danh sách chờ đang trống", quay lại menu
        Đọc seats_text
        Thử gọi upgrade(waitlist, seats_text)
            Thành công -> in "Được nâng hạng:", in danh sách được cấp, in "Còn <len(waitlist)> hành khách chờ"
            Bắt ValueError e -> in "Lỗi: <e>"

    NẾU choice == "4":
        In "Tạm biệt!" và thoát vòng lặp

    NGƯỢC LẠI:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
```

## 3. Khóa tuple, chạy tay

### Khóa tuple của `priority_list`

```python
key = lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0])
```

Python so sánh hai tuple **theo thứ tự từ điển (từ trái sang phải)**:
1. `TIER_RANK[row[2]]` (tăng dần): tra thứ tự hạng thẻ trong bảng `TIER_RANK` (`Bạch kim: 0`, `Vàng: 1`, `Titan: 2`, `Bạc: 3`, `Thường: 4`). Số nhỏ hơn đứng trước nên hạng thẻ cao hơn được ưu tiên.
2. `-row[3]` (tăng dần): đổi dấu điểm tích lũy. Điểm càng lớn thì `-điểm` càng nhỏ nên điểm cao hơn đứng trước.
3. `row[4]` (tăng dần): giờ check-in định dạng cố định `HH:MM` (có số 0 dẫn đầu), nên so chuỗi tăng dần tương đương giờ sớm hơn đứng trước.
4. `row[0]` (tăng dần): mã hành khách dạng `VN` + 4 chữ số, mã nhỏ hơn đứng trước.

Nếu phần tử thứ nhất khác nhau, Python quyết định ngay; chỉ khi bằng nhau mới so tiếp phần tử thứ hai, thứ ba, rồi thứ tư.

### Chạy tay trên 7 hành khách mẫu

| Mã | Tên | Hạng thẻ | Điểm | Giờ | Khóa tuple `(rank, -điểm, giờ, mã)` | Thứ tự kết quả |
|---|---|---|---|---|---|---|
| `VN1001` | An | Bạc | 52000 | `06:40` | `(3, -52000, "06:40", "VN1001")` | **6** |
| `VN1002` | Bình | Vàng | 88000 | `06:55` | `(1, -88000, "06:55", "VN1002")` | **4** |
| `VN1003` | Chi | Bạch kim | 150000 | `07:20` | `(0, -150000, "07:20", "VN1003")` | **1** |
| `VN1004` | Dũng | Vàng | 88000 | `06:30` | `(1, -88000, "06:30", "VN1004")` | **3** |
| `VN1005` | Giang | Titan | 61000 | `06:10` | `(2, -61000, "06:10", "VN1005")` | **5** |
| `VN1006` | Hà | Thường | 0 | `06:05` | `(4, 0, "06:05", "VN1006")` | **7** |
| `VN1007` | Khánh | Vàng | 120000 | `07:05` | `(1, -120000, "07:05", "VN1007")` | **2** |

Giải thích các trường hợp cùng hạng `Vàng` (`rank = 1`):
- `VN1007` (`-120000`) < `VN1004`, `VN1002` (`-88000`) → `VN1007` đứng thứ 2.
- `VN1004` và `VN1002` cùng `rank = 1`, cùng `-88000`, so giờ `"06:30" < "06:55"` → `VN1004` đứng thứ 3, `VN1002` đứng thứ 4.

**Thứ tự kết quả:** `VN1003` → `VN1007` → `VN1004` → `VN1002` → `VN1005` → `VN1001` → `VN1006`.

## 4. Hai cách làm sai và kết quả sai

### Cách làm sai 1: So tên hạng thẻ như chuỗi

Nếu dùng khóa `(row[2], -row[3], row[4], row[0])`, Python so chuỗi theo mã Unicode:
`"Bạc" < "Bạch kim" < "Thường" < "Titan" < "Vàng"` (vì `"Bạc"` là tiền tố của `"Bạch kim"`, `'B' < 'T' < 'V'`, và `'h' < 'i'`).

Kết quả sai trên 7 hành khách mẫu:
1. `VN1001` An (`Bạc`) — **sai**: hạng Bạc nhảy lên trên Bạch kim.
2. `VN1003` Chi (`Bạch kim`)
3. `VN1006` Hà (`Thường`, 0 điểm) — **sai**: hạng Thường nhảy lên trên Titan và Vàng.
4. `VN1005` Giang (`Titan`)
5. `VN1007` Khánh (`Vàng`, 120000)
6. `VN1004` Dũng (`Vàng`, 88000, `06:30`)
7. `VN1002` Bình (`Vàng`, 88000, `06:55`)

### Cách làm sai 2: Dùng khóa `(hạng, điểm, giờ)` kèm `reverse=True`

- **Nếu `hạng` là `TIER_RANK` (Bạch kim = 0 .. Thường = 4)** và bật `reverse=True`: toàn bộ thứ tự hạng bị lộn ngược — `VN1006` (`Thường`, 4) lên đầu, `VN1003` (`Bạch kim`, 0) xuống cuối:
  `VN1006` → `VN1001` → `VN1005` → `VN1007` → `VN1002` → `VN1004` → `VN1003`.
- **Kể cả khi đổi số hạng ngược lại (Bạch kim = 4 .. Thường = 0)** rồi dùng `reverse=True`: hạng và điểm đúng chiều giảm dần, nhưng tiêu chí **giờ check-in** cũng bị đảo thành giảm dần. Khi đó giữa `VN1004` (`06:30`) và `VN1002` (`06:55`), vì `"06:55" > "06:30"` nên `VN1002` (check-in muộn hơn) bị xếp trước `VN1004` (check-in sớm hơn):
  `VN1003` → `VN1007` → **`VN1002`** → **`VN1004`** → `VN1005` → `VN1001` → `VN1006` (**sai**).

## 5. Big-O

Gọi $n$ là số hành khách trong danh sách chờ, $k$ là số ghế cấp ($1 \le k \le n$).

- **`priority_list(waitlist)`**:
  - Tạo khóa cho từng hành khách: mỗi hành khách tra `TIER_RANK[row[2]]` mất $O(1)$, tổng cộng $O(n)$.
  - `sorted()` dùng thuật toán Timsort có độ phức tạp thời gian trung bình và xấu nhất là $O(n \log n)$, bộ nhớ phụ $O(n)$ cho danh sách kết quả mới và mảng khóa.
  - **Tổng:** Thời gian $O(n \log n)$, bộ nhớ $O(n)$.

- **`upgrade(waitlist, seats_text)`**:
  - Gọi `priority_list(waitlist)` mất $O(n \log n)$.
  - Cắt `[:k]` lấy $k$ người đầu mất $O(k)$.
  - Tạo tập mã `upgraded_codes` (`set`) mất $O(k)$.
  - Lọc lại `waitlist[:]` bằng list comprehension, mỗi phần tử kiểm tra `row[0] not in upgraded_codes` trong $O(1)$ trung bình, tổng $O(n)$.
  - **Tổng:** Thời gian $O(n \log n + k + n) = O(n \log n)$, bộ nhớ $O(n)$.

- **Vì sao tra `TIER_RANK[row[2]]` là $O(1)$?**
  `TIER_RANK` là một `dict` trong Python, được cài đặt bằng **bảng băm (hash table)**. Khi tra `TIER_RANK[tên_hạng]`, Python tính giá trị băm `hash(tên_hạng)` và truy cập trực tiếp vào ô tương ứng trong bảng mà không cần duyệt tuần tự các phần tử, nên thời gian tra cứu trung bình là hằng số $O(1)$ (hơn nữa số lượng hạng thẻ cũng cố định là 5).
