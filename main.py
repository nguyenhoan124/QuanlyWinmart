import copy
import functools
import json
import math
import os
import re
from datetime import datetime

import tao_hd
import xoa_hd
import cap_nhat_hd
import tim_kiem_hd

FILE_DATA, FILE_KHO = tao_hd.TEP_HOA_DON, tao_hd.TEP_KHO_SP   # khớp tệp mà tao_hd.py ghi
FILE_LOI = "hoadon_loi.json"
PTTT = tuple(tao_hd.PHUONG_THUC_TT.values())

MENU = """
==================================================
   CHƯƠNG TRÌNH QUẢN LÝ BÁN HÀNG SIÊU THỊ VINMART
==================================================
1. Tạo hóa đơn mới
2. Xóa bỏ hóa đơn
3. Cập nhật thông tin hóa đơn
4. Tìm kiếm thông tin hóa đơn
0. Thoát chương trình
=================================================="""

# ---------------------------- RÀNG BUỘC DỮ LIỆU ----------------------------
def xau(x):
    return isinstance(x, str) and x.strip() != ""

def so_duong(x, nguyen=False):
    kieu = int if nguyen else (int, float)
    return isinstance(x, kieu) and not isinstance(x, bool) and math.isfinite(x) and x > 0

def ngay_ok(x):
    for dd in ("%d/%m/%Y %H:%M:%S", "%d/%m/%Y"):
        try:
            datetime.strptime(x, dd)
            return True
        except (ValueError, TypeError):
            pass
    return False

def loi_hoa_don(hd):
    if not isinstance(hd, dict):
        return ["hóa đơn không phải dict"]
    kh, ds = hd.get("khach_hang"), hd.get("ds_san_pham")
    kh = kh if isinstance(kh, dict) else {}
    sdt = kh.get("sdt")
    kiem = [
        (xau(hd.get("ma_hd")), "ma_hd rỗng"),
        (ngay_ok(hd.get("ngay_lap")), "ngay_lap sai định dạng"),
        (hd.get("phuong_thuc_tt") in PTTT, "phuong_thuc_tt không hợp lệ"),
        (xau(kh.get("ma_kh")), "ma_kh rỗng"),
        (xau(kh.get("ho_ten")), "ho_ten rỗng"),
        (isinstance(sdt, str) and re.fullmatch(r"0[0-9]{9}", sdt) is not None,
         "sdt phải gồm 10 chữ số, bắt đầu bằng 0"),
        (isinstance(ds, list) and len(ds) >= 1, "phải có ít nhất 1 sản phẩm"),
    ]
    loi = [m for ok, m in kiem if not ok]
    for sp in ds if isinstance(ds, list) else []:
        sp = sp if isinstance(sp, dict) else {}
        loi += [m for ok, m in [
            (xau(sp.get("ma_sp")), "ma_sp rỗng"),
            (xau(sp.get("ten_sp")), "ten_sp rỗng"),
            (so_duong(sp.get("so_luong"), True), "so_luong phải là số nguyên > 0"),
            (so_duong(sp.get("don_gia")), "don_gia phải > 0"),
        ] if not ok]
    return loi

def kiem_tra_danh_sach(ds):
    loi, da_co = [], set()
    for hd in ds:
        ls = loi_hoa_don(hd)
        ma = hd.get("ma_hd") if isinstance(hd, dict) else None
        if not ls and ma in da_co:
            ls = [f"ma_hd '{ma}' bị trùng"]
        if ls:
            loi += [(ma, l) for l in ls]
            continue
        da_co.add(ma)
        for sp in hd["ds_san_pham"]:
            sp["thanh_tien"] = round(float(sp["so_luong"] * sp["don_gia"]), 2)
        hd["tong_tien"] = round(sum(sp["thanh_tien"] for sp in hd["ds_san_pham"]), 2)
    return loi

def dong_bo_gia(hd, cu, kho):
    if not (isinstance(hd, dict) and isinstance(hd.get("ds_san_pham"), list)):
        return []
    gia_cu = {sp.get("ma_sp"): sp.get("don_gia")
              for sp in (cu or {}).get("ds_san_pham", []) if isinstance(sp, dict)}
    loi = []
    for sp in hd["ds_san_pham"]:
        ma = sp.get("ma_sp") if isinstance(sp, dict) else None
        if not isinstance(ma, str):
            continue  # loi_hoa_don sẽ báo
        if ma in gia_cu:
            sp["don_gia"] = gia_cu[ma]
        elif isinstance(kho.get(ma), dict) and so_duong(kho[ma].get("don_gia")):
            sp["don_gia"] = float(kho[ma]["don_gia"])
        else:
            loi.append(f"ma_sp '{ma}' không có trong {FILE_KHO}")
    return loi

# ------------------------------- ĐỌC / GHI TỆP -------------------------------
def ghi(duong_dan, du_lieu):
    try:
        with open(duong_dan + ".tmp", "w", encoding="utf-8") as f:
            json.dump(du_lieu, f, ensure_ascii=False, indent=4)
        os.replace(duong_dan + ".tmp", duong_dan)
        return True
    except (OSError, TypeError, ValueError) as e:
        print(f"[!] Không ghi được '{duong_dan}': {e}")
        return False

def doc_du_lieu():
    if not os.path.exists(FILE_DATA):
        return []
    try:
        with open(FILE_DATA, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError
    except ValueError: 
        os.replace(FILE_DATA, FILE_DATA + ".bak")
        print(f"[!] Tệp dữ liệu bị lỗi, đã sao lưu sang '{FILE_DATA}.bak'.")
        return []
    except OSError as e:
        print(f"[!] Không đọc được tệp dữ liệu: {e}")
        return []

    ds, loi, da_co = [], [], set()
    for hd in data:
        if loi_hoa_don(hd) or hd["ma_hd"] in da_co:
            loi.append(hd)
        else:
            da_co.add(hd["ma_hd"])
            ds.append(hd)
    if loi:
        ghi(FILE_LOI, loi)
        print(f"[!] {len(loi)} hóa đơn vi phạm ràng buộc, đã bỏ qua và lưu vào '{FILE_LOI}'.")
    kiem_tra_danh_sach(ds) 
    return ds

def doc_kho():
    try:
        return tao_hd.nap_kho_san_pham()
    except (KeyError, TypeError, ValueError) as e:
        print(f"[!] '{FILE_KHO}' sai cấu trúc: {e}")
        return {}

# --------------------------- GỌI CHỨC NĂNG AN TOÀN ---------------------------
def chay_chuc_nang(ham, ds, kho, ghi_du_lieu=True):
    ds_cu, kho_cu = copy.deepcopy(ds), copy.deepcopy(kho)

    def hoan_tac(ly_do):
        print(f"[!] {ly_do} Dữ liệu được khôi phục.")
        if kho != kho_cu:
            kho.clear()
            kho.update(kho_cu)
            ghi(FILE_KHO, kho)
        ds[:] = ds_cu
        ghi(FILE_DATA, ds) 

    try:
        ham(ds)
    except KeyboardInterrupt:
        return hoan_tac("Đã hủy thao tác.")
    except Exception as e:
        return hoan_tac(f"Lỗi ({type(e).__name__}: {e}).")
    if not ghi_du_lieu:
        return

    cu = {hd["ma_hd"]: hd for hd in ds_cu}
    loi = []
    for hd in ds:
        ma = hd.get("ma_hd") if isinstance(hd, dict) else None
        loi += [(ma, l) for l in dong_bo_gia(hd, cu.get(ma) if isinstance(ma, str) else None, kho)]
    loi += kiem_tra_danh_sach(ds)
    if loi:
        for ma, l in loi:
            print(f"    - Hóa đơn '{ma}': {l}")
        return hoan_tac("Dữ liệu vi phạm ràng buộc.")
    ghi(FILE_DATA, ds)

# ----------------------------------- MENU -----------------------------------
def main():
    ds, kho = doc_du_lieu(), doc_kho()
    chuc_nang = {  # phím: (hàm, có thay đổi dữ liệu không)
        "1": (functools.partial(tao_hd.tao_hoa_don, ds_kho=kho), True),
        "2": (xoa_hd.xoa_hoa_don, True),
        "3": (cap_nhat_hd.cap_nhat_hoa_don, True),
        "4": (tim_kiem_hd.tim_kiem_hoa_don, False),
    }
    try:
        while True:
            print(MENU)
            chon = input("Vui lòng chọn chức năng (0-4): ").strip()
            if chon == "0":
                break
            if chon not in chuc_nang:
                print("[!] Lựa chọn không hợp lệ. Vui lòng nhập lại!")
                continue
            ham, thay_doi = chuc_nang[chon]
            chay_chuc_nang(ham, ds, kho, thay_doi)
            input("\nNhấn Enter để quay lại menu chính...")
    except (KeyboardInterrupt, EOFError):
        print("\n[!] Chương trình bị ngắt.")
    if ghi(FILE_DATA, ds):
        print("Đã lưu dữ liệu. Thoát chương trình thành công!")

if __name__ == "__main__":
    main()