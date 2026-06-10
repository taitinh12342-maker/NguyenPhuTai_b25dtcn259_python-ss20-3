import logging
logging.basicConfig(
    filename='tournament_app.log',
    level=logging.INFO,
    format='[%(asctime)s] - [%(levelname)s] - %(message)s'
)

def display_matches(match_list: list) -> None:
    """
    Hiển thị lịch thi đấu và kết quả hiện tại dưới dạng bảng rõ ràng.
    Ghi log khi người dùng xem danh sách.
    """
    logging.info("User viewed the match list.")
    
    if not match_list:
        print("\nHiện chưa có trận đấu nào trong hệ thống.")
        return

    print("\n--- LỊCH THI ĐẤU & KẾT QUẢ ---")
    print(f"{'Mã trận':<8} | {'Đội A':<15} | {'Đội B':<15} | {'Tỷ số':<7} | Trạng thái")
    print("-" * 65)
    
    for match in match_list:
        try:
            score = f"{match['score_a']}-{match['score_b']}"
            print(f"{match['match_id']:<8} | {match['team_a']:<15} | {match['team_b']:<15} | {score:<7} | {match['status']}")
        except KeyError as e:
            print(f"{match.get('match_id', 'N/A'):<8} | Lỗi dữ liệu: Thiếu trường dữ liệu {e}")


def add_match(match_list: list) -> None:
    """
    Thêm một trận đấu mới vào hệ thống.
    Kiểm tra tính hợp lệ của mã trận đấu và tên đội (không được để trống, không trùng lặp).
    """
    print("\n--- THÊM TRẬN ĐẤU MỚI ---")
    match_id = input("Nhập mã trận đấu: ").strip()
    
    if not match_id:
        print("Mã trận đấu không được để trống.")
        logging.warning("User tried to add a match with empty match ID.")
        return
    for match in match_list:
        if match.get("match_id") == match_id:
            print(f"Lỗi: Mã trận đấu {match_id} đã tồn tại.")
            logging.warning(f"Match ID {match_id} already exists.")
            return

    team_a = input("Nhập tên Đội A: ").strip()
    if not team_a:
        print("Tên đội không được để trống.")
        logging.warning("User tried to add a match with empty team name.")
        return

    team_b = input("Nhập tên Đội B: ").strip()
    if not team_b:
        print("Tên đội không được để trống.")
        logging.warning("User tried to add a match with empty team name.")
        return

    new_match = {
        "match_id": match_id,
        "team_a": team_a,
        "team_b": team_b,
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
    match_list.append(new_match)
    print(f"\nThành công: Đã thêm trận đấu {match_id}.")
    logging.info(f"Match {match_id} added successfully")


def determine_winner(match: dict) -> str:
    """
    Hàm phụ trợ xác định tên đội thắng cuộc, kết quả hòa hoặc chưa đá.
    Sử dụng try-except để phòng chống KeyError từ dữ liệu API lỗi.
    """
    if match.get("status") == "Pending":
        return "Not Started"
        
    try:
        score_a = match["score_a"]
        score_b = match["score_b"]
        
        if score_a > score_b:
            return match["team_a"]
        elif score_b > score_a:
            return match["team_b"]
        else:
            return "Draw"
    except KeyError as e:
        logging.error(f"Missing score key in match structure: {e}")
        return "Data Error"


def update_score(match_list: list) -> None:
    """
    Cập nhật tỷ số trận đấu và tự động quản lý trạng thái Completed/Pending.
    Bẫy lỗi dữ liệu nhập vào (ValueError, số âm) và bẫy logic ẩn 0-0.
    """
    print("\n--- CẬP NHẬT TỶ SỐ TRẬN ĐẤU ---")
    match_id = input("Nhập mã trận đấu cần cập nhật: ").strip()
    
    selected_match = None
    for match in match_list:
        if match.get("match_id") == match_id:
            selected_match = match
            break
            
    if not selected_match:
        print(f"Không tìm thấy trận đấu mang mã {match_id}.")
        logging.warning(f"User tried to update non-existing match {match_id}")
        return

    print(f"\nTrận đấu: {selected_match['team_a']} vs {selected_match['team_b']} ({selected_match['status']})")
    
    # Nhập điểm Đội A kèm bẫy lỗi loại dữ liệu và số âm
    while True:
        try:
            input_a = input("Nhập điểm Đội A: ").strip()
            score_a = int(input_a)
            if score_a < 0:
                print("Điểm số phải lớn hơn hoặc bằng 0.")
                logging.error(f"Negative score input detected: {score_a}")
                continue
            break
        except ValueError as e:
            print("Điểm số phải là số nguyên. Vui lòng nhập lại.")
            logging.error(f"Invalid score input. Error: {e}")

    # Nhập điểm Đội B
    while True:
        try:
            input_b = input("Nhập điểm Đội B: ").strip()
            score_b = int(input_b)
            if score_b < 0:
                print("Điểm số phải lớn hơn hoặc bằng 0.")
                logging.error(f"Negative score input detected: {score_b}")
                continue
            break
        except ValueError as e:
            print("Điểm số phải là số nguyên. Vui lòng nhập lại.")
            logging.error(f"Invalid score input. Error: {e}")

    # Xử lý bẫy logic ẩn (Tỷ số 0-0)
    status = "Completed"
    if score_a == 0 and score_b == 0:
        while True:
            confirm = input("Tỷ số đang là 0-0. Trọng tài có xác nhận trận đã hoàn thành không? (y/n): ").strip().lower()
            if confirm == 'y':
                status = "Completed"
                break
            elif confirm == 'n':
                status = "Pending"
                break
            else:
                print("Lựa chọn không hợp lệ. Vui lòng nhập 'y' hoặc 'n'.")

    selected_match["score_a"] = score_a
    selected_match["score_b"] = score_b
    selected_match["status"] = status
    
    print(f"\nThành công: Đã cập nhật tỷ số trận đấu {match_id}.")
    logging.info(f"Match {match_id} score updated successfully")


def generate_report(match_list: list) -> None:
    """
    Xuất báo cáo thống kê các trận đấu đã hoàn thành kèm đội chiến thắng.
    """
    print("\n--- BÁO CÁO THỐNG KÊ GIẢI ĐẤU ---")
    logging.info("User generated tournament report.")
    
    completed_matches = [m for m in match_list if m.get("status") == "Completed"]
    
    if not completed_matches:
        print("Chưa có trận đấu nào hoàn thành.")
        print("Tổng số trận đã hoàn thành: 0")
        return
        
    for match in completed_matches:
        winner = determine_winner(match)
        print(f"{match['match_id']}: {match['team_a']} {match['score_a']}-{match['score_b']} {match['team_b']} | Kết quả: {winner}")
        
    print(f"\nTổng số trận đã hoàn thành: {len(completed_matches)}")


def main():
    """Luồng chạy chính điều hướng menu chương trình."""
    matches = [
        {"match_id": "M01", "team_a": "T1", "team_b": "GenG", "score_a": 2, "score_b": 1, "status": "Completed"},
        {"match_id": "M02", "team_a": "JDG", "team_b": "BLG", "score_a": 0, "score_b": 0, "status": "Pending"}
    ]
    
    while True:
        print("\n===== HỆ THỐNG QUẢN LÝ GIẢI ĐẤU RIKKEI ESPORTS =====")
        print("1. Hiển thị lịch thi đấu & Kết quả")
        print("2. Thêm trận đấu mới")
        print("3. Cập nhật tỷ số trận đấu")
        print("4. Báo cáo thống kê")
        print("5. Thoát chương trình")
        print("==================================================")
        
        choice = input("Chọn chức năng (1-5): ").strip()
        
        if choice == "1":
            display_matches(matches)
        elif choice == "2":
            add_match(matches)
        elif choice == "3":
            update_score(matches)
        elif choice == "4":
            generate_report(matches)
        elif choice == "5":
            print("\nCảm ơn bạn đã sử dụng hệ thống! Đang đóng ứng dụng...")
            logging.info("System shutdown successfully.")
            break
        else:
            print("\nLựa chọn không hợp lệ! Vui lòng chọn từ 1 đến 5.")
            logging.warning("Invalid menu choice selected")

if __name__ == "__main__":
    main()