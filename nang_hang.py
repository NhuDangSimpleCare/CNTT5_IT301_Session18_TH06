"""Danh sách chờ nâng hạng ghế của Vietnam Airlines: xếp ưu tiên theo nhiều tiêu chí bằng một khóa tuple."""

TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")  # thứ tự ưu tiên giảm dần
TIER_RANK = {name: k for k, name in enumerate(TIERS)}    # Bạch kim -> 0, ..., Thường -> 4
_TIER_LOOKUP = {name.lower(): name for name in TIERS}    # tra cứu hạng thẻ không phân biệt hoa thường


def make_waitlist():
    """Có sẵn. Dữ liệu mẫu: list (mã, tên, hạng thẻ, điểm tích lũy, giờ check-in) theo thứ tự đăng ký chờ."""
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    """Chuẩn hóa hạng thẻ (không phân biệt hoa thường, bỏ khoảng trắng thừa); trả tên đúng trong TIERS."""
    normalized = " ".join(text.strip().split()).lower()
    if normalized not in _TIER_LOOKUP:
        raise ValueError("Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường")
    return _TIER_LOOKUP[normalized]


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    """Thêm hành khách vào cuối danh sách chờ; trả mã. Kiểm tra theo thứ tự: mã, trùng mã, tên, hạng, điểm, giờ."""
    # 1. Kiểm tra định dạng mã: VN + 4 chữ số
    clean_code = code.strip().upper()
    if len(clean_code) != 6 or not clean_code.startswith("VN") or not (clean_code[2:].isascii() and clean_code[2:].isdigit()):
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")

    # 2. Kiểm tra trùng mã trong danh sách chờ
    for row in waitlist:
        if row[0] == clean_code:
            raise ValueError(f"Hành khách đã trong danh sách chờ: {clean_code}")

    # 3. Kiểm tra tên hành khách
    clean_name = " ".join(name.strip().split())
    if not clean_name:
        raise ValueError("Tên hành khách không được để trống")

    # 4. Kiểm tra và chuẩn hóa hạng thẻ
    tier = check_tier(tier_text)

    # 5. Kiểm tra điểm tích lũy: số nguyên từ 0 đến 10.000.000
    try:
        points = int(points_text.strip())
    except ValueError:
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    if not (0 <= points <= 10000000):
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")

    # 6. Kiểm tra giờ check-in định dạng HH:MM (00:00 - 23:59)
    clean_time = time_text.strip()
    if (
        len(clean_time) != 5
        or clean_time[2] != ":"
        or not (clean_time[:2].isascii() and clean_time[:2].isdigit())
        or not (clean_time[3:].isascii() and clean_time[3:].isdigit())
    ):
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    hour = int(clean_time[:2])
    minute = int(clean_time[3:])
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Giờ check-in phải có dạng HH:MM")

    waitlist.append((clean_code, clean_name, tier, points, clean_time))
    return clean_code


def priority_list(waitlist):
    """List MỚI theo thứ tự ưu tiên: hạng thẻ cao trước, điểm cao trước, check-in sớm trước, mã nhỏ trước.

    Một lần sorted với khóa tuple; hạng thẻ so bằng TIER_RANK, không so chuỗi tên hạng; không sửa waitlist.
    """
    return sorted(waitlist, key=lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0]))


def upgrade(waitlist, seats_text):
    """Cấp k ghế hạng Thương gia cho k người đầu danh sách ưu tiên: xóa họ khỏi waitlist, trả list người được cấp."""
    if not waitlist:
        raise ValueError("Danh sách chờ đang trống")

    total = len(waitlist)
    try:
        seats = int(seats_text.strip())
    except ValueError:
        raise ValueError(f"Số ghế phải từ 1 đến {total}")
    if not (1 <= seats <= total):
        raise ValueError(f"Số ghế phải từ 1 đến {total}")

    upgraded = priority_list(waitlist)[:seats]
    upgraded_codes = {row[0] for row in upgraded}
    # Xóa người được cấp ghế, giữ nguyên thứ tự đăng ký của những người còn lại
    waitlist[:] = [row for row in waitlist if row[0] not in upgraded_codes]
    return upgraded
