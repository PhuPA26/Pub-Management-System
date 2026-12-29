"""F1.4.15 Phiếu điều chỉnh kho – đọc và ghi (thiết kế backend 9.16; thiết kế CSDL 7.17)."""
from __future__ import annotations

from app.chung import dong_ho, nhat_ky, so_chung_tu
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.kieu import lam_tron, nguoi
from app.chung.loi import khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen
from app.kho import ton_kho

SAI_SO = 0.0005


# --------------------------------------------------------------------------- số hiện hành của dòng gốc
def _sau_cung(conn, cot: str, dong_id: int, gia: bool) -> dict | None:
    dk = "d.don_gia_sau IS NOT NULL" if gia else "d.don_gia_sau IS NULL"
    return mot(conn, f"SELECT d.* FROM dong_dieu_chinh d JOIN phieu_dieu_chinh p ON p.id = d.phieu_dieu_chinh_id"
                     f" WHERE d.{cot} = ? AND p.trang_thai = 'Đã ghi sổ' AND {dk} ORDER BY d.id DESC LIMIT 1", (dong_id,))


def hien_hanh_nhap(conn, dong_nhap_id: int) -> tuple[float, float]:
    """(số lượng theo ĐVT kho, đơn giá theo ĐVT kho) sau mọi điều chỉnh đã ghi sổ."""
    d = mot(conn, "SELECT so_luong_kho, don_gia, he_so_quy_doi FROM v_dong_nhap WHERE id = ?", (dong_nhap_id,))
    sl = _sau_cung(conn, "dong_nhap_id", dong_nhap_id, False)
    gia = _sau_cung(conn, "dong_nhap_id", dong_nhap_id, True)
    return (round(sl["so_luong_sau"] if sl else d["so_luong_kho"], 3),
            round(gia["don_gia_sau"] if gia else d["don_gia"] / d["he_so_quy_doi"], 4))


def hien_hanh_xuat(conn, dong_xuat_id: int) -> float:
    sl = _sau_cung(conn, "dong_xuat_id", dong_xuat_id, False)
    return round(sl["so_luong_sau"] if sl else gia_tri(conn, "SELECT so_luong FROM dong_xuat WHERE id = ?", (dong_xuat_id,)), 3)


# --------------------------------------------------------------------------- đọc
def phieu(conn, pid: int, ng: NguoiGoi | None = None, kem_dong: bool = True) -> dict | None:
    r = mot(conn, "SELECT p.*, a.ho_ten AS ten_lap, b.ho_ten AS ten_duyet, pn.so_phieu AS so_pn, px.so_phieu AS so_px,"
                  " px.loai AS loai_px, bb.id AS bb_id, bb.so_bien_ban FROM phieu_dieu_chinh p"
                  " JOIN nhan_vien a ON a.id = p.nguoi_lap_id LEFT JOIN nhan_vien b ON b.id = p.nguoi_duyet_id"
                  " LEFT JOIN phieu_nhap pn ON pn.id = p.phieu_nhap_id LEFT JOIN phieu_xuat px ON px.id = p.phieu_xuat_id"
                  " LEFT JOIN dong_kiem_ke dk ON dk.id = p.dong_kiem_ke_id"
                  " LEFT JOIN bien_ban_kiem_ke bb ON bb.id = dk.bien_ban_kiem_ke_id WHERE p.id = ?", (pid,))
    if r is None:
        return None
    goc = ({"loai": "Phiếu nhập", "id": r["phieu_nhap_id"], "so": r["so_pn"]} if r["phieu_nhap_id"] else
           {"loai": r["loai_px"], "id": r["phieu_xuat_id"], "so": r["so_px"]} if r["phieu_xuat_id"] else None)
    kq = {"id": r["id"], "soPhieu": r["so_phieu"], "loai": r["loai"], "trangThai": r["trang_thai"], "chungTuGoc": goc,
          "bienBanKiemKe": {"id": r["bb_id"], "soBienBan": r["so_bien_ban"]} if r["bb_id"] else None,
          "lyDo": r["ly_do"], "ngayKd": r["ngay_kd"], "thoiDiem": r["thoi_diem"],
          "nguoiLap": nguoi(r["nguoi_lap_id"], r["ten_lap"]), "nguoiDuyet": nguoi(r["nguoi_duyet_id"], r["ten_duyet"])}
    if not kem_dong:
        return kq
    dong = []
    for d in nhieu(conn, "SELECT d.*, nl.ten, nl.dvt_kho, dn.he_so_quy_doi, dn.dvt_nhap, dx.gia_von AS gia_von_xuat"
                         " FROM v_dong_dieu_chinh d JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id"
                         " LEFT JOIN dong_nhap dn ON dn.id = d.dong_nhap_id LEFT JOIN dong_xuat dx ON dx.id = d.dong_xuat_id"
                         " WHERE d.phieu_dieu_chinh_id = ? ORDER BY d.id", (pid,)):
        hs = d["he_so_quy_doi"] or 1
        if d["don_gia_sau"] is not None:
            gia_tri_chenh = round(d["so_luong_sau"] * (d["don_gia_sau"] - d["don_gia_truoc"]))
        elif d["dong_nhap_id"]:
            gia_tri_chenh = round(d["thay_doi_ton"] * hien_hanh_nhap(conn, d["dong_nhap_id"])[1])
        elif d["dong_xuat_id"]:
            gia_tri_chenh = round(d["thay_doi_ton"] * d["gia_von_xuat"])
        else:
            gia_tri_chenh = gia_tri(conn, "SELECT gia_tri FROM v_the_kho WHERE id = (SELECT id FROM giao_dich_kho"
                                          " WHERE dong_dieu_chinh_id = ?)", (d["id"],))
        dong.append({
            "id": d["id"], "dongNhapId": d["dong_nhap_id"], "dongXuatId": d["dong_xuat_id"],
            "nguyenLieuId": d["nguyen_lieu_id"], "ten": d["ten"], "dvtKho": d["dvt_kho"], "maLo": d["ma_lo_hieu_luc"],
            "soLuongTruoc": lam_tron(d["so_luong_truoc"]), "soLuongSau": lam_tron(d["so_luong_sau"]),
            "donGiaTruoc": round(d["don_gia_truoc"] * hs) if d["don_gia_truoc"] is not None else None,
            "donGiaSau": round(d["don_gia_sau"] * hs) if d["don_gia_sau"] is not None else None,
            "dvtDonGia": d["dvt_nhap"], "thayDoiTon": lam_tron(d["thay_doi_ton"]), "giaTriChenh": gia_tri_chenh,
            "lyDo": d["ly_do"]})
    kq["dong"] = dong
    kq["thaoTacDuocPhep"] = (["sua", "xoa", "ghiSo"] if r["trang_thai"] == "Nháp" and r["loai"] != "Kiểm kê"
                             and ng is not None and co_mot_quyen(conn, ng, "MAY_KHO") else [])
    return kq


def chung_tu_goc(conn, loai: str) -> list[dict]:
    if loai == "phieu-nhap":
        ds = nhieu(conn, "SELECT p.id, p.so_phieu, p.thoi_diem, n.ten AS ten_ncc FROM phieu_nhap p"
                         " JOIN nha_cung_cap n ON n.id = p.nha_cung_cap_id WHERE p.trang_thai = 'Đã nhập kho'"
                         " ORDER BY p.thoi_diem DESC")
        kq = []
        for p in ds:
            dong = []
            for d in nhieu(conn, "SELECT d.id, d.nguyen_lieu_id, nl.ten, nl.dvt_kho, d.dvt_nhap, d.he_so_quy_doi, d.ma_lo"
                                 " FROM v_dong_nhap d JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id"
                                 " WHERE d.phieu_nhap_id = ? AND d.so_luong_kho > 0 ORDER BY d.id", (p["id"],)):
                sl, gia = hien_hanh_nhap(conn, d["id"])
                dong.append({"dongNhapId": d["id"], "nguyenLieuId": d["nguyen_lieu_id"], "ten": d["ten"], "maLo": d["ma_lo"],
                             "soLuongKho": sl, "dvtKho": d["dvt_kho"], "donGia": round(gia * d["he_so_quy_doi"]),
                             "dvtDonGia": d["dvt_nhap"]})
            if dong:
                kq.append({"loai": "Phiếu nhập", "id": p["id"], "so": p["so_phieu"], "thoiDiem": p["thoi_diem"],
                           "doiTac": p["ten_ncc"], "dong": dong})
        return kq
    kq = []
    for p in nhieu(conn, "SELECT id, so_phieu, loai, thoi_diem_lap FROM phieu_xuat WHERE trang_thai = 'Đã xác nhận'"
                         " AND loai <> 'Xuất vật tư decor' ORDER BY thoi_diem_lap DESC"):
        kq.append({"loai": p["loai"], "id": p["id"], "so": p["so_phieu"], "thoiDiem": p["thoi_diem_lap"], "dong": [
            {"dongXuatId": d["id"], "nguyenLieuId": d["nguyen_lieu_id"], "ten": d["ten"], "maLo": d["ma_lo"],
             "soLuong": hien_hanh_xuat(conn, d["id"]), "dvtKho": d["dvt_kho"], "giaVon": d["gia_von"]}
            for d in nhieu(conn, "SELECT d.*, nl.ten, nl.dvt_kho FROM dong_xuat d JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id"
                                 " WHERE d.phieu_xuat_id = ? ORDER BY d.id", (p["id"],))]})
    return kq


# --------------------------------------------------------------------------- ghi
def _chuan_bi(conn, d: dict) -> list[dict]:
    loi, kq, da_co = [], [], set()
    nhap = d["loai"] == "Sửa phiếu nhập"
    for i, x in enumerate(d["dong"]):
        if (x.get("so_luong_sau") is None) == (x.get("don_gia_sau") is None):
            loi.append({"truong": f"dong[{i}]", "message": "Mỗi dòng sửa đúng một thứ: số lượng hoặc đơn giá"})
            continue
        khoa = (x.get("dong_nhap_id") if nhap else x.get("dong_xuat_id"), x.get("don_gia_sau") is not None)
        if khoa in da_co:       # hai dòng cùng tính từ một số gốc thì tồn bị cộng hai lần
            loi.append({"truong": f"dong[{i}]", "message": "Trùng dòng gốc: mỗi dòng của chứng từ chỉ sửa một lần trên một phiếu"})
            continue
        da_co.add(khoa)
        dvt = mot(conn, f"SELECT n.ten, n.dvt_kho FROM {'dong_nhap' if nhap else 'dong_xuat'} d JOIN nguyen_lieu n"
                        " ON n.id = d.nguyen_lieu_id WHERE d.id = ?", (khoa[0],))
        if dvt and ton_kho.phai_nguyen(dvt["dvt_kho"], x.get("so_luong_sau")):
            loi.append({"truong": f"dong[{i}].soLuongSau", "message": f"{dvt['ten']}: nhập số {dvt['dvt_kho']} nguyên"})
            continue
        if nhap:
            dn = mot(conn, "SELECT d.*, p.trang_thai, v.so_luong_kho FROM dong_nhap d"
                           " JOIN phieu_nhap p ON p.id = d.phieu_nhap_id JOIN v_dong_nhap v ON v.id = d.id"
                           " WHERE d.id = ?", (x.get("dong_nhap_id"),))
            if dn is None or dn["phieu_nhap_id"] != d["phieu_nhap_id"]:
                loi.append({"truong": f"dong[{i}].dongNhapId", "message": "Dòng không thuộc phiếu nhập gốc"})
                continue
            if dn["so_luong_kho"] <= 0:
                loi.append({"truong": f"dong[{i}].dongNhapId",
                            "message": "Dòng hàng đã trả hết nhà cung cấp, không có tồn hoặc giao dịch sổ cái để điều chỉnh (QT-KH-02)."})
                continue
            sl, gia = hien_hanh_nhap(conn, dn["id"])
            if x.get("so_luong_sau") is not None:
                if abs(x["so_luong_sau"] - sl) <= SAI_SO:
                    loi.append({"truong": f"dong[{i}].soLuongSau", "message": "Số lượng đúng bằng số hiện có"})
                    continue
                kq.append({"dong_nhap_id": dn["id"], "so_luong_truoc": sl, "so_luong_sau": x["so_luong_sau"],
                           "ly_do": x.get("ly_do")})
            else:
                gia_moi = round(x["don_gia_sau"] / dn["he_so_quy_doi"], 4)
                if abs(gia_moi - gia) < 1e-6:
                    loi.append({"truong": f"dong[{i}].donGiaSau", "message": "Đơn giá đúng bằng đơn giá hiện có"})
                    continue
                kq.append({"dong_nhap_id": dn["id"], "so_luong_truoc": sl, "so_luong_sau": sl,
                           "don_gia_truoc": gia, "don_gia_sau": gia_moi, "ly_do": x.get("ly_do")})
        else:
            dx = mot(conn, "SELECT * FROM dong_xuat WHERE id = ?", (x.get("dong_xuat_id"),))
            if dx is None or dx["phieu_xuat_id"] != d["phieu_xuat_id"]:
                loi.append({"truong": f"dong[{i}].dongXuatId", "message": "Dòng không thuộc phiếu xuất gốc"})
                continue
            if x.get("don_gia_sau") is not None:
                loi.append({"truong": f"dong[{i}].donGiaSau", "message": "Phiếu xuất chỉ sửa số lượng"})
                continue
            sl = hien_hanh_xuat(conn, dx["id"])
            if abs(x["so_luong_sau"] - sl) <= SAI_SO:
                loi.append({"truong": f"dong[{i}].soLuongSau", "message": "Số lượng đúng bằng số hiện có"})
                continue
            kq.append({"dong_xuat_id": dx["id"], "so_luong_truoc": sl, "so_luong_sau": x["so_luong_sau"],
                       "ly_do": x.get("ly_do")})
    if not d["dong"]:
        loi.append({"truong": "dong", "message": "Phiếu phải có ít nhất một dòng"})
    if loi:
        raise vi_pham("QT-KH-01", "Phiếu điều chỉnh chưa hợp lệ", loi)
    return kq


def _kiem_tra_goc(conn, d: dict) -> None:
    if d["loai"] == "Sửa phiếu nhập":
        if gia_tri(conn, "SELECT trang_thai FROM phieu_nhap WHERE id = ?", (d.get("phieu_nhap_id"),)) != "Đã nhập kho":
            raise vi_pham("QT-KH-01", "Chỉ sửa phiếu nhập đã nhập kho")
        d["phieu_xuat_id"] = None
    else:
        r = mot(conn, "SELECT trang_thai, loai FROM phieu_xuat WHERE id = ?", (d.get("phieu_xuat_id"),))
        if r is None or r["trang_thai"] != "Đã xác nhận" or r["loai"] == "Xuất vật tư decor":
            raise vi_pham("QT-KH-01", "Chỉ sửa phiếu trả nhà cung cấp hoặc phiếu hủy đã xác nhận")
        d["phieu_nhap_id"] = None


def lap(conn, ng: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        _kiem_tra_goc(conn, d)
        dong = _chuan_bi(conn, d)
        bay_gio = dong_ho.bay_gio(conn)
        ngay = dong_ho.ngay_kd_cua(bay_gio)
        pid = them(conn, "phieu_dieu_chinh", {
            "so_phieu": so_chung_tu.cap_so(conn, "ĐC", ngay, "phieu_dieu_chinh"), "loai": d["loai"],
            "phieu_nhap_id": d.get("phieu_nhap_id"), "phieu_xuat_id": d.get("phieu_xuat_id"), "ly_do": d["ly_do"],
            "nguoi_lap_id": ng.nhan_vien_id, "thoi_diem": bay_gio, "ngay_kd": ngay})
        for x in dong:
            them(conn, "dong_dieu_chinh", {"phieu_dieu_chinh_id": pid, **x})
        nhat_ky.ghi(conn, ng, "phieu_dieu_chinh", pid, "Thêm", moi=d)
    return pid


def _nhap(conn, pid: int) -> dict:
    p = mot(conn, "SELECT * FROM phieu_dieu_chinh WHERE id = ?", (pid,))
    if p is None:
        raise khong_tim_thay("phiếu điều chỉnh")
    if p["loai"] == "Kiểm kê":
        raise xung_dot("Phiếu điều chỉnh từ kiểm kê lập tự động khi duyệt, chỉ xem")
    if p["trang_thai"] != "Nháp":
        raise xung_dot("Phiếu đã ghi sổ, không sửa được; lập phiếu điều chỉnh mới", "QT-KH-01")
    return p


def sua(conn, ng: NguoiGoi, pid: int, d: dict) -> None:
    with giao_dich(conn):
        p = _nhap(conn, pid)
        d = {**d, "loai": p["loai"], "phieu_nhap_id": p["phieu_nhap_id"], "phieu_xuat_id": p["phieu_xuat_id"]}
        dong = _chuan_bi(conn, d)
        conn.execute("DELETE FROM dong_dieu_chinh WHERE phieu_dieu_chinh_id = ?", (pid,))
        for x in dong:
            them(conn, "dong_dieu_chinh", {"phieu_dieu_chinh_id": pid, **x})
        conn.execute("UPDATE phieu_dieu_chinh SET ly_do = ? WHERE id = ?", (d["ly_do"], pid))
        nhat_ky.ghi(conn, ng, "phieu_dieu_chinh", pid, "Sửa", moi=d)


def xoa(conn, ng: NguoiGoi, pid: int) -> None:
    with giao_dich(conn):
        p = _nhap(conn, pid)
        dong = nhieu(conn, "SELECT * FROM dong_dieu_chinh WHERE phieu_dieu_chinh_id = ?", (pid,))
        conn.execute("DELETE FROM dong_dieu_chinh WHERE phieu_dieu_chinh_id = ?", (pid,))
        conn.execute("DELETE FROM phieu_dieu_chinh WHERE id = ?", (pid,))
        nhat_ky.ghi(conn, ng, "phieu_dieu_chinh", pid, "Xóa nháp", cu={**p, "dong": dong})


def ghi_so(conn, ng: NguoiGoi, pid: int) -> dict:
    """Thiết kế CSDL 7.17: mỗi dòng sinh đúng một giao dịch Điều chỉnh hoặc Điều chỉnh giá."""
    with giao_dich(conn):
        p = _nhap(conn, pid)
        dong = nhieu(conn, "SELECT * FROM v_dong_dieu_chinh WHERE phieu_dieu_chinh_id = ? ORDER BY id", (pid,))
        if not dong:
            raise vi_pham("QT-KH-01", "Phiếu chưa có dòng nào")
        theo_nl, theo_lo = {}, {}
        for d in dong:
            hien = hien_hanh_nhap(conn, d["dong_nhap_id"]) if d["dong_nhap_id"] else (hien_hanh_xuat(conn, d["dong_xuat_id"]), None)
            khop = abs(hien[0] - d["so_luong_truoc"]) <= SAI_SO and (
                d["don_gia_truoc"] is None or abs(hien[1] - d["don_gia_truoc"]) < 1e-6)
            if not khop:
                raise xung_dot("Chứng từ gốc vừa được điều chỉnh, mở lại phiếu", "QT-KH-01")
            if d["thay_doi_ton"] < 0:
                theo_nl[d["nguyen_lieu_id"]] = theo_nl.get(d["nguyen_lieu_id"], 0) - d["thay_doi_ton"]
                if d["ma_lo_hieu_luc"]:
                    k = (d["nguyen_lieu_id"], d["ma_lo_hieu_luc"])
                    theo_lo[k] = theo_lo.get(k, 0) - d["thay_doi_ton"]
        loi = ton_kho.kiem_tra_xuat(conn, theo_nl, theo_lo)
        if loi:
            raise vi_pham("QT-KH-03", "Điều chỉnh giảm làm tồn nhỏ hơn lượng đang giữ hoặc âm tồn lô", loi)
        conn.execute("UPDATE phieu_dieu_chinh SET trang_thai = 'Đã ghi sổ' WHERE id = ?", (pid,))
        for d in dong:
            if d["don_gia_sau"] is not None:
                ton_kho.ghi_so_cai(conn, nguyen_lieu_id=d["nguyen_lieu_id"], loai="Điều chỉnh giá", so_luong=0,
                                   gia_von=ton_kho.gia_von_hien_tai(conn, d["nguyen_lieu_id"]), ma_lo=d["ma_lo_hieu_luc"],
                                   dong_dieu_chinh_id=d["id"],
                                   gia_tri_dieu_chinh=int(round(d["so_luong_sau"] * (d["don_gia_sau"] - d["don_gia_truoc"]))),
                                   nguoi=ng)
                he_so = gia_tri(conn, "SELECT he_so_quy_doi FROM dong_nhap WHERE id = ?", (d["dong_nhap_id"],))
                conn.execute("UPDATE ncc_nguyen_lieu SET gia_gan_nhat = ? WHERE nguyen_lieu_id = ? AND nha_cung_cap_id ="
                             " (SELECT nha_cung_cap_id FROM phieu_nhap WHERE id = ?)",
                             (int(round(d["don_gia_sau"] * he_so)), d["nguyen_lieu_id"], p["phieu_nhap_id"]))
            else:
                gia_von = (hien_hanh_nhap(conn, d["dong_nhap_id"])[1] if d["dong_nhap_id"] else
                           gia_tri(conn, "SELECT gia_von FROM dong_xuat WHERE id = ?", (d["dong_xuat_id"],)))
                ton_kho.ghi_so_cai(conn, nguyen_lieu_id=d["nguyen_lieu_id"], loai="Điều chỉnh", so_luong=d["thay_doi_ton"],
                                   gia_von=gia_von, ma_lo=d["ma_lo_hieu_luc"], dong_dieu_chinh_id=d["id"], nguoi=ng)
        kq = ton_kho.sau_khi_doi_ton(conn, [d["nguyen_lieu_id"] for d in dong], "Điều chỉnh", ng)
        nhat_ky.ghi(conn, ng, "phieu_dieu_chinh", pid, "Đổi trạng thái", {"trang_thai": "Nháp"}, {"trang_thai": "Đã ghi sổ"})
    return kq
