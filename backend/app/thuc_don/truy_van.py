"""F1.3 Thực đơn – đọc dữ liệu và dựng đối tượng trả về (thiết kế backend 8)."""
from __future__ import annotations

from app.chung import dong_ho
from app.chung.ket_noi import gia_tri, mot, nhieu
from app.chung.kieu import nguoi
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen
from app.kho import ton_kho


# --------------------------------------------------------------------------- nhóm món
def nhom_mon(conn, nhom_id: int | None = None, dang_dung: bool | None = None) -> list[dict]:
    dk, ts = [], []
    if nhom_id is not None:
        dk.append("n.id = ?"); ts.append(nhom_id)
    if dang_dung is not None:
        dk.append("n.dang_dung = ?"); ts.append(int(dang_dung))
    dong = nhieu(conn, "SELECT n.*, (SELECT count(*) FROM mon m WHERE m.nhom_mon_id = n.id AND m.trang_thai = 'Đang bán')"
                       " AS so_mon_dang_ban FROM nhom_mon n" + (" WHERE " + " AND ".join(dk) if dk else "")
                 + " ORDER BY coalesce(n.thu_tu, 9999), n.id", ts)
    return [{"id": r["id"], "ma": r["ma"], "ten": r["ten"], "loai": r["loai"], "thuTu": r["thu_tu"],
             "hienTrenApp": bool(r["hien_tren_app"]), "dangDung": bool(r["dang_dung"]),
             "soMonDangBan": r["so_mon_dang_ban"]} for r in dong]


def nhom_he_thong(conn) -> list[dict]:
    so = gia_tri(conn, "SELECT count(*) FROM v_ban_chay_hien_hanh") or 0
    return [{"ten": "Bán chạy", "moTa": "Lập sau khi chốt báo cáo ngày", "soMon": so}]


# --------------------------------------------------------------------------- món
_SQL_MON = """
SELECT m.*, n.ten AS ten_nhom, g.gia AS gia_hien_hanh,
       dx.id AS de_xuat_id, dx.phut_de_xuat AS de_xuat_phut
FROM mon m
JOIN nhom_mon n ON n.id = m.nhom_mon_id
LEFT JOIN v_gia_hien_hanh g ON g.mon_id = m.id
LEFT JOIN de_xuat_thoi_gian_chuan dx ON dx.mon_id = m.id AND dx.trang_thai = 'Chờ duyệt'
"""


def _mon_tom_tat(r: dict) -> dict:
    return {
        "id": r["id"], "ma": r["ma"], "ten": r["ten"], "nhomMon": {"id": r["nhom_mon_id"], "ten": r["ten_nhom"]},
        "donViBan": r["don_vi_ban"], "noiCheBien": r["noi_che_bien"], "thoiGianChuanPhut": r["thoi_gian_chuan_phut"],
        "giaHienHanh": r["gia_hien_hanh"], "trangThai": r["trang_thai"], "lyDoTamNgung": r["ly_do_tam_ngung"],
        "coDinhMuc": bool(r["co_dinh_muc"]), "anKhoiBanChay": bool(r["an_khoi_ban_chay"]), "hinhAnh": r["hinh_anh"],
        "deXuatDangCho": {"id": r["de_xuat_id"], "phutDeXuat": r["de_xuat_phut"]} if r["de_xuat_id"] else None,
    }


def ds_mon(conn, nhom_mon_id=None, trang_thai=None, noi_che_bien=None, co_de_xuat_cho=None) -> list[dict]:
    dk, ts = [], []
    if nhom_mon_id is not None:
        dk.append("m.nhom_mon_id = ?"); ts.append(nhom_mon_id)
    if trang_thai:
        dk.append("m.trang_thai = ?"); ts.append(trang_thai)
    else:
        dk.append("m.trang_thai <> 'Ngừng kinh doanh'")
    if noi_che_bien:
        dk.append("m.noi_che_bien = ?"); ts.append(noi_che_bien)
    if co_de_xuat_cho:
        dk.append("dx.id IS NOT NULL")
    return [_mon_tom_tat(r) for r in nhieu(conn, _SQL_MON + " WHERE " + " AND ".join(dk) + " ORDER BY n.thu_tu, m.ma", ts)]


def dem_mon(conn) -> dict:
    kq = {r["ten"]: r["so"] for r in nhieu(
        conn, "SELECT n.ten, count(*) AS so FROM mon m JOIN nhom_mon n ON n.id = m.nhom_mon_id"
              " WHERE m.trang_thai <> 'Ngừng kinh doanh' GROUP BY n.id ORDER BY n.thu_tu")}
    kq["Ngừng kinh doanh"] = gia_tri(conn, "SELECT count(*) FROM mon WHERE trang_thai = 'Ngừng kinh doanh'")
    kq["Đề xuất đang chờ"] = gia_tri(conn, "SELECT count(*) FROM de_xuat_thoi_gian_chuan WHERE trang_thai = 'Chờ duyệt'")
    return kq


def de_xuat(r: dict) -> dict:
    return {
        "id": r["id"], "monId": r["mon_id"], "phutHienTai": r["phut_hien_tai"], "phutDeXuat": r["phut_de_xuat"],
        "lyDo": r["ly_do"], "nguoiDeXuat": nguoi(r["nguoi_de_xuat_id"], r.get("ten_de_xuat")),
        "thoiDiemDeXuat": r["thoi_diem_de_xuat"], "trangThai": r["trang_thai"],
        "nguoiDuyet": nguoi(r["nguoi_duyet_id"], r.get("ten_duyet")), "thoiDiemDuyet": r["thoi_diem_duyet"],
        "lyDoTuChoi": r["ly_do_tu_choi"],
    }


_SQL_DE_XUAT = """
SELECT d.*, a.ho_ten AS ten_de_xuat, b.ho_ten AS ten_duyet FROM de_xuat_thoi_gian_chuan d
JOIN nhan_vien a ON a.id = d.nguoi_de_xuat_id LEFT JOIN nhan_vien b ON b.id = d.nguoi_duyet_id
"""


def mot_de_xuat(conn, de_xuat_id: int) -> dict | None:
    r = mot(conn, _SQL_DE_XUAT + " WHERE d.id = ?", (de_xuat_id,))
    return de_xuat(r) if r else None


def tom_tat_dinh_muc(conn, mon_id: int) -> dict | None:
    dong = nhieu(conn, "SELECT nl.ten, nl.dvt_kho, d.luong_dung FROM v_dinh_muc_hien_hanh d"
                       " JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id WHERE d.mon_id = ? ORDER BY nl.ten", (mon_id,))
    if not dong:
        return None
    return {"soBan": so_ban_da_duyet(conn, mon_id),
            "tomTat": ", ".join(f"{d['ten']} {so_vn(d['luong_dung'])} {d['dvt_kho']}" for d in dong)}


def so_vn(x: float) -> str:
    """0.3 -> '0,3'; 1.0 -> '1'."""
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


def mon_chi_tiet(conn, mon_id: int, nguoi_goi: NguoiGoi) -> dict | None:
    r = mot(conn, _SQL_MON + " WHERE m.id = ?", (mon_id,))
    if r is None:
        return None
    kq = _mon_tom_tat(r)
    ngay = dong_ho.ngay_kd(conn)
    tg = mot(conn, "SELECT count(*) AS so, avg(so_phut) AS tb, sum(tre_han) AS tre FROM v_thoi_gian_ra_mon"
                   " WHERE ngay_kd = ? AND ma = ?", (ngay, r["ma"]))
    gan = mot(conn, _SQL_DE_XUAT + " WHERE d.mon_id = ? AND d.trang_thai = 'Đã duyệt'"
                                   " ORDER BY d.thoi_diem_duyet DESC LIMIT 1", (mon_id,))
    thao_tac = []
    if co_mot_quyen(conn, nguoi_goi, "CHU_QUAN", "QUAN_LY_CA"):
        thao_tac.append("sua")
    if co_mot_quyen(conn, nguoi_goi, "CHU_QUAN"):
        thao_tac += ["kinhDoanhLai"] if r["trang_thai"] == "Ngừng kinh doanh" else ["ngungKinhDoanh"]
        if r["de_xuat_id"]:
            thao_tac.append("duyetDeXuat")
    if co_mot_quyen(conn, nguoi_goi, "BEP_TRUONG") and not r["de_xuat_id"] and r["trang_thai"] != "Ngừng kinh doanh":
        thao_tac.append("deXuatThoiGian")
    kq.update({
        "moTa": r["mo_ta"], "taoLuc": r["tao_luc"],
        "dinhMucHienHanh": tom_tat_dinh_muc(conn, mon_id),
        "soPhanConBan": ton_kho.so_phan_con_ban(conn, mon_id),
        "thoiGianRaMonHomNay": {"soDong": tg["so"], "trungBinhPhut": round(tg["tb"], 1) if tg["tb"] else None,
                                "soTreHan": tg["tre"] or 0},
        "lanDoiThoiGianGanNhat": {"thoiDiem": gan["thoi_diem_duyet"], "tuPhut": gan["phut_hien_tai"],
                                  "denPhut": gan["phut_de_xuat"],
                                  "nguoiDuyet": nguoi(gan["nguoi_duyet_id"], gan["ten_duyet"])} if gan else None,
        "lichSuGia": [{"gia": g["gia"], "hieuLucTu": g["hieu_luc_tu"], "soPhieu": g["so_phieu"]} for g in nhieu(
            conn, "SELECT g.gia, p.hieu_luc_tu, p.so_phieu FROM gia_ban g JOIN phieu_ban_hanh_gia p"
                  " ON p.id = g.phieu_ban_hanh_gia_id WHERE g.mon_id = ? AND p.trang_thai = 'Đã ban hành'"
                  " ORDER BY p.hieu_luc_tu DESC", (mon_id,))],
        "deXuat": [de_xuat(d) for d in nhieu(conn, _SQL_DE_XUAT + " WHERE d.mon_id = ? ORDER BY d.id DESC", (mon_id,))],
        "thaoTacDuocPhep": thao_tac,
    })
    return kq


# --------------------------------------------------------------------------- phiếu ban hành giá
def phieu_gia(conn, phieu_id: int, nguoi_goi: NguoiGoi | None = None, kem_dong: bool = True) -> dict | None:
    r = mot(conn, "SELECT p.*, nv.ho_ten, (SELECT count(*) FROM gia_ban g WHERE g.phieu_ban_hanh_gia_id = p.id) AS so_mon"
                  " FROM phieu_ban_hanh_gia p JOIN nhan_vien nv ON nv.id = p.nguoi_lap_id WHERE p.id = ?", (phieu_id,))
    if r is None:
        return None
    kq = {"id": r["id"], "soPhieu": r["so_phieu"], "hieuLucTu": r["hieu_luc_tu"], "trangThai": r["trang_thai"],
          "lyDo": r["ly_do"], "ghiChu": r["ghi_chu"], "nguoiLap": nguoi(r["nguoi_lap_id"], r["ho_ten"]),
          "soMon": r["so_mon"]}
    if kem_dong:
        dong = nhieu(conn, "SELECT g.id, g.mon_id, g.gia, m.ma, m.ten, m.don_vi_ban, h.gia AS gia_hien_hanh"
                           " FROM gia_ban g JOIN mon m ON m.id = g.mon_id LEFT JOIN v_gia_hien_hanh h ON h.mon_id = g.mon_id"
                           " WHERE g.phieu_ban_hanh_gia_id = ? ORDER BY m.ma", (phieu_id,))
        kq["dong"] = [{"id": d["id"], "monId": d["mon_id"], "ma": d["ma"], "ten": d["ten"], "donViBan": d["don_vi_ban"],
                       "giaHienHanh": d["gia_hien_hanh"], "giaMoi": d["gia"],
                       "chenhLechPhanTram": round((d["gia"] - d["gia_hien_hanh"]) * 100 / d["gia_hien_hanh"], 1)
                       if d["gia_hien_hanh"] else None} for d in dong]
        nhap = r["trang_thai"] == "Nháp" and nguoi_goi is not None and co_mot_quyen(conn, nguoi_goi, "CHU_QUAN")
        kq["thaoTacDuocPhep"] = ["sua", "xoa", "banHanh"] if nhap else []
    return kq


# --------------------------------------------------------------------------- định mức
def so_ban_da_duyet(conn, mon_id: int) -> int:
    return gia_tri(conn, "SELECT count(DISTINCT hieu_luc_tu) FROM dinh_muc WHERE mon_id = ? AND trang_thai = 'Đã duyệt'",
                   (mon_id,)) or 0


def _ban(conn, mon_id: int, dieu_kien: str, ts: tuple, so_ban: int | None) -> dict | None:
    dong = nhieu(conn, "SELECT d.*, nl.ten, nl.loai, nl.dvt_kho, a.ho_ten AS ten_lap, b.ho_ten AS ten_duyet"
                       " FROM dinh_muc d JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id"
                       " JOIN nhan_vien a ON a.id = d.nguoi_lap_id LEFT JOIN nhan_vien b ON b.id = d.nguoi_duyet_id"
                       f" WHERE d.mon_id = ? AND {dieu_kien} ORDER BY nl.ten", (mon_id, *ts))
    if not dong:
        return None
    dau = dong[0]
    cu = {r["nguyen_lieu_id"]: r["luong_dung"] for r in nhieu(
        conn, "SELECT nguyen_lieu_id, luong_dung FROM v_dinh_muc_hien_hanh WHERE mon_id = ?", (mon_id,))}
    return {
        "soBan": so_ban, "hieuLucTu": dau["hieu_luc_tu"], "hieuLucDen": dau["hieu_luc_den"], "trangThai": dau["trang_thai"],
        "nguoiLap": nguoi(dau["nguoi_lap_id"], dau["ten_lap"]),
        "nguoiDuyet": nguoi(dau["nguoi_duyet_id"], dau["ten_duyet"]), "thoiDiemDuyet": dau["thoi_diem_duyet"],
        "lyDoTuChoi": dau["ly_do_tu_choi"],
        "dong": [{"id": r["id"], "nguyenLieuId": r["nguyen_lieu_id"], "ten": r["ten"], "loai": r["loai"],
                  "dvtKho": r["dvt_kho"], "luongDung": r["luong_dung"], "luongBanTruoc": cu.get(r["nguyen_lieu_id"])}
                 for r in dong],
    }


def dinh_muc_cua_mon(conn, mon_id: int) -> dict:
    m = mot(conn, "SELECT id, ma, ten, don_vi_ban, co_dinh_muc FROM mon WHERE id = ?", (mon_id,))
    ban_duyet = [r["hieu_luc_tu"] for r in nhieu(
        conn, "SELECT DISTINCT hieu_luc_tu FROM dinh_muc WHERE mon_id = ? AND trang_thai = 'Đã duyệt' ORDER BY hieu_luc_tu",
        (mon_id,))]
    hien = gia_tri(conn, "SELECT max(hieu_luc_tu) FROM dinh_muc WHERE mon_id = ? AND trang_thai = 'Đã duyệt'"
                         " AND hieu_luc_tu <= (SELECT bay_gio FROM v_bay_gio)", (mon_id,))
    lich_su = [_ban(conn, mon_id, "d.trang_thai = 'Đã duyệt' AND d.hieu_luc_tu = ?", (h,), i + 1)
               for i, h in enumerate(ban_duyet)]
    return {
        "mon": {"id": m["id"], "ma": m["ma"], "ten": m["ten"], "donViBan": m["don_vi_ban"]},
        "banHieuLuc": next((b for b in lich_su if b["hieuLucTu"] == hien), None),
        "banMoi": _ban(conn, mon_id, "d.trang_thai IN ('Nháp', 'Chờ duyệt')", (), len(ban_duyet) + 1),
        "lichSu": lich_su[::-1],
        "biTuChoi": [_ban(conn, mon_id, "d.trang_thai = 'Từ chối' AND d.hieu_luc_tu = ?", (h["hieu_luc_tu"],), None)
                     for h in nhieu(conn, "SELECT DISTINCT hieu_luc_tu FROM dinh_muc WHERE mon_id = ?"
                                          " AND trang_thai = 'Từ chối' ORDER BY hieu_luc_tu DESC", (mon_id,))],
    }


def tong_quan_dinh_muc(conn) -> list[dict]:
    kq = []
    for m in nhieu(conn, "SELECT id, ma, ten, don_vi_ban FROM mon WHERE co_dinh_muc = 1"
                         " AND trang_thai <> 'Ngừng kinh doanh' ORDER BY ma"):
        tt = tom_tat_dinh_muc(conn, m["id"])
        moi = mot(conn, "SELECT trang_thai FROM dinh_muc WHERE mon_id = ? AND trang_thai IN ('Nháp', 'Chờ duyệt') LIMIT 1",
                  (m["id"],))
        so = so_ban_da_duyet(conn, m["id"])
        kq.append({"monId": m["id"], "ma": m["ma"], "ten": m["ten"], "donViBan": m["don_vi_ban"],
                   "soBanHieuLuc": tt["soBan"] if tt else None, "tomTat": tt["tomTat"] if tt else None,
                   "banMoi": {"soBan": so + 1, "trangThai": moi["trang_thai"]} if moi else None})
    return kq


# --------------------------------------------------------------------------- tình trạng bán
def tinh_trang_ban(conn, mon_id: int | None = None, ng: NguoiGoi | None = None) -> list[dict]:
    dk = "m.trang_thai <> 'Ngừng kinh doanh'" + (" AND m.id = ?" if mon_id is not None else "")
    kq = []
    for m in nhieu(conn, f"SELECT m.* FROM mon m JOIN nhom_mon n ON n.id = m.nhom_mon_id WHERE {dk}"
                         " ORDER BY n.thu_tu, m.ma", (mon_id,) if mon_id is not None else ()):
        sp = ton_kho.so_phan_con_ban(conn, m["id"])
        tu = gia_tri(conn, "SELECT thoi_diem FROM nhat_ky_trang_thai_mon WHERE mon_id = ? AND trang_thai_moi = ?"
                           " ORDER BY thoi_diem DESC, id DESC LIMIT 1", (m["id"], m["trang_thai"]))
        tu_dong = m["ly_do_tam_ngung"] in ("Hết tồn", "Lô hết hạn")
        kq.append({"monId": m["id"], "ma": m["ma"], "ten": m["ten"], "noiCheBien": m["noi_che_bien"],
                   "soPhanConBan": sp, "trangThai": m["trang_thai"], "lyDoTamNgung": m["ly_do_tam_ngung"],
                   "tuLuc": tu, "tuDong": tu_dong,
                   "duocMoBanLai": m["trang_thai"] == "Tạm ngưng" and not tu_dong and sp != 0
                   and (ng is None or m["ly_do_tam_ngung"] != "Quản lý ca tạm ngưng" or co_mot_quyen(conn, ng, "QUAN_LY_CA"))})
    return kq
