"""Việc tự động của F1.8 (thiết kế CSDL mục 8): hết hạn điểm, hết hạn voucher, xét hạng và phát voucher hằng tháng."""
from __future__ import annotations

from app.chung import dong_ho
from app.chung.ket_noi import mot, nhieu, them
from app.chung.viec_tu_dong import viec_dinh_ky
from app.khach_hang.dich_vu import _phat_voucher, chi_tieu_12_thang, gui_thong_bao_khach


@viec_dinh_ky("khach_hang.het_han", "Hết hạn điểm và voucher", "06:00")
def het_han(conn, ky: str, nguoi=None) -> dict:
    """QT-KQ-03, 05: dòng Tích quá hạn còn điểm → dòng Hết hạn (số âm); voucher quá hạn dùng → Hết hạn."""
    bay_gio = dong_ho.bay_gio(conn)
    diem = 0
    for r in nhieu(conn, "SELECT id, tai_khoan_khach_id, diem_con_lai FROM giao_dich_diem WHERE loai = 'Tích'"
                         " AND diem_con_lai > 0 AND han_diem < ?", (ky,)):
        conn.execute("UPDATE giao_dich_diem SET diem_con_lai = 0 WHERE id = ?", (r["id"],))
        them(conn, "giao_dich_diem", {"tai_khoan_khach_id": r["tai_khoan_khach_id"], "thoi_diem": bay_gio, "loai": "Hết hạn",
                                      "so_diem": -r["diem_con_lai"]})
        diem += r["diem_con_lai"]
    vc = conn.execute("UPDATE voucher SET trang_thai = 'Hết hạn' WHERE trang_thai = 'Còn hiệu lực' AND han_dung < ?", (ky,)).rowcount
    return {"diemHetHan": diem, "voucherHetHan": vc, "soBanGhi": vc + (1 if diem else 0)}


@viec_dinh_ky("khach_hang.xet_hang", "Xét hạng thành viên, phát voucher lên hạng và sinh nhật", "06:00", ky="thang")
def xet_hang(conn, ky: str, nguoi=None) -> dict:
    """QT-KQ-04, 05: ngày 1 hằng tháng. Ngưỡng theo chính sách đã ban hành có hiệu lực (v_nguong_hang_hien_hanh)."""
    moc = f"{ky}-01 06:00:00"
    nguong = nhieu(conn, "SELECT * FROM v_nguong_hang_hien_hanh ORDER BY chi_tieu_toi_thieu DESC")
    if not nguong:
        return {"soBanGhi": 0, "ghiChu": "Chưa có chính sách điểm hiệu lực"}
    len_hang, doi, sinh_nhat = [], 0, []
    for k in nhieu(conn, "SELECT k.*, h.thu_tu FROM tai_khoan_khach k JOIN hang_thanh_vien h ON h.id = k.hang_thanh_vien_id"
                         " WHERE k.trang_thai IN ('Hoạt động', 'Chưa kích hoạt')"
                         " AND NOT EXISTS (SELECT 1 FROM lich_su_hang l WHERE l.tai_khoan_khach_id = k.id AND l.ky_xet = ?)", (ky,)):
        chi = chi_tieu_12_thang(conn, k["id"], moc)
        moi = next(n for n in nguong if chi >= n["chi_tieu_toi_thieu"])
        them(conn, "lich_su_hang", {"tai_khoan_khach_id": k["id"], "ky_xet": ky, "chi_tieu_12_thang": chi,
                                    "hang_cu_id": k["hang_thanh_vien_id"], "hang_moi_id": moi["hang_thanh_vien_id"]})
        conn.execute("UPDATE tai_khoan_khach SET hang_thanh_vien_id = ?, chi_tieu_12_thang = ? WHERE id = ?",
                     (moi["hang_thanh_vien_id"], chi, k["id"]))
        if moi["hang_thanh_vien_id"] != k["hang_thanh_vien_id"]:
            doi += 1
            if moi["thu_tu"] > k["thu_tu"]:
                len_hang.append(k["id"])
                if moi["mau_voucher_len_hang_id"]:
                    mau = mot(conn, "SELECT * FROM mau_voucher WHERE id = ? AND dang_dung = 1", (moi["mau_voucher_len_hang_id"],))
                    if mau:
                        v = _phat_voucher(conn, k["id"], mau)
                        gui_thong_bao_khach(conn, k["id"], "Lên hạng", f"Chúc mừng bạn lên hạng {moi['ten']}!", "voucher", v)
    mau_sn = mot(conn, "SELECT * FROM mau_voucher WHERE nguon = 'Sinh nhật' AND dang_dung = 1 ORDER BY id DESC LIMIT 1")
    if mau_sn:
        for k in nhieu(conn, "SELECT id FROM tai_khoan_khach WHERE trang_thai = 'Hoạt động' AND substr(ngay_sinh, 6, 2) = ?"
                             " AND NOT EXISTS (SELECT 1 FROM voucher v WHERE v.tai_khoan_khach_id = tai_khoan_khach.id"
                             " AND v.nguon = 'Sinh nhật' AND substr(v.ngay_phat, 1, 7) = ?)", (ky[5:7], ky)):
            v = _phat_voucher(conn, k["id"], mau_sn)
            gui_thong_bao_khach(conn, k["id"], "Sinh nhật", "Quán Sông Quê chúc mừng sinh nhật bạn!", "voucher", v)
            sinh_nhat.append(k["id"])
    return {"ky": ky, "doiHang": doi, "lenHang": len_hang, "voucherSinhNhat": sinh_nhat,
            "soBanGhi": doi + len(sinh_nhat)}
