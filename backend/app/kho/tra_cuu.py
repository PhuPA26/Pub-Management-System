"""F1.4.11–F1.4.14 Tra cứu, báo cáo kho (thiết kế backend 9.12–9.15)."""
from __future__ import annotations

from datetime import date, timedelta

from app.chung import dong_ho
from app.chung.ket_noi import gia_tri, mot, nhieu
from app.chung.kieu import lam_tron
from app.hoa_don.hoa_don_tam import BAN_HOA_DON


# --------------------------------------------------------------------------- 9.12 tồn kho hiện tại
def thieu_cho_tiec(conn) -> list[dict]:
    """QT-KH-12: nhu cầu vật tư của các tiệc decor Đã xác nhận từ hôm nay, so với tồn khả dụng."""
    ngay = dong_ho.ngay_kd(conn)
    nhu_cau: dict[int, list] = {}
    for y in nhieu(conn, "SELECT y.id, y.goi_decor_id, y.gio_phai_xong, g.ten AS goi, b.ma AS phong FROM yeu_cau_decor y"
                         " JOIN goi_decor g ON g.id = y.goi_decor_id JOIN dat_ban d ON d.id = y.dat_ban_id"
                         " LEFT JOIN ban b ON b.id = d.ban_id WHERE y.trang_thai = 'Đã xác nhận'"
                         " AND date(y.gio_phai_xong, '-6 hours') >= ? ORDER BY y.gio_phai_xong", (ngay,)):
        can: dict[int, float] = {}
        for r in nhieu(conn, "SELECT nguyen_lieu_id, so_luong_moi_lan FROM vat_tu_goi WHERE goi_decor_id = ?",
                       (y["goi_decor_id"],)):
            can[r["nguyen_lieu_id"]] = can.get(r["nguyen_lieu_id"], 0) + r["so_luong_moi_lan"]
        for r in nhieu(conn, "SELECT coalesce(x.nguyen_lieu_id, pk.nguyen_lieu_id) AS nl,"
                             " coalesce(x.so_luong_vat_tu, pk.so_luong_vat_tu, 1) * x.so_luong AS sl FROM yc_decor_phu_kien x"
                             " LEFT JOIN phu_kien_decor pk ON pk.id = x.phu_kien_decor_id WHERE x.yeu_cau_decor_id = ?"
                             " AND coalesce(x.trang_thai_duyet, 'Đã duyệt') = 'Đã duyệt'", (y["id"],)):
            if r["nl"]:
                can[r["nl"]] = can.get(r["nl"], 0) + r["sl"]
        da_xuat = {r["nguyen_lieu_id"]: r["sl"] for r in nhieu(
            conn, "SELECT d.nguyen_lieu_id, sum(d.so_luong) AS sl FROM dong_xuat d JOIN phieu_xuat p ON p.id = d.phieu_xuat_id"
                  " JOIN viec_decor v ON v.id = p.viec_decor_id WHERE v.yeu_cau_decor_id = ? AND p.trang_thai = 'Đã xác nhận'"
                  " GROUP BY d.nguyen_lieu_id", (y["id"],))}
        for nl, sl in can.items():
            con_can = round(sl - da_xuat.get(nl, 0), 3)
            if con_can > 0:
                nhu_cau.setdefault(nl, []).append({"ngayTiec": dong_ho.ngay_kd_cua(y["gio_phai_xong"]), "phong": y["phong"],
                                                   "goiDecor": y["goi"], "can": con_can})
    kq = []
    for nl, ds in nhu_cau.items():
        r = mot(conn, "SELECT ten, ton_kha_dung FROM v_ton_kha_dung WHERE nguyen_lieu_id = ?", (nl,))
        tong = sum(x["can"] for x in ds)
        if tong > r["ton_kha_dung"] + 0.0005:
            for x in ds:
                kq.append({**x, "nguyenLieuId": nl, "ten": r["ten"], "tongCan": round(tong, 3),
                           "tonKhaDung": lam_tron(r["ton_kha_dung"]), "thieu": round(tong - r["ton_kha_dung"], 3)})
    return kq


def ton_kho(conn) -> tuple[list[dict], list[dict]]:
    thieu = thieu_cho_tiec(conn)
    thieu_nl = {t["nguyenLieuId"] for t in thieu}
    kq = []
    for r in nhieu(conn, "SELECT t.*, nl.ton_toi_thieu FROM v_ton_kha_dung t JOIN nguyen_lieu nl ON nl.id = t.nguyen_lieu_id"
                         " WHERE nl.dang_dung = 1 ORDER BY t.ma"):
        lo = [{"maLo": l["ma_lo"], "hanSuDung": l["han_su_dung"], "tonLo": lam_tron(l["ton_lo"]), "trangThai": l["trang_thai"]}
              for l in nhieu(conn, "SELECT * FROM lo_hang WHERE nguyen_lieu_id = ? AND ton_lo > 0 ORDER BY han_su_dung",
                             (r["nguyen_lieu_id"],))]
        canh_bao = []
        if r["loai"] != "Tươi trong ngày" and r["ton_toi_thieu"] is not None and r["ton_so_sach"] < r["ton_toi_thieu"]:
            canh_bao.append("Dưới tối thiểu")
        so_can_han = sum(1 for l in lo if l["trangThai"] == "Cận hạn")
        if so_can_han:
            canh_bao.append(f"Cận hạn {so_can_han} lô")
        if any(l["trangThai"] == "Hết hạn" for l in lo):
            canh_bao.append("Có lô hết hạn")
        if r["nguyen_lieu_id"] in thieu_nl:
            canh_bao.append("Thiếu cho tiệc")
        kq.append({"nguyenLieuId": r["nguyen_lieu_id"], "ma": r["ma"], "ten": r["ten"], "loai": r["loai"],
                   "dvtKho": r["dvt_kho"], "tonSoSach": lam_tron(r["ton_so_sach"]), "dangGiu": lam_tron(r["luong_dang_giu"]),
                   "tonHetHan": lam_tron(r["ton_het_han"]), "tonKhaDung": lam_tron(r["ton_kha_dung"]),
                   "tonToiThieu": r["ton_toi_thieu"], "canhBao": canh_bao, "lo": lo})
    return kq, thieu


# --------------------------------------------------------------------------- 9.13 thẻ kho
def _chung_tu(conn, g: dict) -> tuple[dict | None, str]:
    if g["dong_nhap_id"]:
        r = mot(conn, "SELECT p.id, p.so_phieu, n.ten FROM dong_nhap d JOIN phieu_nhap p ON p.id = d.phieu_nhap_id"
                      " JOIN nha_cung_cap n ON n.id = p.nha_cung_cap_id WHERE d.id = ?", (g["dong_nhap_id"],))
        return {"loai": "Phiếu nhập", "so": r["so_phieu"], "id": r["id"]}, f"Nhập {r['ten']}"
    if g["dong_xuat_id"]:
        r = mot(conn, "SELECT p.id, p.so_phieu, p.loai, p.ly_do, d.ly_do AS ly_do_dong FROM dong_xuat d"
                      " JOIN phieu_xuat p ON p.id = d.phieu_xuat_id WHERE d.id = ?", (g["dong_xuat_id"],))
        return {"loai": r["loai"], "so": r["so_phieu"], "id": r["id"]}, r["loai"] + (
            f": {r['ly_do_dong'] or r['ly_do']}" if (r["ly_do_dong"] or r["ly_do"]) else "")
    if g["dong_dieu_chinh_id"]:
        r = mot(conn, "SELECT p.id, p.so_phieu, p.loai, p.ly_do FROM dong_dieu_chinh d JOIN phieu_dieu_chinh p"
                      " ON p.id = d.phieu_dieu_chinh_id WHERE d.id = ?", (g["dong_dieu_chinh_id"],))
        dau = "Điều chỉnh sau kiểm kê" if r["loai"] == "Kiểm kê" else f"Điều chỉnh ({r['loai'].lower()})"
        return {"loai": "Phiếu điều chỉnh", "so": r["so_phieu"], "id": r["id"]}, f"{dau}: {r['ly_do']}"
    if g["dong_hoa_don_id"]:
        r = mot(conn, "SELECT h.id, h.so_hoa_don, b.ma AS ban, o.so_luong_goi, o.so_luong_tra_lai FROM dong_hoa_don dh"
                      " JOIN v_hoa_don h ON h.id = dh.hoa_don_id"
                      f" LEFT JOIN ban b ON b.id = {BAN_HOA_DON} JOIN dong_order o ON o.id = dh.dong_order_id WHERE dh.id = ?",
              (g["dong_hoa_don_id"],))
        tra = f", {r['so_luong_tra_lai']} trả lại" if r["so_luong_tra_lai"] else ""
        return {"loai": "Hóa đơn", "so": r["so_hoa_don"], "id": r["id"]}, \
            f"Xuất bán {r['ban'] or ''} ({r['so_luong_goi']} gọi{tra})".replace("  ", " ")
    if g["huy_mon_id"]:
        return {"loai": "Hủy món", "so": str(g["huy_mon_id"]), "id": g["huy_mon_id"]}, "Xuất hao hụt do hủy món sau chế biến"
    if g["dong_hoan_id"]:
        r = mot(conn, "SELECT p.id, p.so_phieu FROM dong_hoan d JOIN phieu_hoan_tien p ON p.id = d.phieu_hoan_tien_id"
                      " WHERE d.id = ?", (g["dong_hoan_id"],))
        return {"loai": "Phiếu hoàn tiền", "so": r["so_phieu"], "id": r["id"]}, "Hoàn nhập món chưa phục vụ"
    return None, "Tồn đầu kỳ"


def the_kho(conn, nl_id: int, tu_ngay: str, den_ngay: str, ma_lo: str | None = None) -> dict:
    nl = mot(conn, "SELECT id, ten, dvt_kho FROM nguyen_lieu WHERE id = ?", (nl_id,))
    lo_dk, ts = ("AND ma_lo = ?", (ma_lo,)) if ma_lo else ("", ())
    # Tồn đầu = mọi giao dịch trước kỳ + dòng 'Tồn đầu kỳ' (khởi tạo hệ thống) nằm trong kỳ
    ton_dau = gia_tri(conn, f"SELECT coalesce(sum(so_luong), 0) FROM giao_dich_kho WHERE nguyen_lieu_id = ? {lo_dk}"
                            " AND (ngay_kd < ? OR (loai = 'Tồn đầu kỳ' AND ngay_kd <= ?))", (nl_id, *ts, tu_ngay, den_ngay))
    gd = nhieu(conn, f"SELECT * FROM giao_dich_kho WHERE nguyen_lieu_id = ? AND ngay_kd BETWEEN ? AND ? {lo_dk}"
                     " AND loai <> 'Tồn đầu kỳ' ORDER BY id", (nl_id, tu_ngay, den_ngay, *ts))
    tong = lambda *loai: round(sum(g["so_luong"] for g in gd if g["loai"] in loai), 3)
    dong, ton = [], ton_dau
    gom: dict = {}
    for g in gd:
        ton = round(ton + g["so_luong"], 3)
        ct, dien_giai = _chung_tu(conn, g)
        khoa = (ct["loai"], ct["id"], g["ma_lo"], g["loai"]) if ct and g["loai"] == "Xuất bán" else None
        gia_tri_dong = int(round(g["so_luong"] * g["gia_von"])) + g["gia_tri_dieu_chinh"]
        if khoa and khoa in gom:
            e = gom[khoa]
            e["soLuong"] = round(e["soLuong"] + g["so_luong"], 3)
            e["tonSau"], e["giaTri"] = ton, e["giaTri"] + gia_tri_dong
            continue
        e = {"id": g["id"], "thoiDiem": g["thoi_diem"], "ngayKd": g["ngay_kd"], "loai": g["loai"], "chungTu": ct,
             "dienGiai": dien_giai, "maLo": g["ma_lo"], "soLuong": round(g["so_luong"], 3), "tonSau": ton,
             "giaVon": round(g["gia_von"], 2), "giaTri": gia_tri_dong}
        dong.append(e)
        if khoa:
            gom[khoa] = e
    xuat = {"ban": -tong("Xuất bán"), "haoHut": -tong("Xuất hao hụt"), "huy": -tong("Xuất hủy"), "traNcc": -tong("Trả NCC"),
            "decor": -tong("Xuất decor"), "dieuChinh": -tong("Điều chỉnh")}
    xuat["tong"] = round(sum(xuat.values()), 3)
    return {"nguyenLieu": {"id": nl["id"], "ten": nl["ten"], "dvtKho": nl["dvt_kho"]}, "tuNgay": tu_ngay, "denNgay": den_ngay,
            "maLo": ma_lo, "tonDau": round(ton_dau, 3), "nhap": tong("Nhập"), "xuat": xuat,
            "hoanNhap": tong("Hoàn nhập"), "tonCuoi": ton,
            "dsLo": [r["ma_lo"] for r in nhieu(conn, "SELECT ma_lo FROM lo_hang WHERE nguyen_lieu_id = ? ORDER BY han_su_dung",
                                               (nl_id,))], "dong": dong}


# --------------------------------------------------------------------------- 9.14 lô cận hạn, hết hạn
def lo_can_han(conn, bao_truoc_ngay: int | None = None) -> dict:
    """Không truyền số ngày: mọi lô Cận hạn, Hết hạn và lô còn ≤ 30 ngày (O-6). Có truyền: lô hết hạn và lô còn ≤ số đó."""
    lan = mot(conn, "SELECT max(ket_thuc) AS luc FROM lan_chay_viec WHERE ma_viec = 'kho.danh_dau_lo' AND trang_thai = 'Xong'")
    kq = []
    for r in nhieu(conn, "SELECT v.*, nl.dvt_kho FROM v_lo_hang_con_han v JOIN nguyen_lieu nl ON nl.id = v.nguyen_lieu_id"
                         " WHERE v.trang_thai = 'Hết hạn' OR (v.trang_thai = 'Cận hạn' AND ?) OR v.so_ngay_con_lai <= ?"
                         " ORDER BY v.han_su_dung",
                   (int(bao_truoc_ngay is None), 30 if bao_truoc_ngay is None else bao_truoc_ngay)):
        ph = mot(conn, "SELECT p.id, p.so_phieu, p.trang_thai FROM dong_xuat d JOIN phieu_xuat p ON p.id = d.phieu_xuat_id"
                       " WHERE d.nguyen_lieu_id = ? AND d.ma_lo = ? AND p.loai = 'Hủy hết hạn' AND p.trang_thai <> 'Đã hủy'"
                       " ORDER BY p.id DESC LIMIT 1", (r["nguyen_lieu_id"], r["ma_lo"]))
        if r["trang_thai"] == "Hết hạn":
            viec = "Lô đã khóa, không bán. Lập phiếu hủy." if not ph else \
                f"Đã hủy một phần theo {ph['so_phieu']}, còn lại chưa hủy. Lập thêm phiếu hủy." \
                if ph["trang_thai"] == "Đã xác nhận" else f"Đã có phiếu hủy {ph['so_phieu']}"
            nhan = "Hết hạn"
        elif r["trang_thai"] == "Cận hạn":
            viec, nhan = "Xuất trước, cân nhắc trả nhà cung cấp", "Cận hạn"
        else:
            viec, nhan = "Theo dõi", "Sắp vào ngưỡng"
        kq.append({"nguyenLieuId": r["nguyen_lieu_id"], "ten": r["nguyen_lieu"], "maLo": r["ma_lo"],
                   "hanSuDung": r["han_su_dung"], "soNgayConLai": r["so_ngay_con_lai"],
                   "nguongCanHanNgay": r["nguong_can_han_ngay"], "tonLo": lam_tron(r["ton_lo"]), "dvtKho": r["dvt_kho"],
                   "trangThai": r["trang_thai"], "nhan": nhan, "viecCanLam": viec,
                   "phieuHuy": {"id": ph["id"], "soPhieu": ph["so_phieu"], "trangThai": ph["trang_thai"]} if ph else None})
    return {"capNhatLuc": lan["luc"] if lan else None, "duLieu": kq}


# --------------------------------------------------------------------------- 9.15 hàng tươi, giờ hết tồn
def bao_cao_hang_tuoi(conn, nl_id: int, tu_ngay: str, den_ngay: str) -> dict:
    nl = mot(conn, "SELECT id, ten, dvt_kho, loai FROM nguyen_lieu WHERE id = ?", (nl_id,))
    ngay_ds, d = [], date.fromisoformat(tu_ngay)
    while d <= date.fromisoformat(den_ngay):
        ngay_ds.append(d.isoformat())
        d += timedelta(days=1)
    mon_ids = [r["mon_id"] for r in nhieu(conn, "SELECT DISTINCT mon_id FROM dinh_muc WHERE nguyen_lieu_id = ?"
                                                " AND trang_thai = 'Đã duyệt'", (nl_id,))]
    dau = ",".join("?" for _ in mon_ids) or "NULL"
    dong, het_truoc_22, huy_tong, lech_tong, chan_sau, ngay_chan, tien_huy = [], [], 0.0, 0.0, 0, 0, 0
    for ngay in ngay_ds:
        sl = lambda loai: round(-gia_tri(conn, "SELECT coalesce(sum(so_luong), 0) FROM giao_dich_kho WHERE nguyen_lieu_id = ?"
                                               " AND ngay_kd = ? AND loai = ?", (nl_id, ngay, loai)), 3)
        nhap = -sl("Nhập")
        huy = gia_tri(conn, "SELECT coalesce(sum(d.so_luong), 0) FROM dong_xuat d JOIN phieu_xuat p ON p.id = d.phieu_xuat_id"
                            " WHERE d.nguyen_lieu_id = ? AND p.ngay_kd = ? AND p.loai = 'Hủy hàng tươi cuối ngày'"
                            " AND p.trang_thai = 'Đã xác nhận'", (nl_id, ngay))
        lech = gia_tri(conn, "SELECT coalesce(sum(d.so_can_thuc_te - d.so_luong), 0) FROM dong_xuat d"
                             " JOIN phieu_xuat p ON p.id = d.phieu_xuat_id WHERE d.nguyen_lieu_id = ? AND p.ngay_kd = ?"
                             " AND p.loai = 'Hủy hàng tươi cuối ngày' AND p.trang_thai = 'Đã xác nhận'"
                             " AND d.so_can_thuc_te IS NOT NULL", (nl_id, ngay))
        gia_tri_huy = round(gia_tri(conn, "SELECT coalesce(sum(d.so_luong * d.gia_von), 0) FROM dong_xuat d JOIN phieu_xuat p"
                                          " ON p.id = d.phieu_xuat_id WHERE d.nguyen_lieu_id = ? AND p.ngay_kd = ? AND"
                                          " p.loai = 'Hủy hàng tươi cuối ngày' AND p.trang_thai = 'Đã xác nhận'", (nl_id, ngay)))
        nk_het = nhieu(conn, "SELECT thoi_diem_het AS t, thoi_diem_co_lai AS co_lai FROM nhat_ky_het_ton WHERE nguyen_lieu_id = ?"
                                               " AND ngay_kd = ? ORDER BY thoi_diem_het", (nl_id, ngay))
        cac_het = [r["t"] for r in nk_het]
        het = cac_het[0] if cac_het else None
        chan = gia_tri(conn, f"SELECT count(*) FROM nhat_ky_goi_bi_chan WHERE ngay_kd = ? AND mon_id IN ({dau})"
                             + (" AND thoi_diem >= ?" if het else ""), (ngay, *mon_ids, *([het] if het else [])))
        if het and het < f"{ngay} 22:00:00":
            het_truoc_22.append(dong_ho.ten_thu(ngay))
        if chan:
            chan_sau += chan
            ngay_chan += 1
        huy_tong += huy
        lech_tong += lech
        tien_huy += gia_tri_huy
        dong.append({"ngayKd": ngay, "thu": dong_ho.ten_thu(ngay), "nhap": nhap, "xuatBan": sl("Xuất bán"),
                     "huyCuoiNgay": round(huy, 3), "lechKhiCan": round(lech, 3), "giaTriHuy": gia_tri_huy,
                     "gioHetTon": het[11:16] if het else None, "cacGioHetTon": [x[11:16] for x in cac_het],
                     "cacGioCoLai": [r["co_lai"][11:16] if r["co_lai"] else None for r in nk_het],
                     "lanGoiBiChan": chan})
    return {"nguyenLieu": {"id": nl["id"], "ten": nl["ten"], "dvtKho": nl["dvt_kho"], "loai": nl["loai"]},
            "tomTat": {"soNgayHetTruoc22h": len(het_truoc_22), "soNgay": len(ngay_ds), "ngayHet": het_truoc_22,
                       "huyCuoiNgay": round(huy_tong, 3), "giaTriHuy": tien_huy, "lechKhiCan": round(lech_tong, 3),
                       "goiBiChanSauHetTon": {"soLan": chan_sau, "soNgay": ngay_chan}},
            "ngay": dong}
