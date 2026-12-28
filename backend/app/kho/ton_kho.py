"""Thay đổi tồn, tình trạng bán, sổ cái kho, phân lô (thiết kế backend 6.9, 6.10). Dùng chung cho cả hai người.

Mọi hàm nhận `conn` đang ở trong giao dịch của người gọi, không tự mở giao dịch.
"""
from __future__ import annotations

from typing import Iterable

from app.chung import dong_ho, thong_bao
from app.chung.ket_noi import gia_tri, mot, nhieu
from app.chung.loi import vi_pham

# Đơn vị chỉ đếm nguyên: không có 7,992 chai hay 171,5 chai trong kho. Túi, kg, cuộn... vẫn nhận số lẻ.
DVT_DEM = {"chai", "lon", "cái", "chiếc", "quả", "cây", "bộ"}


def phai_nguyen(dvt: str, so: float | None) -> bool:
    """Đúng khi `so` là số lẻ của một đơn vị chỉ đếm nguyên."""
    return so is not None and dvt.strip().lower() in DVT_DEM and abs(so - round(so)) > 0.0005


def trang_thai_lo(han_su_dung: str, nguong_ngay: int | None, ngay: str) -> str:
    """QT-KH-09, 10: trạng thái của lô vào ngày `ngay`. Hạn sử dụng là ngày cuối còn dùng được."""
    con = (dong_ho.doc(han_su_dung + " 00:00:00") - dong_ho.doc(ngay + " 00:00:00")).days
    return "Hết hạn" if con < 0 else "Cận hạn" if nguong_ngay and con <= nguong_ngay else "Bình thường"


NGUYEN_NHAN = ("Nhập hàng", "Xuất kho", "Trả tồn giữ", "Giữ tồn", "Lô hết hạn", "Điều chỉnh", "Định mức mới")
SAI_SO = 0.0005


def ton_kha_dung(conn, nguyen_lieu_id: int) -> float:
    return gia_tri(conn, "SELECT ton_kha_dung FROM v_ton_kha_dung WHERE nguyen_lieu_id = ?", (nguyen_lieu_id,)) or 0.0


def so_phan_con_ban(conn, mon_id: int) -> int | None:
    """None: món không giới hạn theo tồn (không có định mức)."""
    if not gia_tri(conn, "SELECT co_dinh_muc FROM mon WHERE id = ?", (mon_id,)):
        return None
    return gia_tri(conn, "SELECT so_phan_con_ban FROM v_so_phan_con_ban WHERE mon_id = ?", (mon_id,)) or 0


def doi_trang_thai_mon(conn, mon_id: int, trang_thai_moi: str, ly_do_tam_ngung: str | None,
                       nguyen_nhan: str, ly_do: str | None = None, nguoi=None) -> None:
    cu = mot(conn, "SELECT trang_thai FROM mon WHERE id = ?", (mon_id,))["trang_thai"]
    bay_gio = dong_ho.bay_gio(conn)
    conn.execute("UPDATE mon SET trang_thai = ?, ly_do_tam_ngung = ?, sua_luc = ?, sua_boi = ? WHERE id = ?",
                 (trang_thai_moi, ly_do_tam_ngung, bay_gio, getattr(nguoi, "nhan_vien_id", None), mon_id))
    conn.execute("INSERT INTO nhat_ky_trang_thai_mon (mon_id, trang_thai_cu, trang_thai_moi, nguyen_nhan, ly_do,"
                 " thoi_diem, nhan_vien_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
                 (mon_id, cu, trang_thai_moi, nguyen_nhan, ly_do, bay_gio, getattr(nguoi, "nhan_vien_id", None)))


def sau_khi_doi_ton(conn, nguyen_lieu_ids: Iterable[int], nguyen_nhan: str, nguoi=None,
                    mon_ids: Iterable[int] = ()) -> dict:
    """Hệ quả của việc tồn khả dụng thay đổi: tạm ngưng, mở bán món; giờ hết tồn; dưới mức tối thiểu."""
    if nguyen_nhan not in NGUYEN_NHAN:
        raise ValueError(f"Nguyên nhân không hợp lệ: {nguyen_nhan}")
    nl_ids = sorted(set(nguyen_lieu_ids))
    dau = ",".join("?" for _ in nl_ids) or "NULL"
    mon_lien_quan = {r["mon_id"] for r in nhieu(
        conn, f"SELECT DISTINCT mon_id FROM v_dinh_muc_hien_hanh WHERE nguyen_lieu_id IN ({dau})", nl_ids)}
    mon_lien_quan |= set(mon_ids)
    tam_ngung, mo_ban = [], []
    for mon_id in sorted(mon_lien_quan):
        m = mot(conn, "SELECT id, ten, trang_thai, ly_do_tam_ngung, co_dinh_muc FROM mon WHERE id = ?", (mon_id,))
        if m is None or not m["co_dinh_muc"]:
            continue
        sp = so_phan_con_ban(conn, mon_id)
        if m["trang_thai"] == "Đang bán" and sp == 0:
            ly = "Lô hết hạn" if nguyen_nhan == "Lô hết hạn" else "Hết tồn"
            doi_trang_thai_mon(conn, mon_id, "Tạm ngưng", ly, ly, None, nguoi)
            tam_ngung.append({"id": mon_id, "ten": m["ten"], "lyDo": ly})
        elif m["trang_thai"] == "Tạm ngưng" and m["ly_do_tam_ngung"] in ("Hết tồn", "Lô hết hạn") and sp > 0:
            nn = {"Nhập hàng": "Nhập hàng", "Trả tồn giữ": "Trả tồn giữ"}.get(nguyen_nhan, "Mở bán lại")
            doi_trang_thai_mon(conn, mon_id, "Đang bán", None, nn, None, nguoi)
            mo_ban.append({"id": mon_id, "ten": m["ten"]})
    if tam_ngung:
        nhan = thong_bao.nguoi_theo_vi_tri(conn, "QUAN_LY_CA", "PHUC_VU", chi_trong_ca=True)
        thong_bao.gui(conn, nhan, "Món tạm ngưng",
                      "Tạm ngưng: " + ", ".join(f"{m['ten']} ({m['lyDo'].lower()})" for m in tam_ngung))
    _gio_het_ton(conn, nl_ids)
    _duoi_toi_thieu(conn, nl_ids)
    return {"monTamNgung": tam_ngung, "monMoBan": mo_ban}


def _gio_het_ton(conn, nl_ids: list[int]) -> None:
    bay_gio = dong_ho.bay_gio(conn)
    ngay = dong_ho.ngay_kd_cua(bay_gio)
    for nl in nl_ids:
        if gia_tri(conn, "SELECT loai FROM nguyen_lieu WHERE id = ?", (nl,)) != "Tươi trong ngày":
            continue
        mo = gia_tri(conn, "SELECT id FROM nhat_ky_het_ton WHERE nguyen_lieu_id = ? AND ngay_kd = ?"
                           " AND thoi_diem_co_lai IS NULL AND thoi_diem_het <= ?", (nl, ngay, bay_gio))
        tkd = ton_kha_dung(conn, nl)
        if tkd <= SAI_SO and mo is None:
            conn.execute("INSERT INTO nhat_ky_het_ton (nguyen_lieu_id, ngay_kd, thoi_diem_het) VALUES (?, ?, ?)",
                         (nl, ngay, bay_gio))
        elif tkd > SAI_SO and mo is not None:
            conn.execute("UPDATE nhat_ky_het_ton SET thoi_diem_co_lai = ? WHERE id = ?", (bay_gio, mo))


def _duoi_toi_thieu(conn, nl_ids: list[int]) -> None:
    for nl in nl_ids:
        r = mot(conn, "SELECT id, ten, loai, dvt_kho, ton_so_sach, ton_toi_thieu FROM nguyen_lieu WHERE id = ?", (nl,))
        if r and r["loai"] != "Tươi trong ngày" and r["ton_toi_thieu"] is not None \
                and r["ton_so_sach"] < r["ton_toi_thieu"]:
            thong_bao.gui(conn, thong_bao.nguoi_theo_vi_tri(conn, "THU_KHO"), "Dưới tối thiểu",
                          f"{r['ten']} còn {r['ton_so_sach']:g} {r['dvt_kho']}, dưới mức tối thiểu "
                          f"{r['ton_toi_thieu']:g}", "nguyen_lieu", nl, mot_lan_moi_ngay=True)


def ghi_so_cai(conn, *, nguyen_lieu_id: int, loai: str, so_luong: float, gia_von: float, ma_lo: str | None = None,
               dong_nhap_id: int | None = None, dong_xuat_id: int | None = None,
               dong_dieu_chinh_id: int | None = None, gia_tri_dieu_chinh: int = 0, nguoi=None) -> int:
    """Thêm một dòng giao_dich_kho; trigger cập nhật tồn sổ sách, tồn lô, giá vốn bình quân."""
    bay_gio = dong_ho.bay_gio(conn)
    return conn.execute(
        "INSERT INTO giao_dich_kho (thoi_diem, ngay_kd, nguyen_lieu_id, ma_lo, loai, so_luong, gia_von,"
        " gia_tri_dieu_chinh, dong_nhap_id, dong_xuat_id, dong_dieu_chinh_id, nhan_vien_id)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (bay_gio, dong_ho.ngay_kd_cua(bay_gio), nguyen_lieu_id, ma_lo, loai, round(so_luong, 3),
         round(gia_von, 2), gia_tri_dieu_chinh, dong_nhap_id, dong_xuat_id, dong_dieu_chinh_id,
         getattr(nguoi, "nhan_vien_id", None))).lastrowid


def gia_von_hien_tai(conn, nguyen_lieu_id: int) -> float:
    return gia_tri(conn, "SELECT gia_von_binh_quan FROM nguyen_lieu WHERE id = ?", (nguyen_lieu_id,)) or 0.0


def phan_lo_fefo(conn, nguyen_lieu_id: int, so_luong: float, ngay_goi: str | None = None,
                 da_dung: dict | None = None) -> list[tuple[str, float]]:
    """Chia lượng xuất theo lô hết hạn trước (QT-KH-08). da_dung: {ma_lo: lượng đã chiếm trên cùng phiếu}.

    ngay_goi: ngày kinh doanh lúc gọi món đang giữ tồn. Lô còn hạn vào ngày đó vẫn xuất được dù nay đã hết hạn (QT-KH-10),
    nhưng lấy sau các lô còn hạn, như trg_hoa_don_sau_thanh_toan."""
    con_lai, kq = round(so_luong, 3), []
    for lo in nhieu(conn, "SELECT ma_lo, ton_lo FROM lo_hang WHERE nguyen_lieu_id = ? AND ton_lo > 0"
                          " AND (trang_thai <> 'Hết hạn' OR han_su_dung >= ?) ORDER BY trang_thai = 'Hết hạn', han_su_dung, ma_lo",
                     (nguyen_lieu_id, ngay_goi or "9999-12-31")):
        co = round(lo["ton_lo"] - (da_dung or {}).get(lo["ma_lo"], 0), 3)
        if co <= 0 or con_lai <= 0:
            continue
        lay = min(co, con_lai)
        kq.append((lo["ma_lo"], round(lay, 3)))
        con_lai = round(con_lai - lay, 3)
    if con_lai > SAI_SO:
        ten = gia_tri(conn, "SELECT ten FROM nguyen_lieu WHERE id = ?", (nguyen_lieu_id,))
        raise vi_pham("QT-KH-08", f"Không đủ tồn lô của {ten}: thiếu {con_lai:g}")
    return kq


def kiem_tra_xuat(conn, theo_nguyen_lieu: dict[int, float], theo_lo: dict[tuple[int, str], float]) -> list[dict]:
    """QT-KH-03: Σ xuất ≤ tồn sổ sách − đang giữ; Σ theo lô ≤ tồn lô. Trả danh sách lỗi (rỗng: hợp lệ)."""
    loi = []
    for nl, sl in theo_nguyen_lieu.items():
        r = mot(conn, "SELECT ten, dvt_kho, ton_so_sach, luong_dang_giu FROM nguyen_lieu WHERE id = ?", (nl,))
        co_the = round(r["ton_so_sach"] - r["luong_dang_giu"], 3)
        if sl > co_the + SAI_SO:
            loi.append({"truong": f"nguyenLieu[{nl}]",
                        "message": f"{r['ten']}: xuất {sl:g} {r['dvt_kho']} vượt tồn sổ sách trừ lượng đang giữ"
                                   f" ({co_the:g}) (QT-KH-03)"})
    for (nl, lo), sl in theo_lo.items():
        ton_lo = gia_tri(conn, "SELECT ton_lo FROM lo_hang WHERE nguyen_lieu_id = ? AND ma_lo = ?", (nl, lo))
        if ton_lo is None:
            loi.append({"truong": f"lo[{lo}]", "message": f"Không có lô {lo}"})
        elif sl > ton_lo + SAI_SO:
            loi.append({"truong": f"lo[{lo}]", "message": f"Lô {lo}: xuất {sl:g} vượt tồn lô {ton_lo:g}"})
    return loi
