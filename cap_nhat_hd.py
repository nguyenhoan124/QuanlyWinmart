import re

PHUONG_THUC_TT = {
    "1": "Tiền mặt",
    "2": "Thẻ ngân hàng",
    "3": "Ví điện tử"
}


def hien_thi_hoa_don(hd):
    kh = hd["khach_hang"]

    print("=" * 70)
    print(f"HÓA ĐƠN BÁN HÀNG: {hd['ma_hd']} | Thời gian lập: {hd['ngay_lap']}")
    print(f"Khách hàng: {kh['ho_ten']} ({kh['ma_kh']}) - SĐT: {kh['sdt']}")
    print(f"Thanh toán: {hd['phuong_thuc_tt']}")
    print("-" * 70)

    print(f"{'Mã SP':<8} {'Tên sản phẩm':<25} {'SL':>5} {'Đơn giá':>14} {'Thành tiền':>15}")

    for sp in hd["ds_san_pham"]:
        print(
            f"{sp['ma_sp']:<8} "
            f"{sp['ten_sp']:<25} "
            f"{sp['so_luong']:>5} "
            f"{sp['don_gia']:>14,.2f} "
            f"{sp['thanh_tien']:>15,.2f}"
        )

    print("-" * 70)
    print(f"{'TỔNG TIỀN THANH TOÁN:':<54} {hd['tong_tien']:>15,.2f} VNĐ")
    print("=" * 70)



def hoi_co_khong(cau_hoi):
    while True:
        chon = input(cau_hoi + " (c/k): ").strip().lower()

        if chon in ("c", "k"):
            return chon == "c"

        print("Chỉ nhập c hoặc k.")


def nhap(hd, truong, j):
    if j is not None:
        ten = hd["ds_san_pham"][j]["ten_sp"]
        goi_y = {
            "so_luong": "số lượng",
            "don_gia": "đơn giá (chỉ gõ số, vd 35000)"
        }
        return input(f"  {ten} - {goi_y[truong]}: ").strip()

    goi_y = {
        "phuong_thuc_tt": "Thanh toán (1. Tiền mặt, 2. Thẻ ngân hàng, 3. Ví điện tử)",
        "ho_ten": "Họ tên khách hàng",
        "sdt": "Số điện thoại"
    }

    return input(goi_y[truong] + ": ").strip()


def hop_le(hd, truong, gia_tri):
    if gia_tri == "":  # Enter: giữ nguyên giá trị cũ
        return True

    if truong == "sdt":
        return re.fullmatch(r"0[0-9]{9}", gia_tri) is not None

    if truong == "ho_ten":
        return gia_tri.strip() != ""

    if truong == "phuong_thuc_tt":
        return gia_tri in PHUONG_THUC_TT

    mau = r"[0-9]+" if truong == "so_luong" else r"[0-9]+(\.[0-9]{1,2})?"

    return re.fullmatch(mau, gia_tri) is not None and float(gia_tri) > 0


def cap_nhat_hoa_don(ds_hoa_don):
    # Bước 2
    n = len(ds_hoa_don)

    if n == 0:
        print("Danh sách hóa đơn trống.")
        return ds_hoa_don  # Bước 14

    # Bước 3
    for hd in ds_hoa_don:
        print(f"{hd['ma_hd']} | {hd['ngay_lap']} | {hd['khach_hang']['ho_ten']}")

    while True:
        # Bước 4
        i = 0
        ma_hd = input("\nNhập mã hóa đơn cần cập nhật: ").strip()

        # Bước 5, 6
        while i < n and ds_hoa_don[i]["ma_hd"] != ma_hd:
            i += 1

        if i < n:
            hd = ds_hoa_don[i]
            break

        print("Mã hóa đơn không tồn tại. Vui lòng nhập lại mã hóa đơn.")

    # Bước 7
    hien_thi_hoa_don(hd)
    print("\nNhập thông tin mới (Enter để giữ nguyên)")

    tam = {
        (t, None): nhap(hd, t, None)
        for t in ("phuong_thuc_tt", "ho_ten", "sdt")
    }

    # Bước 8
    ds_sp = hd["ds_san_pham"]
    ds_xoa = []

    for j, sp in enumerate(ds_sp):
        if hoi_co_khong(f"Xóa sản phẩm '{sp['ten_sp']}'?"):
            ds_xoa.append(j)
        else:
            for t in ("so_luong", "don_gia"):
                tam[(t, j)] = nhap(hd, t, j)

    # Bước 9-10: kiểm tra, chỉ nhập lại phần sai
    while True:
        ds_sai = [
            (t, j)
            for (t, j), v in tam.items()
            if not hop_le(hd, t, v)
        ]

        if not ds_sai and len(ds_xoa) < len(ds_sp):
            break

        print("\nThông tin không hợp lệ. Vui lòng nhập lại.")

        for t, j in ds_sai:
            tam[(t, j)] = nhap(hd, t, j)

        if len(ds_xoa) == len(ds_sp):
            print("Hóa đơn phải còn ít nhất 1 sản phẩm.")

            for j in ds_xoa[:]:
                if hoi_co_khong(f"Giữ lại '{ds_sp[j]['ten_sp']}'?"):
                    ds_xoa.remove(j)

                    for t in ("so_luong", "don_gia"):
                        tam[(t, j)] = nhap(hd, t, j)

    # Bước 11: gán giá trị, xóa sản phẩm, tính lại tiền
    for (t, j), v in tam.items():
        if v == "":
            continue

        if t == "phuong_thuc_tt":
            hd[t] = PHUONG_THUC_TT[v]

        elif j is None:
            hd["khach_hang"][t] = v

        else:
            ds_sp[j][t] = int(v) if t == "so_luong" else float(v)

    hd["ds_san_pham"] = [
        sp for j, sp in enumerate(ds_sp) if j not in ds_xoa
    ]

    for sp in hd["ds_san_pham"]:
        sp["so_luong"] = int(sp["so_luong"])
        sp["don_gia"] = float(sp["don_gia"])
        sp["thanh_tien"] = sp["so_luong"] * sp["don_gia"]

    hd["tong_tien"] = sum(
        sp["thanh_tien"] for sp in hd["ds_san_pham"]
    )

    # Bước 12
    ds_hoa_don[i] = hd

    # Bước 13
    print("\nThông tin đã được cập nhật.")
    hien_thi_hoa_don(hd)

    return ds_hoa_don
