"""F1.1.6 Duyệt phụ kiện ngoài bảng giá, F1.1.7 Lịch và giao việc decor, F1.1.8 Thực hiện việc decor,
F1.1.9 Gói decor và vật tư, F1.1.10 Bảng giá phụ kiện (thiết kế CSDL 7.12, QT-BG-10, 12, QT-KH-12)."""
from __future__ import annotations

import secrets

from app.ban.chung import quan_ly_ca_trong_ca, tham_so
from app.ban.dich_vu_dat_ban import cong_phi
from app.chung import cau_hinh, dong_ho, nhat_ky, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, sua, them
from app.chung.kieu import nguoi as kieu_nguoi
from app.chung.loi import khong_du_quyen, khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.tep_anh import kiem_anh
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen


# --------------------------------------------------------------------------- tạo việc decor khi xác nhận (7.12 bước 2.4)
def dung_hang_muc(conn, viec_id: int) -> None:
    """Chép hạng mục mẫu của gói (điền {chu}, {mau}) và thêm mỗi phụ kiện một hạng mục; giữ các hạng mục đã xong."""
    y = mot(conn, "SELECT y.* FROM viec_decor v JOIN yeu_cau_decor y ON y.id = v.yeu_cau_decor_id WHERE v.id = ?", (viec_id,))
    mau = [r["noi_dung"].replace("{chu}", y["chu_the_hien"] or "").replace("{mau}", y["mau_chu_dao"] or "")
           for r in nhieu(conn, "SELECT noi_dung FROM hang_muc_goi_decor WHERE goi_decor_id = ? ORDER BY thu_tu",
                          (y["goi_decor_id"],))]
    phu_kien = [f"Phụ kiện: {r['ten']} × {r['so_luong']}" for r in nhieu(
        conn, "SELECT coalesce(p.ten, x.ten_ngoai_bang_gia) AS ten, x.so_luong FROM yc_decor_phu_kien x"
              " LEFT JOIN phu_kien_decor p ON p.id = x.phu_kien_decor_id WHERE x.yeu_cau_decor_id = ?"
              " AND x.trang_thai_duyet IN ('Không cần duyệt', 'Đã duyệt') ORDER BY x.id", (y["id"],))]
    co = {r["thu_tu"]: r for r in nhieu(conn, "SELECT * FROM hang_muc_decor WHERE viec_decor_id = ?", (viec_id,))}
    for i, nd in enumerate(mau, 1):
        if i not in co:
            them(conn, "hang_muc_decor", {"viec_decor_id": viec_id, "thu_tu": i, "noi_dung": nd})
        elif not co[i]["da_xong"] and co[i]["noi_dung"] != nd:
            conn.execute("UPDATE hang_muc_decor SET noi_dung = ? WHERE id = ?", (nd, co[i]["id"]))
    # Phụ kiện so theo nội dung, không theo thứ tự: phụ kiện duyệt giá muộn phải thêm vào cuối, không đẩy lệch hạng mục đã xong
    con = [r["noi_dung"] for r in nhieu(conn, "SELECT noi_dung FROM hang_muc_decor WHERE viec_decor_id = ?", (viec_id,))]
    for nd in phu_kien:
        if nd in con:
            con.remove(nd)
        else:
            stt = gia_tri(conn, "SELECT coalesce(max(thu_tu), 0) + 1 FROM hang_muc_decor WHERE viec_decor_id = ?", (viec_id,))
            them(conn, "hang_muc_decor", {"viec_decor_id": viec_id, "thu_tu": stt, "noi_dung": nd})
def tao_viec_decor(conn, y_id: int) -> int:
    """Gọi khi yêu cầu decor chuyển Đã xác nhận (sau thu cọc, F1.5.7). conn đang trong giao dịch."""
    v = gia_tri(conn, "SELECT id FROM viec_decor WHERE yeu_cau_decor_id = ?", (y_id,))
    if v is None:
        v = them(conn, "viec_decor", {"yeu_cau_decor_id": y_id})
    dung_hang_muc(conn, v)
    # 7.12 bước 2.3: kiểm tồn vật tư cho ngày tiệc, thiếu thì báo thủ kho
    y = mot(conn, "SELECT * FROM yeu_cau_decor WHERE id = ?", (y_id,))
    from app.kho.dich_vu_phieu_xuat import vat_tu_decor_thieu
    thieu = [f"{x['ten']} {x['thieu']:g} {x['dvt']}" for x in vat_tu_decor_thieu(conn, y_id)]
    if thieu:
        g = y["gio_phai_xong"]
        thong_bao.gui(conn, thong_bao.nguoi_theo_vi_tri(conn, "THU_KHO"), "Thiếu vật tư decor",
                      f"Yêu cầu {y['so_phieu']} ngày {g[8:10]}/{g[5:7]}/{g[:4]} thiếu: {', '.join(thieu)}", "yeu_cau_decor", y_id)
    return v


# --------------------------------------------------------------------------- F1.1.6 duyệt phụ kiện ngoài bảng giá
def phu_kien_cho_duyet(conn) -> list[dict]:
    return [{"id": r["id"], "yeuCauDecor": {"id": r["yeu_cau_decor_id"], "soPhieu": r["so_phieu"]},
             "datBan": {"soPhieu": r["so_dat"], "tenKhach": r["ten_khach"], "gioHen": r["gio_hen"]},
             "ten": r["ten_ngoai_bang_gia"], "soLuong": r["so_luong"]} for r in nhieu(
        conn, "SELECT x.*, y.so_phieu, d.so_phieu AS so_dat, d.ten_khach, d.gio_hen FROM yc_decor_phu_kien x"
              " JOIN yeu_cau_decor y ON y.id = x.yeu_cau_decor_id JOIN dat_ban d ON d.id = y.dat_ban_id"
              " WHERE x.trang_thai_duyet = 'Chờ duyệt' AND y.trang_thai <> 'Đã hủy' ORDER BY d.gio_hen")]


def duyet_phu_kien(conn, ng: NguoiGoi, id_: int, duyet: bool, gia: int | None, nguyen_lieu_id: int | None,
                   so_luong_vat_tu: float | None, ly_do: str | None) -> None:
    with giao_dich(conn):
        x = mot(conn, "SELECT x.*, y.trang_thai AS tt_yc, y.so_phieu FROM yc_decor_phu_kien x"
                      " JOIN yeu_cau_decor y ON y.id = x.yeu_cau_decor_id WHERE x.id = ?", (id_,))
        if x is None:
            raise khong_tim_thay("phụ kiện của yêu cầu decor")
        if x["trang_thai_duyet"] != "Chờ duyệt":
            raise xung_dot(f"Phụ kiện đang {x['trang_thai_duyet']}")
        if x["tt_yc"] == "Đã hủy":
            raise xung_dot(f"Yêu cầu decor {x['so_phieu']} đã hủy, không duyệt phụ kiện nữa", "QT-BG-11")
        bay_gio = dong_ho.bay_gio(conn)
        if duyet:
            if gia is None:
                raise khong_hop_le("Nhập giá phụ kiện", [{"truong": "gia", "message": "Bắt buộc"}])
            if (nguyen_lieu_id is None) != (so_luong_vat_tu is None):
                raise khong_hop_le("Vật tư kho và số lượng vật tư đi cùng nhau")
            conn.execute("UPDATE yc_decor_phu_kien SET trang_thai_duyet = 'Đã duyệt', gia_luc_dat = ?, nguyen_lieu_id = ?,"
                         " so_luong_vat_tu = ?, nguoi_duyet_id = ?, thoi_diem_duyet = ? WHERE id = ?",
                         (gia, nguyen_lieu_id, so_luong_vat_tu, ng.nhan_vien_id, bay_gio, id_))
            cong_phi(conn, x["yeu_cau_decor_id"], gia * x["so_luong"])
            # Đã có việc decor (duyệt giá sau khi thu cọc) thì phụ kiện phải thành hạng mục để người làm thấy
            v = gia_tri(conn, "SELECT id FROM viec_decor WHERE yeu_cau_decor_id = ? AND thoi_diem_bao_xong IS NULL"
                              " AND thoi_diem_hoan_tat IS NULL", (x["yeu_cau_decor_id"],))
            if v:
                dung_hang_muc(conn, v)
        else:
            conn.execute("UPDATE yc_decor_phu_kien SET trang_thai_duyet = 'Từ chối', ly_do_tu_choi = ?, nguoi_duyet_id = ?,"
                         " thoi_diem_duyet = ? WHERE id = ?", (ly_do, ng.nhan_vien_id, bay_gio, id_))
        y = mot(conn, "SELECT * FROM yeu_cau_decor WHERE id = ?", (x["yeu_cau_decor_id"],))
        thong_bao.gui(conn, [y["nguoi_tao_id"]], "Duyệt phụ kiện decor",
                      f"{x['ten_ngoai_bang_gia']} của {y['so_phieu']}: " + (f"duyệt giá {gia:,}đ".replace(",", ".")
                                                                           if duyet else f"từ chối – {ly_do}"),
                      "yeu_cau_decor", y["id"])
        nhat_ky.ghi(conn, ng, "yc_decor_phu_kien", id_, "Duyệt" if duyet else "Từ chối",
                    moi={"gia": gia, "nguyenLieuId": nguyen_lieu_id}, ly_do=ly_do)


# --------------------------------------------------------------------------- F1.1.7 lịch decor
def _viec(conn, v_id: int) -> dict:
    v = mot(conn, "SELECT v.*, y.so_phieu, y.trang_thai AS tt_yc, y.gio_phai_xong, y.gio_bat_dau_chuan_bi, y.chu_the_hien,"
                  " y.mau_chu_dao, y.dip, g.ten AS ten_goi, d.ten_khach, d.gio_hen, d.so_khach, b.ma AS ban"
                  " FROM viec_decor v JOIN yeu_cau_decor y ON y.id = v.yeu_cau_decor_id JOIN goi_decor g ON g.id = y.goi_decor_id"
                  " JOIN dat_ban d ON d.id = y.dat_ban_id LEFT JOIN ban b ON b.id = d.ban_id WHERE v.id = ?", (v_id,))
    if v is None:
        raise khong_tim_thay("việc decor")
    return v


def _co_ca(conn, ngay: str) -> set[int] | None:
    """Người có ca trong ngày; None khi ngày đó chưa xếp lịch (tiệc đặt xa), lúc đó chưa xét được."""
    return {r["nhan_vien_id"] for r in nhieu(conn, "SELECT DISTINCT nhan_vien_id FROM v_phan_ca_khung_gio WHERE ngay = ?",
                                             (ngay,))} or None


def chi_tiet_viec(conn, v_id: int) -> dict:
    v = _viec(conn, v_id)
    bay_gio = dong_ho.bay_gio(conn)
    co_ca = _co_ca(conn, dong_ho.ngay_kd_cua(v["gio_bat_dau_chuan_bi"]))
    from app.kho.dich_vu_phieu_xuat import vat_tu_decor_thieu
    hm = nhieu(conn, "SELECT h.*, nv.ho_ten FROM hang_muc_decor h LEFT JOIN nhan_vien nv ON nv.id = h.nguoi_danh_dau_id"
                     " WHERE h.viec_decor_id = ? ORDER BY h.thu_tu", (v_id,))
    anh = nhieu(conn, "SELECT a.*, nv.ho_ten FROM anh_xac_nhan_decor a JOIN nhan_vien nv ON nv.id = a.nguoi_tai_id"
                      " WHERE a.viec_decor_id = ? ORDER BY a.id", (v_id,))
    xong = sum(h["da_xong"] for h in hm)
    return {"id": v["id"], "yeuCauDecor": {"id": v["yeu_cau_decor_id"], "soPhieu": v["so_phieu"], "trangThai": v["tt_yc"],
                                           "goi": v["ten_goi"], "dip": v["dip"], "chuTheHien": v["chu_the_hien"],
                                           "mauChuDao": v["mau_chu_dao"]},
            "ban": v["ban"], "tenKhach": v["ten_khach"], "gioHen": v["gio_hen"], "soKhach": v["so_khach"],
            "gioBatDauChuanBi": v["gio_bat_dau_chuan_bi"], "gioPhaiXong": v["gio_phai_xong"],
            "thoiDiemBatDau": v["thoi_diem_bat_dau"], "thoiDiemBaoXong": v["thoi_diem_bao_xong"],
            "thoiDiemHoanTat": v["thoi_diem_hoan_tat"],
            "traLai": {"lyDo": v["ly_do_tra_lai"], "thoiDiem": v["thoi_diem_tra_lai"]} if v["ly_do_tra_lai"] else None,
            "phanCong": [{**kieu_nguoi(r["id"], r["ho_ten"]), "coCa": None if co_ca is None else r["id"] in co_ca} for r in nhieu(
                conn, "SELECT nv.id, nv.ho_ten FROM phan_cong_decor p JOIN nhan_vien nv ON nv.id = p.nhan_vien_id"
                      " WHERE p.viec_decor_id = ? ORDER BY nv.ma", (v_id,))],
            "hangMuc": [{"id": h["id"], "thuTu": h["thu_tu"], "noiDung": h["noi_dung"], "daXong": bool(h["da_xong"]),
                         "gioXong": h["gio_xong"], "nguoiDanhDau": kieu_nguoi(h["nguoi_danh_dau_id"], h["ho_ten"])} for h in hm],
            "tienDo": {"xong": xong, "tong": len(hm)},
            "anh": [{"id": a["id"], "duongDan": a["duong_dan"], "thoiDiem": a["thoi_diem_tai"],
                     "nguoiTai": kieu_nguoi(a["nguoi_tai_id"], a["ho_ten"])} for a in anh],
            "thieuVatTu": [] if v["thoi_diem_bat_dau"] else vat_tu_decor_thieu(conn, v["yeu_cau_decor_id"]),
            "baoDo": v["thoi_diem_hoan_tat"] is None and bay_gio >= v["gio_phai_xong"],
            "phieuXuat": mot(conn, "SELECT id, so_phieu AS soPhieu, trang_thai AS trangThai FROM phieu_xuat"
                                   " WHERE viec_decor_id = ? ORDER BY id DESC LIMIT 1", (v_id,))}


def lich(conn, ngay: str) -> list[dict]:
    return [chi_tiet_viec(conn, r["id"]) for r in nhieu(
        conn, "SELECT v.id FROM viec_decor v JOIN yeu_cau_decor y ON y.id = v.yeu_cau_decor_id"
              " WHERE date(y.gio_bat_dau_chuan_bi, '-6 hours') = ? AND y.trang_thai <> 'Đã hủy'"
              " ORDER BY y.gio_bat_dau_chuan_bi", (ngay,))]


def phuc_vu(conn, ngay: str) -> list[dict]:
    """Phục vụ giao được việc decor trong ngày: có ca hôm đó; ngày chưa xếp lịch thì mọi phục vụ đang làm."""
    co_ca = _co_ca(conn, ngay)
    return [kieu_nguoi(r["id"], r["ho_ten"]) for r in nhieu(
        conn, "SELECT n.id, n.ho_ten FROM nhan_vien n JOIN vi_tri v ON v.id = n.vi_tri_id"
              " WHERE v.ma = 'PHUC_VU' AND n.trang_thai = 'Đang làm' ORDER BY n.ho_ten")
            if co_ca is None or r["id"] in co_ca]


def phan_cong(conn, ng: NguoiGoi, v_id: int, nhan_vien_ids: list[int]) -> None:
    v = _viec(conn, v_id)
    if v["thoi_diem_hoan_tat"]:
        raise xung_dot("Việc decor đã hoàn tất")
    if v["tt_yc"] not in ("Đã xác nhận", "Đang làm"):
        raise xung_dot(f"Yêu cầu decor đang {v['tt_yc']}, không giao việc", "QT-BG-12")
    with giao_dich(conn):
        for nv in nhan_vien_ids:
            if gia_tri(conn, "SELECT v.ma FROM nhan_vien nv JOIN vi_tri v ON v.id = nv.vi_tri_id WHERE nv.id = ?"
                             " AND nv.trang_thai = 'Đang làm'", (nv,)) != "PHUC_VU":
                raise vi_pham("QT-BG-12", "Việc decor giao cho phục vụ đang làm")
        cu = {r["nhan_vien_id"] for r in nhieu(conn, "SELECT nhan_vien_id FROM phan_cong_decor WHERE viec_decor_id = ?", (v_id,))}
        ngay = dong_ho.ngay_kd_cua(v["gio_bat_dau_chuan_bi"])
        co_ca = _co_ca(conn, ngay)
        khong_ca = [] if co_ca is None else [gia_tri(conn, "SELECT ho_ten FROM nhan_vien WHERE id = ?", (nv,))
                                             for nv in sorted(set(nhan_vien_ids) - cu - co_ca)]
        if khong_ca:
            raise vi_pham("QT-BG-12", f"{', '.join(khong_ca)} không có ca ngày {ngay[8:10]}/{ngay[5:7]}, chọn phục vụ có ca hôm đó")
        for nv in cu - set(nhan_vien_ids):
            conn.execute("DELETE FROM phan_cong_decor WHERE viec_decor_id = ? AND nhan_vien_id = ?", (v_id, nv))
        for nv in set(nhan_vien_ids) - cu:
            them(conn, "phan_cong_decor", {"viec_decor_id": v_id, "nhan_vien_id": nv})
        thong_bao.gui(conn, set(nhan_vien_ids) - cu, "Việc decor",
                      f"Bạn được giao decor {v['ban']} lúc {v['gio_bat_dau_chuan_bi'][11:16]}, xong trước"
                      f" {v['gio_phai_xong'][11:16]}", "viec_decor", v_id)
        nhat_ky.ghi(conn, ng, "viec_decor", v_id, "Phân công", {"nhanVien": sorted(cu)}, {"nhanVien": nhan_vien_ids})


def hoan_tat(conn, ng: NguoiGoi, v_id: int) -> None:
    v = _viec(conn, v_id)
    with giao_dich(conn):
        if v["thoi_diem_hoan_tat"]:
            raise xung_dot("Việc decor đã hoàn tất")
        if not v["thoi_diem_bao_xong"]:
            raise vi_pham("QT-BG-12", "Nhân viên chưa báo xong")
        if gia_tri(conn, "SELECT count(*) FROM hang_muc_decor WHERE viec_decor_id = ? AND da_xong = 0", (v_id,)):
            raise vi_pham("QT-BG-12", "Còn hạng mục chưa xong")
        if not gia_tri(conn, "SELECT 1 FROM anh_xac_nhan_decor WHERE viec_decor_id = ?", (v_id,)):
            raise vi_pham("QT-BG-12", "Chưa có ảnh phòng sau khi decor")
        bay_gio = dong_ho.bay_gio(conn)
        conn.execute("UPDATE viec_decor SET thoi_diem_hoan_tat = ?, nguoi_xac_nhan_id = ? WHERE id = ?",
                     (bay_gio, ng.nhan_vien_id, v_id))
        conn.execute("UPDATE yeu_cau_decor SET trang_thai = 'Hoàn tất' WHERE id = ?", (v["yeu_cau_decor_id"],))
        nhat_ky.ghi(conn, ng, "viec_decor", v_id, "Hoàn tất", moi={"treHan": bay_gio > v["gio_phai_xong"]})


def tra_lai(conn, ng: NguoiGoi, v_id: int, ly_do: str) -> None:
    v = _viec(conn, v_id)
    with giao_dich(conn):
        conn.execute("UPDATE viec_decor SET ly_do_tra_lai = ?, nguoi_tra_lai_id = ?, thoi_diem_tra_lai = ?,"
                     " thoi_diem_bao_xong = NULL WHERE id = ?", (ly_do, ng.nhan_vien_id, dong_ho.bay_gio(conn), v_id))
        thong_bao.gui(conn, [r["nhan_vien_id"] for r in nhieu(conn, "SELECT nhan_vien_id FROM phan_cong_decor"
                                                                    " WHERE viec_decor_id = ?", (v_id,))],
                      "Việc decor", f"Decor {v['ban']} bị trả lại: {ly_do}", "viec_decor", v_id)
        nhat_ky.ghi(conn, ng, "viec_decor", v_id, "Trả lại", ly_do=ly_do)


# --------------------------------------------------------------------------- F1.1.8 thực hiện việc decor
def _kiem_duoc_giao(conn, ng: NguoiGoi, v_id: int) -> None:
    if co_mot_quyen(conn, ng, "QUAN_LY_CA"):
        return
    if not gia_tri(conn, "SELECT 1 FROM phan_cong_decor WHERE viec_decor_id = ? AND nhan_vien_id = ?", (v_id, ng.nhan_vien_id)):
        raise khong_du_quyen("Bạn không được giao việc decor này")


def viec_cua_toi(conn, ng: NguoiGoi) -> list[dict]:
    return [chi_tiet_viec(conn, r["viec_decor_id"]) for r in nhieu(
        conn, "SELECT p.viec_decor_id FROM phan_cong_decor p JOIN viec_decor v ON v.id = p.viec_decor_id"
              " JOIN yeu_cau_decor y ON y.id = v.yeu_cau_decor_id WHERE p.nhan_vien_id = ? AND v.thoi_diem_hoan_tat IS NULL"
              " AND y.trang_thai IN ('Đã xác nhận', 'Đang làm') ORDER BY y.gio_bat_dau_chuan_bi", (ng.nhan_vien_id,))]


def bat_dau(conn, ng: NguoiGoi, v_id: int) -> None:
    v = _viec(conn, v_id)
    _kiem_duoc_giao(conn, ng, v_id)
    with giao_dich(conn):
        if v["tt_yc"] != "Đã xác nhận" or v["thoi_diem_bat_dau"]:
            raise xung_dot(f"Yêu cầu decor đang {v['tt_yc']}", "QT-BG-12")
        bay_gio = dong_ho.bay_gio(conn)
        conn.execute("UPDATE viec_decor SET thoi_diem_bat_dau = ? WHERE id = ?", (bay_gio, v_id))
        conn.execute("UPDATE yeu_cau_decor SET trang_thai = 'Đang làm' WHERE id = ?", (v["yeu_cau_decor_id"],))
        from app.kho.dich_vu_phieu_xuat import lap_phieu_xuat_decor
        lap_phieu_xuat_decor(conn, v_id, ng)
        nhat_ky.ghi(conn, ng, "viec_decor", v_id, "Bắt đầu")


def danh_dau_hang_muc(conn, ng: NguoiGoi, hm_id: int, xong: bool) -> int:
    h = mot(conn, "SELECT * FROM hang_muc_decor WHERE id = ?", (hm_id,))
    if h is None:
        raise khong_tim_thay("hạng mục decor")
    v = _viec(conn, h["viec_decor_id"])
    _kiem_duoc_giao(conn, ng, v["id"])
    with giao_dich(conn):
        if not v["thoi_diem_bat_dau"] or v["thoi_diem_hoan_tat"]:
            raise xung_dot("Việc decor chưa bắt đầu hoặc đã hoàn tất", "QT-BG-12")
        conn.execute("UPDATE hang_muc_decor SET da_xong = ?, gio_xong = ?, nguoi_danh_dau_id = ? WHERE id = ?",
                     (int(xong), dong_ho.bay_gio(conn) if xong else None, ng.nhan_vien_id if xong else None, hm_id))
    return v["id"]


def tai_anh(conn, ng: NguoiGoi, v_id: int, noi_dung: bytes, kieu: str) -> None:
    v = _viec(conn, v_id)
    _kiem_duoc_giao(conn, ng, v_id)
    ten = f"decor-{v_id}-{secrets.token_hex(4)}{kiem_anh(noi_dung, kieu, 5)}"
    with giao_dich(conn):
        if not v["thoi_diem_bat_dau"] or v["thoi_diem_hoan_tat"]:
            raise xung_dot("Việc decor chưa bắt đầu hoặc đã hoàn tất", "QT-BG-12")
        them(conn, "anh_xac_nhan_decor", {"viec_decor_id": v_id, "duong_dan": f"/api/tep/anh/decor/{ten}",
                                          "thoi_diem_tai": dong_ho.bay_gio(conn), "nguoi_tai_id": ng.nhan_vien_id})
        # Ghi tệp sau cùng trong giao dịch: bị từ chối thì không để lại tệp, ghi tệp lỗi thì không có dòng trỏ vào tệp thiếu
        thu_muc = cau_hinh.lay().thu_muc_anh / "decor"
        thu_muc.mkdir(parents=True, exist_ok=True)
        (thu_muc / ten).write_bytes(noi_dung)


def bao_xong(conn, ng: NguoiGoi, v_id: int) -> None:
    v = _viec(conn, v_id)
    _kiem_duoc_giao(conn, ng, v_id)
    with giao_dich(conn):
        if not v["thoi_diem_bat_dau"] or v["thoi_diem_hoan_tat"] or v["thoi_diem_bao_xong"]:
            raise xung_dot("Việc decor chưa bắt đầu, đã báo xong hoặc đã hoàn tất", "QT-BG-12")
        if gia_tri(conn, "SELECT count(*) FROM hang_muc_decor WHERE viec_decor_id = ? AND da_xong = 0", (v_id,)):
            raise vi_pham("QT-BG-12", "Còn hạng mục chưa đánh dấu xong")
        if not gia_tri(conn, "SELECT 1 FROM anh_xac_nhan_decor WHERE viec_decor_id = ?", (v_id,)):
            raise vi_pham("QT-BG-12", "Tải ít nhất một ảnh phòng sau khi decor")
        conn.execute("UPDATE viec_decor SET thoi_diem_bao_xong = ? WHERE id = ?", (dong_ho.bay_gio(conn), v_id))
        thong_bao.gui(conn, quan_ly_ca_trong_ca(conn), "Việc decor", f"Decor {v['ban']} đã xong, chờ xác nhận hoàn tất",
                      "viec_decor", v_id)
        nhat_ky.ghi(conn, ng, "viec_decor", v_id, "Báo xong")


# --------------------------------------------------------------------------- F1.1.9 gói decor, F1.1.10 phụ kiện
def goi(conn, goi_id: int | None = None) -> list[dict]:
    xong_truoc = tham_so(conn, "PHUT_DECOR_XONG_TRUOC", 30)
    return [{"id": g["id"], "ma": g["ma"], "ten": g["ten"], "noiDung": g["noi_dung"], "gia": g["gia"],
             "datTruocToiThieuGio": g["dat_truoc_toi_thieu_gio"], "thoiGianChuanBiPhut": g["thoi_gian_chuan_bi_phut"],
             "dangDung": bool(g["dang_dung"]),
             "canhBao": ["Thời gian đặt trước tối thiểu ngắn hơn thời gian chuẩn bị cộng"
                         f" {int(xong_truoc)} phút phải xong trước khi khách đến"]
             if g["dat_truoc_toi_thieu_gio"] * 60 < g["thoi_gian_chuan_bi_phut"] + xong_truoc else [],
             "vatTu": [{"nguyenLieuId": r["nguyen_lieu_id"], "ten": r["ten"], "dvt": r["dvt_kho"],
                        "soLuongMoiLan": r["so_luong_moi_lan"]} for r in nhieu(
                 conn, "SELECT t.*, nl.ten, nl.dvt_kho FROM vat_tu_goi t JOIN nguyen_lieu nl ON nl.id = t.nguyen_lieu_id"
                       " WHERE t.goi_decor_id = ? ORDER BY nl.id", (g["id"],))],
             "hangMuc": [r["noi_dung"] for r in nhieu(conn, "SELECT noi_dung FROM hang_muc_goi_decor WHERE goi_decor_id = ?"
                                                           " ORDER BY thu_tu", (g["id"],))]}
            for g in nhieu(conn, "SELECT * FROM goi_decor" + (" WHERE id = ?" if goi_id is not None else "") + " ORDER BY id",
                           (goi_id,) if goi_id is not None else ())]


def ghi_goi(conn, ng: NguoiGoi, goi_id: int | None, d: dict) -> int:
    hm = d.get("hang_muc")
    if hm is not None:
        if not hm:
            raise khong_hop_le("Gói decor cần ít nhất một hạng mục", [{"truong": "hangMuc", "message": "Danh sách rỗng"}])
        if len({x.casefold() for x in hm}) < len(hm):
            raise khong_hop_le("Hạng mục của gói bị trùng tên", [{"truong": "hangMuc", "message": "Trùng tên"}])
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        cu = None
        gt = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items() if k not in ("vat_tu", "hang_muc")}
        if goi_id is None:
            goi_id = them(conn, "goi_decor", {**gt, "tao_boi": ng.nhan_vien_id, "tao_luc": bay_gio})
        else:
            truoc = mot(conn, "SELECT * FROM goi_decor WHERE id = ?", (goi_id,))
            if truoc is None:
                raise khong_tim_thay("gói decor")
            cu = {k: truoc[k] for k in gt}
            sua(conn, "goi_decor", {**gt, "sua_boi": ng.nhan_vien_id, "sua_luc": bay_gio}, "id = ?", (goi_id,))
        if d.get("vat_tu") is not None:
            conn.execute("DELETE FROM vat_tu_goi WHERE goi_decor_id = ?", (goi_id,))
            for x in d["vat_tu"]:
                them(conn, "vat_tu_goi", {"goi_decor_id": goi_id, "nguyen_lieu_id": x["nguyen_lieu_id"],
                                          "so_luong_moi_lan": x["so_luong_moi_lan"]})
        if d.get("hang_muc") is not None:
            conn.execute("DELETE FROM hang_muc_goi_decor WHERE goi_decor_id = ?", (goi_id,))
            for i, nd in enumerate(d["hang_muc"], 1):
                them(conn, "hang_muc_goi_decor", {"goi_decor_id": goi_id, "thu_tu": i, "noi_dung": nd})
        nhat_ky.ghi(conn, ng, "goi_decor", goi_id, "Ghi", cu, d)
    return goi_id


def phu_kien(conn, pk_id: int | None = None) -> list[dict]:
    return [{"id": p["id"], "ma": p["ma"], "ten": p["ten"], "gia": p["gia"], "donVi": p["don_vi"],
             "vatTu": {"nguyenLieuId": p["nguyen_lieu_id"], "ten": p["ten_nl"], "soLuong": p["so_luong_vat_tu"]}
             if p["nguyen_lieu_id"] else None, "dangDung": bool(p["dang_dung"])}
            for p in nhieu(conn, "SELECT p.*, nl.ten AS ten_nl FROM phu_kien_decor p LEFT JOIN nguyen_lieu nl"
                                 " ON nl.id = p.nguyen_lieu_id" + (" WHERE p.id = ?" if pk_id is not None else "") + " ORDER BY p.id",
                           (pk_id,) if pk_id is not None else ())]


def ghi_phu_kien(conn, ng: NguoiGoi, pk_id: int | None, d: dict) -> int:
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        cu = None
        gt = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items()}
        if pk_id is None:
            pk_id = them(conn, "phu_kien_decor", {**gt, "tao_boi": ng.nhan_vien_id, "tao_luc": bay_gio})
        else:
            truoc = mot(conn, "SELECT * FROM phu_kien_decor WHERE id = ?", (pk_id,))
            if truoc is None:
                raise khong_tim_thay("phụ kiện decor")
            cu = {k: truoc[k] for k in gt}
            sua(conn, "phu_kien_decor", {**gt, "sua_boi": ng.nhan_vien_id, "sua_luc": bay_gio}, "id = ?", (pk_id,))
        nhat_ky.ghi(conn, ng, "phu_kien_decor", pk_id, "Ghi", cu, d)
    return pk_id
