from datetime import datetime


# Hàm hiển thị thông tin hóa đơn
def hien_thi_hoa_don(hd):
    print("\n" + "=" * 70)
    print("                         HÓA ĐƠN BÁN HÀNG")
    print("=" * 70)

    print(
        f"HÓA ĐƠN BÁN HÀNG: {hd['ma_hd']} | "
        f"Thời gian lập: {hd['ngay_lap']}"
    )

    print(
        f"Khách hàng: {hd['khach_hang']['ho_ten']} "
        f"({hd['khach_hang']['ma_kh']}) - "
        f"SĐT: {hd['khach_hang']['sdt']}"
    )

    print("Thanh toán:", hd["phuong_thuc_tt"])
    print("-" * 70)

    # Hiển thị tiêu đề bảng sản phẩm
    print(
        f"{'Mã SP':<8} "
        f"{'Tên sản phẩm':<25} "
        f"{'SL':>5} "
        f"{'Đơn giá':>14} "
        f"{'Thành tiền':>15}"
    )

    # Hiển thị danh sách sản phẩm
    for sp in hd["ds_san_pham"]:
        print(
            f"{sp['ma_sp']:<8} "
            f"{sp['ten_sp']:<25} "
            f"{sp['so_luong']:>5} "
            f"{sp['don_gia']:>14,.2f} "
            f"{sp['thanh_tien']:>15,.2f}"
        )

    # Hiển thị tổng tiền thanh toán
    print(
        "-" * 70
        + f"\n{'TỔNG TIỀN THANH TOÁN:':<54} "
        + f"{hd['tong_tien']:>15,.2f} VNĐ"
    )

    print("=" * 70)


# Hàm lấy thời gian lập của hóa đơn
def lay_ngay_lap(hd):
    return datetime.strptime(
        hd["ngay_lap"], "%d/%m/%Y %H:%M:%S"
    )


# Hàm kiểm tra định dạng từ khóa
def kiem_tra_dinh_dang(k):

    # Kiểm tra mã hóa đơn
    if k.upper().startswith("HD"):
        phan_so = k[2:]
        if phan_so.isdigit() and phan_so != "":
            return True

    # Kiểm tra mã khách hàng
    elif k.upper().startswith("KH"):
        if k.upper() == "KH_LE":
            return True

        phan_so = k[2:]
        if phan_so.isdigit() and phan_so != "":
            return True

    # Kiểm tra số điện thoại
    elif len(k) == 10 and k.isdigit():
        return True

    return False


# Hàm tìm kiếm hóa đơn
def tim_kiem_hoa_don(ds_hoa_don):
    n = len(ds_hoa_don)

    # Nhập và kiểm tra từ khóa tìm kiếm
    while True:
        k = input(
            "\nNhập mã hóa đơn, mã khách hàng "
            "hoặc số điện thoại khách hàng: "
        ).strip()

        if kiem_tra_dinh_dang(k):
            break
        else:
            print(
                "Từ khóa không đúng định dạng! "
                "Vui lòng nhập lại."
            )

    # Khởi tạo các biến
    i = 0
    m = 0
    KQ = []

    # Duyệt danh sách hóa đơn
    while i < n:
        hd = ds_hoa_don[i]

        if (
            k.lower() == hd["ma_hd"].lower()
            or k.lower() == hd["khach_hang"]["ma_kh"].lower()
            or k == hd["khach_hang"]["sdt"]
        ):
            KQ.append(hd)
            m = m + 1

        i = i + 1

    # Kiểm tra kết quả tìm kiếm
    if m == 0:
        print("\nKhông tìm thấy hóa đơn phù hợp!")

    elif m == 1:
        hien_thi_hoa_don(KQ[0])

    else:
        # Sắp xếp hóa đơn theo thời gian lập giảm dần
        KQ.sort(key=lay_ngay_lap, reverse=True)

        # Hiển thị danh sách hóa đơn tìm thấy
        print("\n" + "=" * 75)
        print("                 DANH SÁCH HÓA ĐƠN TÌM THẤY")
        print("=" * 75)

        print(
            f"{'STT':<5} "
            f"{'Mã hóa đơn':<15} "
            f"{'Thời gian lập':<25} "
            f"{'Tổng tiền':>18}"
        )

        print("-" * 75)

        for i in range(m):
            hd = KQ[i]

            print(
                f"{i + 1:<5} "
                f"{hd['ma_hd']:<15} "
                f"{hd['ngay_lap']:<25} "
                f"{hd['tong_tien']:>18,.2f} VNĐ"
            )

        print("=" * 75)

        # Nhập STT hóa đơn cần xem chi tiết
        while True:
            try:
                stt = int(
                    input("\nNhập STT hóa đơn cần xem chi tiết: ")
                )

                if 1 <= stt <= m:
                    hien_thi_hoa_don(KQ[stt - 1])
                    break
                else:
                    print(
                        "STT không hợp lệ! "
                        "Vui lòng nhập lại."
                    )

            except ValueError:
                print("Vui lòng nhập STT bằng số nguyên!")
