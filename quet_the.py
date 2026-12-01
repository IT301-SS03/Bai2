import copy
import random
import timeit


# Dữ liệu mẫu 8 lượt quẹt từ 07:50 đến 13:30
SAMPLE_LOGS = [
    ["VT1024", 470],  # 07:50
    ["VT2048", 485],  # 08:05
    ["VT1024", 510],  # 08:30
    ["VT3001", 535],  # 08:55
    ["VT4096", 570],  # 09:30
    ["VT1024", 720],  # 12:00
    ["VT3001", 725],  # 12:05
    ["VT4096", 810],  # 13:30
]


def make_logs():
    """Trả về bản sao độc lập của 8 lượt quẹt mẫu."""
    return copy.deepcopy(SAMPLE_LOGS)


def make_big_logs(n):
    """Tạo nhật ký giả lập gồm n lượt quẹt xếp theo thời gian tăng dần."""
    rng = random.Random(42)
    cards = [f"VT{1000 + i}" for i in range(500)]
    logs = []
    for i in range(n):
        card = rng.choice(cards)
        minute = (i * 1440) // max(n, 1)
        logs.append([card, minute])
    return logs


def format_time(minutes):
    """Chuyển số phút từ 00:00 sang chuỗi HH:MM."""
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"


def parse_time(time_str):
    """
    Chuyển chuỗi HH:MM (00:00 - 23:59) sang số phút từ 00:00.
    Trả về None nếu sai định dạng hoặc ngoài khoảng hợp lệ.
    """
    if not isinstance(time_str, str):
        return None
    s = time_str.strip()
    if len(s) != 5 or s[2] != ":":
        return None
    hh_str, mm_str = s[:2], s[3:]
    if not (hh_str.isdigit() and mm_str.isdigit()):
        return None
    hh = int(hh_str)
    mm = int(mm_str)
    if not (0 <= hh <= 23 and 0 <= mm <= 59):
        return None
    return hh * 60 + mm


def is_valid_card(card_id):
    """Kiểm tra mã thẻ có đúng dạng VT + 4 chữ số hay không."""
    if not isinstance(card_id, str):
        return False
    s = card_id.strip().upper()
    return len(s) == 6 and s.startswith("VT") and s[2:].isdigit()


def get_recent_logs(logs, k):
    """
    Lấy k lượt quẹt mới nhất (xếp mới nhất trước).
    Nếu k > len(logs), trả về toàn bộ lượt hiện có.
    """
    if not logs or k <= 0:
        return []
    limit = min(k, len(logs))
    return [logs[len(logs) - 1 - i] for i in range(limit)]


def add_log(logs, card_id, time_str):
    """
    Ghi thêm một lượt quẹt mới vào cuối nhật ký.
    Trả về (True, "") nếu hợp lệ, hoặc (False, thông_báo_lỗi) nếu vi phạm bẫy.
    """
    if not is_valid_card(card_id):
        return False, "Lỗi: Mã thẻ phải gồm VT và 4 chữ số."

    minutes = parse_time(time_str)
    if minutes is None:
        return False, "Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59."

    if logs and minutes < logs[-1][1]:
        prev_time = format_time(logs[-1][1])
        return False, f"Lỗi: Giờ quẹt không được sớm hơn lượt trước ({prev_time})."

    logs.append([card_id.strip().upper(), minutes])
    return True, ""


def count_card(logs, card_id):
    """Đếm số lượt quẹt của một mã thẻ trong nhật ký."""
    target = card_id.strip().upper()
    total = 0
    for entry in logs:
        if entry[0] == target:
            total += 1
    return total


def busiest_hour(logs):
    """
    Tìm khung giờ đông nhất (0..23) và số lượt trong giờ đó.
    Bằng nhau lấy giờ sớm hơn. Bộ nhớ phụ O(1) cố định 24 phần tử.
    Trả về (best_hour, max_count).
    """
    hour_counts = [0] * 24
    for entry in logs:
        hour = entry[1] // 60
        if 0 <= hour < 24:
            hour_counts[hour] += 1

    best_h = 0
    max_cnt = hour_counts[0]
    for h in range(1, 24):
        if hour_counts[h] > max_cnt:
            max_cnt = hour_counts[h]
            best_h = h

    return best_h, max_cnt


def benchmark():
    """
    Đo thời gian một lần gọi (ms) của count_card và busiest_hour
    với n = 20.000, 40.000, 80.000.
    Trả về danh sách tuple: (n, time_count_ms, time_hour_ms).
    """
    sizes = [20000, 40000, 80000]
    results = []
    loops = 20  # Chạy lặp để lấy trung bình 1 lần gọi ổn định

    for n in sizes:
        sample = make_big_logs(n)
        t_count = timeit.timeit(lambda: count_card(sample, "VT1024"), number=loops) * 1000 / loops
        t_hour = timeit.timeit(lambda: busiest_hour(sample), number=loops) * 1000 / loops
        results.append((n, t_count, t_hour))

    return results
