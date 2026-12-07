import json
import os
import re
from datetime import datetime

TEP_HOA_DON = "hoadon.json"
TEP_KHO_SP = "SP_KHO.json"
PHUONG_THUC_TT = {"1": "Tiền mặt", "2": "Thẻ ngân hàng", "3": "Ví điện tử"}

def nap_kho_san_pham():
    if not os.path.exists(TEP_KHO_SP):
        return {}
    with open(TEP_KHO_SP, "r", encoding="utf-8") as f:
        return json.load(f)

def _luu_json(duong_dan, du_lieu):
    with open(duong_dan, "w", encoding="utf-8") as f:
        json.dump(du_lieu, f, ensure_ascii=False, indent=4)

def _nhap_sdt():
    while True:
        sdt = input("Nhập số điện thoại khách hàng: ").strip()
        if re.fullmatch(r"0[0-9]{9}", sdt):
            return sdt
        print("-> SĐT không hợp lệ (phải gồm 10 số, bắt đầu bằng 0)!")

def _nhap_chuoi(loi_nhac):
    while True:
        s = input(loi_nhac).strip()
        if s != "":
            return s
        print("-> Không được để trống!")

def _nhap_so_duong(loi_nhac):
    while True:
        val = input(loi_nhac).strip()
        if val.isdigit() and int(val) > 0:
            return int(val)
        print("-> Vui lòng nhập số nguyên > 0!")

def _hoi_ck(loi_nhac):
    while True:
        chon = input(loi_nhac).strip().lower()
        if chon in ("c", "k"):
            return chon == "c"
        print("-> Vui lòng chỉ nhập 'C' hoặc 'K'!")

CC_MAC_DINH = {
    "nhap_sdt": _nhap_sdt,
    "nhap_chuoi": _nhap_chuoi,
    "nhap_so_duong": _nhap_so_duong,
    "hoi_ck": _hoi_ck,
    "luu_json": _luu_json,
}

def sinh_ma_tu_dong(ds_hoa_don, tien_to, khoa_lay_ma):
    if not ds_hoa_don:
        return f"{tien_to}001"
  
    so_max = max(int(khoa_lay_ma(hd)[2:]) for hd in ds_hoa_don)
    return f"{tien_to}{so_max + 1:03d}"

def tao_hoa_don(ds_hoa_don, ds_kho, cc=CC_MAC_DINH):
    print("\n" + "=" * 60 + "\n               TẠO HÓA ĐƠN BÁN HÀNG MỚI\n" + "=" * 60)

    if not ds_kho:
        print("-> Kho hàng đang trống hoặc chưa nạp được dữ liệu!")
        return

    ma_hd = sinh_ma_tu_dong(ds_hoa_don, "HD", lambda hd: hd["ma_hd"])
    ngay_lap = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    print(f"Mã hóa đơn: {ma_hd} | Thời gian lập: {ngay_lap}")

    sdt = cc["nhap_sdt"]()
    kh_cu = next((hd["khach_hang"] for hd in ds_hoa_don if hd["khach_hang"]["sdt"] == sdt), None)

    if kh_cu:
        khach_hang = kh_cu.copy()
        print(f"-> Khách hàng thân thiết: {khach_hang['ho_ten']} ({khach_hang['ma_kh']})")
    else:
        ma_kh = sinh_ma_tu_dong(ds_hoa_don, "KH", lambda hd: hd["khach_hang"]["ma_kh"])
        print(f"-> Khách hàng mới! Tự động cấp mã: {ma_kh}")
        ho_ten = cc["nhap_chuoi"]("Nhập họ tên khách hàng: ")
        khach_hang = {"ma_kh": ma_kh, "ho_ten": ho_ten, "sdt": sdt}

    ds_sp_mua, tong_tien = [], 0.0

    while True:
        
        while True:
            ma_sp = input("\nNhập mã sản phẩm: ").strip().upper()
            if any(sp["ma_sp"] == ma_sp for sp in ds_sp_mua):
                print("-> Sản phẩm đã có trong giỏ. Vui lòng nhập mã khác!")
            elif ma_sp not in ds_kho:
                print("Sản phẩm không tồn tại")
            elif ds_kho[ma_sp]["so_luong_ton"] <= 0:
                print("-> Sản phẩm đã hết hàng. Vui lòng nhập mã khác!")
            else:
                sp_chon = ds_kho[ma_sp]
                print(f"-> {sp_chon['ten_sp']} | Giá: {float(sp_chon['don_gia']):,.2f} | Tồn: {sp_chon['so_luong_ton']}")
                break

        so_luong = cc["nhap_so_duong"]("Nhập số lượng mua: ")
        bo_qua = False

        if so_luong > sp_chon["so_luong_ton"]:
            print(f"-> Không đủ hàng (chỉ còn {sp_chon['so_luong_ton']} sản phẩm).")
            if cc["hoi_ck"]("Bạn có muốn mua hết số lượng còn trong kho không? (C/K): "):
                so_luong = sp_chon["so_luong_ton"]
                print(f"-> Đã cập nhật số lượng mua = {so_luong}.")
            else:
                bo_qua = True
                print(f"-> Đã bỏ qua {sp_chon['ten_sp']}.")

        if not bo_qua:
            don_gia = float(sp_chon["don_gia"])
            thanh_tien = round(so_luong * don_gia, 2)
            tong_tien = round(tong_tien + thanh_tien, 2)
            sp_chon["so_luong_ton"] -= so_luong
            ds_sp_mua.append({
                "ma_sp": ma_sp, "ten_sp": sp_chon["ten_sp"],
                "so_luong": so_luong, "don_gia": don_gia, "thanh_tien": thanh_tien
            })

        if not cc["hoi_ck"]("Bạn có muốn nhập thêm sản phẩm khác không? (C/K): "):
            break

    if not ds_sp_mua:
        print("\n-> Giỏ hàng trống. Đã hủy tạo hóa đơn.")
        return

    while True:
        chon_tt = input("\nPhương thức thanh toán (1. Tiền mặt | 2. Thẻ | 3. Ví điện tử): ").strip()
        if chon_tt in PHUONG_THUC_TT:
            phuong_thuc_tt = PHUONG_THUC_TT[chon_tt]
            break
        print("-> Vui lòng chỉ chọn 1, 2 hoặc 3!")

    ds_hoa_don.append({
        "ma_hd": ma_hd, "ngay_lap": ngay_lap, "khach_hang": khach_hang,
        "ds_san_pham": ds_sp_mua, "tong_tien": tong_tien, "phuong_thuc_tt": phuong_thuc_tt
    })
    cc["luu_json"]("hoadon.json", ds_hoa_don)
    cc["luu_json"]("SP_KHO.json", ds_kho)

    print(f"\nTạo hóa đơn thành công! | {ma_hd} | {ngay_lap}")
    print(f"Khách hàng: {khach_hang['ho_ten']} ({khach_hang['ma_kh']}) - SĐT: {khach_hang['sdt']} | TT: {phuong_thuc_tt}")
    print("-" * 70)
    print(f"{'Mã SP':<8} {'Tên sản phẩm':<25} {'SL':>5} {'Đơn giá':>14} {'Thành tiền':>15}")
    for sp in ds_sp_mua:
        print(f"{sp['ma_sp']:<8} {sp['ten_sp']:<25} {sp['so_luong']:>5} {sp['don_gia']:>14,.2f} {sp['thanh_tien']:>15,.2f}")
    print("-" * 70 + f"\n{'TỔNG TIỀN THANH TOÁN:':<54} {tong_tien:>15,.2f} VNĐ")