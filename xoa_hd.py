def xoa_hoa_don(ds_hoa_don, ds_kho):
    n = len(ds_hoa_don)
    if n == 0:
        print("\nDanh sách hóa đơn trống!")
        return

    for hd in ds_hoa_don:
        print(f"{hd['ma_hd']} | {hd['ngay_lap']} | {hd['khach_hang']['ho_ten']}")

    while True:
        ma_can_xoa = input("\nNhập mã hóa đơn cần xóa: ").strip()
        if ma_can_xoa == "":
            print("Mã hóa đơn không được để trống! Vui lòng nhập lại.")
            continue

        i = 0
        tim_thay = False
        while i < n:
            if ds_hoa_don[i]["ma_hd"].lower() == ma_can_xoa.lower():
                tim_thay = True
                break
            i = i + 1

        if tim_thay:
            break
        else:
            print("Không tìm thấy hóa đơn phù hợp! Vui lòng nhập lại mã hóa đơn khác.")

    hd = ds_hoa_don[i]
    print(f"\nHÓA ĐƠN {hd['ma_hd']} - Ngày lập: {hd['ngay_lap']}")
    print(f"Thanh toán: {hd['phuong_thuc_tt']}")
    print(f"Khách hàng: {hd['khach_hang']['ma_kh']} - {hd['khach_hang']['ho_ten']} - {hd['khach_hang']['sdt']}")
    for sp in hd["ds_san_pham"]:
        print(
            f"  {sp['ma_sp']} | {sp['ten_sp']} | SL: {sp['so_luong']} | "
            f"Đơn giá: {sp['don_gia']:,.2f} | Thành tiền: {sp['thanh_tien']:,.2f}"
        )
    print(f"TỔNG TIỀN: {hd['tong_tien']:,.2f} VNĐ")

    while True:
        xac_nhan = input("\nBạn có chắc chắn muốn xóa hóa đơn này không? (c/k): ").strip().lower()
        if xac_nhan == "c":
            for sp in hd["ds_san_pham"]:
                ma_sp = sp["ma_sp"].strip().upper()
                if ma_sp in ds_kho:
                    ds_kho[ma_sp]["so_luong_ton"] += sp["so_luong"]

            ds_hoa_don.pop(i)
            print("\nXóa hóa đơn thành công và đã hoàn lại số lượng sản phẩm về kho!")
            break
        elif xac_nhan == "k":
            print("\nĐã hủy thao tác xóa!")
            break
        else:
            print("Vui lòng chỉ nhập 'c' hoặc 'k'!")