"""F1.4.10 Biên bản kiểm kê – đọc và ghi (thiết kế backend 9.11; thiết kế CSDL 7.10)."""
from __future__ import annotations

from datetime import date, timedelta

from app.chung import dong_ho, nhat_ky, so_chung_tu, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import lam_tron, nguoi
from app.chung.loi import khong_du_quyen, khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen
from app.kho import ton_kho

SAI_SO = 0.0005


def _tham_so(conn, ma: str, mac_dinh: float) -> float:
    v = gia_tri(conn, "SELECT gia_tri FROM tham_so WHERE ma = ?", (ma,))
    return float(v) if v is not None else mac_dinh


def nguong(conn) -> dict:
    return {"tyLe": _tham_so(conn, "NGUONG_KK_TY_LE", 2), "giaTri": int(_tham_so(conn, "NGUONG_KK_GIA_TRI", 200000))}


def _la_vai(conn, nv_id: int, vai: str) -> bool:
    return bool(gia_tri(conn, "SELECT 1 FROM v_nhan_vien_vai_tro WHERE nhan_vien_id = ? AND vai_tro = ?", (nv_id, vai)))


def can_chu_quan(conn, d: dict) -> bool:
    return bool(d["vuot_nguong"]) or _la_vai(conn, d["nguoi_dem_id"], "QUAN_LY_CA")


def duoc_duyet_boi(conn, d: dict, ng: NguoiGoi) -> bool:
    if d["trang_thai"] != "Chờ duyệt" or ng.nhan_vien_id == d["nguoi_dem_id"]:
        return False
    return co_mot_quyen(conn, ng, "CHU_QUAN") or (not can_chu_quan(conn, d) and co_mot_quyen(conn, ng, "QUAN_LY_CA"))


# --------------------------------------------------------------------------- đọc
def _dong(conn, d: dict, ng: NguoiGoi | None) -> dict:
    dc = mot(conn, "SELECT id, so_phieu FROM phieu_dieu_chinh WHERE dong_kiem_ke_id = ?", (d["id"],))
    return {
        "id": d["id"], "nguyenLieuId": d["nguyen_lieu_id"], "ten": d["ten"], "dvtKho": d["dvt_kho"], "maLo": d["ma_lo"],
        "tonSoSach": lam_tron(d["ton_so_sach"]), "luongDaRaMon": lam_tron(d["luong_da_ra_mon"]),
        "soThucTe": lam_tron(d["so_thuc_te"]), "chenhLech": lam_tron(d["chenh_lech"]),
        "giaTriChenhLech": d["gia_tri_chenh_lech"], "vuotNguong": bool(d["vuot_nguong"]), "lyDo": d["ly_do"],
        "nguoiDem": nguoi(d["nguoi_dem_id"], d["ten_dem"]), "thoiDiemDem": d["thoi_diem_dem"],
        "trangThai": d["trang_thai"], "canChuQuanDuyet": d["trang_thai"] is not None and can_chu_quan(conn, d),
        "nguoiDuyet": nguoi(d["nguoi_duyet_id"], d["ten_duyet"]), "thoiDiemDuyet": d["thoi_diem_duyet"],
        "lyDoTuChoi": d["ly_do_tu_choi"], "phieuDieuChinh": {"id": dc["id"], "soPhieu": dc["so_phieu"]} if dc else None,
        "duocDuyetBoiToi": bool(ng) and duoc_duyet_boi(conn, d, ng),
    }


_SQL_DONG = ("SELECT d.*, nl.ten, nl.dvt_kho, a.ho_ten AS ten_dem, b.ho_ten AS ten_duyet FROM v_dong_kiem_ke d"
             " JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id JOIN nhan_vien a ON a.id = d.nguoi_dem_id"
             " LEFT JOIN nhan_vien b ON b.id = d.nguoi_duyet_id")


def bien_ban(conn, bb_id: int, ng: NguoiGoi | None = None, loc: str = "tat-ca", kem_dong: bool = True) -> dict | None:
    r = mot(conn, "SELECT b.*, a.ho_ten AS ten_lap, c.ho_ten AS ten_ra_soat FROM bien_ban_kiem_ke b"
                  " JOIN nhan_vien a ON a.id = b.nguoi_lap_id LEFT JOIN nhan_vien c ON c.id = b.nguoi_ra_soat_id"
                  " WHERE b.id = ?", (bb_id,))
    if r is None:
        return None
    dong = [_dong(conn, d, ng) for d in nhieu(conn, _SQL_DONG + " WHERE d.bien_ban_kiem_ke_id = ? ORDER BY nl.ten, d.ma_lo",
                                              (bb_id,))]
    tom_tat = {"tatCa": len(dong), "coChenhLech": sum(1 for d in dong if d["trangThai"] is not None),
               "choDuyet": sum(d["trangThai"] == "Chờ duyệt" for d in dong),
               "choToiDuyet": sum(d["duocDuyetBoiToi"] for d in dong),
               "choChuQuan": sum(d["trangThai"] == "Chờ duyệt" and d["canChuQuanDuyet"] for d in dong),
               "daDuyet": sum(d["trangThai"] == "Đã duyệt" for d in dong),
               "demLai": sum(d["trangThai"] == "Đếm lại" for d in dong)}
    kq = {"id": r["id"], "soBienBan": r["so_bien_ban"], "ngayKd": r["ngay_kd"], "loai": r["loai"],
          "thoiDiemBatDau": r["thoi_diem_bat_dau"], "nguoiLap": nguoi(r["nguoi_lap_id"], r["ten_lap"]),
          "nguoiRaSoat": nguoi(r["nguoi_ra_soat_id"], r["ten_ra_soat"]), "thoiDiemRaSoat": r["thoi_diem_ra_soat"],
          "nguong": nguong(conn), "tomTat": tom_tat}
    if kem_dong:
        loc_ham = {"tat-ca": lambda d: True, "co-chenh-lech": lambda d: d["trangThai"] is not None,
                   "cho-toi-duyet": lambda d: d["duocDuyetBoiToi"],
                   "cho-chu-quan": lambda d: d["trangThai"] == "Chờ duyệt" and d["canChuQuanDuyet"],
                   "da-duyet": lambda d: d["trangThai"] == "Đã duyệt"}[loc]
        kq["dong"] = [d for d in dong if loc_ham(d)]
    return kq


def danh_sach_can_dem(conn, loai: str) -> list[dict]:
    if loai == "Giữa ca":
        return []
    bay_gio = dong_ho.bay_gio(conn)
    dk = "kiem_ke_hang_ngay = 1 AND dang_dung = 1" if loai == "Cuối ngày" else "dang_dung = 1"
    kq = []
    for n in nhieu(conn, f"SELECT * FROM nguyen_lieu WHERE {dk} ORDER BY ten"):
        lo = [{"maLo": l["ma_lo"], "hanSuDung": l["han_su_dung"], "tonLo": lam_tron(l["ton"])} for l in nhieu(
            conn, "SELECT l.ma_lo, l.han_su_dung, coalesce(sum(g.so_luong), 0) AS ton FROM lo_hang l"
                  " LEFT JOIN giao_dich_kho g ON g.nguyen_lieu_id = l.nguyen_lieu_id AND g.ma_lo = l.ma_lo"
                  " AND g.thoi_diem <= ? WHERE l.nguyen_lieu_id = ? GROUP BY l.ma_lo HAVING ton > 0"
                  " ORDER BY l.han_su_dung", (bay_gio, n["id"]))]
        kq.append({"nguyenLieuId": n["id"], "ten": n["ten"], "dvtKho": n["dvt_kho"],
                   "tonSoSach": lam_tron(ton_den(conn, n["id"], None, bay_gio)),
                   "luongDaRaMon": lam_tron(da_ra_mon(conn, n["id"])), "lo": lo})
    return kq


# --------------------------------------------------------------------------- ghi
def lap(conn, ng: NguoiGoi, loai: str, ngay_kd: str | None) -> int:
    with giao_dich(conn):
        ngay = ngay_kd or dong_ho.ngay_kd(conn)
        if ngay > dong_ho.ngay_kd(conn):
            raise khong_hop_le("Ngày kiểm kê chưa đến")
        if loai == "Cuối ngày":
            cu = gia_tri(conn, "SELECT so_bien_ban FROM bien_ban_kiem_ke WHERE ngay_kd = ? AND loai = ?", (ngay, loai))
            if cu:
                raise xung_dot(f"Ngày này đã có biên bản cuối ngày {cu}; đếm tiếp trên biên bản đó", "QT-KH-04")
        id_ = them(conn, "bien_ban_kiem_ke", {
            "so_bien_ban": so_chung_tu.cap_so(conn, "KK", ngay, "bien_ban_kiem_ke", "so_bien_ban"), "ngay_kd": ngay,
            "loai": loai, "thoi_diem_bat_dau": dong_ho.bay_gio(conn), "nguoi_lap_id": ng.nhan_vien_id})
        nhat_ky.ghi(conn, ng, "bien_ban_kiem_ke", id_, "Thêm", moi={"loai": loai, "ngayKd": ngay})
    return id_


def ton_den(conn, nl_id: int, ma_lo: str | None, den: str) -> float:
    """Tồn theo sổ cái đến một giờ (trg_dong_kiem_ke_anh_chup_*, QT-KH-04, KT-39).

    Không đọc cache nguyen_lieu.ton_so_sach / lo_hang.ton_lo: dữ liệu mẫu có chứng từ sau giờ giả lập.
    """
    return round(gia_tri(conn, "SELECT coalesce(sum(so_luong), 0) FROM giao_dich_kho WHERE nguyen_lieu_id = ?"
                               " AND (? IS NULL OR ma_lo = ?) AND thoi_diem <= ?", (nl_id, ma_lo, ma_lo, den)), 3)


def da_ra_mon(conn, nl_id: int) -> float:
    """Lượng đã lấy khỏi kho cho món chưa thanh toán: còn trong tồn sổ sách nhưng không còn trên kệ để đếm (QT-KH-04)."""
    return gia_tri(conn, "SELECT coalesce(sum(g.luong_con_giu), 0) FROM v_giu_ton g JOIN dong_order d ON d.id = g.dong_order_id"
                         " WHERE g.nguyen_lieu_id = ? AND d.trang_thai IN ('Đang làm', 'Đã xong', 'Đã phục vụ')", (nl_id,))


def _chup(conn, nl_id: int, ma_lo: str | None, bay_gio: str) -> tuple[float, float]:
    """Ảnh chụp tồn sổ sách (hoặc tồn lô) lúc đếm và lượng đang giữ đã ra món (thiết kế CSDL 7.10)."""
    if ma_lo:
        if not gia_tri(conn, "SELECT 1 FROM lo_hang WHERE nguyen_lieu_id = ? AND ma_lo = ?", (nl_id, ma_lo)):
            raise khong_hop_le(f"Không có lô {ma_lo}")
        return ton_den(conn, nl_id, ma_lo, bay_gio), 0.0
    return ton_den(conn, nl_id, None, bay_gio), da_ra_mon(conn, nl_id)


def _khoa_so_dem(conn, bb: dict, bay_gio: str) -> str | None:
    """Vì sao biên bản không nhận số đếm mới; dòng bị trả về Đếm lại thì vẫn đếm lại được."""
    if bb["nguoi_ra_soat_id"]:
        return "Biên bản đã rà soát xong"
    if bb["loai"] == "Giữa ca":
        return None
    if dong_ho.da_chot_bao_cao(conn, bb["ngay_kd"]):
        return "Báo cáo của ngày này đã chốt"
    if bb["loai"] == "Cuối ngày" and bay_gio >= f"{date.fromisoformat(bb['ngay_kd']) + timedelta(days=1)} 02:00:00":
        return "Danh sách đóng quán đã khóa lúc 02:00"
    return None


def _ban_dang_giu(conn, nl_id: int) -> str:
    return ", ".join(f"{r['ma'] or 'order ' + str(r['oid'])} ({r['sl']:g})" for r in nhieu(
        conn, "SELECT o.id AS oid, b.ma, round(sum(g.luong_con_giu), 3) AS sl FROM v_giu_ton g JOIN dong_order d"
              " ON d.id = g.dong_order_id JOIN don_goi_mon o ON o.id = d.don_goi_mon_id LEFT JOIN ban b ON b.id = o.ban_id"
              " WHERE g.nguyen_lieu_id = ? AND g.luong_con_giu > 0 GROUP BY o.id ORDER BY b.ma", (nl_id,)))


def nhap_so_dem(conn, ng: NguoiGoi, bb_id: int, dong: list[dict]) -> None:
    with giao_dich(conn):
        bb = mot(conn, "SELECT * FROM bien_ban_kiem_ke WHERE id = ?", (bb_id,))
        if bb is None:
            raise khong_tim_thay("biên bản kiểm kê")
        bay_gio = dong_ho.bay_gio(conn)
        khoa = _khoa_so_dem(conn, bb, bay_gio)
        if khoa and not all(gia_tri(
                conn, "SELECT trang_thai FROM dong_kiem_ke WHERE bien_ban_kiem_ke_id = ? AND nguyen_lieu_id = ? AND ma_lo IS ?",
                (bb_id, d["nguyen_lieu_id"], d.get("ma_lo"))) == "Đếm lại" for d in dong):
            raise xung_dot(f"{khoa}, không nhận số đếm mới", "QT-NV-04")
        ng_kk = nguong(conn)
        loi, can_duyet = [], []
        for i, d in enumerate(dong):
            nl = mot(conn, "SELECT * FROM nguyen_lieu WHERE id = ?", (d["nguyen_lieu_id"],))
            if nl is None:
                loi.append({"truong": f"dong[{i}].nguyenLieuId", "message": "Không có nguyên liệu"})
                continue
            if d.get("ma_lo") and nl["loai"] != "Có hạn sử dụng":
                loi.append({"truong": f"dong[{i}].maLo", "message": f"{nl['ten']} không quản lý theo lô"})
                continue
            if ton_kho.phai_nguyen(nl["dvt_kho"], d["so_thuc_te"]):
                raise khong_hop_le("Số đếm không hợp lệ", [{"truong": f"dong[{i}].soThucTe",
                                                            "message": f"{nl['ten']}: nhập số {nl['dvt_kho']} nguyên"}])
            if gia_tri(conn, "SELECT 1 FROM dong_kiem_ke WHERE bien_ban_kiem_ke_id = ? AND nguyen_lieu_id = ?"
                             " AND (ma_lo IS NULL) <> ?", (bb_id, nl["id"], int(not d.get("ma_lo")))):
                loi.append({"truong": f"dong[{i}].maLo", "message": f"{nl['ten']} đã đếm {'cả mặt hàng' if d.get('ma_lo') else 'theo lô'}"
                                                                     " trên biên bản này, không đếm thêm cách khác"})
                continue
            ton, ra_mon = _chup(conn, nl["id"], d.get("ma_lo"), bay_gio)
            chenh = round(d["so_thuc_te"] - (ton - ra_mon), 3)
            gia_tri_chenh = int(round(chenh * nl["gia_von_binh_quan"]))
            vuot = abs(chenh) > ng_kk["tyLe"] / 100 * ton + SAI_SO or abs(gia_tri_chenh) > ng_kk["giaTri"]
            if abs(chenh) > SAI_SO and not d.get("ly_do"):
                loi.append({"truong": f"dong[{i}].lyDo", "message": f"{nl['ten']} lệch {chenh:g}: ghi lý do"})
                continue
            cu = mot(conn, "SELECT * FROM dong_kiem_ke WHERE bien_ban_kiem_ke_id = ? AND nguyen_lieu_id = ? AND ma_lo IS ?",
                     (bb_id, nl["id"], d.get("ma_lo")))
            gt = {"ton_so_sach": ton, "luong_da_ra_mon": ra_mon, "so_thuc_te": d["so_thuc_te"],
                  "gia_tri_chenh_lech": gia_tri_chenh, "vuot_nguong": int(vuot), "ly_do": d.get("ly_do"),
                  "nguoi_dem_id": ng.nhan_vien_id, "thoi_diem_dem": bay_gio}
            if cu is None:
                dong_id = them(conn, "dong_kiem_ke", {"bien_ban_kiem_ke_id": bb_id, "nguyen_lieu_id": nl["id"],
                                                      "ma_lo": d.get("ma_lo"), **gt,
                                                      "trang_thai": "Chờ duyệt" if abs(chenh) > SAI_SO else None})
            elif cu["trang_thai"] == "Đã duyệt":
                loi.append({"truong": f"dong[{i}]", "message": f"{nl['ten']}: dòng đã duyệt, không sửa"})
                continue
            elif cu["trang_thai"] == "Đếm lại":
                if cu["nguoi_duyet_id"] == ng.nhan_vien_id:
                    loi.append({"truong": f"dong[{i}]", "message": "Người trả về đếm lại không tự đếm lại dòng này"})
                    continue
                dong_id = cu["id"]
                conn.execute("UPDATE dong_kiem_ke SET " + ", ".join(f"{k} = ?" for k in gt)
                             + ", trang_thai = 'Chờ duyệt', nguoi_duyet_id = NULL, thoi_diem_duyet = NULL WHERE id = ?",
                             (*gt.values(), dong_id))
            else:
                if cu["nguoi_dem_id"] != ng.nhan_vien_id:
                    loi.append({"truong": f"dong[{i}]", "message": f"{nl['ten']}: dòng do người khác đếm"})
                    continue
                dong_id = cu["id"]
                # đếm nhầm: dòng không lệch ghi lại số lệch thì chờ duyệt như dòng mới (9.11 bước 1)
                gt["trang_thai"] = cu["trang_thai"] or ("Chờ duyệt" if abs(chenh) > SAI_SO else None)
                conn.execute("UPDATE dong_kiem_ke SET " + ", ".join(f"{k} = ?" for k in gt) + " WHERE id = ?",
                             (*gt.values(), dong_id))
            if abs(chenh) > SAI_SO:
                can_duyet.append((dong_id, nl["ten"], vuot))
        if loi:
            raise vi_pham("QT-KH-04", "Có dòng kiểm kê chưa hợp lệ", loi)
        for dong_id, ten, vuot in can_duyet:
            ds = thong_bao.nguoi_co_vai_tro(conn, "CHU_QUAN") if vuot or co_mot_quyen(conn, ng, "QUAN_LY_CA") \
                else thong_bao.nguoi_theo_vi_tri(conn, "QUAN_LY_CA", chi_trong_ca=True)
            thong_bao.gui(conn, [x for x in ds if x != ng.nhan_vien_id], "Chờ duyệt",
                          f"Kiểm kê {bb['so_bien_ban']}: {ten} có chênh lệch chờ duyệt", "dong_kiem_ke", dong_id)
        nhat_ky.ghi(conn, ng, "bien_ban_kiem_ke", bb_id, "Sửa", moi={"dong": dong}, ly_do="Nhập số đếm")


def _chon_lo_dieu_chinh(conn, nl_id: int, chenh: float) -> list[tuple[str, float, float]]:
    """Đếm cả nguyên liệu hàng có hạn: lệch âm trừ lô hết hạn trước; lệch dương cộng vào lô hạn xa nhất.
    Trả [(ma_lo, ton_lo, thay_doi)]."""
    if chenh < 0:
        kq, con = [], -chenh
        for l in nhieu(conn, "SELECT ma_lo, ton_lo FROM lo_hang WHERE nguyen_lieu_id = ? AND ton_lo > 0"
                             " ORDER BY han_su_dung, ma_lo", (nl_id,)):
            lay = min(l["ton_lo"], con)
            if lay > 0:
                kq.append((l["ma_lo"], l["ton_lo"], -round(lay, 3)))
                con = round(con - lay, 3)
            if con <= SAI_SO:
                break
        if con > SAI_SO:
            raise vi_pham("QT-KH-04", "Tồn các lô không đủ để trừ phần lệch")
        return kq
    l = mot(conn, "SELECT ma_lo, ton_lo FROM lo_hang WHERE nguyen_lieu_id = ? ORDER BY han_su_dung DESC, ma_lo DESC LIMIT 1",
            (nl_id,))
    if l is None:
        raise vi_pham("QT-KH-04", "Nguyên liệu chưa có lô để cộng phần lệch")
    return [(l["ma_lo"], l["ton_lo"], round(chenh, 3))]


def duyet(conn, ng: NguoiGoi, dong_id: int) -> None:
    """Thiết kế CSDL 7.10, phần duyệt: lập phiếu điều chỉnh Kiểm kê và ghi sổ cái."""
    with giao_dich(conn):
        d = mot(conn, "SELECT d.*, nl.loai, nl.ten, nl.ton_so_sach AS ton_hien, nl.luong_dang_giu, nl.gia_von_binh_quan,"
                      " b.ngay_kd AS ngay_bb, b.so_bien_ban FROM v_dong_kiem_ke d JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id"
                      " JOIN bien_ban_kiem_ke b ON b.id = d.bien_ban_kiem_ke_id WHERE d.id = ?", (dong_id,))
        if d is None:
            raise khong_tim_thay("dòng kiểm kê")
        if d["trang_thai"] != "Chờ duyệt":
            raise xung_dot(f"Dòng đang {d['trang_thai'] or 'không lệch'}", "QT-KH-04")
        if ng.nhan_vien_id == d["nguoi_dem_id"]:
            raise vi_pham("QT-KH-04", "Không duyệt dòng do chính mình đếm")
        if can_chu_quan(conn, d) and not co_mot_quyen(conn, ng, "CHU_QUAN"):
            raise khong_du_quyen("Chênh lệch vượt ngưỡng: dòng này phải do chủ quán duyệt")
        chenh = round(d["chenh_lech"], 3)
        bay_gio = dong_ho.bay_gio(conn)
        if abs(chenh) <= SAI_SO:
            conn.execute("UPDATE dong_kiem_ke SET trang_thai = 'Đã duyệt', nguoi_duyet_id = ?, thoi_diem_duyet = ? WHERE id = ?",
                         (ng.nhan_vien_id, bay_gio, dong_id))
            return
        trung = gia_tri(conn, "SELECT p.so_phieu FROM dong_kiem_ke k JOIN phieu_dieu_chinh p ON p.dong_kiem_ke_id = k.id"
                              " WHERE k.nguyen_lieu_id = ? AND k.id <> ? AND p.trang_thai = 'Đã ghi sổ' AND p.thoi_diem BETWEEN ? AND ?"
                              " AND (k.ma_lo IS NULL OR ? IS NULL OR k.ma_lo = ?)",
                        (d["nguyen_lieu_id"], dong_id, d["thoi_diem_dem"], bay_gio, d["ma_lo"], d["ma_lo"]))
        if trung:
            raise vi_pham("QT-KH-04", f"{d['ten']} đã được điều chỉnh theo {trung} sau lần đếm này; trả về đếm lại để không trừ tồn hai lần")
        if d["ton_hien"] + chenh < d["luong_dang_giu"] - SAI_SO:
            thieu = round(d["luong_dang_giu"] - d["ton_hien"] - chenh, 3)
            raise vi_pham("QT-KH-04", f"Tồn sau điều chỉnh thiếu {thieu:g} so với lượng đang giữ; xử lý các dòng order đang giữ"
                                      f" trước: {_ban_dang_giu(conn, d['nguyen_lieu_id'])}")
        if d["ma_lo"]:
            ton_lo = gia_tri(conn, "SELECT ton_lo FROM lo_hang WHERE nguyen_lieu_id = ? AND ma_lo = ?",
                             (d["nguyen_lieu_id"], d["ma_lo"]))
            if ton_lo + chenh < -SAI_SO:
                raise vi_pham("QT-KH-04", f"Tồn lô {d['ma_lo']} không đủ để trừ phần lệch")
            dong_dc = [(None, ton_lo, chenh)]
        elif d["loai"] == "Có hạn sử dụng":
            dong_dc = _chon_lo_dieu_chinh(conn, d["nguyen_lieu_id"], chenh)
        else:
            dong_dc = [(None, d["ton_hien"], chenh)]
        ngay = dong_ho.ngay_kd_cua(bay_gio)
        so = so_chung_tu.cap_so(conn, "ĐC", ngay, "phieu_dieu_chinh")
        pdc = them(conn, "phieu_dieu_chinh", {
            "so_phieu": so, "loai": "Kiểm kê", "dong_kiem_ke_id": dong_id, "ly_do": d["ly_do"],
            "nguoi_lap_id": ng.nhan_vien_id, "nguoi_duyet_id": ng.nhan_vien_id, "thoi_diem": bay_gio, "ngay_kd": ngay})
        ids = []
        for ma_lo, truoc, thay in dong_dc:
            ids.append((them(conn, "dong_dieu_chinh", {
                "phieu_dieu_chinh_id": pdc, "ma_lo": ma_lo if not d["ma_lo"] else None,
                "so_luong_truoc": round(truoc, 3), "so_luong_sau": round(truoc + thay, 3)}), ma_lo or d["ma_lo"], thay))
        conn.execute("UPDATE phieu_dieu_chinh SET trang_thai = 'Đã ghi sổ' WHERE id = ?", (pdc,))
        for dc_id, ma_lo, thay in ids:
            ton_kho.ghi_so_cai(conn, nguyen_lieu_id=d["nguyen_lieu_id"], loai="Điều chỉnh", so_luong=thay,
                               gia_von=d["gia_von_binh_quan"], ma_lo=ma_lo, dong_dieu_chinh_id=dc_id, nguoi=ng)
        conn.execute("UPDATE dong_kiem_ke SET trang_thai = 'Đã duyệt', nguoi_duyet_id = ?, thoi_diem_duyet = ? WHERE id = ?",
                     (ng.nhan_vien_id, bay_gio, dong_id))
        if gia_tri(conn, "SELECT trang_thai FROM bao_cao_ngay WHERE ngay_kd = ?", (d["ngay_bb"],)) == "Đã chốt" \
                and ngay > d["ngay_bb"]:
            them(conn, "ghi_chu_bao_cao", {"ngay_kd": d["ngay_bb"], "ngay_kd_phat_sinh": ngay,
                                           "loai_chung_tu": "Phiếu điều chỉnh", "so_chung_tu": so,
                                           "noi_dung": f"Duyệt chênh lệch kiểm kê {d['so_bien_ban']}: {d['ten']} {chenh:g}",
                                           "thoi_diem": bay_gio, "nguoi_ghi_id": ng.nhan_vien_id})
        ton_kho.sau_khi_doi_ton(conn, [d["nguyen_lieu_id"]], "Điều chỉnh", ng)
        nhat_ky.ghi(conn, ng, "dong_kiem_ke", dong_id, "Đổi trạng thái", {"trang_thai": "Chờ duyệt"},
                    {"trang_thai": "Đã duyệt", "phieuDieuChinh": so})


def tu_choi(conn, ng: NguoiGoi, dong_id: int, ly_do: str) -> None:
    with giao_dich(conn):
        d = mot(conn, "SELECT * FROM dong_kiem_ke WHERE id = ?", (dong_id,))
        if d is None:
            raise khong_tim_thay("dòng kiểm kê")
        if d["trang_thai"] != "Chờ duyệt":
            raise xung_dot(f"Dòng đang {d['trang_thai'] or 'không lệch'}", "QT-KH-04")
        if ng.nhan_vien_id == d["nguoi_dem_id"]:
            raise vi_pham("QT-KH-04", "Không trả về dòng do chính mình đếm")
        conn.execute("UPDATE dong_kiem_ke SET trang_thai = 'Đếm lại', nguoi_duyet_id = ?, thoi_diem_duyet = ?,"
                     " ly_do_tu_choi = ? WHERE id = ?", (ng.nhan_vien_id, dong_ho.bay_gio(conn), ly_do, dong_id))
        thong_bao.gui(conn, [d["nguoi_dem_id"]], "Chờ duyệt", f"Dòng kiểm kê bị trả về đếm lại: {ly_do}",
                      "dong_kiem_ke", dong_id)
        nhat_ky.ghi(conn, ng, "dong_kiem_ke", dong_id, "Đổi trạng thái", {"trang_thai": "Chờ duyệt"},
                    {"trang_thai": "Đếm lại"}, ly_do)


def ra_soat(conn, ng: NguoiGoi, bb_id: int) -> None:
    with giao_dich(conn):
        bb = mot(conn, "SELECT * FROM bien_ban_kiem_ke WHERE id = ?", (bb_id,))
        if bb is None:
            raise khong_tim_thay("biên bản kiểm kê")
        if bb["nguoi_ra_soat_id"]:
            raise xung_dot("Biên bản đã rà soát")
        if not gia_tri(conn, "SELECT count(*) FROM dong_kiem_ke WHERE bien_ban_kiem_ke_id = ?", (bb_id,)):
            raise vi_pham("QT-KH-04", "Biên bản chưa có số đếm nào để rà soát")
        con = {r["trang_thai"]: r["n"] for r in nhieu(
            conn, "SELECT trang_thai, count(*) AS n FROM dong_kiem_ke WHERE bien_ban_kiem_ke_id = ?"
                  " AND trang_thai IN ('Chờ duyệt', 'Đếm lại') GROUP BY trang_thai", (bb_id,))}
        if con:
            raise vi_pham("QT-KH-04", "Chưa rà soát xong được: còn " + ", ".join(f"{n} dòng {tt.lower()}" for tt, n in con.items()))
        conn.execute("UPDATE bien_ban_kiem_ke SET nguoi_ra_soat_id = ?, thoi_diem_ra_soat = ? WHERE id = ?",
                     (ng.nhan_vien_id, dong_ho.bay_gio(conn), bb_id))
        from app.nhan_vien import dong_quan
        dong_quan.danh_dau_xong(conn, ng.nhan_vien_id, "Kiểm kê", bb["ngay_kd"])
        nhat_ky.ghi(conn, ng, "bien_ban_kiem_ke", bb_id, "Đổi trạng thái", moi={"raSoat": True})
