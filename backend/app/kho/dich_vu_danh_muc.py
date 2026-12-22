"""F1.4.1 Nguyên liệu, F1.4.2 Nhà cung cấp – xử lý ghi (thiết kế backend 9.1, 9.2)."""
from __future__ import annotations

from app.chung import dong_ho, nhat_ky
from app.chung.ket_noi import gia_tri, giao_dich, mot, sua, them
from app.chung.loi import khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi
from app.kho import ton_kho


def _ghi_quy_doi(conn, nl_id: int, quy_doi: list[dict], dvt_kho: str) -> None:
    conn.execute("DELETE FROM quy_doi_dvt WHERE nguyen_lieu_id = ?", (nl_id,))
    for q in quy_doi:
        if q["dvt_nhap"] == dvt_kho:
            raise khong_hop_le(f"Đơn vị nhập {q['dvt_nhap']} trùng đơn vị tính kho")
        if ton_kho.phai_nguyen(dvt_kho, q["he_so"]):
            raise khong_hop_le(f"1 {q['dvt_nhap']} phải bằng số {dvt_kho} nguyên")
        them(conn, "quy_doi_dvt", {"nguyen_lieu_id": nl_id, "dvt_nhap": q["dvt_nhap"], "he_so": q["he_so"]})


BO_TOI_THIEU = "Hàng tươi trong ngày không xét mức tồn tối thiểu (QT-KH-05); đã bỏ giá trị gửi lên"


def _chuan_nguong(d: dict) -> None:
    """Ngưỡng cận hạn 0 nghĩa là không cảnh báo trước, lưu như bỏ trống."""
    if d.get("nguong_can_han_ngay") == 0:
        d["nguong_can_han_ngay"] = None


def them_nguyen_lieu(conn, nguoi: NguoiGoi, d: dict) -> tuple[int, list[str]]:
    canh_bao = []
    _chuan_nguong(d)
    if d["loai"] != "Có hạn sử dụng" and d.get("nguong_can_han_ngay") is not None:
        raise khong_hop_le("Ngưỡng cận hạn chỉ dùng cho hàng có hạn sử dụng")
    if d["loai"] == "Tươi trong ngày" and d.get("ton_toi_thieu") is not None:
        d["ton_toi_thieu"] = None
        canh_bao.append(BO_TOI_THIEU)
    with giao_dich(conn):
        quy_doi = d.pop("quy_doi", None) or []
        id_ = them(conn, "nguyen_lieu", {**d, "kiem_ke_hang_ngay": int(d.get("kiem_ke_hang_ngay", False)),
                                         "tao_boi": nguoi.nhan_vien_id, "tao_luc": dong_ho.bay_gio(conn)})
        _ghi_quy_doi(conn, id_, quy_doi, d["dvt_kho"])
        nhat_ky.ghi(conn, nguoi, "nguyen_lieu", id_, "Thêm", moi={**d, "quy_doi": quy_doi})
    return id_, canh_bao


def sua_nguyen_lieu(conn, nguoi: NguoiGoi, nl_id: int, d: dict) -> list[str]:
    canh_bao = []
    _chuan_nguong(d)
    with giao_dich(conn):
        cu = mot(conn, "SELECT * FROM nguyen_lieu WHERE id = ?", (nl_id,))
        if cu is None:
            raise khong_tim_thay("nguyên liệu")
        co_giao_dich = gia_tri(conn, "SELECT 1 FROM giao_dich_kho WHERE nguyen_lieu_id = ? LIMIT 1", (nl_id,))
        if "dvt_kho" in d and d["dvt_kho"] != cu["dvt_kho"] and co_giao_dich:
            raise vi_pham("QT-KH-07", "Nguyên liệu đã có giao dịch, không đổi đơn vị tính kho")
        loai = d.get("loai", cu["loai"])
        if loai != "Có hạn sử dụng" and d.get("nguong_can_han_ngay") is not None:
            raise khong_hop_le("Ngưỡng cận hạn chỉ dùng cho hàng có hạn sử dụng")
        if loai == "Tươi trong ngày" and d.get("ton_toi_thieu", cu["ton_toi_thieu"]) is not None:
            if d.get("ton_toi_thieu") is not None:
                canh_bao.append(BO_TOI_THIEU)
            d["ton_toi_thieu"] = None
        if d.get("dang_dung") is False:
            if cu["ton_so_sach"] > 0:
                raise vi_pham("F1.4.1", "Nguyên liệu còn tồn, không ngừng dùng được")
            if gia_tri(conn, "SELECT 1 FROM v_dinh_muc_hien_hanh WHERE nguyen_lieu_id = ?", (nl_id,)):
                raise vi_pham("F1.4.1", "Nguyên liệu còn trong định mức đang dùng")
        quy_doi = d.pop("quy_doi", None)
        moi = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items()}
        sua(conn, "nguyen_lieu", {**moi, "sua_boi": nguoi.nhan_vien_id, "sua_luc": dong_ho.bay_gio(conn)}, "id = ?", (nl_id,))
        if quy_doi is not None:
            _ghi_quy_doi(conn, nl_id, quy_doi, moi.get("dvt_kho", cu["dvt_kho"]))
        nhat_ky.ghi(conn, nguoi, "nguyen_lieu", nl_id, "Sửa", {k: cu[k] for k in moi},
                    {**moi, **({"quy_doi": quy_doi} if quy_doi is not None else {})})
    return canh_bao


def _ghi_mat_hang(conn, ncc_id: int, mat_hang: list[int]) -> None:
    cu = {r[0] for r in conn.execute("SELECT nguyen_lieu_id FROM ncc_nguyen_lieu WHERE nha_cung_cap_id = ?", (ncc_id,))}
    for nl in cu - set(mat_hang):
        conn.execute("DELETE FROM ncc_nguyen_lieu WHERE nha_cung_cap_id = ? AND nguyen_lieu_id = ?", (ncc_id, nl))
    for nl in set(mat_hang) - cu:
        them(conn, "ncc_nguyen_lieu", {"nha_cung_cap_id": ncc_id, "nguyen_lieu_id": nl})


def them_ncc(conn, nguoi: NguoiGoi, d: dict) -> int:
    with giao_dich(conn):
        mat_hang = d.pop("mat_hang", None) or []
        id_ = them(conn, "nha_cung_cap", {**d, "tao_boi": nguoi.nhan_vien_id, "tao_luc": dong_ho.bay_gio(conn)})
        _ghi_mat_hang(conn, id_, mat_hang)
        nhat_ky.ghi(conn, nguoi, "nha_cung_cap", id_, "Thêm", moi={**d, "mat_hang": mat_hang})
    return id_


def sua_ncc(conn, nguoi: NguoiGoi, ncc_id: int, d: dict) -> None:
    with giao_dich(conn):
        cu = mot(conn, "SELECT * FROM nha_cung_cap WHERE id = ?", (ncc_id,))
        if cu is None:
            raise khong_tim_thay("nhà cung cấp")
        mat_hang = d.pop("mat_hang", None)
        if "dang_dung" in d:
            if bool(cu["dang_dung"]) == d["dang_dung"]:
                raise xung_dot("Nhà cung cấp đã ở trạng thái này")
            d["dang_dung"] = int(d["dang_dung"])
        sua(conn, "nha_cung_cap", {**d, "sua_boi": nguoi.nhan_vien_id, "sua_luc": dong_ho.bay_gio(conn)}, "id = ?", (ncc_id,))
        if mat_hang is not None:
            _ghi_mat_hang(conn, ncc_id, mat_hang)
        nhat_ky.ghi(conn, nguoi, "nha_cung_cap", ncc_id, "Sửa", {k: cu[k] for k in d},
                    {**d, **({"mat_hang": mat_hang} if mat_hang is not None else {})})
