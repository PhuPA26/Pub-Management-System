"""F1.4.3 Đề nghị nhập, F1.4.4 Phiếu nhập kho – xử lý ghi (thiết kế backend 9.3, 9.4; thiết kế CSDL 7.9)."""
from __future__ import annotations

from app.chung import dong_ho, nhat_ky, so_chung_tu, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.loi import khong_du_quyen, khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi
from app.kho import ton_kho, truy_van


# --------------------------------------------------------------------------- 9.3 đề nghị nhập
def _ghi_dong_de_nghi(conn, dn_id: int, dong: list[dict]) -> None:
    if not dong:
        raise khong_hop_le("Đề nghị phải có ít nhất một nguyên liệu")
    if len({d["nguyen_lieu_id"] for d in dong}) != len(dong):
        raise khong_hop_le("Mỗi nguyên liệu một dòng")
    conn.execute("DELETE FROM dong_de_nghi_nhap WHERE phieu_de_nghi_nhap_id = ?", (dn_id,))
    for d in dong:
        if not gia_tri(conn, "SELECT 1 FROM nguyen_lieu WHERE id = ? AND dang_dung = 1", (d["nguyen_lieu_id"],)):
            raise khong_hop_le(f"Nguyên liệu {d['nguyen_lieu_id']} không có hoặc đã ngừng dùng")
        them(conn, "dong_de_nghi_nhap", {"phieu_de_nghi_nhap_id": dn_id, "nguyen_lieu_id": d["nguyen_lieu_id"],
                                         "so_luong": d["so_luong"], "ghi_chu": d.get("ghi_chu")})


def lap_de_nghi(conn, nguoi: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        ngay = dong_ho.ngay_kd(conn)
        if d["ngay_can_hang"] < ngay:
            raise khong_hop_le("Ngày cần hàng đã qua")
        id_ = them(conn, "phieu_de_nghi_nhap", {
            "so_phieu": so_chung_tu.cap_so(conn, "DN", ngay, "phieu_de_nghi_nhap"), "nguoi_lap_id": nguoi.nhan_vien_id,
            "thoi_diem_lap": dong_ho.bay_gio(conn), "ngay_can_hang": d["ngay_can_hang"], "trang_thai": "Mới",
            "ghi_chu": d.get("ghi_chu")})
        _ghi_dong_de_nghi(conn, id_, d["dong"])
        thong_bao.gui(conn, thong_bao.nguoi_theo_vi_tri(conn, "THU_KHO"), "Chờ duyệt",
                      f"Đề nghị nhập mới của {nguoi.ho_ten}, cần ngày {d['ngay_can_hang']}", "phieu_de_nghi_nhap", id_)
        nhat_ky.ghi(conn, nguoi, "phieu_de_nghi_nhap", id_, "Thêm", moi=d)
    return id_


def _de_nghi(conn, dn_id: int) -> dict:
    r = mot(conn, "SELECT * FROM phieu_de_nghi_nhap WHERE id = ?", (dn_id,))
    if r is None:
        raise khong_tim_thay("đề nghị nhập")
    return r


def sua_de_nghi(conn, nguoi: NguoiGoi, dn_id: int, d: dict) -> None:
    with giao_dich(conn):
        r = _de_nghi(conn, dn_id)
        if r["nguoi_lap_id"] != nguoi.nhan_vien_id:
            raise khong_du_quyen("Chỉ người lập sửa được đề nghị")
        if r["trang_thai"] != "Mới":
            raise xung_dot(f"Đề nghị đang {r['trang_thai']}")
        if d["ngay_can_hang"] < dong_ho.ngay_kd(conn):
            raise khong_hop_le("Ngày cần hàng đã qua, chọn lại ngày")
        conn.execute("UPDATE phieu_de_nghi_nhap SET ngay_can_hang = ?, ghi_chu = ? WHERE id = ?",
                     (d["ngay_can_hang"], d.get("ghi_chu"), dn_id))
        _ghi_dong_de_nghi(conn, dn_id, d["dong"])
        nhat_ky.ghi(conn, nguoi, "phieu_de_nghi_nhap", dn_id, "Sửa", moi=d)


def doi_trang_thai_de_nghi(conn, nguoi: NguoiGoi, dn_id: int, hanh_dong: str, ly_do: str | None = None) -> None:
    """hanh_dong: 'rut-lai' (người lập) | 'huy' (thủ kho) | 'da-dat-hang' (thủ kho)."""
    with giao_dich(conn):
        r = _de_nghi(conn, dn_id)
        tt = r["trang_thai"]
        if hanh_dong == "rut-lai":
            if r["nguoi_lap_id"] != nguoi.nhan_vien_id:
                raise khong_du_quyen("Chỉ người lập rút lại được")
            hop_le, moi, ly_do = tt == "Mới", "Hủy", "Người lập rút lại"
        elif hanh_dong == "huy":
            hop_le, moi = tt in ("Mới", "Đã đặt hàng"), "Hủy"
        else:
            hop_le, moi = tt == "Mới", "Đã đặt hàng"
        if not hop_le:
            raise xung_dot(f"Đề nghị đang {tt}")
        conn.execute("UPDATE phieu_de_nghi_nhap SET trang_thai = ? WHERE id = ?", (moi, dn_id))
        if r["nguoi_lap_id"] != nguoi.nhan_vien_id:
            thong_bao.gui(conn, [r["nguoi_lap_id"]], "Chờ duyệt", f"Đề nghị {r['so_phieu']}: {moi.lower()}"
                          + (f" ({ly_do})" if ly_do else ""), "phieu_de_nghi_nhap", dn_id)
        nhat_ky.ghi(conn, nguoi, "phieu_de_nghi_nhap", dn_id, "Đổi trạng thái", {"trang_thai": tt}, {"trang_thai": moi},
                    ly_do)


# --------------------------------------------------------------------------- 9.4 phiếu nhập
def _phieu_nhap_nhap(conn, phieu_id: int) -> dict:
    r = mot(conn, "SELECT * FROM phieu_nhap WHERE id = ?", (phieu_id,))
    if r is None:
        raise khong_tim_thay("phiếu nhập")
    if r["trang_thai"] != "Nháp":
        raise xung_dot("Phiếu đã nhập kho, không sửa được; lập phiếu điều chỉnh (F1.4.15)", "QT-KH-01")
    return r


def _kiem_tra_dau_phieu(conn, d: dict) -> None:
    ncc = mot(conn, "SELECT dang_dung FROM nha_cung_cap WHERE id = ?", (d["nha_cung_cap_id"],))
    if ncc is None:
        raise khong_hop_le("Không có nhà cung cấp")
    if not ncc["dang_dung"]:
        raise vi_pham("F1.4.2", "Nhà cung cấp đã ngừng giao dịch")
    if d.get("phieu_de_nghi_nhap_id"):
        tt = gia_tri(conn, "SELECT trang_thai FROM phieu_de_nghi_nhap WHERE id = ?", (d["phieu_de_nghi_nhap_id"],))
        if tt not in ("Mới", "Đã đặt hàng"):
            raise vi_pham("F1.4.3", "Đề nghị nhập không còn chờ xử lý")


def _ghi_dong_nhap(conn, phieu_id: int, dong: list[dict]) -> None:
    loi = []
    for i, d in enumerate(dong):
        nl = mot(conn, "SELECT id, ten, loai, dvt_kho FROM nguyen_lieu WHERE id = ? AND dang_dung = 1", (d["nguyen_lieu_id"],))
        if nl is None:
            loi.append({"truong": f"dong[{i}].nguyenLieuId", "message": "Nguyên liệu không có hoặc đã ngừng dùng"})
            continue
        hs = truy_van._he_so(conn, nl["id"], d["dvt_nhap"])
        if hs is None:
            loi.append({"truong": f"dong[{i}].dvtNhap", "message": f"{nl['ten']} không có quy đổi cho đơn vị {d['dvt_nhap']}"})
        so_luong_kho = round((d["so_luong_giao"] - d.get("so_luong_tra_lai", 0)) * hs, 3) if hs is not None else 0
        if d.get("so_luong_tra_lai", 0) > d["so_luong_giao"]:
            loi.append({"truong": f"dong[{i}].soLuongTraLai", "message": "Số lượng trả lại không được lớn hơn số lượng giao (QT-KH-02)"})
        co_hang_nhap = so_luong_kho > 0
        if co_hang_nhap and nl["loai"] != "Có hạn sử dụng" and (d.get("ma_lo") or d.get("han_su_dung")):
            loi.append({"truong": f"dong[{i}].maLo", "message": f"{nl['ten']} không quản lý theo lô"})
        if hs is not None and ton_kho.phai_nguyen(nl["dvt_kho"], (d["so_luong_giao"] - d.get("so_luong_tra_lai", 0)) * hs):
            loi.append({"truong": f"dong[{i}].soLuongGiao", "message": f"{nl['ten']}: số lượng quy ra kho phải là số"
                                                                       f" {nl['dvt_kho']} nguyên"})
        if co_hang_nhap and d.get("ngay_san_xuat") and d.get("han_su_dung") and d["ngay_san_xuat"] >= d["han_su_dung"]:
            loi.append({"truong": f"dong[{i}].ngaySanXuat", "message": f"{nl['ten']}: ngày sản xuất phải trước hạn sử dụng"})
        d["_he_so"], d["_loai"] = hs, nl["loai"]
    if loi:
        raise khong_hop_le("Dòng nhập không hợp lệ", loi)
    cu = {r["id"]: r for r in nhieu(conn, "SELECT * FROM dong_nhap WHERE phieu_nhap_id = ?", (phieu_id,))}
    giu = {d["id"] for d in dong if d.get("id")}
    if not giu <= set(cu):
        raise khong_hop_le("Có dòng không thuộc phiếu này")
    for dong_id in set(cu) - giu:
        conn.execute("DELETE FROM lo_hang WHERE dong_nhap_id = ?", (dong_id,))
        conn.execute("DELETE FROM dong_nhap WHERE id = ?", (dong_id,))
    for d in dong:
        du_lieu = {"nguyen_lieu_id": d["nguyen_lieu_id"], "dvt_nhap": d["dvt_nhap"], "so_luong_giao": d["so_luong_giao"],
                   "so_luong_tra_lai": d.get("so_luong_tra_lai", 0), "he_so_quy_doi": d["_he_so"], "don_gia": d["don_gia"],
                   "ghi_chu": d.get("ghi_chu"), "ly_do_tra_lai": (d.get("ly_do_tra_lai") or "").strip() or None}
        if d.get("id"):
            dong_id = d["id"]
            conn.execute("UPDATE dong_nhap SET " + ", ".join(f"{k} = ?" for k in du_lieu) + " WHERE id = ?",
                         (*du_lieu.values(), dong_id))
        else:
            dong_id = them(conn, "dong_nhap", {"phieu_nhap_id": phieu_id, **du_lieu})
        lo = mot(conn, "SELECT * FROM lo_hang WHERE dong_nhap_id = ?", (dong_id,))
        so_luong_kho = round((d["so_luong_giao"] - d.get("so_luong_tra_lai", 0)) * d["_he_so"], 3)
        if so_luong_kho > 0 and d["_loai"] == "Có hạn sử dụng" and d.get("ma_lo") and d.get("han_su_dung"):
            trung = gia_tri(conn, "SELECT dong_nhap_id FROM lo_hang WHERE nguyen_lieu_id = ? AND ma_lo = ?",
                            (d["nguyen_lieu_id"], d["ma_lo"]))
            if trung is not None and trung != dong_id or (trung is None and gia_tri(
                    conn, "SELECT 1 FROM lo_hang WHERE nguyen_lieu_id = ? AND ma_lo = ? AND dong_nhap_id IS NULL",
                    (d["nguyen_lieu_id"], d["ma_lo"]))):
                raise vi_pham("QT-KH-07", f"Mã lô {d['ma_lo']} đã có của nguyên liệu này")
            gt = {"nguyen_lieu_id": d["nguyen_lieu_id"], "ma_lo": d["ma_lo"], "han_su_dung": d["han_su_dung"],
                  "ngay_san_xuat": d.get("ngay_san_xuat"), "so_luong_nhap": so_luong_kho}
            if lo:
                conn.execute("UPDATE lo_hang SET nguyen_lieu_id = ?, ma_lo = ?, han_su_dung = ?, ngay_san_xuat = ?,"
                             " so_luong_nhap = ? WHERE dong_nhap_id = ?", (*gt.values(), dong_id))
            else:
                them(conn, "lo_hang", {**gt, "dong_nhap_id": dong_id})
        elif lo:
            conn.execute("DELETE FROM lo_hang WHERE dong_nhap_id = ?", (dong_id,))


def lap_phieu_nhap(conn, nguoi: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        _kiem_tra_dau_phieu(conn, d)
        bay_gio = dong_ho.bay_gio(conn)
        ngay = dong_ho.ngay_kd_cua(bay_gio)
        id_ = them(conn, "phieu_nhap", {
            "so_phieu": so_chung_tu.cap_so(conn, "PN", ngay, "phieu_nhap"), "ngay_kd": ngay, "thoi_diem": bay_gio,
            "nha_cung_cap_id": d["nha_cung_cap_id"], "phieu_de_nghi_nhap_id": d.get("phieu_de_nghi_nhap_id"),
            "so_phieu_giao": d.get("so_phieu_giao"), "nguoi_lap_id": nguoi.nhan_vien_id, "ghi_chu": d.get("ghi_chu")})
        _ghi_dong_nhap(conn, id_, d["dong"])
        nhat_ky.ghi(conn, nguoi, "phieu_nhap", id_, "Thêm", moi=_sach(d))
    return id_


def _sach(d: dict) -> dict:
    return {k: ([{x: y for x, y in dd.items() if not x.startswith("_")} for dd in v] if k == "dong" else v)
            for k, v in d.items()}


def sua_phieu_nhap(conn, nguoi: NguoiGoi, phieu_id: int, d: dict) -> None:
    with giao_dich(conn):
        _phieu_nhap_nhap(conn, phieu_id)
        _kiem_tra_dau_phieu(conn, d)
        conn.execute("UPDATE phieu_nhap SET nha_cung_cap_id = ?, phieu_de_nghi_nhap_id = ?, so_phieu_giao = ?, ghi_chu = ?"
                     " WHERE id = ?", (d["nha_cung_cap_id"], d.get("phieu_de_nghi_nhap_id"), d.get("so_phieu_giao"),
                                       d.get("ghi_chu"), phieu_id))
        _ghi_dong_nhap(conn, phieu_id, d["dong"])
        nhat_ky.ghi(conn, nguoi, "phieu_nhap", phieu_id, "Sửa", moi=_sach(d))


def xoa_phieu_nhap(conn, nguoi: NguoiGoi, phieu_id: int) -> None:
    with giao_dich(conn):
        p = _phieu_nhap_nhap(conn, phieu_id)
        dong = nhieu(conn, "SELECT * FROM dong_nhap WHERE phieu_nhap_id = ?", (phieu_id,))
        for d in dong:
            conn.execute("DELETE FROM lo_hang WHERE dong_nhap_id = ?", (d["id"],))
        conn.execute("DELETE FROM dong_nhap WHERE phieu_nhap_id = ?", (phieu_id,))
        conn.execute("DELETE FROM phieu_nhap WHERE id = ?", (phieu_id,))
        nhat_ky.ghi(conn, nguoi, "phieu_nhap", phieu_id, "Xóa nháp", cu={**p, "dong": dong})


def nhap_kho(conn, nguoi: NguoiGoi, phieu_id: int) -> dict:
    """Thiết kế CSDL 7.9: ghi sổ cái từng dòng, giá vốn bình quân do trigger tính."""
    with giao_dich(conn):
        p = _phieu_nhap_nhap(conn, phieu_id)
        loi = truy_van.kiem_tra_phieu_nhap(conn, phieu_id)
        if loi:
            raise vi_pham("QT-KH-07", f"Còn {len(loi)} mục cần sửa trước khi nhập kho", loi)
        bay_gio = dong_ho.bay_gio(conn)
        conn.execute("UPDATE phieu_nhap SET thoi_diem = ?, ngay_kd = ? WHERE id = ?",
                     (bay_gio, dong_ho.ngay_kd_cua(bay_gio), phieu_id))
        conn.execute("UPDATE phieu_nhap SET trang_thai = 'Đã nhập kho' WHERE id = ?", (phieu_id,))
        dong = nhieu(conn, "SELECT d.*, nl.ten FROM v_dong_nhap d JOIN nguyen_lieu nl ON nl.id = d.nguyen_lieu_id"
                           " WHERE d.phieu_nhap_id = ? ORDER BY d.id", (phieu_id,))
        for d in dong:
            if d["so_luong_kho"] <= 0:
                continue
            ton_kho.ghi_so_cai(conn, nguyen_lieu_id=d["nguyen_lieu_id"], loai="Nhập", so_luong=d["so_luong_kho"],
                               gia_von=d["don_gia"] / d["he_so_quy_doi"], ma_lo=d["ma_lo"], dong_nhap_id=d["id"],
                               nguoi=nguoi)
            if d["ma_lo"]:      # lô về đã sát hạn thì cảnh báo ngay, không đợi lượt quét 06:00 hôm sau (QT-KH-09)
                nguong = gia_tri(conn, "SELECT nguong_can_han_ngay FROM nguyen_lieu WHERE id = ?", (d["nguyen_lieu_id"],))
                conn.execute("UPDATE lo_hang SET trang_thai = ? WHERE nguyen_lieu_id = ? AND ma_lo = ?",
                             (ton_kho.trang_thai_lo(d["han_su_dung"], nguong, dong_ho.ngay_kd_cua(bay_gio)),
                              d["nguyen_lieu_id"], d["ma_lo"]))
            if gia_tri(conn, "SELECT 1 FROM ncc_nguyen_lieu WHERE nha_cung_cap_id = ? AND nguyen_lieu_id = ?",
                       (p["nha_cung_cap_id"], d["nguyen_lieu_id"])):
                conn.execute("UPDATE ncc_nguyen_lieu SET gia_gan_nhat = ? WHERE nha_cung_cap_id = ? AND nguyen_lieu_id = ?",
                             (d["don_gia"], p["nha_cung_cap_id"], d["nguyen_lieu_id"]))
            else:
                them(conn, "ncc_nguyen_lieu", {"nha_cung_cap_id": p["nha_cung_cap_id"], "nguyen_lieu_id": d["nguyen_lieu_id"],
                                               "gia_gan_nhat": d["don_gia"]})
        co_hang_nhap = any(d["so_luong_kho"] > 0 for d in dong)
        if p["phieu_de_nghi_nhap_id"] and co_hang_nhap:
            conn.execute("UPDATE phieu_de_nghi_nhap SET trang_thai = 'Đã nhận' WHERE id = ? AND trang_thai <> 'Đã nhận'",
                         (p["phieu_de_nghi_nhap_id"],))
        kq = ton_kho.sau_khi_doi_ton(conn, [d["nguyen_lieu_id"] for d in dong if d["so_luong_kho"] > 0], "Nhập hàng", nguoi)
        nhan = thong_bao.nguoi_theo_vi_tri(conn, "BEP_TRUONG", "PHU_BEP", "PHA_CHE", chi_trong_ca=True)
        if co_hang_nhap:
            thong_bao.gui(conn, nhan, "Chờ nhận hàng", f"Phiếu {p['so_phieu']} đã nhập kho, xác nhận đã nhận hàng", "phieu_nhap", phieu_id)
        if p["phieu_de_nghi_nhap_id"] and any(d["so_luong_tra_lai"] > 0 for d in dong):
            dn = mot(conn, "SELECT nguoi_lap_id FROM phieu_de_nghi_nhap WHERE id = ?", (p["phieu_de_nghi_nhap_id"],))
            chi_tiet = "; ".join(f"{d['ten']}: trả {d['so_luong_tra_lai']:g} {d['dvt_nhap']}" +
                                  (f" ({d['ly_do_tra_lai']})" if d["ly_do_tra_lai"] else "") for d in dong if d["so_luong_tra_lai"] > 0)
            thong_bao.gui(conn, [dn["nguoi_lap_id"]], "Hàng bị trả lại", f"Phiếu {p['so_phieu']}: {chi_tiet}", "phieu_nhap", phieu_id)
        nhat_ky.ghi(conn, nguoi, "phieu_nhap", phieu_id, "Đổi trạng thái", {"trang_thai": "Nháp"},
                    {"trang_thai": "Đã nhập kho"})
    return kq


def xac_nhan_nhan(conn, nguoi: NguoiGoi, phieu_id: int, ket_qua: str, ghi_chu: str | None,
                  dong_ids: list[int] | None) -> None:
    with giao_dich(conn):
        p = mot(conn, "SELECT * FROM phieu_nhap WHERE id = ?", (phieu_id,))
        if p is None:
            raise khong_tim_thay("phiếu nhập")
        if p["trang_thai"] != "Đã nhập kho":
            raise xung_dot("Phiếu chưa nhập kho")
        if p["ngay_kd"] != dong_ho.ngay_kd(conn):
            raise vi_pham("F1.4.4", "Chỉ xác nhận nhận hàng trong ngày nhập")
        if ket_qua == "Thiếu hoặc hỏng" and not ghi_chu:
            raise khong_hop_le("Ghi rõ thiếu hoặc hỏng gì")
        con = nhieu(conn, "SELECT id, nguyen_lieu_id FROM v_dong_nhap WHERE phieu_nhap_id = ? AND nguoi_nhan_id IS NULL"
                           " AND so_luong_kho > 0",
                    (phieu_id,))
        chua = [r["id"] for r in con if truy_van.thuoc_tram(conn, r["nguyen_lieu_id"], nguoi)]
        if con and not chua or set(dong_ids or []) & ({r["id"] for r in con} - set(chua)):
            raise vi_pham("QT-NV-07", "Dòng hàng này do trạm khác nhận")
        chon = dong_ids or chua
        if not chon or not set(chon) <= set(chua):
            raise xung_dot("Không còn dòng nào chờ xác nhận, hoặc dòng đã xác nhận")
        bay_gio = dong_ho.bay_gio(conn)
        for i in chon:
            conn.execute("UPDATE dong_nhap SET nguoi_nhan_id = ?, thoi_diem_nhan = ?, ket_qua_nhan = ?, ghi_chu_nhan = ?"
                         " WHERE id = ?", (nguoi.nhan_vien_id, bay_gio, ket_qua, ghi_chu, i))
        if ket_qua == "Thiếu hoặc hỏng":
            thong_bao.gui(conn, thong_bao.nguoi_theo_vi_tri(conn, "THU_KHO"), "Báo thiếu hàng",
                          f"{nguoi.ho_ten} báo thiếu hoặc hỏng ở phiếu {p['so_phieu']}: {ghi_chu}", "phieu_nhap", phieu_id)
        nhat_ky.ghi(conn, nguoi, "phieu_nhap", phieu_id, "Sửa", moi={"xacNhanNhan": ket_qua, "dong": chon}, ly_do=ghi_chu)
