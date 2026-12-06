import json
import os
from datetime import datetime

TEP_HOA_DON = "hoadon.json"
TEP_KHO_SP = "SP_KHO.json"

PHUONG_THUC_TT = {
    "1": "Tiền mặt",
    "2": "Thẻ ngân hàng",
    "3": "Ví điện tử"
}


# Nạp dữ liệu sản phẩm từ tệp SP_KHO.json (hỗ trợ cả dạng dict {"SP01": {...}} và list [{...}])
def nap_kho_san_pham():
    if not os.path.exists(TEP_KHO_SP):
        print(f"-> Lỗi: Không tìm thấy tệp dữ liệu kho {TEP_KHO_SP}!")
        return {}
    try:
        with open(TEP_KHO_SP, "r", encoding="utf-8") as f:
            du_lieu = json.load(f)
            if isinstance(du_lieu, dict):
                return du_lieu
            if isinstance(du_lieu, list):
                kho_dict = {}
                for sp in du_lieu:
                    kho_dict[sp["ma_sp"]] = {
                        "ten_sp": sp["ten_sp"],
                        "so_luong_ton": sp["so_luong_ton"],
                        "don_gia": float(sp["don_gia"])
                    }
                return kho_dict
            return {}
    except (json.JSONDecodeError, OSError):
        print(f"-> Lỗi: Không thể đọc dữ liệu từ tệp {TEP_KHO_SP}!")
        return {}


# Tự động cấp mã hóa đơn mới (lấy số hiệu mã hóa đơn cuối cùng + 1)
def tao_ma_hd_tu_dong(ds_hoa_don):
    if len(ds_hoa_don) == 0:
        return "HD001"
    ma_hd_cuoi = ds_hoa_don[-1]["ma_hd"]
    so_cuoi = int(ma_hd_cuoi[2:])
    return f"HD{so_cuoi + 1:03d}"


# Xử lý thông tin khách hàng: lấy khách cũ theo SĐT hoặc cấp mã KH cuối cùng + 1
def xu_ly_khach_hang(ds_hoa_don):
    while True:
        sdt = input("Nhập số điện thoại khách hàng: ").strip()
        if sdt.isdigit() and len(sdt) == 10 and sdt.startswith("0"):
            break
        print("Vui lòng nhập lại SĐT!")

    for hd in ds_hoa_don:
        kh = hd["khach_hang"]
        if kh["sdt"] == sdt:
            print(f"-> Khách hàng thân thiết: {kh['ho_ten']} (Mã KH: {kh['ma_kh']})")
            return kh.copy()

    if len(ds_hoa_don) == 0:
        ma_kh_moi = "KH001"
    else:
        max_kh = 0
        for hd in ds_hoa_don:
            so_kh = int(hd["khach_hang"]["ma_kh"][2:])
            if so_kh > max_kh:
                max_kh = so_kh
        ma_kh_moi = f"KH{max_kh + 1:03d}"

    print(f"-> Khách hàng mới! Hệ thống tự động cấp mã: {ma_kh_moi}")
    while True:
        ho_ten = input("Nhập họ tên khách hàng: ").strip()
        if ho_ten != "":
            break
        print("-> Họ tên khách hàng không được để trống. Vui lòng nhập lại!")

    return {
        "ma_kh": ma_kh_moi,
        "ho_ten": ho_ten,
        "sdt": sdt
    }


# Hàm chính tạo hóa đơn (nhận đồng bộ ds_hoa_don và ds_kho từ main.py)
def tao_hoa_don(ds_hoa_don, ds_kho):
    print("\n" + "=" * 65)
    print("                    TẠO HÓA ĐƠN BÁN HÀNG MỚI")
    print("=" * 65)

    if len(ds_kho) == 0:
        print("-> Kho hàng đang trống hoặc chưa nạp được dữ liệu. Không thể tạo hóa đơn!")
        return

    # 1. Tự động cấp mã hóa đơn và lấy ngày giờ hiện tại
    ma_hd = tao_ma_hd_tu_dong(ds_hoa_don)
    ngay_lap = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    print(f"Mã hóa đơn (tự động) : {ma_hd}")
    print(f"Ngày giờ lập         : {ngay_lap}")

    # 2. Nhập SĐT (và họ tên nếu là khách hàng mới)
    khach_hang = xu_ly_khach_hang(ds_hoa_don)

    # 3. Nhập thẳng mã sản phẩm và đối chiếu kiểm tra với kho (không in toàn bộ danh mục kho)
    ds_sp_mua = []
    tong_tien = 0.0

    while True:
        # Bước nhập & kiểm tra mã sản phẩm
        while True:
            ma_sp = input("\nNhập mã sản phẩm: ").strip().upper()
            if any(item["ma_sp"] == ma_sp for item in ds_sp_mua):
                print("-> Mã sản phẩm này đã có trong giỏ hàng. Vui lòng nhập mã khác!")
                continue

            if ma_sp not in ds_kho:
                print("Sản phẩm không tồn tại")
                continue

            sp_chon = ds_kho[ma_sp]
            if sp_chon["so_luong_ton"] <= 0:
                print("-> Sản phẩm này hiện đã hết hàng trong kho. Vui lòng nhập mã khác!")
                continue

            print(f"-> Tìm thấy: {sp_chon['ten_sp']} | Đơn giá: {float(sp_chon['don_gia']):,.2f} VNĐ | Tồn kho: {sp_chon['so_luong_ton']}")
            break

        # Bước nhập & kiểm tra số lượng mua
        bo_qua_sp = False
        while True:
            sl_str = input("Nhập số lượng mua: ").strip()
            if not (sl_str.isdigit() and int(sl_str) > 0):
                print("Vui lòng nhập đúng số lượng!")
                continue

            so_luong = int(sl_str)
            if so_luong <= sp_chon["so_luong_ton"]:
                break
            else:
                print(f"-> Không đủ số lượng trong kho (chỉ còn {sp_chon['so_luong_ton']} sản phẩm).")
                while True:
                    mua_het = input("Bạn có muốn mua hết số lượng còn trong kho không? (C/K): ").strip().upper()
                    if mua_het in ("C", "K"):
                        break
                    print("-> Vui lòng chỉ nhập C hoặc K!")

                if mua_het == "C":
                    so_luong = sp_chon["so_luong_ton"]
                    print(f"-> Đã cập nhật số lượng mua = {so_luong}.")
                    break
                else:
                    bo_qua_sp = True
                    print(f"-> Đã bỏ qua sản phẩm {sp_chon['ten_sp']}.")
                    break

        # Tính thành tiền, cộng dồn tổng tiền, thêm vào giỏ và giảm tạm tồn kho
        if not bo_qua_sp:
            don_gia = float(sp_chon["don_gia"])
            thanh_tien = round(float(so_luong * don_gia), 2)
            tong_tien = round(float(tong_tien + thanh_tien), 2)
            sp_chon["so_luong_ton"] -= so_luong

            ds_sp_mua.append({
                "ma_sp": ma_sp,
                "ten_sp": sp_chon["ten_sp"],
                "so_luong": so_luong,
                "don_gia": don_gia,
                "thanh_tien": thanh_tien
            })

        # Hỏi nhập thêm sản phẩm khác (C/K)
        while True:
            tiep_tuc = input("Bạn có muốn nhập thêm sản phẩm khác không? (C/K): ").strip().upper()
            if tiep_tuc in ("C", "K"):
                break
            print("-> Vui lòng chỉ nhập C hoặc K!")

        if tiep_tuc == "K":
            break

    if len(ds_sp_mua) == 0:
        print("\n-> Giỏ hàng trống. Đã hủy tạo hóa đơn và quay về menu chính.")
        return

    # 4. Nhập phương thức thanh toán
    while True:
        print("\nPhương thức thanh toán: 1. Tiền mặt | 2. Thẻ ngân hàng | 3. Ví điện tử")
        chon_tt = input("Chọn phương thức thanh toán (1/2/3): ").strip()
        if chon_tt in PHUONG_THUC_TT:
            phuong_thuc_tt = PHUONG_THUC_TT[chon_tt]
            break
        print("-> Phương thức thanh toán không hợp lệ. Vui lòng chọn 1, 2 hoặc 3!")

    # 5. Lưu hóa đơn vào hoadon.json và cập nhật tồn kho vào SP_KHO.json
    hoa_don_moi = {
        "ma_hd": ma_hd,
        "ngay_lap": ngay_lap,
        "khach_hang": khach_hang,
        "ds_san_pham": ds_sp_mua,
        "tong_tien": tong_tien,
        "phuong_thuc_tt": phuong_thuc_tt
    }

    ds_hoa_don.append(hoa_don_moi)
    with open(TEP_HOA_DON, "w", encoding="utf-8") as f:
        json.dump(ds_hoa_don, f, ensure_ascii=False, indent=4)

    with open(TEP_KHO_SP, "w", encoding="utf-8") as f:
        json.dump(ds_kho, f, ensure_ascii=False, indent=4)

    # 6. In thông báo thành công và chi tiết hóa đơn
    print("\nTạo hóa đơn thành công!")
    print("=" * 72)
    print(f"HÓA ĐƠN BÁN HÀNG: {ma_hd} | Thời gian lập: {ngay_lap}")
    print(f"Khách hàng: {khach_hang['ho_ten']} ({khach_hang['ma_kh']}) - SĐT: {khach_hang['sdt']}")
    print(f"Thanh toán: {phuong_thuc_tt}")
    print("-" * 72)
    print(f"{'Mã SP':<8} {'Tên sản phẩm':<26} {'SL':>5} {'Đơn giá':>14} {'Thành tiền':>15}")
    for sp in ds_sp_mua:
        print(
            f"{sp['ma_sp']:<8} {sp['ten_sp']:<26} {sp['so_luong']:>5} "
            f"{sp['don_gia']:>14,.2f} {sp['thanh_tien']:>15,.2f}"
        )
    print("-" * 72)
    print(f"{'TỔNG TIỀN THANH TOÁN:':<55} {tong_tien:>15,.2f} VNĐ")
    print("=" * 72)


if __name__ == "__main__":
    if os.path.exists(TEP_HOA_DON):
        with open(TEP_HOA_DON, "r", encoding="utf-8") as f:
            ds_hd_test = json.load(f)
    else:
        ds_hd_test = []
    ds_kho_test = nap_kho_san_pham()
    tao_hoa_don(ds_hd_test, ds_kho_test)
