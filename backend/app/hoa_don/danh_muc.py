"""F1.5.10 Chương trình giảm giá, F1.5.11 Phụ thu và ngày lễ (QT-HD-02, 03)."""
from __future__ import annotations

from app.chung import dong_ho, nhat_ky
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, sua, them
from app.chung.loi import khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi


def chuong_trinh(conn, id_: int | None = None) -> list[dict]:
    return [{"id": c["id"], "ma": c["ma"], "ten": c["ten"], "loaiGiam": c["loai_giam"], "mucGiam": c["muc_giam"],
             "giamToiDa": c["giam_toi_da"], "hoaDonToiThieu": c["hoa_don_toi_thieu"], "phamVi": c["pham_vi"],
             "gioTu": c["gio_tu"], "gioDen": c["gio_den"], "thuApDung": c["thu_ap_dung"], "hieuLucTu": c["hieu_luc_tu"],
             "hieuLucDen": c["hieu_luc_den"], "dangDung": bool(c["dang_dung"]),
             "nhomMonIds": [r["nhom_mon_id"] for r in nhieu(conn, "SELECT nhom_mon_id FROM ctgg_nhom_mon"
                                                                  " WHERE chuong_trinh_giam_gia_id = ?", (c["id"],))],
             "monIds": [r["mon_id"] for r in nhieu(conn, "SELECT mon_id FROM ctgg_mon WHERE chuong_trinh_giam_gia_id = ?", (c["id"],))],
             "daApVaoHoaDon": bool(gia_tri(conn, "SELECT 1 FROM hoa_don WHERE chuong_trinh_giam_gia_id = ? LIMIT 1", (c["id"],)))}
            for c in nhieu(conn, "SELECT * FROM chuong_trinh_giam_gia" + (" WHERE id = ?" if id_ is not None else "") + " ORDER BY id",
                           (id_,) if id_ is not None else ())]


def _kiem_chuong_trinh(conn, id_: int | None, d: dict) -> None:
    """Chặn cấu hình mâu thuẫn: xét giá trị sau khi sửa."""
    c = {**(mot(conn, "SELECT * FROM chuong_trinh_giam_gia WHERE id = ?", (id_,)) or {} if id_ is not None else {}), **d}
    if c.get("loai_giam") == "Số tiền" and c.get("muc_giam") is not None and c["muc_giam"] != int(c["muc_giam"]):
        raise khong_hop_le("Mức giảm theo số tiền là số đồng nguyên", [{"truong": "mucGiam", "message": "Không nhận phần lẻ"}])
    if c.get("gio_tu") and c["gio_tu"] == c.get("gio_den"):
        raise khong_hop_le("Giờ từ và giờ đến phải khác nhau; áp cả ngày thì để trống cả hai",
                           [{"truong": "gioDen", "message": "Trùng giờ từ"}])
    if d.get("nhom_mon_ids") and c.get("pham_vi") != "Theo nhóm món" or d.get("mon_ids") and c.get("pham_vi") != "Theo món":
        raise khong_hop_le(f"Phạm vi {c.get('pham_vi')} không đi với danh sách món hoặc nhóm món đã gửi",
                           [{"truong": "phamVi", "message": "Không khớp danh sách món"}])


def ghi_chuong_trinh(conn, ng: NguoiGoi, id_: int | None, d: dict) -> int:
    _kiem_chuong_trinh(conn, id_, d)
    if d.get("thu_ap_dung"):
        d["thu_ap_dung"] = "".join(sorted(set(d["thu_ap_dung"])))
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        gt = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items() if k not in ("nhom_mon_ids", "mon_ids")}
        if id_ is None:
            id_ = them(conn, "chuong_trinh_giam_gia", {**gt, "nguoi_ban_hanh_id": ng.nhan_vien_id, "tao_boi": ng.nhan_vien_id,
                                                       "tao_luc": bay_gio})
        else:
            if not gia_tri(conn, "SELECT 1 FROM chuong_trinh_giam_gia WHERE id = ?", (id_,)):
                raise khong_tim_thay("chương trình giảm giá")
            if d.get("nhom_mon_ids") is not None or d.get("mon_ids") is not None or "pham_vi" in d:
                conn.execute("DELETE FROM ctgg_nhom_mon WHERE chuong_trinh_giam_gia_id = ?", (id_,))
                conn.execute("DELETE FROM ctgg_mon WHERE chuong_trinh_giam_gia_id = ?", (id_,))
            sua(conn, "chuong_trinh_giam_gia", {**gt, "sua_boi": ng.nhan_vien_id, "sua_luc": bay_gio}, "id = ?", (id_,))
        pv = gia_tri(conn, "SELECT pham_vi FROM chuong_trinh_giam_gia WHERE id = ?", (id_,))
        if pv == "Theo nhóm món":
            if not d.get("nhom_mon_ids") and not gia_tri(conn, "SELECT 1 FROM ctgg_nhom_mon WHERE chuong_trinh_giam_gia_id = ?", (id_,)):
                raise khong_hop_le("Chọn nhóm món được giảm")
            for n in d.get("nhom_mon_ids") or []:
                them(conn, "ctgg_nhom_mon", {"chuong_trinh_giam_gia_id": id_, "nhom_mon_id": n})
        if pv == "Theo món":
            if not d.get("mon_ids") and not gia_tri(conn, "SELECT 1 FROM ctgg_mon WHERE chuong_trinh_giam_gia_id = ?", (id_,)):
                raise khong_hop_le("Chọn món được giảm")
            for m in d.get("mon_ids") or []:
                them(conn, "ctgg_mon", {"chuong_trinh_giam_gia_id": id_, "mon_id": m})
        nhat_ky.ghi(conn, ng, "chuong_trinh_giam_gia", id_, "Ghi", moi=d)
    return id_


def phu_thu(conn) -> dict:
    return {"phuThu": [{"id": p["id"], "ma": p["ma"], "ten": p["ten"], "loai": p["loai"], "cachTinh": p["cach_tinh"],
                        "giaTri": p["gia_tri"], "hieuLucTu": p["hieu_luc_tu"], "hieuLucDen": p["hieu_luc_den"],
                        "dangDung": bool(p["dang_dung"]),
                        "khuVuc": [{"id": r["id"], "ten": r["ten"]} for r in nhieu(
                            conn, "SELECT k.id, k.ten FROM phu_thu_khu_vuc x JOIN khu_vuc k ON k.id = x.khu_vuc_id"
                                  " WHERE x.phu_thu_id = ?", (p["id"],))]}
                       for p in nhieu(conn, "SELECT * FROM phu_thu ORDER BY id")],
            "ngayLe": [{"ngay": r["ngay"], "ten": r["ten"], "phuThuId": r["phu_thu_id"]}
                       for r in nhieu(conn, "SELECT * FROM ngay_le ORDER BY ngay")]}


def ghi_phu_thu(conn, ng: NguoiGoi, id_: int | None, d: dict) -> int:
    c = {**(mot(conn, "SELECT cach_tinh, gia_tri FROM phu_thu WHERE id = ?", (id_,)) or {} if id_ is not None else {}), **d}
    if c.get("cach_tinh") == "%" and (c.get("gia_tri") or 0) > 100:
        raise khong_hop_le("Phụ thu theo phần trăm không quá 100%", [{"truong": "giaTri", "message": "Từ 0 đến 100"}])
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        gt = {k: (int(v) if isinstance(v, bool) else v) for k, v in d.items() if k != "khu_vuc_ids"}
        if id_ is None:
            id_ = them(conn, "phu_thu", {**gt, "tao_boi": ng.nhan_vien_id, "tao_luc": bay_gio})
        else:
            if not gia_tri(conn, "SELECT 1 FROM phu_thu WHERE id = ?", (id_,)):
                raise khong_tim_thay("phụ thu")
            sua(conn, "phu_thu", {**gt, "sua_boi": ng.nhan_vien_id, "sua_luc": bay_gio}, "id = ?", (id_,))
        if d.get("khu_vuc_ids") is not None:
            conn.execute("DELETE FROM phu_thu_khu_vuc WHERE phu_thu_id = ?", (id_,))
            for k in d["khu_vuc_ids"]:
                them(conn, "phu_thu_khu_vuc", {"phu_thu_id": id_, "khu_vuc_id": k})
        nhat_ky.ghi(conn, ng, "phu_thu", id_, "Ghi", moi=d)
    return id_


def ghi_ngay_le(conn, ng: NguoiGoi, ngay: str, ten: str | None, phu_thu_id: int | None, xoa: bool = False,
                ghi_de: bool = False) -> None:
    with giao_dich(conn):
        if xoa:
            if ngay < dong_ho.ngay_kd(conn):
                raise vi_pham("QT-HD-03", "Ngày lễ đã qua, giữ lại để đối chiếu phụ thu đã tính")
            if not conn.execute("DELETE FROM ngay_le WHERE ngay = ?", (ngay,)).rowcount:
                raise khong_tim_thay(f"ngày lễ {ngay}")
        else:
            if mot(conn, "SELECT loai FROM phu_thu WHERE id = ?", (phu_thu_id,)) != {"loai": "Ngày lễ"}:
                raise khong_hop_le("Chọn phụ thu loại Ngày lễ")
            co = gia_tri(conn, "SELECT ten FROM ngay_le WHERE ngay = ?", (ngay,))
            if co and not ghi_de:
                raise xung_dot(f"Ngày {ngay[8:]}/{ngay[5:7]}/{ngay[:4]} đã có: {co}. Mở ngày đó để sửa", "QT-HD-03")
            conn.execute("INSERT INTO ngay_le (ngay, ten, phu_thu_id) VALUES (?, ?, ?) ON CONFLICT (ngay)"
                         " DO UPDATE SET ten = excluded.ten, phu_thu_id = excluded.phu_thu_id", (ngay, ten, phu_thu_id))
        nhat_ky.ghi(conn, ng, "ngay_le", 0, "Xóa" if xoa else "Ghi", moi={"ngay": ngay, "ten": ten})
