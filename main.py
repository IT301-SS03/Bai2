from quet_the import (
    add_log,
    benchmark,
    busiest_hour,
    count_card,
    format_time,
    get_recent_logs,
    is_valid_card,
    make_logs,
)


def parse_positive_int(raw_text):
    """Chuyển chuỗi nhập vào thành số nguyên dương; trả về None nếu sai."""
    text = raw_text.strip()
    if not text.isdigit():
        return None
    val = int(text)
    return val if val > 0 else None


def main():
    logs = make_logs()

    while True:
        print("===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====")
        print("1. Xem các lượt quẹt gần nhất")
        print("2. Ghi lượt quẹt mới")
        print("3. Tra cứu")
        print("4. Đo hiệu năng")
        print("5. Thoát")
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            raw_k = input("Số lượt cần xem: ")
            k = parse_positive_int(raw_k)
            if k is None:
                print("Lỗi: Số lượt phải là số nguyên dương.")
                continue
            recent = get_recent_logs(logs, k)
            for idx, entry in enumerate(recent, start=1):
                print(f"{idx}. {format_time(entry[1])} | {entry[0]}")

        elif choice == "2":
            card_id = input("Mã thẻ: ")
            time_str = input("Giờ quẹt (HH:MM): ")
            ok, msg = add_log(logs, card_id, time_str)
            if not ok:
                print(msg)

        elif choice == "3":
            print("1. Số lượt của một thẻ  2. Giờ đông nhất")
            sub = input("Chọn tra cứu: ").strip()
            if sub == "1":
                card_id = input("Mã thẻ: ")
                if not is_valid_card(card_id):
                    print("Lỗi: Mã thẻ phải gồm VT và 4 chữ số.")
                    continue
                norm_card = card_id.strip().upper()
                cnt = count_card(logs, norm_card)
                print(f"Thẻ {norm_card} quẹt {cnt} lượt.")
            elif sub == "2":
                hour, cnt = busiest_hour(logs)
                print(f"Giờ đông nhất: {hour:02d}:00-{hour:02d}:59 với {cnt} lượt.")
            else:
                print("Lựa chọn không hợp lệ.")

        elif choice == "4":
            results = benchmark()
            print("n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)")
            prev_c = None
            prev_h = None
            for n, t_c, t_h in results:
                if prev_c is None:
                    print(f"{n} | {t_c:.2f} | {t_h:.2f}")
                else:
                    ratio_c = t_c / prev_c if prev_c > 0 else 0.0
                    ratio_h = t_h / prev_h if prev_h > 0 else 0.0
                    print(f"{n} | {t_c:.2f} (x{ratio_c:.1f}) | {t_h:.2f} (x{ratio_h:.1f})")
                prev_c, prev_h = t_c, t_h

        elif choice == "5":
            print("Đã lưu nhật ký. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
