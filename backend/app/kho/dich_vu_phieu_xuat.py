"""F1.4.5–F1.4.9 Phiếu xuất dùng chung – xử lý ghi (thiết kế backend 9.5–9.10; thiết kế CSDL 7.11)."""
from __future__ import annotations

from app.chung import dong_ho, nhat_ky, so_chung_tu, thong_bao
from app.chung.ket_noi import gia_tri, giao_dich, mot, nhieu, them
from app.chung.loi import khong_du_quyen, khong_hop_le, khong_tim_thay, vi_pham, xung_dot
from app.chung.xac_thuc import NguoiGoi, co_mot_quyen
from app.chung.xac_thuc import tu_choi as tu_choi_quyen
from app.kho import quy_tac_xuat, ton_kho
from app.kho.truy_van import LOAI_SO_CAI, TIEN_TO_XUAT

DANG_MO = ("Nháp", "Chờ xác nhận")


# --------------------------------------------------------------------------- gợi ý dòng
def goi_y(conn, loai: str, ngay_kd: str | None = None, nguyen_lieu_id: int | None = None,
          so_luong: float | None = None) -> list[dict]:
    if loai == "Hủy hết hạn":
        return [{"nguyenLieuId": r["nguyen_lieu_id"], "ten": r["ten"], "maLo": r["ma_lo"], "hanSuDung": r["han_su_dung"],
                 "tonLo": r["ton_lo"], "soLuong": r["ton_lo"], "giaVon": round(r["gia_von_binh_quan"], 2),
                 "giaTri": round(r["ton_lo"] * r["gia_von_binh_quan"])} for r in nhieu(
            conn, "SELECT l.*, nl.ten, nl.gia_von_binh_quan FROM lo_hang l JOIN nguyen_lieu nl ON nl.id = l.nguyen_lieu_id"
                  " WHERE l.trang_thai = 'Hết hạn' AND l.ton_lo > 0 AND NOT EXISTS (SELECT 1 FROM dong_xuat d"
                  " JOIN phieu_xuat p ON p.id = d.phieu_xuat_id WHERE d.nguyen_lieu_id = l.nguyen_lieu_id"
                  " AND d.ma_lo = l.ma_lo AND p.trang_thai IN ('Nháp', 'Chờ xác nhận')) ORDER BY l.han_su_dung")]
    if loai == "Hủy hàng tươi cuối ngày":
        return [{"nguyenLieuId": r["id"], "ten": r["ten"], "dvtKho": r["dvt_kho"], "tonSoSach": round(r["ton_so_sach"], 3),
                 "dangGiu": round(r["luong_dang_giu"], 3),
                 "huyTheoSoSach": round(r["ton_so_sach"] - r["luong_dang_giu"], 3),
                 "giaVon": round(r["gia_von_binh_quan"], 2),
                 "giaTri": round((r["ton_so_sach"] - r["luong_dang_giu"]) * r["gia_von_binh_quan"])}
                for r in nhieu(conn, "SELECT * FROM nguyen_lieu WHERE loai = 'Tươi trong ngày' AND dang_dung = 1 ORDER BY ten")]
    if nguyen_lieu_id is None or so_luong is None:
        raise khong_hop_le("Cần nguyenLieuId và soLuong để gợi ý chia lô")
    nl = mot(conn, "SELECT loai, gia_von_binh_quan FROM nguyen_lieu WHERE id = ?", (nguyen_lieu_id,))
    if nl is None:
        raise khong_tim_thay("nguyên liệu")
    if nl["loai"] != "Có hạn sử dụng":
        return [{"nguyenLieuId": nguyen_lieu_id, "maLo": None, "soLuong": so_luong}]
    return [{"nguyenLieuId": nguyen_lieu_id, "maLo": lo, "soLuong": sl,
             "hanSuDung": gia_tri(conn, "SELECT han_su_dung FROM lo_hang WHERE nguyen_lieu_id = ? AND ma_lo = ?",
                                  (nguyen_lieu_id, lo))}
            for lo, sl in ton_kho.phan_lo_fefo(conn, nguyen_lieu_id, so_luong)]


# --------------------------------------------------------------------------- dòng
def _chuan_bi_dong(conn, loai: str, dong: list[dict]) -> list[dict]:
    """Kiểm tra và tách dòng theo lô (FEFO). Trả các dòng sẵn sàng ghi."""
    loi, kq, da_dung = [], [], {}
    for i, d in enumerate(dong):
        nl = mot(conn, "SELECT * FROM nguyen_lieu WHERE id = ?", (d["nguyen_lieu_id"],))
        if nl is None:
            loi.append({"truong": f"dong[{i}].nguyenLieuId", "message": "Không có nguyên liệu"})
            continue
        if loai == "Hủy hàng tươi cuối ngày":
            if nl["loai"] != "Tươi trong ngày":
                loi.append({"truong": f"dong[{i}].nguyenLieuId", "message": f"{nl['ten']} không phải hàng tươi trong ngày"})
                continue
            if d.get("so_can_thuc_te") is None:
                loi.append({"truong": f"dong[{i}].soCanThucTe", "message": f"{nl['ten']}: nhập số cân thực tế"})
                continue
            huy = round(nl["ton_so_sach"] - nl["luong_dang_giu"], 3)
            if huy > 0:
                kq.append({**d, "ma_lo": None, "so_luong": huy})
            continue
        if loai == "Hủy hàng hỏng" and not d.get("ly_do"):
            loi.append({"truong": f"dong[{i}].lyDo", "message": f"{nl['ten']}: ghi lý do hủy"})
        if nl["loai"] == "Có hạn sử dụng":
            if d.get("ma_lo"):
                lo = mot(conn, "SELECT * FROM lo_hang WHERE nguyen_lieu_id = ? AND ma_lo = ?", (nl["id"], d["ma_lo"]))
                if lo is None:
                    loi.append({"truong": f"dong[{i}].maLo", "message": f"Không có lô {d['ma_lo']}"})
                    continue
                if loai == "Hủy hết hạn" and (lo["trang_thai"] != "Hết hạn" or lo["han_su_dung"] >= dong_ho.ngay_kd(conn)):
                    loi.append({"truong": f"dong[{i}].maLo", "message": f"Lô {d['ma_lo']} chưa hết hạn"})
                    continue
                if loai == "Hủy hết hạn":
                    d = {**d, "so_luong": d.get("so_luong") or lo["ton_lo"]}     # không nhập số thì hủy cả lô
                if not d.get("so_luong"):
                    loi.append({"truong": f"dong[{i}].soLuong", "message": "Nhập số lượng"})
                    continue
                kq.append(d)
                da_dung[d["ma_lo"]] = da_dung.get(d["ma_lo"], 0) + d["so_luong"]
            else:
                if loai == "Hủy hết hạn":
                    loi.append({"truong": f"dong[{i}].maLo", "message": "Phiếu hủy lô hết hạn phải chọn lô"})
                    continue
                if not d.get("so_luong"):
                    loi.append({"truong": f"dong[{i}].soLuong", "message": "Nhập số lượng"})
                    continue
                for lo, sl in ton_kho.phan_lo_fefo(conn, nl["id"], d["so_luong"], da_dung=da_dung):
                    kq.append({**d, "ma_lo": lo, "so_luong": sl})
                    da_dung[lo] = da_dung.get(lo, 0) + sl
        else:
            if d.get("ma_lo"):
                loi.append({"truong": f"dong[{i}].maLo", "message": f"{nl['ten']} không quản lý theo lô"})
                continue
            if loai == "Hủy hết hạn":
                loi.append({"truong": f"dong[{i}].nguyenLieuId", "message": "Chỉ hủy lô hàng có hạn sử dụng"})
                continue
            if not d.get("so_luong"):
                loi.append({"truong": f"dong[{i}].soLuong", "message": "Nhập số lượng"})
                continue
            kq.append(d)
    for d in kq if loai != "Hủy hàng tươi cuối ngày" else []:
        nl = mot(conn, "SELECT ten, dvt_kho FROM nguyen_lieu WHERE id = ?", (d["nguyen_lieu_id"],))
        if ton_kho.phai_nguyen(nl["dvt_kho"], d["so_luong"]):
            loi.append({"truong": "soLuong", "message": f"{nl['ten']}: số lượng phải là số {nl['dvt_kho']} nguyên"})
    if loi:
        raise vi_pham("QT-KH-03", "Phiếu xuất chưa hợp lệ", loi)
    if not kq:
        raise khong_hop_le("Phiếu không có dòng nào cần xuất")
    _kiem_tra_so_luong(conn, kq)
    return kq


def _kiem_tra_so_luong(conn, dong: list[dict]) -> None:
    theo_nl, theo_lo = {}, {}
    for d in dong:
        theo_nl[d["nguyen_lieu_id"]] = theo_nl.get(d["nguyen_lieu_id"], 0) + d["so_luong"]
        if d.get("ma_lo"):
            k = (d["nguyen_lieu_id"], d["ma_lo"])
            theo_lo[k] = theo_lo.get(k, 0) + d["so_luong"]
    loi = ton_kho.kiem_tra_xuat(conn, theo_nl, theo_lo)
    if loi:
        raise vi_pham("QT-KH-03", "Số lượng xuất vượt tồn", loi)


def _ghi_dong(conn, phieu_id: int, dong: list[dict]) -> None:
    for d in dong:
        them(conn, "dong_xuat", {
            "phieu_xuat_id": phieu_id, "nguyen_lieu_id": d["nguyen_lieu_id"], "ma_lo": d.get("ma_lo"),
            "so_luong_de_xuat": d.get("so_luong_de_xuat"), "so_luong": round(d["so_luong"], 3),
            "ly_do_chenh": d.get("ly_do_chenh"), "gia_von": round(ton_kho.gia_von_hien_tai(conn, d["nguyen_lieu_id"]), 2),
            "ly_do": d.get("ly_do"), "so_can_thuc_te": d.get("so_can_thuc_te"), "nguon": d.get("nguon")})


def _kiem_tra_tra_ncc(conn, d: dict, dong: list[dict]) -> None:
    """QT-KH-02: phiếu trả có lý do, đúng nhà cung cấp đã giao và đúng phiếu nhập gốc nếu có ghi."""
    ncc, pn = d.get("nha_cung_cap_id"), d.get("phieu_nhap_id")
    if not ncc:
        raise khong_hop_le("Phiếu trả phải chọn nhà cung cấp")
    if not (d.get("ly_do") or "").strip() and not all((x.get("ly_do") or "").strip() for x in dong):
        raise khong_hop_le("Ghi lý do trả hàng", [{"truong": "lyDo", "message": "Bắt buộc"}])
    if pn and gia_tri(conn, "SELECT nha_cung_cap_id FROM phieu_nhap WHERE id = ? AND trang_thai = 'Đã nhập kho'", (pn,)) != ncc:
        raise khong_hop_le("Phiếu nhập gốc không thuộc nhà cung cấp này hoặc chưa nhập kho")
    loi = []
    for x in dong:
        ten = gia_tri(conn, "SELECT ten FROM nguyen_lieu WHERE id = ?", (x["nguyen_lieu_id"],))
        goc = mot(conn, "SELECT p.id, p.nha_cung_cap_id AS ncc FROM lo_hang l JOIN dong_nhap n ON n.id = l.dong_nhap_id"
                        " JOIN phieu_nhap p ON p.id = n.phieu_nhap_id WHERE l.nguyen_lieu_id = ? AND l.ma_lo = ?",
                  (x["nguyen_lieu_id"], x.get("ma_lo"))) if x.get("ma_lo") else None
        if pn:
            dung = goc["id"] == pn if goc else not x.get("ma_lo") and gia_tri(
                conn, "SELECT 1 FROM dong_nhap WHERE phieu_nhap_id = ? AND nguyen_lieu_id = ?", (pn, x["nguyen_lieu_id"]))
            if not dung:
                loi.append({"truong": "dong", "message": f"{ten}{' lô ' + x['ma_lo'] if x.get('ma_lo') else ''} không thuộc phiếu nhập gốc"})
        elif (goc["ncc"] != ncc if goc else not gia_tri(
                conn, "SELECT 1 FROM ncc_nguyen_lieu WHERE nha_cung_cap_id = ? AND nguyen_lieu_id = ?", (ncc, x["nguyen_lieu_id"]))):
            loi.append({"truong": "dong", "message": f"{ten} không phải hàng của nhà cung cấp này"})
    if loi:
        raise khong_hop_le("Phiếu trả không khớp nơi đã nhập hàng", loi)


def _ncc_ghi(d: dict) -> int | None:
    """Có phiếu nhập gốc thì nhà cung cấp đọc qua phiếu nhập, không ghi lại (thiết kế CSDL mục 12.2)."""
    return None if d.get("phieu_nhap_id") else d.get("nha_cung_cap_id")


# --------------------------------------------------------------------------- lập, sửa
def lap(conn, nguoi: NguoiGoi, d: dict) -> int:
    loai = d["loai"]
    if not quy_tac_xuat.duoc_lap(conn, loai, nguoi):
        raise khong_du_quyen(f"Bạn không lập được phiếu {loai.lower()}")
    with giao_dich(conn):
        bay_gio = dong_ho.bay_gio(conn)
        ngay = dong_ho.ngay_kd_cua(bay_gio)
        if loai != "Trả nhà cung cấp":
            d["nha_cung_cap_id"] = d["phieu_nhap_id"] = None
        if loai == "Hủy hàng tươi cuối ngày" and gia_tri(
                conn, "SELECT so_phieu FROM phieu_xuat WHERE loai = ? AND ngay_kd = ? AND trang_thai <> 'Đã hủy'",
                (loai, ngay)):
            raise vi_pham("QT-KH-11", "Ngày kinh doanh này đã có phiếu hủy hàng tươi cuối ngày")
        dong = _chuan_bi_dong(conn, loai, d["dong"])
        if loai == "Trả nhà cung cấp":
            _kiem_tra_tra_ncc(conn, d, dong)
        id_ = them(conn, "phieu_xuat", {
            "so_phieu": so_chung_tu.cap_so(conn, TIEN_TO_XUAT[loai], ngay, "phieu_xuat"), "loai": loai, "ngay_kd": ngay,
            "thoi_diem_lap": bay_gio, "nguoi_lap_id": nguoi.nhan_vien_id, "nha_cung_cap_id": _ncc_ghi(d),
            "phieu_nhap_id": d.get("phieu_nhap_id"), "ly_do": d.get("ly_do"), "trang_thai": "Nháp"})
        _ghi_dong(conn, id_, dong)
        nhat_ky.ghi(conn, nguoi, "phieu_xuat", id_, "Thêm", moi={**d, "dong": dong})
        ket_qua = {}
        if d.get("gui"):
            _gui(conn, nguoi, id_)
            if loai == "Trả nhà cung cấp":
                ket_qua = _xac_nhan(conn, nguoi, id_)
    return id_


def _phieu(conn, phieu_id: int) -> dict:
    r = mot(conn, "SELECT x.*, coalesce(x.nha_cung_cap_id, pn.nha_cung_cap_id) AS ncc_id FROM phieu_xuat x"
                  " LEFT JOIN phieu_nhap pn ON pn.id = x.phieu_nhap_id WHERE x.id = ?", (phieu_id,))
    if r is None:
        raise khong_tim_thay("phiếu xuất")
    return r


def sua(conn, nguoi: NguoiGoi, phieu_id: int, d: dict) -> None:
    with giao_dich(conn):
        p = _phieu(conn, phieu_id)
        if p["trang_thai"] != "Nháp":
            raise xung_dot(f"Phiếu đang {p['trang_thai']}; chỉ sửa được bản nháp", "QT-KH-01")
        if p["nguoi_lap_id"] != nguoi.nhan_vien_id:
            raise khong_du_quyen("Chỉ người lập sửa được phiếu")
        dong = _chuan_bi_dong(conn, p["loai"], d["dong"])
        if p["loai"] == "Trả nhà cung cấp":
            if not d.get("nha_cung_cap_id"):
                d = {**d, "nha_cung_cap_id": p["ncc_id"], "phieu_nhap_id": p["phieu_nhap_id"]}
            _kiem_tra_tra_ncc(conn, d, dong)
        conn.execute("DELETE FROM dong_xuat WHERE phieu_xuat_id = ?", (phieu_id,))
        _ghi_dong(conn, phieu_id, dong)
        if p["loai"] == "Trả nhà cung cấp":
            conn.execute("UPDATE phieu_xuat SET nha_cung_cap_id = ?, phieu_nhap_id = ? WHERE id = ?",
                         (_ncc_ghi(d), d.get("phieu_nhap_id"), phieu_id))
        conn.execute("UPDATE phieu_xuat SET ly_do = ? WHERE id = ?", (d.get("ly_do"), phieu_id))
        nhat_ky.ghi(conn, nguoi, "phieu_xuat", phieu_id, "Sửa", moi={**d, "dong": dong})


# --------------------------------------------------------------------------- vòng đời
def _gui(conn, nguoi: NguoiGoi, phieu_id: int) -> None:
    p = _phieu(conn, phieu_id)
    conn.execute("UPDATE phieu_xuat SET trang_thai = 'Chờ xác nhận' WHERE id = ?", (phieu_id,))
    if p["loai"] != "Trả nhà cung cấp":
        nhan = thong_bao.nguoi_theo_vi_tri(conn, "QUAN_LY_CA", chi_trong_ca=True) or \
            thong_bao.nguoi_theo_vi_tri(conn, "QUAN_LY_CA")
        thong_bao.gui(conn, nhan, "Chờ xác nhận phiếu xuất", f"Phiếu {p['so_phieu']} ({p['loai'].lower()}) chờ xác nhận",
                      "phieu_xuat", phieu_id)


def doi_trang_thai(conn, nguoi: NguoiGoi, phieu_id: int, hanh_dong: str, ly_do: str | None = None) -> dict:
    """hanh_dong: 'gui' | 'rut-lai' | 'tra-lai' | 'huy' | 'xac-nhan'."""
    with giao_dich(conn):
        p = _phieu(conn, phieu_id)
        tt, la_nguoi_lap = p["trang_thai"], p["nguoi_lap_id"] == nguoi.nhan_vien_id
        can = {"gui": ("Nháp",), "rut-lai": ("Chờ xác nhận",), "tra-lai": ("Chờ xác nhận",),
               "huy": DANG_MO, "xac-nhan": ("Chờ xác nhận",)}[hanh_dong]
        if tt not in can:
            raise xung_dot(f"Phiếu đang {tt}", "QT-KH-01")
        ket_qua: dict = {}
        if hanh_dong in ("gui", "rut-lai", "huy"):
            if not la_nguoi_lap:
                raise khong_du_quyen("Chỉ người lập làm được thao tác này")
            if hanh_dong == "gui":
                _gui(conn, nguoi, phieu_id)
            elif hanh_dong == "rut-lai":
                conn.execute("UPDATE phieu_xuat SET trang_thai = 'Nháp' WHERE id = ?", (phieu_id,))
            else:
                if not ly_do:
                    raise khong_hop_le("Ghi lý do hủy phiếu")
                conn.execute("UPDATE phieu_xuat SET trang_thai = 'Đã hủy' WHERE id = ?", (phieu_id,))
        else:
            if not quy_tac_xuat.duoc_xac_nhan(conn, p["loai"], nguoi):
                raise khong_du_quyen(f"Bạn không xác nhận được phiếu {p['loai'].lower()}")
            if hanh_dong == "xac-nhan" and la_nguoi_lap and p["loai"] != "Trả nhà cung cấp":
                raise vi_pham("QT-KH-03", "Người lập phiếu không tự xác nhận phiếu của mình")
            if hanh_dong == "tra-lai":
                if not ly_do:
                    raise khong_hop_le("Ghi lý do trả lại")
                if p["nguoi_lap_id"] is None:
                    raise xung_dot("Phiếu do hệ thống lập, sửa thực xuất thay vì trả lại")
                conn.execute("UPDATE phieu_xuat SET trang_thai = 'Nháp', ly_do_tra_lai = ?, nguoi_tra_lai_id = ?,"
                             " thoi_diem_tra_lai = ? WHERE id = ?", (ly_do, nguoi.nhan_vien_id, dong_ho.bay_gio(conn), phieu_id))
                thong_bao.gui(conn, [p["nguoi_lap_id"]], "Phiếu bị trả lại", f"Phiếu {p['so_phieu']} bị trả lại: {ly_do}",
                              "phieu_xuat", phieu_id)
            else:
                ket_qua = _xac_nhan(conn, nguoi, phieu_id)
        nhat_ky.ghi(conn, nguoi, "phieu_xuat", phieu_id, "Đổi trạng thái", {"trang_thai": tt}, {"hanhDong": hanh_dong},
                    ly_do)
    return ket_qua


def _xac_nhan(conn, nguoi: NguoiGoi, phieu_id: int) -> dict:
    """Thiết kế backend 9.5: kiểm tra lại số lượng, cập nhật giá vốn, ghi sổ cái, hệ quả đổi tồn."""
    p = _phieu(conn, phieu_id)
    dong = nhieu(conn, "SELECT * FROM dong_xuat WHERE phieu_xuat_id = ? ORDER BY id", (phieu_id,))
    if p["loai"] == "Hủy hàng tươi cuối ngày":
        for d in dong:
            nl = mot(conn, "SELECT ten, ton_so_sach, luong_dang_giu FROM nguyen_lieu WHERE id = ?", (d["nguyen_lieu_id"],))
            huy = round(nl["ton_so_sach"] - nl["luong_dang_giu"], 3)
            if huy <= 0:
                raise vi_pham("QT-KH-11", f"{nl['ten']} không còn lượng để hủy; trả lại sửa phiếu")
            if abs(huy - d["so_luong"]) > 0.0005:
                raise vi_pham("QT-KH-11", f"{nl['ten']}: lượng phải hủy vừa đổi từ {d['so_luong']:g} thành {huy:g};"
                                          " trả lại phiếu để cân lại")
    _kiem_tra_so_luong(conn, dong)
    for d in dong:
        conn.execute("UPDATE dong_xuat SET gia_von = ? WHERE id = ?",
                     (round(ton_kho.gia_von_hien_tai(conn, d["nguyen_lieu_id"]), 2), d["id"]))
    conn.execute("UPDATE phieu_xuat SET trang_thai = 'Đã xác nhận', nguoi_xac_nhan_id = ?, thoi_diem_xac_nhan = ?"
                 " WHERE id = ?", (nguoi.nhan_vien_id, dong_ho.bay_gio(conn), phieu_id))
    if p["loai"] == "Hủy hàng tươi cuối ngày":
        _ghi_lech_can(conn, nguoi, p, dong)             # chụp tồn trước khi trừ kho
    # Vật tư decor không dùng tới ghi thực xuất 0 (QT-KH-12): giữ dòng trên phiếu, không có gì để ghi sổ cái
    for d in nhieu(conn, "SELECT * FROM dong_xuat WHERE phieu_xuat_id = ? AND so_luong > 0 ORDER BY id", (phieu_id,)):
        ton_kho.ghi_so_cai(conn, nguyen_lieu_id=d["nguyen_lieu_id"], loai=LOAI_SO_CAI[p["loai"]], so_luong=-d["so_luong"],
                           gia_von=d["gia_von"], ma_lo=d["ma_lo"], dong_xuat_id=d["id"], nguoi=nguoi)
    if p["loai"] == "Hủy hàng tươi cuối ngày" and p["nguoi_lap_id"]:
        from app.nhan_vien import dong_quan
        dong_quan.danh_dau_xong(conn, p["nguoi_lap_id"], "Hủy hàng tươi cuối ngày", p["ngay_kd"])
    return ton_kho.sau_khi_doi_ton(conn, [d["nguyen_lieu_id"] for d in dong], "Xuất kho", nguoi)


def _ghi_lech_can(conn, nguoi: NguoiGoi, p: dict, dong: list[dict]) -> None:
    """QT-KH-11: số cân lúc hủy khác sổ sách thì ghi thành chênh lệch kiểm kê để báo cáo thất thoát thấy, không chờ duyệt
    riêng: người xác nhận phiếu hủy đã thấy số cân. Giá trị chênh lệch ghi 0 vì phiếu hủy đã tính cả lượng theo sổ sách."""
    lech = [d for d in dong if d["so_can_thuc_te"] is not None and abs(d["so_can_thuc_te"] - d["so_luong"]) > 0.0005]
    if not lech:
        return
    from app.kho.dich_vu_kiem_ke import can_chu_quan, ton_den
    bay_gio = dong_ho.bay_gio(conn)
    ngay = p["ngay_kd"]
    bb = them(conn, "bien_ban_kiem_ke", {
        "so_bien_ban": so_chung_tu.cap_so(conn, "KK", ngay, "bien_ban_kiem_ke", "so_bien_ban"), "ngay_kd": ngay,
        "loai": "Giữa ca", "thoi_diem_bat_dau": bay_gio, "nguoi_lap_id": p["nguoi_lap_id"],
        "nguoi_ra_soat_id": nguoi.nhan_vien_id, "thoi_diem_ra_soat": bay_gio})
    for d in lech:
        ton = ton_den(conn, d["nguyen_lieu_id"], None, bay_gio)
        id_ = them(conn, "dong_kiem_ke", {
            "bien_ban_kiem_ke_id": bb, "nguyen_lieu_id": d["nguyen_lieu_id"], "ton_so_sach": ton,
            "luong_da_ra_mon": round(max(ton - d["so_luong"], 0), 3), "so_thuc_te": d["so_can_thuc_te"],
            "ly_do": f"Cân khi hủy cuối ngày, phiếu {p['so_phieu']}", "nguoi_dem_id": p["nguoi_lap_id"], "thoi_diem_dem": bay_gio,
            "trang_thai": "Chờ duyệt"})
        # Người cân là quản lý ca (danh sách đóng quán) thì chỉ chủ quán chốt được (QT-KH-04): dòng ở lại Chờ duyệt
        if co_mot_quyen(conn, nguoi, "CHU_QUAN") or not can_chu_quan(conn, {"vuot_nguong": 0, "nguoi_dem_id": p["nguoi_lap_id"]}):
            conn.execute("UPDATE dong_kiem_ke SET trang_thai = 'Đã duyệt', nguoi_duyet_id = ?, thoi_diem_duyet = ? WHERE id = ?",
                         (nguoi.nhan_vien_id, bay_gio, id_))
    nhat_ky.ghi(conn, nguoi, "bien_ban_kiem_ke", bb, "Thêm", moi={"phieuXuat": p["so_phieu"]}, ly_do="Hệ thống lập từ số cân khi hủy")


# --------------------------------------------------------------------------- 9.10 vật tư decor
def sua_thuc_xuat_decor(conn, nguoi: NguoiGoi, phieu_id: int, dong: list[dict]) -> None:
    with giao_dich(conn):
        p = _phieu(conn, phieu_id)
        if p["loai"] != "Xuất vật tư decor":
            raise khong_hop_le("Chỉ phiếu xuất vật tư decor sửa thực xuất ở đây")
        if p["trang_thai"] != "Chờ xác nhận":
            raise xung_dot(f"Phiếu đang {p['trang_thai']}")
        if not quy_tac_xuat.duoc_xac_nhan(conn, p["loai"], nguoi):
            raise tu_choi_quyen(nguoi, *quy_tac_xuat.XAC_NHAN[p["loai"]])
        cu = {r["id"]: r for r in nhieu(conn, "SELECT * FROM dong_xuat WHERE phieu_xuat_id = ?", (phieu_id,))}
        for i, d in enumerate(dong):
            if d.get("id"):
                if d["id"] not in cu:
                    raise khong_hop_le(f"Dòng {d['id']} không thuộc phiếu")
                r = cu[d["id"]]
                if r["so_luong_de_xuat"] is not None and d["so_luong"] > r["so_luong_de_xuat"] and not d.get("ly_do_chenh"):
                    raise vi_pham("QT-KH-12", "Thực xuất vượt danh mục phải ghi lý do", [
                        {"truong": f"dong[{i}].lyDoChenh", "message": "Bắt buộc khi xuất thêm"}])
                conn.execute("UPDATE dong_xuat SET so_luong = ?, ly_do_chenh = ? WHERE id = ?",
                             (d["so_luong"], d.get("ly_do_chenh"), d["id"]))
            else:
                if not d["so_luong"]:
                    raise khong_hop_le("Vật tư xuất thêm phải có số lượng lớn hơn 0")
                if not d.get("nguyen_lieu_id") or not d.get("ly_do_chenh"):
                    raise vi_pham("QT-KH-12", "Xuất thêm ngoài danh mục phải chọn vật tư và ghi lý do", [
                        {"truong": f"dong[{i}].lyDoChenh", "message": "Bắt buộc khi xuất thêm"}])
                if gia_tri(conn, "SELECT loai FROM nguyen_lieu WHERE id = ?", (d["nguyen_lieu_id"],)) != "Vật tư":
                    raise khong_hop_le("Chỉ xuất thêm vật tư")
                _ghi_dong(conn, phieu_id, [{**d, "so_luong_de_xuat": None, "nguon": None}])
        nhat_ky.ghi(conn, nguoi, "phieu_xuat", phieu_id, "Sửa",
                    {"thucXuat": [{"id": r["id"], "nguyen_lieu_id": r["nguyen_lieu_id"], "so_luong": r["so_luong"],
                                   "so_luong_de_xuat": r["so_luong_de_xuat"]} for r in cu.values()]}, {"thucXuat": dong})


def _vat_tu_decor(conn, y: dict) -> dict[tuple[int, str], float]:
    """Vật tư của gói và của phụ kiện đã chọn (trong bảng giá, hoặc ngoài bảng giá đã duyệt) theo (nguyên liệu, nguồn)."""
    nhu_cau: dict[tuple[int, str], float] = {}
    for r in nhieu(conn, "SELECT nguyen_lieu_id, so_luong_moi_lan FROM vat_tu_goi WHERE goi_decor_id = ?", (y["goi_decor_id"],)):
        k = (r["nguyen_lieu_id"], "Gói decor")
        nhu_cau[k] = nhu_cau.get(k, 0) + r["so_luong_moi_lan"]
    for r in nhieu(conn, "SELECT coalesce(x.nguyen_lieu_id, pk.nguyen_lieu_id) AS nl,"
                         " coalesce(x.so_luong_vat_tu, pk.so_luong_vat_tu, 1) * x.so_luong AS sl FROM yc_decor_phu_kien x"
                         " LEFT JOIN phu_kien_decor pk ON pk.id = x.phu_kien_decor_id WHERE x.yeu_cau_decor_id = ?"
                         " AND x.trang_thai_duyet IN ('Không cần duyệt', 'Đã duyệt')", (y["id"],)):
        if r["nl"]:
            k = (r["nl"], "Phụ kiện thêm")
            nhu_cau[k] = nhu_cau.get(k, 0) + r["sl"]
    return nhu_cau


def vat_tu_decor_thieu(conn, yeu_cau_decor_id: int) -> list[dict]:
    """QT-KH-12: vật tư không đủ cho yêu cầu decor theo tồn khả dụng hiện tại."""
    y = mot(conn, "SELECT id, goi_decor_id FROM yeu_cau_decor WHERE id = ?", (yeu_cau_decor_id,))
    can: dict[int, float] = {}
    for (nl, _), sl in _vat_tu_decor(conn, y).items():
        can[nl] = can.get(nl, 0) + sl
    kq = []
    for nl, sl in sorted(can.items()):
        n = mot(conn, "SELECT ten, dvt_kho, ton_so_sach - luong_dang_giu AS con FROM nguyen_lieu WHERE id = ?", (nl,))
        if n["con"] < sl:
            kq.append({"nguyenLieuId": nl, "ten": n["ten"], "dvt": n["dvt_kho"], "can": sl, "con": round(n["con"], 3),
                       "thieu": round(sl - max(n["con"], 0), 3)})
    return kq


def lap_phieu_xuat_decor(conn, viec_decor_id: int, nguoi=None) -> int:
    """Người 1 gọi khi phục vụ bắt đầu việc decor (F1.1.8, QT-KH-12). conn đang trong giao dịch của người gọi.
    Không kiểm tra tồn: thiếu thì quản lý ca sửa thực xuất trước khi xác nhận."""
    y = mot(conn, "SELECT y.id, y.goi_decor_id, g.ten AS ten_goi FROM viec_decor v JOIN yeu_cau_decor y"
                  " ON y.id = v.yeu_cau_decor_id JOIN goi_decor g ON g.id = y.goi_decor_id WHERE v.id = ?", (viec_decor_id,))
    if y is None:
        raise khong_tim_thay("việc decor")
    if gia_tri(conn, "SELECT 1 FROM phieu_xuat WHERE viec_decor_id = ? AND trang_thai <> 'Đã hủy'", (viec_decor_id,)):
        raise xung_dot("Việc decor đã có phiếu xuất vật tư")
    nhu_cau = _vat_tu_decor(conn, y)
    bay_gio = dong_ho.bay_gio(conn)
    ngay = dong_ho.ngay_kd_cua(bay_gio)
    id_ = them(conn, "phieu_xuat", {
        "so_phieu": so_chung_tu.cap_so(conn, "XD", ngay, "phieu_xuat"), "loai": "Xuất vật tư decor", "ngay_kd": ngay,
        "thoi_diem_lap": bay_gio, "nguoi_lap_id": None, "viec_decor_id": viec_decor_id,
        "ly_do": f"Gói {y['ten_goi']} và phụ kiện", "trang_thai": "Chờ xác nhận"})
    _ghi_dong(conn, id_, [{"nguyen_lieu_id": nl, "so_luong_de_xuat": sl, "so_luong": sl, "nguon": nguon}
                          for (nl, nguon), sl in sorted(nhu_cau.items())])
    thong_bao.gui(conn, thong_bao.nguoi_theo_vi_tri(conn, "QUAN_LY_CA", chi_trong_ca=True), "Chờ xác nhận phiếu xuất",
                  "Phiếu xuất vật tư decor chờ xác nhận", "phieu_xuat", id_)
    nhat_ky.ghi(conn, nguoi, "phieu_xuat", id_, "Thêm", moi={"viecDecorId": viec_decor_id}, ly_do="Hệ thống lập")
    return id_
