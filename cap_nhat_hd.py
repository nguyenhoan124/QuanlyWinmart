import json
import os
import re

TEP_KHO_SP = "SP_KHO.json"
PHUONG_THUC_TT = {"1": "Tiền mặt", "2": "Thẻ ngân hàng", "3": "Ví điện tử"}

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
            f"{sp['ma_sp']:<8} {sp['ten_sp']:<25} {sp['so_luong']:>5} "
            f"{sp['don_gia']:>14,.2f} {sp['thanh_tien']:>15,.2f}"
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

def nhap(hd, truong, j=None):
    if j is not None:
        sp = hd["ds_san_pham"][j]
        return input(f"  {sp['ten_sp']} - số lượng (hiện tại: {sp['so_luong']}): ").strip()

    goi_y = {
        "phuong_thuc_tt": "Thanh toán (1. Tiền mặt, 2. Thẻ ngân hàng, 3. Ví điện tử)",
        "ho_ten": "Họ tên khách hàng",
        "sdt": "Số điện thoại",
    }
    cu = hd["phuong_thuc_tt"] if truong == "phuong_thuc_tt" else hd["khach_hang"][truong]
    return input(f"{goi_y[truong]} (hiện tại: {cu}): ").strip()

def hop_le(truong, gia_tri):
    if gia_tri == "":
        return True
    if truong == "sdt":
        return bool(re.fullmatch(r"0[0-9]{9}", gia_tri))
    if truong == "ho_ten":
        return gia_tri.strip() != ""
    if truong == "phuong_thuc_tt":
        return gia_tri in PHUONG_THUC_TT
    if truong == "so_luong":
        return bool(re.fullmatch(r"[0-9]+", gia_tri)) and int(gia_tri) > 0
    return False

def _ton_kho(ds_kho, ma_sp):
    sp_kho = ds_kho.get(ma_sp)
    ton = sp_kho.get("so_luong_ton") if isinstance(sp_kho, dict) else None
    if isinstance(ton, (int, float)) and not isinstance(ton, bool) and ton >= 0:
        return int(ton)
    return None

def _tinh_chenh_lech(ds_sp, ds_xoa, tam):
    cl = {}
    for j, sp in enumerate(ds_sp):
        sl_cu = int(sp["so_luong"])
        if j in ds_xoa:
            sl_moi = 0
        else:
            sl_tam = tam.get(("so_luong", j), "")
            sl_moi = int(sl_tam) if sl_tam != "" and hop_le("so_luong", sl_tam) else sl_cu
        cl[sp["ma_sp"]] = cl.get(sp["ma_sp"], 0) + (sl_moi - sl_cu)
    return cl

def _tim_sp_vuot_kho(ds_sp, ds_xoa, tam, ds_kho):
    chenh_lech = _tinh_chenh_lech(ds_sp, ds_xoa, tam)
    vuot = []
    for ma_sp, tang in chenh_lech.items():
        if tang <= 0:
            continue
        ton = _ton_kho(ds_kho, ma_sp)
        if ton is None:
            return None
        if tang > ton:
            vuot.extend(j for j, sp in enumerate(ds_sp) if sp["ma_sp"] == ma_sp and j not in ds_xoa)
    return vuot

def _luu_ton_kho(ds_kho, tep_kho=TEP_KHO_SP):
    tep_tam = tep_kho + ".tmp"
    with open(tep_tam, "w", encoding="utf-8") as f:
        json.dump(ds_kho, f, indent=4, ensure_ascii=False)
    os.replace(tep_tam, tep_kho)

def cap_nhat_hoa_don(ds_hoa_don, ds_kho):
    if not ds_hoa_don:
        print("Danh sách hóa đơn trống.")
        return ds_hoa_don, ds_kho

    if not isinstance(ds_kho, dict):
        print("Dữ liệu kho không hợp lệ.")
        return ds_hoa_don, ds_kho

    for hd in ds_hoa_don:
        print(f"{hd['ma_hd']} | {hd['ngay_lap']} | {hd['khach_hang']['ho_ten']}")

    while True:
        ma_hd = input("\nNhập mã hóa đơn cần cập nhật: ").strip()
        ma_hd_chuan = ma_hd.lower()
        idx = next(
            (i for i, h in enumerate(ds_hoa_don) if str(h.get("ma_hd", "")).strip().lower() == ma_hd_chuan),
            -1
        )
        if idx != -1:
            hd = ds_hoa_don[idx]
            break
        print("Mã hóa đơn không tồn tại. Vui lòng nhập lại mã hóa đơn.")

    hien_thi_hoa_don(hd)
    print("\nNhập thông tin mới (Enter để giữ nguyên)")

    tam = {(t, None): nhap(hd, t) for t in ("phuong_thuc_tt", "ho_ten", "sdt")}
    ds_sp = hd["ds_san_pham"]
    ds_xoa = []

    for sp in ds_sp:
        if _ton_kho(ds_kho, sp["ma_sp"]) is None:
            print(f"Không tìm thấy sản phẩm {sp['ma_sp']} trong kho.")
            return ds_hoa_don, ds_kho

    for j, sp in enumerate(ds_sp):
        if hoi_co_khong(f"Xóa sản phẩm '{sp['ten_sp']}'?"):
            ds_xoa.append(j)
        else:
            tam[("so_luong", j)] = nhap(hd, "so_luong", j)

    while True:
        ds_sai = [(t, j) for (t, j), v in tam.items() if not hop_le(t, v)]
        thieu_sp = len(ds_xoa) >= len(ds_sp)
        ds_vuot_kho = _tim_sp_vuot_kho(ds_sp, ds_xoa, tam, ds_kho)

        if ds_vuot_kho is None:
            print("Dữ liệu tồn kho không hợp lệ.")
            return ds_hoa_don, ds_kho

        if not ds_sai and not thieu_sp and not ds_vuot_kho:
            break

        print("\nThông tin không hợp lệ. Vui lòng nhập lại.")

        if thieu_sp:
            print("Hóa đơn phải còn ít nhất 1 sản phẩm.")
            for j in ds_xoa[:]:
                if hoi_co_khong(f"Giữ lại '{ds_sp[j]['ten_sp']}'?"):
                    ds_xoa.remove(j)
                    tam[("so_luong", j)] = nhap(hd, "so_luong", j)
                    break

        for j in ds_vuot_kho:
            print(
                f"Sản phẩm '{ds_sp[j]['ten_sp']}' vượt tồn kho. "
                f"Số lượng tồn hiện tại: {_ton_kho(ds_kho, ds_sp[j]['ma_sp'])}."
            )
            tam[("so_luong", j)] = nhap(hd, "so_luong", j)

        for t, j in [(t, j) for (t, j), v in tam.items() if not hop_le(t, v)]:
            tam[(t, j)] = nhap(hd, t, j)

    for ma_sp, tang in _tinh_chenh_lech(ds_sp, ds_xoa, tam).items():
        ds_kho[ma_sp]["so_luong_ton"] = int(ds_kho[ma_sp]["so_luong_ton"]) - tang
    _luu_ton_kho(ds_kho)

    for (t, j), v in tam.items():
        if v == "":
            continue
        if t == "phuong_thuc_tt":
            hd["phuong_thuc_tt"] = PHUONG_THUC_TT[v]
        elif j is None:
            hd["khach_hang"][t] = v
        elif j not in ds_xoa and t == "so_luong":
            ds_sp[j]["so_luong"] = int(v)

    hd["ds_san_pham"] = [sp for j, sp in enumerate(ds_sp) if j not in ds_xoa]
    for sp in hd["ds_san_pham"]:
        sp["thanh_tien"] = round(int(sp["so_luong"]) * float(sp["don_gia"]), 2)
    hd["tong_tien"] = round(sum(sp["thanh_tien"] for sp in hd["ds_san_pham"]), 2)

    ds_hoa_don[idx] = hd
    print("\nThông tin đã được cập nhật.")
    hien_thi_hoa_don(hd)
    return ds_hoa_don, ds_kho