"""F1.1.2 Phiếu đặt bàn và danh sách chờ, F1.1.5 Đặt phòng VIP kèm yêu cầu decor (thiết kế CSDL 7.12, QT-BG-02, 10, 11)."""
from __future__ import annotations

from app.ban.chung import kiem_quyen_xep, lay_ban, quan_ly_ca_trong_ca, tham_so
from app.chung import dong_ho, nhat_ky, so_chung_tu, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import nguoi as kieu_nguoi
from app.chung.loi import khong_du_quyen, khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen


def lay_dat_ban(conn, id_: int) -> dict:
    d = mot(conn, "SELECT * FROM v_dat_ban WHERE id = ?", (id_,))
    if d is None:
        raise khong_tim_thay("đặt bàn")
    return d


def chi_tiet(conn, id_: int) -> dict:
    d = lay_dat_ban(conn, id_)
    b = mot(conn, "SELECT ma, khu_vuc_id FROM ban WHERE id = ?", (d["ban_id"],)) if d["ban_id"] else None
    y = mot(conn, "SELECT id FROM yeu_cau_decor WHERE dat_ban_id = ?", (id_,))
    return {"id": d["id"], "soPhieu": d["so_phieu"], "loai": d["loai"], "kenh": d["kenh"], "loaiBan": d["loai_ban"],
            "tenKhach": d["ten_khach"], "sdtKhach": d["sdt_khach"], "taiKhoanKhachId": d["tai_khoan_khach_id"],
            "soKhach": d["so_khach"], "gioHen": d["gio_hen"], "ban": b["ma"] if b else None,
            "khuVucMongMuonId": d["khu_vuc_mong_muon_id"], "goiDecorMongMuonId": d["goi_decor_mong_muon_id"],
            "chanTu": d["chan_tu"], "chanDen": d["chan_den"], "trangThai": d["trang_thai"],
            "thoiDiemGui": d["thoi_diem_gui"], "nguoiTiepNhan": d["nguoi_tiep_nhan_id"],
            "nguoiXacNhan": d["nguoi_xac_nhan_id"], "lyDoTuChoi": d["ly_do_tu_choi"], "thoiDiemHuy": d["thoi_diem_huy"],
            "benHuy": d["ben_huy"], "lyDoHuy": d["ly_do_huy"], "ghiChu": d["ghi_chu"],
            "yeuCauDecor": yeu_cau_decor(conn, y["id"]) if y else None}


def danh_sach(conn, ngay: str | None, trang_thai: str | None, loai_ban: str | None, loai: str | None,
              tu_ngay: str | None = None) -> list[dict]:
    dk, ts = [], []
    if ngay:
        dk.append("(date(gio_hen, '-6 hours') = ? OR (trang_thai = 'Chờ xác nhận'))"); ts.append(ngay)
    if tu_ngay:
        dk.append("(date(gio_hen, '-6 hours') >= ? OR trang_thai = 'Chờ xác nhận')"); ts.append(tu_ngay)
    if trang_thai:
        dk.append("trang_thai = ?"); ts.append(trang_thai)
    if loai_ban:
        dk.append("loai_ban = ?"); ts.append(loai_ban)
    if loai:
        dk.append("loai = ?"); ts.append(loai)
    return [chi_tiet(conn, r["id"]) for r in nhieu(
        conn, "SELECT id FROM v_dat_ban" + (" WHERE " + " AND ".join(dk) if dk else "") + " ORDER BY gio_hen, id", ts)]


def _khung(conn, gio_hen: str, chan_tu: str | None = None) -> tuple[str, str]:
    """Khung chặn trùng [chan_tu, chan_den): từ giờ hẹn (hoặc giờ bắt đầu chuẩn bị decor) đến giờ hẹn + 2 giờ."""
    gio = tham_so(conn, "GIO_KHUNG_DAT_TRUNG", 2)
    return chan_tu or gio_hen, dong_ho.cong_phut(gio_hen, gio * 60)


def _kiem_gio_hen(conn, gio_hen: str) -> None:
    if gio_hen <= dong_ho.bay_gio(conn):
        raise khong_hop_le("Giờ hẹn phải sau bây giờ", [{"truong": "gioHen", "message": "Giờ hẹn đã qua"}])


# --------------------------------------------------------------------------- F1.1.2 bàn thường và danh sách chờ
def dat_ban(conn, ng: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        gt = {"loai": d["loai"], "kenh": d["kenh"], "ten_khach": d.get("ten_khach"), "sdt_khach": d.get("sdt_khach"),
              "so_khach": d["so_khach"], "thoi_diem_gui": bay_gio, "nguoi_tiep_nhan_id": ng.nhan_vien_id,
              "nguoi_xac_nhan_id": ng.nhan_vien_id, "thoi_diem_xac_nhan": bay_gio, "ghi_chu": d.get("ghi_chu"),
              "trang_thai": "Chờ đến"}
        if d["loai"] == "Danh sách chờ":
            gt.update({"gio_hen": bay_gio, "loai_ban_yeu_cau": None if d.get("khu_vuc_mong_muon_id") else "Thường",
                       "khu_vuc_mong_muon_id": d.get("khu_vuc_mong_muon_id")})
        else:
            if not d.get("ban_id"):
                raise khong_hop_le("Chọn bàn cho đặt trước", [{"truong": "banId", "message": "Bắt buộc"}])
            b = lay_ban(conn, d["ban_id"])
            if b["loai_xep"] != "Thường":
                raise vi_pham("QT-BG-01", "Phòng VIP đặt ở F1.1.5 (quản lý ca)")
            _kiem_gio_hen(conn, d["gio_hen"])
            tu, den = _khung(conn, d["gio_hen"])
            gt.update({"gio_hen": d["gio_hen"], "ban_id": b["id"], "chan_tu": tu, "chan_den": den})
        id_ = them(conn, "dat_ban", {**gt, "so_phieu": so_chung_tu.cap_so(conn, "DB", dong_ho.ngay_kd_cua(bay_gio), "dat_ban")})
        nhat_ky.ghi(conn, ng, "dat_ban", id_, "Thêm", moi=d)
    return id_


def sua_dat_ban(conn, ng: NguoiGoi, id_: int, d: dict) -> None:
    db = lay_dat_ban(conn, id_)
    kiem_quyen_xep(conn, ng, db["loai_ban"])
    if db["trang_thai"] != "Chờ đến":
        raise xung_dot(f"Đặt bàn đang {db['trang_thai']}", "QT-BG-02")
    with giao_dich(conn):
        gt = {k: d[k] for k in ("so_khach", "ghi_chu", "ten_khach", "sdt_khach") if k in d}
        gio_hen = d.get("gio_hen", db["gio_hen"])
        ban_id = db["ban_id"]
        if "ban_id" in d and d["ban_id"] != db["ban_id"]:
            b = lay_ban(conn, d["ban_id"])
            if b["loai_xep"] != db["loai_ban"]:
                raise vi_pham("QT-BG-01", "Không đổi loại bàn (Thường, VIP) của đặt bàn; hủy và đặt lại")
            ban_id = b["id"]
            gt["ban_id"] = ban_id
            if db["ban_id"]:
                conn.execute("UPDATE ban SET trang_thai = 'Trống' WHERE id = ? AND trang_thai = 'Đã đặt'", (db["ban_id"],))
        if ("gio_hen" in d or "ban_id" in d) and db["loai"] == "Đặt trước":
            _kiem_gio_hen(conn, gio_hen)
            y = mot(conn, "SELECT * FROM yeu_cau_decor WHERE dat_ban_id = ? AND trang_thai <> 'Đã hủy'", (id_,))
            if y and "gio_hen" in d and d["gio_hen"] != db["gio_hen"]:
                raise vi_pham("QT-BG-10", "Đặt phòng có decor: đổi giờ hẹn thì hủy và đặt lại để tính lại giờ chuẩn bị")
            tu, den = _khung(conn, gio_hen, y["gio_bat_dau_chuan_bi"] if y else None)
            gt.update({"gio_hen": gio_hen, "chan_tu": tu, "chan_den": den})
        if gt:
            conn.execute("UPDATE dat_ban SET " + ", ".join(f"{k} = ?" for k in gt) + " WHERE id = ?", (*gt.values(), id_))
        nhat_ky.ghi(conn, ng, "dat_ban", id_, "Sửa", {k: db.get(k) for k in gt}, gt)


def _bao_khach(conn, d: dict, noi_dung: str) -> None:
    if d["tai_khoan_khach_id"]:
        conn.execute("INSERT INTO thong_bao (tai_khoan_khach_id, loai, noi_dung, bang_lien_quan, ban_ghi_lien_quan_id,"
                     " thoi_diem) VALUES (?, 'Đặt bàn', ?, 'dat_ban', ?, ?)",
                     (d["tai_khoan_khach_id"], noi_dung, d["id"], dong_ho.bay_gio(conn)))


def xac_nhan(conn, ng: NguoiGoi, id_: int, ban_id: int, decor: dict | None) -> None:
    """Xác nhận yêu cầu đặt online (Chờ xác nhận → Chờ đến): chọn bàn; phòng VIP có gói decor thì lập yêu cầu decor."""
    db = lay_dat_ban(conn, id_)
    kiem_quyen_xep(conn, ng, db["loai_ban"])
    if db["trang_thai"] != "Chờ xác nhận":
        raise xung_dot(f"Đặt bàn đang {db['trang_thai']}", "QT-KQ-07")
    b = lay_ban(conn, ban_id)
    if b["loai_xep"] != db["loai_ban"]:
        raise vi_pham("QT-BG-01", f"Bàn {b['ma']} không cùng loại với yêu cầu ({db['loai_ban']})")
    if b["so_cho"] < db["so_khach"] and db["loai_ban"] == "VIP":
        raise vi_pham("QT-BG-01", f"Phòng {b['ma']} chỉ {b['so_cho']} chỗ")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        goi = (decor or {}).get("goi_decor_id") or db["goi_decor_mong_muon_id"]
        chan_tu = None
        if goi:
            chan_tu = _gio_decor(conn, db["gio_hen"], goi)[1]
        tu, den = _khung(conn, db["gio_hen"], chan_tu)
        conn.execute("UPDATE dat_ban SET ban_id = ?, loai_ban_yeu_cau = NULL, chan_tu = ?, chan_den = ?, trang_thai = 'Chờ đến',"
                     " nguoi_xac_nhan_id = ?, thoi_diem_xac_nhan = ? WHERE id = ?",
                     (b["id"], tu, den, ng.nhan_vien_id, bay_gio, id_))
        if goi:
            _tao_yeu_cau_decor(conn, ng, {**lay_dat_ban(conn, id_)}, {**(decor or {}), "goi_decor_id": goi})
        _bao_khach(conn, db, f"Đặt bàn {db['so_phieu']} đã được xác nhận: {b['ma']} lúc {db['gio_hen'][11:16]}"
                             f" ngày {db['gio_hen'][8:10]}/{db['gio_hen'][5:7]}")
        nhat_ky.ghi(conn, ng, "dat_ban", id_, "Xác nhận", moi={"ban": b["ma"], "goiDecor": goi})


def tu_choi(conn, ng: NguoiGoi, id_: int, ly_do: str) -> None:
    db = lay_dat_ban(conn, id_)
    kiem_quyen_xep(conn, ng, db["loai_ban"])
    if db["trang_thai"] != "Chờ xác nhận":
        raise xung_dot(f"Đặt bàn đang {db['trang_thai']}", "QT-KQ-07")
    with giao_dich(conn):
        conn.execute("UPDATE dat_ban SET trang_thai = 'Bị từ chối', ly_do_tu_choi = ?, nguoi_xac_nhan_id = ?,"
                     " thoi_diem_xac_nhan = ? WHERE id = ?", (ly_do, ng.nhan_vien_id, dong_ho.bay_gio(conn), id_))
        _bao_khach(conn, db, f"Rất tiếc, đặt bàn {db['so_phieu']} không nhận được: {ly_do}")
        nhat_ky.ghi(conn, ng, "dat_ban", id_, "Từ chối", ly_do=ly_do)


def _xu_ly_coc_khi_huy(conn, y: dict, gio_hen: str, bay_gio: str, ben_huy: str) -> str | None:
    """QT-BG-11: hủy từ 24 giờ trước giờ đến thì cọc chờ phiếu hoàn (F1.5.8); hủy muộn thì cọc chuyển doanh thu."""
    t = mot(conn, "SELECT * FROM phieu_thu_coc WHERE yeu_cau_decor_id = ? AND trang_thai = 'Đang giữ'", (y["id"],))
    if t is None:
        return None
    moc = dong_ho.cong_phut(gio_hen, -tham_so(conn, "GIO_HUY_HOAN_COC", 24) * 60)
    if ben_huy != "Hệ thống" and bay_gio <= moc:
        thong_bao.gui(conn, [t["thu_ngan_id"]] + quan_ly_ca_trong_ca(conn), "Hoàn cọc",
                      f"Khách hủy {y['so_phieu']} trước {int(tham_so(conn, 'GIO_HUY_HOAN_COC', 24))} giờ: lập phiếu hoàn cọc"
                      f" {t['so_phieu']}", "phieu_thu_coc", t["id"])
        return "Chờ hoàn cọc"
    conn.execute("UPDATE phieu_thu_coc SET trang_thai = 'Đã chuyển doanh thu', ngay_kd_ghi_doanh_thu = ? WHERE id = ?",
                 (dong_ho.ngay_kd_cua(bay_gio), t["id"]))
    return "Chuyển doanh thu"


def huy(conn, ng: NguoiGoi | None, id_: int, ly_do: str, ben_huy: str) -> dict:
    """Hủy đặt bàn (khách báo hủy, nhân viên hủy, hoặc hệ thống hủy khi quá hạn cọc). Gọi trong hoặc ngoài giao dịch."""
    db = lay_dat_ban(conn, id_)
    if ng is not None and ben_huy != "Khách app":
        kiem_quyen_xep(conn, ng, db["loai_ban"])
    if db["trang_thai"] not in ("Chờ xác nhận", "Chờ đến"):
        raise xung_dot(f"Đặt bàn đang {db['trang_thai']}", "QT-BG-02")
    ben = "Khách" if ben_huy in ("Khách", "Khách app") else ben_huy

    def _lam() -> dict:
        bay_gio = dong_ho.bay_gio(conn)
        conn.execute("UPDATE dat_ban SET trang_thai = 'Đã hủy', thoi_diem_huy = ?, ben_huy = ?, ly_do_huy = ? WHERE id = ?",
                     (bay_gio, ben, ly_do, id_))
        if db["ban_id"]:
            conn.execute("UPDATE ban SET trang_thai = 'Trống' WHERE id = ? AND trang_thai = 'Đã đặt'", (db["ban_id"],))
        coc = None
        y = mot(conn, "SELECT * FROM yeu_cau_decor WHERE dat_ban_id = ? AND trang_thai <> 'Đã hủy'", (id_,))
        if y:
            if y["trang_thai"] in ("Đang làm", "Hoàn tất"):
                raise vi_pham("QT-BG-11", "Decor đã bắt đầu, không hủy đặt phòng")
            conn.execute("UPDATE yeu_cau_decor SET trang_thai = 'Đã hủy' WHERE id = ?", (y["id"],))
            coc = _xu_ly_coc_khi_huy(conn, y, db["gio_hen"], bay_gio, ben)
        nhat_ky.ghi(conn, ng, "dat_ban", id_, "Hủy", ly_do=ly_do, moi={"benHuy": ben, "coc": coc})
        if ben != "Khách":
            _bao_khach(conn, db, f"Đặt bàn {db['so_phieu']} đã bị hủy: {ly_do}")
        return {"coc": coc}

    if conn.in_transaction:
        return _lam()
    with giao_dich(conn):
        return _lam()


def khong_den(conn, ng: NguoiGoi, id_: int) -> dict:
    """Phòng VIP có cọc quá giờ hẹn + 60 phút, quản lý ca đã liên hệ khách: xác nhận Không đến, cọc chuyển doanh thu."""
    db = lay_dat_ban(conn, id_)
    kiem_quyen_xep(conn, ng, db["loai_ban"])
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        if db["trang_thai"] != "Chờ đến":
            raise xung_dot(f"Đặt bàn đang {db['trang_thai']}", "QT-BG-02")
        phut = tham_so(conn, "PHUT_GIU_PHONG_VIP_CO_COC" if db["loai_ban"] == "VIP" else "PHUT_GIU_DAT_BAN",
                       60 if db["loai_ban"] == "VIP" else 15)
        if bay_gio < dong_ho.cong_phut(db["gio_hen"], phut):
            raise vi_pham("QT-BG-02", f"Chưa quá giờ hẹn {int(phut)} phút")
        conn.execute("UPDATE dat_ban SET trang_thai = 'Không đến' WHERE id = ?", (id_,))
        if db["ban_id"]:
            conn.execute("UPDATE ban SET trang_thai = 'Trống' WHERE id = ? AND trang_thai = 'Đã đặt'", (db["ban_id"],))
        coc = None
        y = mot(conn, "SELECT * FROM yeu_cau_decor WHERE dat_ban_id = ? AND trang_thai NOT IN ('Đã hủy', 'Hoàn tất')", (id_,))
        if y:
            conn.execute("UPDATE yeu_cau_decor SET trang_thai = 'Đã hủy' WHERE id = ?", (y["id"],))
            coc = _xu_ly_coc_khi_huy(conn, y, db["gio_hen"], bay_gio, "Hệ thống")
        nhat_ky.ghi(conn, ng, "dat_ban", id_, "Không đến", moi={"coc": coc})
    return {"coc": coc}


# --------------------------------------------------------------------------- F1.1.5 phòng VIP và yêu cầu decor
def _gio_decor(conn, gio_hen: str, goi_id: int) -> tuple[str, str, dict]:
    g = mot(conn, "SELECT * FROM goi_decor WHERE id = ?", (goi_id,))
    if g is None or not g["dang_dung"]:
        raise vi_pham("QT-BG-10", "Gói decor không có hoặc đã ngừng dùng")
    xong = dong_ho.cong_phut(gio_hen, -tham_so(conn, "PHUT_DECOR_XONG_TRUOC", 30))
    return xong, dong_ho.cong_phut(xong, -g["thoi_gian_chuan_bi_phut"]), g


def _phi(conn, y_id: int) -> int:
    goi = gia_tri(conn, "SELECT g.gia FROM yeu_cau_decor y JOIN goi_decor g ON g.id = y.goi_decor_id WHERE y.id = ?", (y_id,))
    pk = gia_tri(conn, "SELECT coalesce(sum(so_luong * gia_luc_dat), 0) FROM yc_decor_phu_kien WHERE yeu_cau_decor_id = ?"
                       " AND trang_thai_duyet IN ('Không cần duyệt', 'Đã duyệt')", (y_id,))
    return goi + pk


def tien_coc(conn, phi: int) -> int:
    return int(round(phi * tham_so(conn, "TY_LE_COC_DECOR", 50) / 100.0))


def tinh_lai_phi(conn, y_id: int) -> tuple[int, int]:
    """Cập nhật phí decor; còn Chờ cọc thì tiền cọc theo phí mới (trg_yeu_cau_decor_coc_sua). Trả (phí cũ, phí mới)."""
    y = mot(conn, "SELECT * FROM yeu_cau_decor WHERE id = ?", (y_id,))
    phi = _phi(conn, y_id)
    if y["trang_thai"] == "Chờ cọc":
        conn.execute("UPDATE yeu_cau_decor SET phi_decor = ?, tien_coc = ? WHERE id = ?", (phi, tien_coc(conn, phi), y_id))
    else:
        conn.execute("UPDATE yeu_cau_decor SET phi_decor = ? WHERE id = ?", (phi, y_id))
    return y["phi_decor"], phi


def _them_phu_kien(conn, y_id: int, phu_kien: list[dict]) -> int:
    cho = 0
    for p in phu_kien:
        if p.get("phu_kien_decor_id"):
            pk = mot(conn, "SELECT * FROM phu_kien_decor WHERE id = ? AND dang_dung = 1", (p["phu_kien_decor_id"],))
            if pk is None:
                raise khong_hop_le("Phụ kiện không có trong bảng giá hoặc đã ngừng dùng")
            them(conn, "yc_decor_phu_kien", {"yeu_cau_decor_id": y_id, "phu_kien_decor_id": pk["id"], "so_luong": p["so_luong"],
                                             "gia_luc_dat": pk["gia"], "trang_thai_duyet": "Không cần duyệt"})
        elif p.get("ten_ngoai_bang_gia"):
            them(conn, "yc_decor_phu_kien", {"yeu_cau_decor_id": y_id, "ten_ngoai_bang_gia": p["ten_ngoai_bang_gia"],
                                             "so_luong": p["so_luong"], "gia_luc_dat": 0, "trang_thai_duyet": "Chờ duyệt"})
            cho += 1
        else:
            raise khong_hop_le("Phụ kiện cần mã trong bảng giá hoặc tên phụ kiện ngoài bảng giá")
    return cho


def _tao_yeu_cau_decor(conn, ng: NguoiGoi, db: dict, d: dict) -> int:
    xong, bat_dau, g = _gio_decor(conn, db["gio_hen"], d["goi_decor_id"])
    bay_gio = dong_ho.bay_gio(conn)
    if bat_dau <= bay_gio:
        raise vi_pham("QT-BG-10", "Không còn đủ thời gian chuẩn bị decor trước giờ khách đến")
    han_coc = min(dong_ho.cong_phut(bay_gio, 24 * 60), bat_dau)
    y_id = them(conn, "yeu_cau_decor", {
        "so_phieu": so_chung_tu.cap_so(conn, "YCD", dong_ho.ngay_kd_cua(bay_gio), "yeu_cau_decor"),
        "dat_ban_id": db["id"], "goi_decor_id": g["id"], "dip": d.get("dip"), "chu_the_hien": d.get("chu_the_hien"),
        "mau_chu_dao": d.get("mau_chu_dao"), "ghi_chu": d.get("ghi_chu_decor"), "gio_phai_xong": xong,
        "gio_bat_dau_chuan_bi": bat_dau, "phi_decor": g["gia"], "tien_coc": tien_coc(conn, g["gia"]), "han_coc": han_coc,
        "trang_thai": "Chờ cọc", "nguoi_tao_id": ng.nhan_vien_id, "thoi_diem_tao": bay_gio})
    cho = _them_phu_kien(conn, y_id, d.get("phu_kien") or [])
    tinh_lai_phi(conn, y_id)
    if cho:
        thong_bao.gui(conn, thong_bao.nguoi_co_vai_tro(conn, "CHU_QUAN"), "Chờ duyệt",
                      f"Yêu cầu decor có {cho} phụ kiện ngoài bảng giá chờ duyệt giá", "yeu_cau_decor", y_id)
    return y_id


def dat_phong(conn, ng: NguoiGoi, d: dict) -> int:
    b = lay_ban(conn, d["ban_id"])
    if b["loai_xep"] != "VIP":
        raise vi_pham("QT-BG-01", f"{b['ma']} không phải phòng VIP")
    kiem_quyen_xep(conn, ng, "VIP")
    _kiem_gio_hen(conn, d["gio_hen"])
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        chan_tu = _gio_decor(conn, d["gio_hen"], d["goi_decor_id"])[1] if d.get("goi_decor_id") else None
        tu, den = _khung(conn, d["gio_hen"], chan_tu)
        id_ = them(conn, "dat_ban", {
            "so_phieu": so_chung_tu.cap_so(conn, "DP", dong_ho.ngay_kd_cua(bay_gio), "dat_ban"), "loai": "Đặt trước",
            "kenh": d["kenh"], "ten_khach": d["ten_khach"], "sdt_khach": d["sdt_khach"], "so_khach": d["so_khach"],
            "gio_hen": d["gio_hen"], "ban_id": b["id"], "chan_tu": tu, "chan_den": den, "trang_thai": "Chờ đến",
            "thoi_diem_gui": bay_gio, "nguoi_tiep_nhan_id": ng.nhan_vien_id, "nguoi_xac_nhan_id": ng.nhan_vien_id,
            "thoi_diem_xac_nhan": bay_gio, "ghi_chu": d.get("ghi_chu")})
        if d.get("goi_decor_id"):
            _tao_yeu_cau_decor(conn, ng, lay_dat_ban(conn, id_), d)
        nhat_ky.ghi(conn, ng, "dat_ban", id_, "Thêm", moi=d)
    return id_


def yeu_cau_decor(conn, y_id: int) -> dict:
    y = mot(conn, "SELECT y.*, g.ma AS ma_goi, g.ten AS ten_goi FROM yeu_cau_decor y JOIN goi_decor g ON g.id = y.goi_decor_id"
                  " WHERE y.id = ?", (y_id,))
    if y is None:
        raise khong_tim_thay("yêu cầu decor")
    pk = nhieu(conn, "SELECT x.*, p.ten AS ten_pk, p.don_vi FROM yc_decor_phu_kien x LEFT JOIN phu_kien_decor p"
                     " ON p.id = x.phu_kien_decor_id WHERE x.yeu_cau_decor_id = ? ORDER BY x.id", (y_id,))
    coc = mot(conn, "SELECT * FROM phieu_thu_coc WHERE yeu_cau_decor_id = ? ORDER BY id DESC LIMIT 1", (y_id,))
    v = mot(conn, "SELECT id FROM viec_decor WHERE yeu_cau_decor_id = ?", (y_id,))
    return {"id": y["id"], "soPhieu": y["so_phieu"], "datBanId": y["dat_ban_id"],
            "goi": {"id": y["goi_decor_id"], "ma": y["ma_goi"], "ten": y["ten_goi"]}, "dip": y["dip"],
            "chuTheHien": y["chu_the_hien"], "mauChuDao": y["mau_chu_dao"], "ghiChu": y["ghi_chu"],
            "gioPhaiXong": y["gio_phai_xong"], "gioBatDauChuanBi": y["gio_bat_dau_chuan_bi"], "phiDecor": y["phi_decor"],
            "tienCoc": y["tien_coc"], "hanCoc": y["han_coc"], "trangThai": y["trang_thai"],
            "phuKien": [{"id": x["id"], "phuKienDecorId": x["phu_kien_decor_id"], "ten": x["ten_pk"] or x["ten_ngoai_bang_gia"],
                         "ngoaiBangGia": x["phu_kien_decor_id"] is None, "soLuong": x["so_luong"], "gia": x["gia_luc_dat"],
                         "trangThaiDuyet": x["trang_thai_duyet"], "lyDoTuChoi": x["ly_do_tu_choi"]} for x in pk],
            "phieuThuCoc": {"id": coc["id"], "soPhieu": coc["so_phieu"], "soTien": coc["so_tien"],
                            "trangThai": coc["trang_thai"]} if coc else None,
            "viecDecorId": v["id"] if v else None,
            "lichSuDoi": [{"thoiDiem": r["thoi_diem"], "noiDung": r["noi_dung_doi"], "phiTruoc": r["phi_truoc"],
                           "phiSau": r["phi_sau"], "nguoiSua": kieu_nguoi(r["nguoi_sua_id"], r["ho_ten"])} for r in nhieu(
                conn, "SELECT l.*, nv.ho_ten FROM lich_su_doi_decor l JOIN nhan_vien nv ON nv.id = l.nguoi_sua_id"
                      " WHERE l.yeu_cau_decor_id = ? ORDER BY l.id", (y_id,))]}


def sua_yeu_cau_decor(conn, ng: NguoiGoi, y_id: int, d: dict) -> None:
    """Đổi yêu cầu trước giờ bắt đầu chuẩn bị (7.12 bước 3): ghi lịch sử, tính lại phí, cập nhật hạng mục chưa xong."""
    if not co_mot_quyen(conn, ng, "QUAN_LY_CA"):
        raise khong_du_quyen()
    y = mot(conn, "SELECT * FROM yeu_cau_decor WHERE id = ?", (y_id,))
    if y is None:
        raise khong_tim_thay("yêu cầu decor")
    with giao_dich(conn):
        if y["trang_thai"] not in ("Chờ cọc", "Đã xác nhận") or dong_ho.bay_gio(conn) >= y["gio_bat_dau_chuan_bi"]:
            raise vi_pham("YC-BG-10", "Chỉ đổi yêu cầu decor trước giờ bắt đầu chuẩn bị")
        doi = []
        for k, ten in (("dip", "dịp"), ("chu_the_hien", "chữ"), ("mau_chu_dao", "màu"), ("ghi_chu", "ghi chú")):
            if k in d and d[k] != y[k]:
                doi.append(f"{ten}: {y[k] or '—'} → {d[k] or '—'}")
                conn.execute(f"UPDATE yeu_cau_decor SET {k} = ? WHERE id = ?", (d[k], y_id))
        if d.get("phu_kien_them"):
            _them_phu_kien(conn, y_id, d["phu_kien_them"])
            doi.append("thêm " + ", ".join(f"{p.get('ten_ngoai_bang_gia') or 'phụ kiện ' + str(p.get('phu_kien_decor_id'))}"
                                           f" × {p['so_luong']}" for p in d["phu_kien_them"]))
        if not doi:
            return
        cu, moi = tinh_lai_phi(conn, y_id)
        them(conn, "lich_su_doi_decor", {"yeu_cau_decor_id": y_id, "thoi_diem": dong_ho.bay_gio(conn),
                                         "noi_dung_doi": "; ".join(doi), "phi_truoc": cu, "phi_sau": moi,
                                         "nguoi_sua_id": ng.nhan_vien_id})
        v = gia_tri(conn, "SELECT id FROM viec_decor WHERE yeu_cau_decor_id = ?", (y_id,))
        if v:
            from app.ban.dich_vu_decor import dung_hang_muc
            dung_hang_muc(conn, v)
