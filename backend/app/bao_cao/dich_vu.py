"""F1.7 Báo cáo (thiết kế backend 11; thiết kế CSDL 7.15, mục 9). Bảng của Người 1 chỉ đọc."""
from __future__ import annotations

from datetime import date, timedelta

from app.chung import dong_ho, nhat_ky
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import lam_tron, nguoi
from app.chung.loi import khong_hop_le, vi_pham, xung_dot
from app.hoa_don.hoa_don_tam import BAN_HOA_DON
from app.nhan_vien import dong_quan


# --------------------------------------------------------------------------- kỳ báo cáo (11.1)
def ky_bao_cao(conn, ky: str = "ngay", ngay: str | None = None, tu_ngay: str | None = None,
               den_ngay: str | None = None) -> tuple[dict, dict]:
    neo = date.fromisoformat(ngay or dong_ho.ngay_kd(conn))
    if ky == "ngay":
        tu = den = neo
        ss_tu = ss_den = neo - timedelta(days=7)
        nhan, nhan_ss = f"Ngày {neo:%d/%m/%Y}", f"{dong_ho.ten_thu(ss_tu.isoformat())} {ss_tu:%d/%m}"
    elif ky == "tuan":
        tu = neo - timedelta(days=neo.weekday())
        den = tu + timedelta(days=6)
        ss_tu, ss_den = tu - timedelta(days=7), den - timedelta(days=7)
        nhan, nhan_ss = f"Tuần {tu:%d/%m} – {den:%d/%m/%Y}", f"Tuần {ss_tu:%d/%m} – {ss_den:%d/%m}"
    elif ky == "thang":
        tu = neo.replace(day=1)
        den = (tu.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        ss_den = tu - timedelta(days=1)
        ss_tu = ss_den.replace(day=1)
        nhan, nhan_ss = f"Tháng {tu:%m/%Y}", f"Tháng {ss_tu:%m/%Y}"
    elif ky == "tuy-chon":
        if not tu_ngay or not den_ngay:
            raise khong_hop_le("Kỳ tùy chọn cần tuNgay và denNgay")
        tu, den = date.fromisoformat(tu_ngay), date.fromisoformat(den_ngay)
        if tu > den:
            raise khong_hop_le("Từ ngày phải trước đến ngày")
        dai = (den - tu).days + 1
        ss_den = tu - timedelta(days=1)
        ss_tu = ss_den - timedelta(days=dai - 1)
        nhan, nhan_ss = f"{tu:%d/%m/%Y} – {den:%d/%m/%Y}", f"{ss_tu:%d/%m} – {ss_den:%d/%m}"
    else:
        raise khong_hop_le("ky phải là ngay, tuan, thang hoặc tuy-chon")
    return ({"tuNgay": tu.isoformat(), "denNgay": den.isoformat(), "nhan": nhan},
            {"tuNgay": ss_tu.isoformat(), "denNgay": ss_den.isoformat(), "nhan": nhan_ss})


def _cac_ngay(k: dict) -> list[str]:
    d, kq = date.fromisoformat(k["tuNgay"]), []
    while d <= date.fromisoformat(k["denNgay"]):
        kq.append(d.isoformat())
        d += timedelta(days=1)
    return kq


def trang_thai_chot(conn, k: dict) -> dict:
    return {r["ngay_kd"]: f"Đã chốt {r['thoi_diem_chot'][11:16]}" for r in nhieu(
        conn, "SELECT ngay_kd, thoi_diem_chot FROM bao_cao_ngay WHERE trang_thai = 'Đã chốt' AND ngay_kd BETWEEN ? AND ?",
        (k["tuNgay"], k["denNgay"]))}


# --------------------------------------------------------------------------- 11.2 doanh thu
_COT_TONG = ("so_hoa_don", "luot_khach", "tam_tinh", "giam_gia", "phu_thu", "phi_decor", "hoan_tien", "coc_bi_giu",
             "doanh_thu_thuan")


def _tong_ngay(conn, ngay: str) -> dict:
    """Số chụp lúc chốt (QT-BC-04) nếu ngày đã chốt, ngược lại tính từ v_doanh_thu_ngay."""
    r = mot(conn, "SELECT * FROM v_bao_cao_ngay WHERE ngay_kd = ? AND trang_thai = 'Đã chốt'", (ngay,))
    if r is None:
        r = mot(conn, "SELECT * FROM v_doanh_thu_ngay WHERE ngay_kd = ?", (ngay,))
    return {c: (r[c] if r else 0) or 0 for c in _COT_TONG}


def _tong_ky(conn, k: dict) -> dict:
    kq = {c: 0 for c in _COT_TONG}
    for ngay in _cac_ngay(k):
        for c, v in _tong_ngay(conn, ngay).items():
            kq[c] += v
    return kq


def _hoa_don(conn, k: dict, khu_vuc_id: int | None) -> list[dict]:
    return nhieu(conn, "SELECT h.*, c.ma AS ca, b.khu_vuc_id FROM v_hoa_don h LEFT JOIN phan_ca p ON p.id = h.phan_ca_id"
                       f" LEFT JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id LEFT JOIN ban b ON b.id = {BAN_HOA_DON}"
                       " WHERE h.trang_thai = 'Đã thanh toán' AND h.ngay_kd BETWEEN ? AND ? AND (? IS NULL OR b.khu_vuc_id = ?)",
                 (k["tuNgay"], k["denNgay"], khu_vuc_id, khu_vuc_id))


def _thuan(h: dict) -> int:
    return (h["tam_tinh"] - h["tien_giam_uu_dai"] - h["tien_giam_ngoai_ct"] + h["phu_thu_phong_rieng"]
            + h["phu_thu_ngay_le"] + h["phi_decor"])


KHUNG_GIO = [(10, 12), (12, 14), (14, 16), (16, 18), (18, 20), (20, 22), (22, 24)]


def _khung(thoi_diem: str | None) -> str | None:
    if not thoi_diem:
        return None
    gio = int(thoi_diem[11:13])
    gio = gio + 24 if gio < 6 else gio
    for a, b in KHUNG_GIO:
        if a <= gio < b:
            return f"{a}–{b}"
    return "22–24" if gio >= 24 else None


def doanh_thu(conn, k: dict, ss: dict | None, khu_vuc_id: int | None) -> dict:
    hd = _hoa_don(conn, k, khu_vuc_id)
    if khu_vuc_id is None:
        tong = _tong_ky(conn, k)
    else:
        tong = {"so_hoa_don": len(hd), "luot_khach": sum(h["so_khach"] for h in hd if h["thu_tu_tach"] == 1),
                "tam_tinh": sum(h["tam_tinh"] for h in hd),
                "giam_gia": sum(h["tien_giam_uu_dai"] + h["tien_giam_ngoai_ct"] for h in hd),
                "phu_thu": sum(h["phu_thu_phong_rieng"] + h["phu_thu_ngay_le"] for h in hd),
                "phi_decor": sum(h["phi_decor"] for h in hd), "hoan_tien": 0, "coc_bi_giu": 0}
        tong["hoan_tien"] = gia_tri(conn, "SELECT coalesce(sum(p.so_tien_hoan), 0) FROM phieu_hoan_tien p"
                                          f" JOIN v_hoa_don h ON h.id = p.hoa_don_id JOIN ban b ON b.id = {BAN_HOA_DON}"
                                          " WHERE p.trang_thai = 'Đã duyệt' AND p.ngay_kd BETWEEN ? AND ? AND b.khu_vuc_id = ?",
                                    (k["tuNgay"], k["denNgay"], khu_vuc_id))
        tong["doanh_thu_thuan"] = (tong["tam_tinh"] - tong["giam_gia"] + tong["phu_thu"] + tong["phi_decor"]
                                   - tong["hoan_tien"])
    tong_ss = _tong_ky(conn, ss) if ss and khu_vuc_id is None else None
    theo_ca: dict[str, dict] = {}
    for h in hd:
        e = theo_ca.setdefault(h["ca"] or "?", {"ca": h["ca"], "soHoaDon": 0, "tamTinh": 0, "giamGia": 0, "phuThuPhongRieng": 0,
                                                "phuThuNgayLe": 0, "phiDecor": 0, "hoanTien": 0, "doanhThuThuan": 0})
        e["soHoaDon"] += 1
        e["tamTinh"] += h["tam_tinh"]
        e["giamGia"] -= h["tien_giam_uu_dai"] + h["tien_giam_ngoai_ct"]
        e["phuThuPhongRieng"] += h["phu_thu_phong_rieng"]
        e["phuThuNgayLe"] += h["phu_thu_ngay_le"]
        e["phiDecor"] += h["phi_decor"]
        e["doanhThuThuan"] += _thuan(h)
    for r in nhieu(conn, "SELECT c.ma AS ca, sum(p.so_tien_hoan) AS tien FROM phieu_hoan_tien p LEFT JOIN phan_ca pc"
                         " ON pc.id = p.phan_ca_id LEFT JOIN ca_lam_viec c ON c.id = pc.ca_lam_viec_id"
                         f" JOIN v_hoa_don h ON h.id = p.hoa_don_id LEFT JOIN ban b ON b.id = {BAN_HOA_DON}"
                         " WHERE p.trang_thai = 'Đã duyệt' AND p.ngay_kd BETWEEN ? AND ? AND (? IS NULL OR b.khu_vuc_id = ?)"
                         " GROUP BY c.ma", (k["tuNgay"], k["denNgay"], khu_vuc_id, khu_vuc_id)):
        if r["ca"] in theo_ca:
            theo_ca[r["ca"]]["hoanTien"] -= r["tien"]
            theo_ca[r["ca"]]["doanhThuThuan"] -= r["tien"]
    # theo phương thức: ngày đã chốt lấy số chụp, ngày khác tính từ khoản thanh toán trừ hoàn cùng phương thức
    pt: dict[int, dict] = {}
    for p in nhieu(conn, "SELECT id, ma, ten FROM phuong_thuc_tt ORDER BY id"):
        pt[p["id"]] = {"ma": p["ma"], "ten": p["ten"], "soTien": 0, "daTruHoan": 0}
    chot = trang_thai_chot(conn, k)
    for ngay in _cac_ngay(k):
        if ngay in chot and khu_vuc_id is None:
            for r in nhieu(conn, "SELECT * FROM bao_cao_ngay_pttt WHERE ngay_kd = ?", (ngay,)):
                pt[r["phuong_thuc_tt_id"]]["soTien"] += r["so_tien"]
            continue
        for r in nhieu(conn, "SELECT k.phuong_thuc_tt_id, sum(k.so_tien) AS tien FROM khoan_thanh_toan k"
                             f" JOIN v_hoa_don h ON h.id = k.hoa_don_id LEFT JOIN ban b ON b.id = {BAN_HOA_DON}"
                             " WHERE h.trang_thai = 'Đã thanh toán' AND h.ngay_kd = ? AND (? IS NULL OR b.khu_vuc_id = ?)"
                             " GROUP BY k.phuong_thuc_tt_id", (ngay, khu_vuc_id, khu_vuc_id)):
            pt[r["phuong_thuc_tt_id"]]["soTien"] += r["tien"]
        for r in nhieu(conn, "SELECT p.phuong_thuc_tt_id, sum(p.so_tien_hoan) AS tien FROM phieu_hoan_tien p"
                             f" JOIN v_hoa_don h ON h.id = p.hoa_don_id LEFT JOIN ban b ON b.id = {BAN_HOA_DON}"
                             " WHERE p.trang_thai = 'Đã duyệt' AND p.ngay_kd = ? AND (? IS NULL OR b.khu_vuc_id = ?)"
                             " GROUP BY p.phuong_thuc_tt_id", (ngay, khu_vuc_id, khu_vuc_id)):
            pt[r["phuong_thuc_tt_id"]]["soTien"] -= r["tien"]
            pt[r["phuong_thuc_tt_id"]]["daTruHoan"] += r["tien"]
    khung = {f"{a}–{b}": {"khung": f"{a}–{b}", "ky": 0, "kySoSanh": 0} for a, b in KHUNG_GIO}
    for h in hd:
        if _khung(h["thoi_diem_thanh_toan"]) in khung:
            khung[_khung(h["thoi_diem_thanh_toan"])]["ky"] += _thuan(h)
    if ss:
        for h in _hoa_don(conn, ss, khu_vuc_id):
            if _khung(h["thoi_diem_thanh_toan"]) in khung:
                khung[_khung(h["thoi_diem_thanh_toan"])]["kySoSanh"] += _thuan(h)
    giam_ct = sum(h["tien_giam_uu_dai"] for h in hd)
    giam_ngoai = sum(h["tien_giam_ngoai_ct"] for h in hd)
    dt = tong["doanh_thu_thuan"]
    return {
        "ky": k, "kySoSanh": ss, "trangThaiChot": chot,
        "tongQuan": {"doanhThuThuan": dt, "doanhThuThuanKySoSanh": tong_ss["doanh_thu_thuan"] if tong_ss else None,
                     "tangGiamPhanTram": round((dt - tong_ss["doanh_thu_thuan"]) * 100 / tong_ss["doanh_thu_thuan"], 1)
                     if tong_ss and tong_ss["doanh_thu_thuan"] else None,
                     "soHoaDon": tong["so_hoa_don"], "soHoaDonTheoCa": {c: e["soHoaDon"] for c, e in theo_ca.items()},
                     "luotKhach": tong["luot_khach"],
                     "binhQuanKhach": round(dt / tong["luot_khach"], -3) if tong["luot_khach"] else None,
                     "giamGia": tong["giam_gia"], "giamTheoChuongTrinh": giam_ct, "giamNgoaiChuongTrinh": giam_ngoai},
        "theoCa": sorted(theo_ca.values(), key=lambda e: e["ca"] or ""),
        "caNgay": {"tamTinh": tong["tam_tinh"], "giamGia": -tong["giam_gia"], "phuThu": tong["phu_thu"],
                   "phiDecor": tong["phi_decor"], "cocBiGiu": tong["coc_bi_giu"], "hoanTien": -tong["hoan_tien"],
                   "doanhThuThuan": dt},
        "theoPhuongThuc": [v for v in pt.values() if v["soTien"] or v["daTruHoan"]],
        "theoKhungGio": list(khung.values()),
        "ghiChu": "Phần theo ca, khu vực, khung giờ tính từ hóa đơn chi tiết; tổng của ngày đã chốt là số chụp lúc chốt"
                  if chot else None,
    }


# --------------------------------------------------------------------------- 11.3 món bán chạy
def mon_ban_chay(conn, k: dict, sap_xep: str, loai_nhom: str | None, nhom_mon_id: int | None) -> dict:
    dong = nhieu(conn, "SELECT m.id, m.ten, m.don_vi_ban, m.trang_thai, m.an_khoi_ban_chay, m.tao_luc, n.ten AS nhom, n.id AS nhom_id,"
                       " v.loai_nhom, sum(v.so_luong) AS so_luong, sum(v.doanh_thu) AS doanh_thu FROM v_mon_ban_chay v"
                       " JOIN mon m ON m.id = v.mon_id JOIN nhom_mon n ON n.id = m.nhom_mon_id"
                       " WHERE v.ngay_kd BETWEEN ? AND ? AND (? IS NULL OR v.loai_nhom = ?) AND (? IS NULL OR n.id = ?)"
                       " GROUP BY m.id", (k["tuNgay"], k["denNgay"], loai_nhom, loai_nhom, nhom_mon_id, nhom_mon_id))
    dong.sort(key=lambda r: -(r["doanh_thu"] if sap_xep == "doanh-thu" else r["so_luong"]))
    ds = {r["mon_id"]: r for r in nhieu(conn, "SELECT * FROM v_ban_chay_hien_hanh")}
    meta = mot(conn, "SELECT * FROM ds_ban_chay ORDER BY ngay_kd DESC LIMIT 1")
    kq = []
    for i, r in enumerate(dong, start=1):
        hoan = gia_tri(conn, "SELECT coalesce(sum(dh.so_tien), 0) FROM dong_hoan dh JOIN phieu_hoan_tien p ON p.id = dh.phieu_hoan_tien_id"
                             " JOIN dong_hoa_don d ON d.id = dh.dong_hoa_don_id JOIN dong_order o ON o.id = d.dong_order_id"
                             " WHERE o.mon_id = ? AND p.trang_thai = 'Đã duyệt' AND p.ngay_kd BETWEEN ? AND ?",
                       (r["id"], k["tuNgay"], k["denNgay"]))
        if r["an_khoi_ban_chay"]:
            bc = {"trangThai": "Chủ quán đã ẩn", "lyDoHienThi": None}
        elif r["id"] in ds:
            bc = {"trangThai": "Đang hiện · hết món" if r["trang_thai"] == "Tạm ngưng" else "Đang hiện",
                  "lyDoHienThi": ds[r["id"]]["ly_do_hien_thi"]}
        else:
            bc = {"trangThai": "Không vào danh sách", "lyDoHienThi": None,
                  "lyDo": "Chưa lập danh sách" if meta is None else "Ngoài danh sách đứng đầu kỳ"}
        kq.append({"hang": i, "monId": r["id"], "ten": r["ten"], "nhom": r["nhom"], "loaiNhom": r["loai_nhom"],
                   "soLuong": r["so_luong"], "donViBan": r["don_vi_ban"], "doanhThu": r["doanh_thu"],
                   "ghiChuDoanhThu": f"đã trừ hoàn {hoan:,}".replace(",", ".") if hoan else None, "banChay": bc})
    return {"ky": k, "duLieu": kq, "danhSachBanChay": {
        "ngayLap": meta["ngay_kd"], "kyTu": meta["ky_tu"], "kyDen": meta["ky_den"], "soNgayChot": meta["so_ngay_chot"],
        "soOrder": meta["so_order"]} if meta else None}


# --------------------------------------------------------------------------- 11.4 tồn kho tổng hợp
def tom_tat_ton(kq: list[dict]) -> dict:
    """Số tổng của danh sách nguyên liệu đang hiện (tính lại khi người xem lọc)."""
    cho = [r for r in kq if r["chenhLechChoDuyet"]]
    return {"giaTriTonCuoi": sum(r["giaTri"] for r in kq), "soNguyenLieu": len(kq),
            "duoiToiThieu": sum("Dưới tối thiểu" in r["canhBao"] for r in kq),
            "chenhLechChoDuyet": {"giaTri": sum(r["chenhLechChoDuyet"]["giaTri"] for r in cho),
                                  "moTa": ", ".join(f"{r['ten']} {r['chenhLechChoDuyet']['soLuong']:g} {r['dvtKho']}" for r in cho)}}
def ton_kho_tong_hop(conn, k: dict) -> dict:
    tu, den = k["tuNgay"], k["denNgay"]
    kq = []
    for nl in nhieu(conn, "SELECT * FROM nguyen_lieu WHERE dang_dung = 1 ORDER BY ma"):
        s = lambda dk, ts=(): gia_tri(conn, f"SELECT coalesce(sum(so_luong), 0) FROM giao_dich_kho WHERE nguyen_lieu_id = ? {dk}",
                                      (nl["id"], *ts)) or 0
        ton_dau = s("AND (ngay_kd < ? OR (loai = 'Tồn đầu kỳ' AND ngay_kd <= ?))", (tu, den))
        trong = lambda *loai: round(s(f"AND ngay_kd BETWEEN ? AND ? AND loai IN ({','.join('?' for _ in loai)})",
                                      (tu, den, *loai)), 3)
        nhap, ban, huy = trong("Nhập"), -trong("Xuất bán"), -trong("Xuất hủy", "Xuất hao hụt")
        dc, khac = trong("Điều chỉnh"), trong("Trả NCC", "Xuất decor", "Hoàn nhập")
        ton_cuoi = round(ton_dau + nhap - ban - huy + dc + khac, 3)
        gia_tri_cuoi = gia_tri(conn, "SELECT coalesce(sum(gia_tri), 0) FROM v_the_kho WHERE nguyen_lieu_id = ? AND ngay_kd <= ?",
                               (nl["id"], den))
        cho = mot(conn, "SELECT sum(d.chenh_lech) AS sl, sum(d.gia_tri_chenh_lech) AS gt FROM v_dong_kiem_ke d"
                        " JOIN bien_ban_kiem_ke b ON b.id = d.bien_ban_kiem_ke_id WHERE d.nguyen_lieu_id = ?"
                        " AND d.trang_thai = 'Chờ duyệt' AND b.ngay_kd BETWEEN ? AND ?", (nl["id"], tu, den))
        canh = []
        if nl["loai"] != "Tươi trong ngày" and nl["ton_toi_thieu"] is not None and ton_cuoi < nl["ton_toi_thieu"]:
            canh.append("Dưới tối thiểu")
        if gia_tri(conn, "SELECT 1 FROM lo_hang WHERE nguyen_lieu_id = ? AND trang_thai = 'Cận hạn' AND ton_lo > 0", (nl["id"],)):
            canh.append("Cận hạn")
        huy_tuoi = gia_tri(conn, "SELECT group_concat(p.so_phieu) FROM dong_xuat d JOIN phieu_xuat p ON p.id = d.phieu_xuat_id"
                                 " WHERE d.nguyen_lieu_id = ? AND p.loai = 'Hủy hàng tươi cuối ngày' AND p.trang_thai = 'Đã xác nhận'"
                                 " AND p.ngay_kd BETWEEN ? AND ?", (nl["id"], tu, den))
        kq.append({"nguyenLieuId": nl["id"], "ten": nl["ten"], "loai": nl["loai"], "dvtKho": nl["dvt_kho"],
                   "tonDau": round(ton_dau, 3), "nhap": nhap, "xuatBan": ban, "xuatHuy": huy, "dieuChinhDaDuyet": dc,
                   "khac": khac, "tonCuoi": ton_cuoi, "giaTri": gia_tri_cuoi,
                   "chenhLechChoDuyet": {"soLuong": lam_tron(cho["sl"]), "giaTri": cho["gt"]} if cho["sl"] is not None else None,
                   "canhBao": canh, "ghiChu": f"Hủy cuối ngày {huy:g} {nl['dvt_kho']} ({huy_tuoi})" if huy_tuoi else None})
    can = nhieu(conn, "SELECT nguyen_lieu, ma_lo, han_su_dung, ton_lo, trang_thai FROM v_lo_hang_con_han"
                      " WHERE trang_thai IN ('Cận hạn', 'Hết hạn') ORDER BY han_su_dung")
    return {"ky": k, "tomTat": {
        **tom_tat_ton(kq),
        "loCanHan": {"soLo": sum(1 for c in can if c["trang_thai"] == "Cận hạn"),
                     "moTa": ", ".join(f"{lam_tron(c['ton_lo']):g} {c['nguyen_lieu']}" for c in can if c["trang_thai"] == "Cận hạn")}},
        "duLieu": kq,
        "lo": [{"ten": c["nguyen_lieu"], "maLo": c["ma_lo"], "hanSuDung": c["han_su_dung"], "tonLo": lam_tron(c["ton_lo"]),
                "trangThai": c["trang_thai"]} for c in can]}


# --------------------------------------------------------------------------- 11.5 kiểm soát thất thoát
def _chung_tu_that_thoat(conn, k: dict) -> dict[str, list[dict]]:
    tu, den = k["tuNgay"], k["denNgay"]
    kq: dict[str, list[dict]] = {}

    def them_ds(ma, ds):
        kq[ma] = [{"thoiDiem": r["thoi_diem"], "chungTu": {"loai": r["loai_ct"], "so": r["so"], "id": r["id"]},
                   "chiTiet": r["chi_tiet"], "nguoiThucHien": nguoi(r["th_id"], r["th_ten"]),
                   "nguoiDuyet": nguoi(r["dy_id"], r["dy_ten"]), "giaTri": r["gia_tri"] or 0} for r in ds]

    them_ds("huy-mon", nhieu(conn, "SELECT h.id, h.thoi_diem_duyet AS thoi_diem, 'Hủy món' AS loai_ct, CAST(h.id AS TEXT) AS so,"
                                   " coalesce(b.ma, '') || ' · ' || m.ten || ' × ' || h.so_luong AS chi_tiet,"
                                   " h.nguoi_de_nghi_id AS th_id, a.ho_ten AS th_ten, h.nguoi_duyet_id AS dy_id, c.ho_ten AS dy_ten,"
                                   " h.gia_tri_hao_hut AS gia_tri FROM huy_mon h JOIN dong_order o ON o.id = h.dong_order_id"
                                   " JOIN mon m ON m.id = o.mon_id JOIN don_goi_mon g ON g.id = o.don_goi_mon_id"
                                   " LEFT JOIN ban b ON b.id = g.ban_id LEFT JOIN nhan_vien a ON a.id = h.nguoi_de_nghi_id"
                                   " LEFT JOIN nhan_vien c ON c.id = h.nguoi_duyet_id WHERE h.giai_doan = 'Sau chế biến'"
                                   " AND h.trang_thai = 'Đã duyệt' AND h.cach_xu_ly IS NOT 'Khách bỏ về'"
                                   " AND date(h.thoi_diem_de_nghi, '-6 hours') BETWEEN ? AND ?", (tu, den)))
    them_ds("khach-bo-ve", nhieu(conn, "SELECT p.id, p.thoi_diem_duyet AS thoi_diem, 'Khách bỏ về' AS loai_ct, g.so_order AS so,"
                                       " coalesce(b.ma, '') || ' · ' || p.ly_do AS chi_tiet, p.nguoi_bao_id AS th_id, a.ho_ten AS th_ten,"
                                       " p.nguoi_duyet_id AS dy_id, c.ho_ten AS dy_ten, p.so_tien AS gia_tri FROM phieu_khach_bo_ve p"
                                       " JOIN don_goi_mon g ON g.id = p.don_goi_mon_id LEFT JOIN ban b ON b.id = g.ban_id"
                                       " LEFT JOIN nhan_vien a ON a.id = p.nguoi_bao_id LEFT JOIN nhan_vien c ON c.id = p.nguoi_duyet_id"
                                       " WHERE p.trang_thai = 'Đã duyệt' AND g.ngay_kd BETWEEN ? AND ?", (tu, den)))
    them_ds("giam-gia-ngoai-ct", nhieu(conn, "SELECT d.id, d.thoi_diem_duyet AS thoi_diem, 'Đề nghị giảm giá' AS loai_ct,"
                                             " coalesce((SELECT group_concat(h.so_hoa_don, ', ') FROM hoa_don h"
                                             " WHERE h.don_goi_mon_id = g.id AND h.trang_thai = 'Đã thanh toán'"
                                             " AND h.tien_giam_ngoai_ct > 0), g.so_order) AS so, d.nhom_ly_do || ': ' || coalesce(d.ly_do_chi_tiet, '') AS chi_tiet,"
                                             " d.nguoi_de_nghi_id AS th_id, a.ho_ten AS th_ten, d.nguoi_duyet_id AS dy_id,"
                                             " c.ho_ten AS dy_ten, d.so_tien_giam AS gia_tri FROM de_nghi_giam_gia d"
                                             " JOIN don_goi_mon g ON g.id = d.don_goi_mon_id"
                                             " LEFT JOIN nhan_vien a ON a.id = d.nguoi_de_nghi_id LEFT JOIN nhan_vien c ON c.id = d.nguoi_duyet_id"
                                             " WHERE d.trang_thai = 'Đã duyệt' AND g.ngay_kd BETWEEN ? AND ?", (tu, den)))
    them_ds("hoan-tien", nhieu(conn, "SELECT p.id, p.thoi_diem_duyet AS thoi_diem, 'Phiếu hoàn tiền' AS loai_ct, p.so_phieu AS so,"
                                     " p.ly_do AS chi_tiet, p.nguoi_de_nghi_id AS th_id, a.ho_ten AS th_ten,"
                                     " p.nguoi_duyet_id AS dy_id, c.ho_ten AS dy_ten, p.so_tien_hoan AS gia_tri FROM phieu_hoan_tien p"
                                     " LEFT JOIN nhan_vien a ON a.id = p.nguoi_de_nghi_id LEFT JOIN nhan_vien c ON c.id = p.nguoi_duyet_id"
                                     " WHERE p.trang_thai = 'Đã duyệt' AND p.ngay_kd BETWEEN ? AND ?", (tu, den)))
    them_ds("chenh-kiem-ke", nhieu(conn, "SELECT d.id, d.thoi_diem_duyet AS thoi_diem, 'Biên bản kiểm kê' AS loai_ct,"
                                         " b.so_bien_ban AS so, nl.ten || ' ' || d.chenh_lech || ' ' || nl.dvt_kho || ': '"
                                         " || coalesce(d.ly_do, '') AS chi_tiet, d.nguoi_dem_id AS th_id, a.ho_ten AS th_ten,"
                                         " d.nguoi_duyet_id AS dy_id, c.ho_ten AS dy_ten, d.gia_tri_chenh_lech AS gia_tri"
                                         " FROM v_dong_kiem_ke d JOIN bien_ban_kiem_ke b ON b.id = d.bien_ban_kiem_ke_id"
                                         " JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id LEFT JOIN nhan_vien a ON a.id = d.nguoi_dem_id"
                                         " LEFT JOIN nhan_vien c ON c.id = d.nguoi_duyet_id WHERE d.trang_thai = 'Đã duyệt'"
                                         # QT-BC-04: duyệt sau khi ngày đã chốt thì tính vào ngày duyệt
                                         " AND round(d.chenh_lech, 3) <> 0 AND date(d.thoi_diem_duyet, '-6 hours') BETWEEN ? AND ?",
                                   (tu, den)))
    for ma, loai in (("huy-het-han", "Hủy hết hạn"), ("huy-hong", "Hủy hàng hỏng"), ("huy-hang-tuoi", "Hủy hàng tươi cuối ngày")):
        them_ds(ma, nhieu(conn, "SELECT p.id, p.thoi_diem_xac_nhan AS thoi_diem, p.loai AS loai_ct, p.so_phieu AS so,"
                                " coalesce(p.ly_do, '') AS chi_tiet, p.nguoi_lap_id AS th_id, a.ho_ten AS th_ten,"
                                " p.nguoi_xac_nhan_id AS dy_id, c.ho_ten AS dy_ten, p.tong_gia_tri AS gia_tri FROM phieu_xuat p"
                                " LEFT JOIN nhan_vien a ON a.id = p.nguoi_lap_id LEFT JOIN nhan_vien c ON c.id = p.nguoi_xac_nhan_id"
                                " WHERE p.loai = ? AND p.trang_thai = 'Đã xác nhận' AND p.ngay_kd BETWEEN ? AND ?", (loai, tu, den)))
    them_ds("chenh-chot-ca", nhieu(conn, "SELECT p.id, p.thoi_diem_nhan AS thoi_diem, 'Phiếu chốt ca' AS loai_ct, p.so_phieu AS so,"
                                         " coalesce(p.ly_do_chenh_lech, '') AS chi_tiet, pc.nhan_vien_id AS th_id, a.ho_ten AS th_ten,"
                                         " p.nguoi_nhan_id AS dy_id, c.ho_ten AS dy_ten, p.chenh_lech AS gia_tri FROM v_phieu_chot_ca p"
                                         " JOIN phan_ca pc ON pc.id = p.phan_ca_id LEFT JOIN nhan_vien a ON a.id = pc.nhan_vien_id"
                                         " LEFT JOIN nhan_vien c ON c.id = p.nguoi_nhan_id WHERE p.chenh_lech <> 0"
                                         " AND p.ngay_kd BETWEEN ? AND ?", (tu, den)))
    return kq


TEN_KHOAN = {"huy-mon": "Hủy món sau chế biến", "khach-bo-ve": "Khách bỏ về không trả tiền", "giam-gia-ngoai-ct": "Giảm giá ngoài chương trình",
             "hoan-tien": "Hoàn tiền", "chenh-kiem-ke": "Chênh lệch kiểm kê", "huy-het-han": "Hủy lô hết hạn",
             "huy-hong": "Hủy hàng hỏng", "huy-hang-tuoi": "Hủy hàng tươi cuối ngày", "chenh-chot-ca": "Chênh lệch chốt ca"}


def that_thoat(conn, k: dict, nguoi_duyet_id: int | None, nguoi_thuc_hien_id: int | None, khoan: str | None = None):
    ds = _chung_tu_that_thoat(conn, k)
    loc = lambda x: (nguoi_duyet_id is None or (x["nguoiDuyet"] or {}).get("id") == nguoi_duyet_id) and \
                    (nguoi_thuc_hien_id is None or (x["nguoiThucHien"] or {}).get("id") == nguoi_thuc_hien_id)
    ds = {ma: [x for x in v if loc(x)] for ma, v in ds.items()}
    if khoan is not None:
        if khoan not in ds:
            raise khong_hop_le("Khoản không có")
        return {"ky": k, "khoan": khoan, "ten": TEN_KHOAN[khoan], "duLieu": ds[khoan]}
    theo = lambda khoa: _gom([x for v in ds.values() for x in v], khoa)
    return {"ky": k, "khoan": [{"ma": ma, "ten": TEN_KHOAN[ma], "soLan": len(v), "giaTri": sum(x["giaTri"] for x in v)}
                               for ma, v in ds.items()],
            "theoNguoiDuyet": theo("nguoiDuyet"), "theoNguoiThucHien": theo("nguoiThucHien")}


def _gom(ds: list[dict], khoa: str) -> list[dict]:
    kq: dict = {}
    for x in ds:
        n = x[khoa]
        if not n:
            continue
        e = kq.setdefault(n["id"], {"nguoi": n, "soLan": 0, "giaTri": 0})
        e["soLan"] += 1
        e["giaTri"] += x["giaTri"]
    return sorted(kq.values(), key=lambda e: -e["soLan"])


# --------------------------------------------------------------------------- 11.6 thời gian ra món
KHUNG_RA_MON = [("16–18", "16:00", "18:00"), ("18–19", "18:00", "19:00"), ("19–19:30", "19:00", "19:30"),
                ("19:30–20:30", "19:30", "20:30"), ("20:30–22", "20:30", "22:00"), ("22–24", "22:00", "24:00")]


def _khung_ra_mon(t: str) -> str | None:
    hm = t[11:16]
    for ten, a, b in KHUNG_RA_MON:
        if a <= hm < b:
            return ten
    return None


def ra_mon(conn, k: dict, noi_che_bien: str | None, chi_mon_bi_chan: bool) -> dict:
    tu, den = k["tuNgay"], k["denNgay"]
    chan = []
    for r in nhieu(conn, "SELECT b.mon_id, m.ten, count(*) AS so, min(b.thoi_diem) AS tu,"
                         " sum(b.nguon = 'Phục vụ') AS pv, sum(b.nguon = 'QR') AS qr FROM nhat_ky_goi_bi_chan b"
                         " JOIN mon m ON m.id = b.mon_id WHERE b.ngay_kd BETWEEN ? AND ? GROUP BY b.mon_id ORDER BY so DESC",
                   (tu, den)):
        thieu = [x["ten"] for x in nhieu(conn, "SELECT nl.ten FROM dinh_muc d JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id"
                                               " WHERE d.mon_id = ? AND d.trang_thai = 'Đã duyệt' AND d.hieu_luc_den IS NULL"
                                               " AND EXISTS (SELECT 1 FROM nhat_ky_het_ton h WHERE h.nguyen_lieu_id = d.nguyen_lieu_id"
                                               " AND h.thoi_diem_het <= ?)", (r["mon_id"], r["tu"]))]
        # bị chặn từ lúc nguyên liệu hết, lần gọi bị chặn đầu tiên có thể muộn hơn
        het = gia_tri(conn, "SELECT max(h.thoi_diem_het) FROM nhat_ky_het_ton h JOIN dinh_muc d ON d.nguyen_lieu_id = h.nguyen_lieu_id"
                            " WHERE d.mon_id = ? AND d.trang_thai = 'Đã duyệt' AND d.hieu_luc_den IS NULL AND h.thoi_diem_het <= ?"
                            " AND h.thoi_diem_het >= ?", (r["mon_id"], r["tu"], f"{dong_ho.ngay_kd_cua(r['tu'])} 06:00:00"))
        chan.append({"monId": r["mon_id"], "ten": r["ten"], "soLan": r["so"], "tuLuc": (het or r["tu"])[11:16],
                     "lanDauBiChan": r["tu"][11:16], "nguyenLieuThieu": thieu, "nguon": {"Phục vụ": r["pv"], "QR": r["qr"]}})
    if chi_mon_bi_chan:
        return {"ky": k, "theoTram": None, "caQuan": None, "treTheoKhungGio": None, "theoMon": None, "monBiChan": chan}
    dong = nhieu(conn, "SELECT * FROM v_thoi_gian_ra_mon WHERE ngay_kd BETWEEN ? AND ? AND (? IS NULL OR noi_che_bien = ?)",
                 (tu, den, noi_che_bien, noi_che_bien))
    theo_tram: dict[str, list] = {}
    for d in dong:
        theo_tram.setdefault(d["noi_che_bien"], []).append(d)

    def tong(ds):
        tre = [d for d in ds if d["tre_han"]]
        phut = round(sum(dong_ho.so_giay(d["han_ra_mon"], d["thoi_diem_xong"]) for d in tre) / 60 / len(tre), 1) if tre else None
        return {"phutTreTrungBinh": phut, "soMon": len(ds), "trungBinhGiay": round(sum(d["so_phut"] for d in ds) * 60 / len(ds)) if ds else None,
                "treHan": len(tre), "tyLeTre": round(len(tre) * 100 / len(ds), 1) if ds else None}

    tram = []
    for ten, ds in theo_tram.items():
        tre_mon: dict = {}
        for d in ds:
            if d["tre_han"]:
                kh = (d["ten"], _khung_ra_mon(d["bat_dau_tinh"]))
                tre_mon[kh] = tre_mon.get(kh, 0) + 1
        nhieu_nhat = max(tre_mon.items(), key=lambda x: x[1]) if tre_mon else None
        tram.append({"noiCheBien": ten, **tong(ds),
                     "treNhieuNhat": {"mon": nhieu_nhat[0][0], "khung": nhieu_nhat[0][1], "soLan": nhieu_nhat[1]}
                     if nhieu_nhat else None})
    khung = []
    for ten, ds in theo_tram.items():
        for k_ten, _, _ in KHUNG_RA_MON:
            trong = [d for d in ds if _khung_ra_mon(d["bat_dau_tinh"]) == k_ten]
            khung.append({"noiCheBien": ten, "khung": k_ten, "soDong": len(trong), "soTre": sum(1 for d in trong if d["tre_han"])})
    theo_mon: dict = {}
    for d in dong:
        theo_mon.setdefault((d["ma"], d["ten"], d["noi_che_bien"]), []).append(d)
    return {"ky": k, "theoTram": tram, "caQuan": tong(dong), "treTheoKhungGio": khung,
            "theoMon": [{"ma": ma, "ten": ten, "noiCheBien": t, **tong(ds)} for (ma, ten, t), ds in theo_mon.items()],
            "monBiChan": chan}


# --------------------------------------------------------------------------- 11.7 chốt báo cáo ngày
def _so_lieu(conn, ngay: str) -> dict:
    dt = mot(conn, "SELECT * FROM v_doanh_thu_ngay WHERE ngay_kd = ?", (ngay,)) or {}
    g = lambda sql: gia_tri(conn, sql, (ngay,)) or 0
    return {
        "so_hoa_don": dt.get("so_hoa_don", 0), "luot_khach": dt.get("luot_khach", 0), "tam_tinh": dt.get("tam_tinh", 0),
        "giam_gia": dt.get("giam_gia", 0), "phu_thu": dt.get("phu_thu", 0), "phi_decor": dt.get("phi_decor", 0),
        "hoan_tien": dt.get("hoan_tien", 0), "coc_bi_giu": dt.get("coc_bi_giu", 0),
        "gia_tri_huy_mon": g("SELECT sum(gia_tri_hao_hut) FROM huy_mon WHERE giai_doan = 'Sau chế biến' AND trang_thai = 'Đã duyệt'"
                             " AND cach_xu_ly IS NOT 'Khách bỏ về' AND date(thoi_diem_de_nghi, '-6 hours') = ?"),
        "gia_tri_huy_kho": g("SELECT sum(tong_gia_tri) FROM phieu_xuat WHERE trang_thai = 'Đã xác nhận' AND ngay_kd = ?"
                             " AND loai IN ('Hủy hàng hỏng', 'Hủy hết hạn', 'Hủy hàng tươi cuối ngày')"),
        "gia_tri_chenh_kiem_ke": g("SELECT sum(d.gia_tri_chenh_lech) FROM dong_kiem_ke d JOIN bien_ban_kiem_ke b"
                                   " ON b.id = d.bien_ban_kiem_ke_id WHERE d.trang_thai = 'Đã duyệt'"
                                   " AND date(d.thoi_diem_duyet, '-6 hours') = ?"),
        "chenh_lech_chot_ca": g("SELECT sum(chenh_lech) FROM v_phieu_chot_ca WHERE ngay_kd = ?"),
    }


def _pttt(conn, ngay: str) -> dict[int, int]:
    kq: dict[int, int] = {}
    for r in nhieu(conn, "SELECT k.phuong_thuc_tt_id AS pt, sum(k.so_tien) AS tien FROM khoan_thanh_toan k"
                         " JOIN hoa_don h ON h.id = k.hoa_don_id WHERE h.trang_thai = 'Đã thanh toán' AND h.ngay_kd = ?"
                         " GROUP BY k.phuong_thuc_tt_id", (ngay,)):
        kq[r["pt"]] = kq.get(r["pt"], 0) + r["tien"]
    for r in nhieu(conn, "SELECT phuong_thuc_tt_id AS pt, sum(so_tien_hoan) AS tien FROM phieu_hoan_tien"
                         " WHERE trang_thai = 'Đã duyệt' AND ngay_kd = ? GROUP BY phuong_thuc_tt_id", (ngay,)):
        kq[r["pt"]] = kq.get(r["pt"], 0) - r["tien"]
    return kq


def viec_con_mo(conn, ngay: str) -> list[dict]:
    can_chot = nhieu(conn, "SELECT p.id, nv.ho_ten, c.ma AS ca FROM phan_ca p JOIN vi_tri v ON v.id = p.vi_tri_id"
                           " JOIN nhan_vien nv ON nv.id = p.nhan_vien_id JOIN ca_lam_viec c ON c.id = p.ca_lam_viec_id"
                           " WHERE p.ngay = ? AND p.trang_thai = 'Hiệu lực' AND v.ma = 'THU_NGAN'"
                           " AND p.vai_thu_ngan IN ('Thanh toán', 'Cả hai')", (ngay,))
    chua_chot = [c for c in can_chot if gia_tri(conn, "SELECT trang_thai FROM phieu_chot_ca WHERE phan_ca_id = ?",
                                                (c["id"],)) != "Đã nhận"]
    hd_mo = gia_tri(conn, "SELECT count(*) FROM hoa_don WHERE ngay_kd = ? AND trang_thai = 'Tạm'", (ngay,))
    order_mo = gia_tri(conn, "SELECT count(*) FROM don_goi_mon WHERE ngay_kd = ? AND trang_thai = 'Đang mở'", (ngay,))
    huy_tuoi = gia_tri(conn, "SELECT so_phieu || ' · ' || trang_thai FROM phieu_xuat WHERE ngay_kd = ?"
                             " AND loai = 'Hủy hàng tươi cuối ngày' AND trang_thai <> 'Đã hủy'", (ngay,))
    kk = gia_tri(conn, "SELECT count(*) FROM dong_kiem_ke d JOIN bien_ban_kiem_ke b ON b.id = d.bien_ban_kiem_ke_id"
                       " WHERE b.ngay_kd = ? AND d.trang_thai IN ('Chờ duyệt', 'Đếm lại')", (ngay,))
    px = gia_tri(conn, "SELECT count(*) FROM phieu_xuat WHERE ngay_kd = ? AND trang_thai = 'Chờ xác nhận'", (ngay,))
    cho_chi = gia_tri(conn, "SELECT count(*) FROM phieu_hoan_tien WHERE ngay_kd = ? AND trang_thai = 'Đã duyệt' AND thoi_diem_chi IS NULL", (ngay,))
    return [
        {"ma": "chot-ca", "moTa": "Các ca đã chốt tiền và được nhận bàn giao" if not chua_chot else
         "Chưa chốt ca hoặc chưa nhận bàn giao: " + ", ".join(f"{c['ho_ten']} ca {c['ca']}" for c in chua_chot),
         "xong": not chua_chot, "chanChot": True},
        {"ma": "hoa-don-mo", "moTa": "Không còn hóa đơn mở" if not hd_mo else f"Còn {hd_mo} hóa đơn tạm",
         "xong": not hd_mo, "chanChot": True},
        {"ma": "order-mo", "moTa": "Không còn order đang mở" if not order_mo else f"Còn {order_mo} order đang mở",
         "xong": not order_mo, "chanChot": True},
        {"ma": "hoan-tien", "moTa": f"Còn {cho_chi} phiếu hoàn tiền đã duyệt, chưa chi cho khách" if cho_chi else
         "Phiếu hoàn tiền đã duyệt đều đã chi", "xong": not cho_chi, "chanChot": False},
        {"ma": "huy-hang-tuoi", "moTa": f"Phiếu hủy hàng tươi cuối ngày: {huy_tuoi}" if huy_tuoi else
         "Chưa lập phiếu hủy hàng tươi cuối ngày", "xong": bool(huy_tuoi) and huy_tuoi.endswith("Đã xác nhận"), "chanChot": False},
        {"ma": "kiem-ke", "moTa": f"Còn {kk} dòng kiểm kê chờ duyệt hoặc đếm lại" if kk else "Kiểm kê không còn dòng chờ",
         "xong": not kk, "chanChot": False},
        {"ma": "phieu-xuat", "moTa": f"Còn {px} phiếu xuất chờ xác nhận" if px else "Không còn phiếu xuất chờ xác nhận",
         "xong": not px, "chanChot": False},
    ]


def bao_cao_ngay(conn, ngay: str) -> dict:
    r = mot(conn, "SELECT b.*, v.doanh_thu_thuan, nv.ho_ten FROM bao_cao_ngay b JOIN v_bao_cao_ngay v ON v.ngay_kd = b.ngay_kd"
                  " LEFT JOIN nhan_vien nv ON nv.id = b.nguoi_chot_id WHERE b.ngay_kd = ?", (ngay,))
    da_chot = r is not None and r["trang_thai"] == "Đã chốt"
    if da_chot:
        so = {c: r[c] for c in ("so_hoa_don", "luot_khach", "tam_tinh", "giam_gia", "phu_thu", "phi_decor", "hoan_tien",
                                "coc_bi_giu", "gia_tri_huy_mon", "gia_tri_huy_kho", "gia_tri_chenh_kiem_ke", "chenh_lech_chot_ca")}
        so["doanh_thu_thuan"] = r["doanh_thu_thuan"]
        pt = {p["phuong_thuc_tt_id"]: p["so_tien"] for p in nhieu(conn, "SELECT * FROM bao_cao_ngay_pttt WHERE ngay_kd = ?", (ngay,))}
    else:
        so = _so_lieu(conn, ngay)
        so["doanh_thu_thuan"] = (so["tam_tinh"] - so["giam_gia"] + so["phu_thu"] + so["phi_decor"] - so["hoan_tien"]
                                 + so["coc_bi_giu"])
        pt = _pttt(conn, ngay)
    bo_ve = gia_tri(conn, "SELECT coalesce(sum(p.so_tien), 0) FROM phieu_khach_bo_ve p JOIN don_goi_mon g ON g.id = p.don_goi_mon_id"
                          " WHERE p.trang_thai = 'Đã duyệt' AND g.ngay_kd = ?", (ngay,))
    ten_pt = {p["id"]: (p["ma"], p["ten"]) for p in nhieu(conn, "SELECT * FROM phuong_thuc_tt")}
    k = {"tuNgay": ngay, "denNgay": ngay, "nhan": ngay}
    theo_ca = {e["ca"]: e["doanhThuThuan"] for e in doanh_thu(conn, k, None, None)["theoCa"]}
    soLieu = {"doanhThuThuan": so["doanh_thu_thuan"], "soHoaDon": so["so_hoa_don"], "luotKhach": so["luot_khach"],
              "tamTinh": so["tam_tinh"], "giamGia": so["giam_gia"], "phuThu": so["phu_thu"], "phiDecor": so["phi_decor"],
              "hoanTien": so["hoan_tien"], "cocBiGiu": so["coc_bi_giu"], "giaTriHuyMon": so["gia_tri_huy_mon"],
              "giaTriHuyKho": so["gia_tri_huy_kho"], "giaTriChenhKiemKe": so["gia_tri_chenh_kiem_ke"],
              "chenhLechChotCa": so["chenh_lech_chot_ca"],
              "theoPhuongThuc": [{"ma": ten_pt[k][0], "ten": ten_pt[k][1], "soTien": v} for k, v in sorted(pt.items())],
              "theoCa": theo_ca}
    bc = mon_ban_chay(conn, k, "so-luong", None, None)["duLieu"][:2]
    rm = ra_mon(conn, k, None, False)
    tk = ton_kho_tong_hop(conn, k)["tomTat"]
    tom_tat = {
        "monBanChay": " · ".join(f"{m['ten']} {m['soLuong']} {m['donViBan']}" for m in bc) or None,
        "tonKho": "; ".join(filter(None, [tk["loCanHan"]["moTa"] and f"Cận hạn: {tk['loCanHan']['moTa']}",
                                          tk["chenhLechChoDuyet"]["moTa"] and f"Chờ duyệt: {tk['chenhLechChoDuyet']['moTa']}"])) or None,
        "raMon": " · ".join(f"{t['noiCheBien']} {t['treHan']} trễ" for t in rm["theoTram"]) or None,
        "thatThoat": f"Hủy món {so['gia_tri_huy_mon']:,} · hoàn {so['hoan_tien']:,}".replace(",", ".")
                     + (f" · khách bỏ về {bo_ve:,}".replace(",", ".") if bo_ve else ""),
    }
    ghi_chu = [{"ngayKdPhatSinh": g["ngay_kd_phat_sinh"], "loaiChungTu": g["loai_chung_tu"], "soChungTu": g["so_chung_tu"],
                "noiDung": g["noi_dung"], "thoiDiem": g["thoi_diem"]}
               for g in nhieu(conn, "SELECT * FROM ghi_chu_bao_cao WHERE ngay_kd = ? ORDER BY thoi_diem", (ngay,))]
    return {"ngayKd": ngay, "trangThai": r["trang_thai"] if r else "Chưa chốt",
            "thoiDiemChot": r["thoi_diem_chot"] if r else None, "nguoiChot": nguoi(r["nguoi_chot_id"], r["ho_ten"]) if r else None,
            "soLieu": soLieu, "tomTatPhu": tom_tat, "viecConMo": [] if da_chot else viec_con_mo(conn, ngay),
            "ghiChuQuanLy": r.get("ghi_chu_quan_ly") if r else None, "ghiChuPhatSinh": ghi_chu}


def _dam_bao_ban_ghi(conn, ngay: str) -> dict:
    r = mot(conn, "SELECT * FROM bao_cao_ngay WHERE ngay_kd = ?", (ngay,))
    if r is None:
        them(conn, "bao_cao_ngay", {"ngay_kd": ngay, "trang_thai": "Chưa chốt"})
        r = mot(conn, "SELECT * FROM bao_cao_ngay WHERE ngay_kd = ?", (ngay,))
    return r


def luu_ghi_chu(conn, ng, ngay: str, ghi_chu: str | None) -> None:
    if ngay > dong_ho.ngay_kd(conn):
        raise vi_pham("QT-BC-04", "Chưa tới ngày kinh doanh này")
    with giao_dich(conn):
        r = _dam_bao_ban_ghi(conn, ngay)
        if r["trang_thai"] == "Đã chốt":
            raise xung_dot("Báo cáo ngày đã chốt, không sửa được", "QT-BC-04")
        conn.execute("UPDATE bao_cao_ngay SET ghi_chu_quan_ly = ? WHERE ngay_kd = ?", (ghi_chu, ngay))
        nhat_ky.ghi(conn, ng, "bao_cao_ngay", int(ngay.replace("-", "")), "Sửa", moi={"ghiChuQuanLy": ghi_chu})


def chot(conn, ng, ngay: str, ghi_chu: str | None) -> dict:
    """Thiết kế CSDL 7.15."""
    with giao_dich(conn):
        r = _dam_bao_ban_ghi(conn, ngay)
        if r["trang_thai"] == "Đã chốt":
            raise xung_dot("Báo cáo ngày đã chốt", "QT-BC-04")
        if ngay > dong_ho.ngay_kd(conn):
            raise vi_pham("QT-BC-04", "Chưa tới ngày kinh doanh này")
        if not any(gia_tri(conn, f"SELECT 1 FROM {b} WHERE {c} = ? LIMIT 1", (ngay,)) for b, c in (
                ("phan_ca", "ngay"), ("don_goi_mon", "ngay_kd"), ("hoa_don", "ngay_kd"), ("phieu_hoan_tien", "ngay_kd"),
                ("phieu_thu_coc", "ngay_kd"), ("giao_dich_kho", "ngay_kd"))):
            raise vi_pham("QT-BC-04", "Ngày này quán không hoạt động, không có gì để chốt")
        chua = [v for v in viec_con_mo(conn, ngay) if v["chanChot"] and not v["xong"]]
        if chua:
            raise vi_pham("QT-BC-04", "Còn việc phải xong trước khi chốt",
                          [{"truong": v["ma"], "message": v["moTa"]} for v in chua])
        so = _so_lieu(conn, ngay)
        conn.execute("UPDATE bao_cao_ngay SET " + ", ".join(f"{c} = ?" for c in so) + ", ghi_chu_quan_ly = coalesce(?, ghi_chu_quan_ly)"
                     " WHERE ngay_kd = ?", (*so.values(), ghi_chu, ngay))
        conn.execute("DELETE FROM bao_cao_ngay_pttt WHERE ngay_kd = ?", (ngay,))
        for pt, tien in _pttt(conn, ngay).items():
            them(conn, "bao_cao_ngay_pttt", {"ngay_kd": ngay, "phuong_thuc_tt_id": pt, "so_tien": tien})
        bay_gio = dong_ho.bay_gio(conn)
        conn.execute("UPDATE bao_cao_ngay SET trang_thai = 'Đã chốt', thoi_diem_chot = ?, nguoi_chot_id = ? WHERE ngay_kd = ?",
                     (bay_gio, ng.nhan_vien_id, ngay))
        conn.execute("UPDATE danh_sach_dong_quan SET thoi_diem_khoa = ? WHERE ngay_kd = ?"
                     " AND (thoi_diem_khoa IS NULL OR thoi_diem_khoa > ?)", (bay_gio, ngay, bay_gio))
        dong_quan.danh_dau_xong(conn, ng.nhan_vien_id, "Duyệt và chốt báo cáo", ngay)
        ds = lap_danh_sach_ban_chay(conn, ngay)
        nhat_ky.ghi(conn, ng, "bao_cao_ngay", int(ngay.replace("-", "")), "Đổi trạng thái", {"trang_thai": "Chưa chốt"},
                    {"trang_thai": "Đã chốt", "danhSachBanChay": ds})
    return ds


def lap_danh_sach_ban_chay(conn, ngay: str) -> dict:
    """QT-BC-06, QT-KQ-09: chạy trong giao dịch chốt báo cáo ngày."""
    ngay_chot = [r["ngay_kd"] for r in nhieu(conn, "SELECT ngay_kd FROM bao_cao_ngay WHERE trang_thai = 'Đã chốt'"
                                                   " AND ngay_kd <= ? ORDER BY ngay_kd DESC LIMIT 30", (ngay,))]
    if len(ngay_chot) < 7:
        return {"daLap": False, "lyDo": f"Chưa đủ 7 ngày đã chốt (mới có {len(ngay_chot)})"}
    dau = ",".join("?" for _ in ngay_chot)
    so_order = gia_tri(conn, f"SELECT count(DISTINCT don_goi_mon_id) FROM hoa_don WHERE trang_thai = 'Đã thanh toán'"
                             f" AND ngay_kd IN ({dau})", ngay_chot)
    ky_tu, ky_den, so_ngay = min(ngay_chot), max(ngay_chot), len(ngay_chot)
    ban = nhieu(conn, f"SELECT m.id, m.ten, m.don_vi_ban, m.trang_thai, m.an_khoi_ban_chay, m.tao_luc, m.nhom_mon_id, n.ten AS nhom,"
                      f" n.loai, sum(v.so_luong) AS sl FROM v_mon_ban_chay v JOIN mon m ON m.id = v.mon_id"
                      f" JOIN nhom_mon n ON n.id = m.nhom_mon_id WHERE v.ngay_kd IN ({dau}) GROUP BY m.id", ngay_chot)
    hang_nhom: dict[int, int] = {}
    for nhom in {b["nhom_mon_id"] for b in ban}:
        for i, b in enumerate(sorted([x for x in ban if x["nhom_mon_id"] == nhom], key=lambda x: -x["sl"]), start=1):
            hang_nhom[b["id"]] = i
    han_moi = (date.fromisoformat(ky_den) - timedelta(days=7)).isoformat()
    hop_le = [b for b in ban if b["loai"] in ("Món ăn", "Đồ uống") and b["trang_thai"] in ("Đang bán", "Tạm ngưng")
              and not b["an_khoi_ban_chay"] and b["tao_luc"][:10] <= han_moi and b["sl"] >= 30]
    bay_gio = dong_ho.bay_gio(conn)
    them(conn, "ds_ban_chay", {"ngay_kd": ngay, "ky_tu": ky_tu, "ky_den": ky_den, "so_ngay_chot": so_ngay,
                               "so_order": so_order, "thoi_diem_lap": bay_gio})
    chon = []
    for loai, so in (("Món ăn", 6), ("Đồ uống", 2)):
        for i, b in enumerate(sorted([x for x in hop_le if x["loai"] == loai], key=lambda x: -x["sl"])[:so], start=1):
            co_mon = gia_tri(conn, f"SELECT count(DISTINCT o.don_goi_mon_id) FROM dong_hoa_don dh JOIN hoa_don h ON h.id = dh.hoa_don_id"
                                   f" JOIN dong_order o ON o.id = dh.dong_order_id WHERE o.mon_id = ? AND h.trang_thai = 'Đã thanh toán'"
                                   f" AND h.ngay_kd IN ({dau})", (b["id"], *ngay_chot))
            ty_le = round(co_mon * 100 / so_order, 1) if so_order else None
            ten_loai = "món ăn" if loai == "Món ăn" else "đồ uống"
            if i <= 3:
                ly_do = f"Top {i} {ten_loai} {so_ngay} ngày qua"
            elif hang_nhom[b["id"]] == 1:
                ly_do = f"Bán chạy nhất nhóm {b['nhom']}"
            elif so_order >= 100 and ty_le and int(ty_le // 10) >= 1:
                ly_do = f"Cứ 10 bàn có {int(ty_le // 10)} bàn gọi"
            else:
                ly_do = f"Đã bán {int(b['sl'])} {b['don_vi_ban']} trong {so_ngay} ngày"
            them(conn, "dong_ds_ban_chay", {"ngay_kd": ngay, "mon_id": b["id"], "loai_nhom": loai, "thu_hang": i,
                                            "so_luong": int(b["sl"]), "ty_le_order": ty_le,
                                            "hang_trong_nhom": hang_nhom[b["id"]], "ly_do_hien_thi": ly_do})
            chon.append(b["ten"])
    return {"daLap": True, "kyTu": ky_tu, "kyDen": ky_den, "mon": chon}
